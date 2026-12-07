"""Chunk and extract metadata from episode influence reports."""
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Optional


EPISODE_HEADING = re.compile(
    r"^####\s+((?:CONS|PROD)-((?:19|20)\d{2}-\d{2})):\s*(.+)$"
)
DATE_PATTERN = re.compile(r"(?<!\d)((?:19|20)\d{2}-(?:0[1-9]|1[0-2]))(?!\d)")
SEVERITY_PATTERN = re.compile(
    r"\b(?:M2\s+)?(?:anomaly\s+)?severity:\s*"
    r"(CONFIRMED|STRONG|MODERATE|WEAK)\b",
    re.IGNORECASE,
)
ANOMALOUS_MONTHS_PATTERN = re.compile(
    r"(?:anomalous month(?:s|\(s\))?|anomaly months)\s*:\s*([^\)\n]+)",
    re.IGNORECASE,
)
WINDOW_PATTERN = re.compile(
    r"\bWindow:\s*((?:19|20)\d{2}-\d{2})\s+to\s+((?:19|20)\d{2}-\d{2})",
    re.IGNORECASE,
)
MAX_EPISODE_CHARS = 5000


@dataclass(frozen=True)
class EpisodeMetadata:
    episode_id: str
    anomaly_date: str
    anomaly_dates: tuple[str, ...]
    anomaly_severity: str
    anomaly_type: str
    window_start: str
    window_end: str

    @property
    def reporting_years(self) -> tuple[int, ...]:
        return tuple(sorted({int(date[:4]) for date in self.anomaly_dates}))


def extract_episode_metadata(text: str) -> Optional[EpisodeMetadata]:
    if "#### CONS-" not in text and "#### PROD-" not in text:
        return None
    heading = next(
        (EPISODE_HEADING.match(line) for line in text.splitlines()
         if EPISODE_HEADING.match(line)),
        None,
    )
    if heading is None:
        return None

    severity_match = SEVERITY_PATTERN.search(text)
    if severity_match is None:
        return None
    months_match = ANOMALOUS_MONTHS_PATTERN.search(text)
    dates = tuple(dict.fromkeys(
        DATE_PATTERN.findall(months_match.group(1))
    )) if months_match else ()
    if not dates:
        dates = (heading.group(2),)
    window_match = WINDOW_PATTERN.search(text)

    return EpisodeMetadata(
        episode_id=heading.group(1),
        anomaly_date=heading.group(2),
        anomaly_dates=dates,
        anomaly_severity=severity_match.group(1).upper(),
        anomaly_type=heading.group(3).split(",", 1)[0].strip().lower(),
        window_start=window_match.group(1) if window_match else heading.group(2),
        window_end=window_match.group(2) if window_match else heading.group(2),
    )


def _pack_lines(lines: list[str], max_chars: int) -> Iterator[tuple[int, str]]:
    start = 0
    current: list[str] = []
    length = 0
    for index, line in enumerate(lines):
        pieces = [line[offset:offset + max_chars]
                  for offset in range(0, len(line), max_chars)] or [""]
        for piece in pieces:
            added = len(piece) + (1 if current else 0)
            if current and length + added > max_chars:
                yield start, "\n".join(current)
                current = []
                length = 0
            if not current:
                start = index
            current.append(piece)
            length += len(piece) + (1 if len(current) > 1 else 0)
    if current:
        yield start, "\n".join(current)


def iter_episode_chunks(path: Path) -> Iterator[tuple[int, str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    starts = [
        index for index, line in enumerate(lines)
        if EPISODE_HEADING.match(line)
    ]
    if not starts:
        raise ValueError(f"No episode sections found in {path}")
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(lines)
        section = lines[start:end]
        metadata = extract_episode_metadata("\n".join(section))
        if metadata is None:
            raise ValueError(f"Could not extract anomaly metadata from {path}:{start + 1}")
        prefix = "\n".join((
            section[0],
            f"Anomaly date: {metadata.anomaly_date}",
            f"Anomaly months: {', '.join(metadata.anomaly_dates)}",
            f"Anomaly severity: {metadata.anomaly_severity}",
            f"Anomaly type: {metadata.anomaly_type}",
            f"Window: {metadata.window_start} to {metadata.window_end}",
        ))
        body = section[1:]
        max_body_chars = max(1, MAX_EPISODE_CHARS - len(prefix) - 1)
        for offset, chunk_text in _pack_lines(body, max_body_chars):
            yield start + offset + 2, f"{prefix}\n{chunk_text}"

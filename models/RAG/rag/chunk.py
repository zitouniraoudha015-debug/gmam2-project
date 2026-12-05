import math
import re
from dataclasses import dataclass
from typing import Optional


TOKEN_RE = re.compile(
    r"[A-Za-z_\u00C0-\u024F][A-Za-z0-9_\-\u00C0-\u024F]*",
    re.UNICODE,
)


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    file_path: str
    category: str
    line_start: int
    line_end: int
    text: str
    document_id: str = ""
    document_name: str = ""
    reporting_years: tuple[int, ...] = ()
    publication_year: Optional[int] = None
    entity: str = ""
    page_number: Optional[int] = None
    source: str = ""


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return max(1, math.ceil(len(text) / 4))


def tokenize(text: str) -> list[str]:
    return [match.lower() for match in TOKEN_RE.findall(text) if len(match) >= 2]

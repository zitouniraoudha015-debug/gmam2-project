import re
from dataclasses import dataclass


YEAR_PATTERN = re.compile(r"(?<!\d)((?:19|20)\d{2})(?!\d)")
ANOMALY_DATE_PATTERN = re.compile(r"(?<!\d)((?:19|20)\d{2})-(0[1-9]|1[0-2])(?:-\d{2})?(?!\d)")
KNOWN_ENTITIES = (
    "tunisia", "tunisian", "steg", "ministry of energy",
    "ministry", "electricity", "renewable energy",
)


@dataclass(frozen=True)
class QueryAnalysis:
    years: tuple[int, ...] = ()
    anomaly_dates: tuple[str, ...] = ()
    anomaly_severity: str = ""
    anomaly_type: str = ""
    year_range: tuple[int, int] | None = None
    entities: tuple[str, ...] = ()
    keywords: tuple[str, ...] = ()
    intent: str = "lookup"
    categories: tuple[str, ...] = ()


def extract_years(query: str) -> tuple[int, ...]:
    values = {int(match) for match in YEAR_PATTERN.findall(query)}
    return tuple(sorted(values))


def extract_reporting_years(text: str, header_names: tuple[str, ...] = ()) -> tuple[int, ...]:
    year_values = set()
    range_match = re.search(
        r"(?<!\d)((?:19|20)\d{2})\s*(?:-|–|—|to)\s*((?:19|20)\d{2})(?!\d)",
        text,
        re.IGNORECASE,
    )
    if range_match:
        start, end = sorted((int(range_match.group(1)), int(range_match.group(2))))
        year_values.update(range(start, end + 1))
    exact_years = extract_years(text)
    if exact_years:
        year_values.update(exact_years)
    return tuple(sorted(year_values))


def extract_record_reporting_years(text: str) -> tuple[int, ...]:
    fields = re.findall(
        r"(?:^|\|\s*)(year|period|date|data_year|reporting_year)\s*=\s*([^|]+)",
        text,
        re.IGNORECASE,
    )
    values = set()
    for _, value in fields:
        value = value.strip()
        range_match = re.search(
            r"(?<!\d)((?:19|20)\d{2})\s*(?:-|–|—|to)\s*((?:19|20)\d{2})(?!\d)",
            value,
            re.IGNORECASE,
        )
        if range_match:
            start, end = sorted((int(range_match.group(1)), int(range_match.group(2))))
            values.update(range(start, end + 1))
            continue
        values.update(extract_years(value))
    return tuple(sorted(values))


def extract_publication_year(text: str) -> int | None:
    patterns = (
        r"Rapport_Annuel_[^\s|]*_(\d{4})",
        r"report(?:_|\s).*?(\d{4})",
    )
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


def extract_entities(query: str) -> tuple[str, ...]:
    normalized = query.lower()
    found = []
    for entity in KNOWN_ENTITIES:
        if entity in normalized:
            label = {
                "tunisia": "Tunisia",
                "tunisian": "Tunisia",
                "steg": "STEG",
                "ministry of energy": "Ministry of Energy",
                "ministry": "Ministry",
                "electricity": "Electricity",
                "renewable energy": "Renewable Energy",
            }[entity]
            if label not in found:
                found.append(label)
    return tuple(found)


def analyze_query(query: str) -> QueryAnalysis:
    years = extract_years(query)
    anomaly_dates = tuple(dict.fromkeys(
        f"{match.group(1)}-{match.group(2)}"
        for match in ANOMALY_DATE_PATTERN.finditer(query)
    ))
    lowered = query.lower()
    severity_match = re.search(r"\b(confirmed|strong|moderate|weak)\b", lowered)
    anomaly_context = bool(re.search(
        r"\b(anomal(?:y|ies)|anomalie|anomalies|episode|episodes)\b", lowered
    ))
    anomaly_severity = (
        severity_match.group(1).upper()
        if anomaly_context and severity_match else ""
    )
    anomaly_type = ""
    if anomaly_context and re.search(r"\b(consommation|consumption)\b", lowered):
        anomaly_type = "consommation"
    elif anomaly_context and re.search(r"\bproduction\b", lowered):
        anomaly_type = "production"
    if not anomaly_context:
        anomaly_dates = ()
    year_range = None
    range_match = re.search(
        r"(?<!\d)((?:19|20)\d{2})\s*(?:-|–|—|to)\s*((?:19|20)\d{2})(?!\d)",
        query,
        re.IGNORECASE,
    )
    if range_match:
        start, end = sorted((int(range_match.group(1)), int(range_match.group(2))))
        year_range = (start, end)
        years = tuple(range(start, end + 1))

    if any(word in lowered for word in ("compare", "comparison", "versus", " vs ", "between")):
        intent = "comparison"
    elif any(word in lowered for word in ("why", "because", "reason")):
        intent = "explanation"
    elif any(word in lowered for word in ("how", "steps", "implement")):
        intent = "how_to"
    else:
        intent = "lookup"

    entities = extract_entities(query)
    stop_words = {
        "the", "a", "an", "of", "in", "on", "for", "to", "and", "or", "what",
        "was", "were", "is", "are", "how", "why", "between", "during",
    }
    keywords = tuple(
        sorted({
            word.lower()
            for word in re.findall(r"[A-Za-z][A-Za-z0-9_-]+", query)
            if len(word) >= 3 and word.lower() not in stop_words
            and not YEAR_PATTERN.fullmatch(word)
        })
    )

    categories = []
    if any(word in lowered for word in ("code", "bug", "function", "class", "api", "test")):
        categories.append("code")
    if any(word in lowered for word in ("data", "csv", "dataset", "statistics", "value",
                                       "electric", "energy", "consumption", "production")):
        categories.append("data")
    if any(word in lowered for word in ("document", "documentation", "report", "guide", "explain")):
        categories.append("documentation")
    if not categories:
        categories = ["code", "data", "documentation", "tests"]
    if anomaly_context and "documentation" not in categories:
        categories.append("documentation")

    return QueryAnalysis(
        years=years,
        anomaly_dates=anomaly_dates,
        anomaly_severity=anomaly_severity,
        anomaly_type=anomaly_type,
        year_range=year_range,
        entities=entities,
        keywords=keywords,
        intent=intent,
        categories=tuple(categories),
    )

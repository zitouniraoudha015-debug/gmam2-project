"""
Collect institutional, economic and news evidence, then build M2 attribution.

Run from the TEI project root:
python scripts\\build_attribution.py <anomaly_csv> <M2_STL_output_folder>

Optional .env:
MEDIACLOUD_API_KEY=...
MEDIACLOUD_COLLECTION_ID=...
TEI_START_DATE=1993-01-01
TEI_END_DATE=2026-12-31

Outputs:
data/interim/evidence_store.jsonl (derived; raw news in data/raw/news/ is read-only input)
data/raw/institutional/
data/raw/probe/
data/processed/source_collection_log.csv
data/processed/attribution_class_tests.csv
data/processed/attribution_episodes.csv
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent))

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

from src.event_analysis.anomaly_windows import load_anomaly_list
from src.event_analysis.attribution import (
    build_driver_table, class_level_tests, episode_evidence
)
from src.event_analysis.policy_events import (
    events_in_window, load_policy_events
)
from src.event_analysis.severity import (
    months_in_tiers, severity_table
)

DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
INTERIM = DATA / "interim"
EVIDENCE_STORE = INTERIM / "evidence_store.jsonl"   # DERIVED: rebuilt every run from immutable raw inputs
NEWS = RAW / "news"
DOCS = RAW / "institutional"
PROBE = RAW / "probe"

for folder in (NEWS, DOCS, PROBE, PROCESSED, INTERIM):
    folder.mkdir(parents=True, exist_ok=True)

START = os.getenv("TEI_START_DATE", "1993-01-01")
END = os.getenv("TEI_END_DATE", date.today().isoformat())
MC_KEY = os.getenv("MEDIACLOUD_API_KEY", "").strip()
MC_COLLECTION = os.getenv("MEDIACLOUD_COLLECTION_ID", "").strip()

S = requests.Session()
S.headers.update({
    "User-Agent": "Mozilla/5.0 (compatible; TunisiaEnergyResearch/1.0)",
    "Accept-Language": "fr,en,ar;q=0.8"
})

LOG = []
ARTICLES = {}


def log(source, status, detail="", count=0):
    LOG.append({
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "status": status,
        "records": int(count),
        "detail": str(detail)[:1000]
    })
    print(f"[{status:10}] {source:22} {count:5} {str(detail)[:140]}")


def get(url, source, **kwargs):
    try:
        r = S.get(url, timeout=60, **kwargs)
        r.raise_for_status()
        return r
    except Exception as exc:
        log(source, "FAILED", f"{url}: {exc}")
        return None


def uid(*values):
    raw = "|".join(str(x or "") for x in values)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def clean(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def normalize_date(value):
    if not value:
        return ""
    try:
        return pd.to_datetime(value, utc=True).date().isoformat()
    except Exception:
        return ""


def add_record(title, published="", source="unknown", language="",
               url="", text="", publisher="", kind="headline",
               metadata=None):
    title = clean(title)
    text = clean(text) or title
    if not title and not text:
        return

    published = normalize_date(published)
    key = uid(source, url or title, published)

    record = {
        "article_id": key,
        "title": title or text[:180],
        "published": published,
        "source": source,
        "language": language or "und",
        "url": url or "",
        "publisher": publisher or source,
        "text": text,
        "document_type": kind,
        "metadata": metadata or {}
    }

    previous = ARTICLES.get(key)
    if previous and len(previous["text"]) >= len(record["text"]):
        return

    ARTICLES[key] = record


def save_records():
    """Write the unified evidence store to data/interim/ (derived, rebuilt each run).
    data/raw/ is never written here: raw files are immutable inputs.
    Guard: if the raw scraped news is much larger than what was imported, the import failed --
    report FAILED and refuse to write a store that silently lost most of the evidence."""
    raw = NEWS / "articles.jsonl"
    raw_count = sum(1 for line in raw.open(encoding="utf-8") if line.strip()) if raw.exists() else 0
    if raw_count and len(ARTICLES) < 0.5 * raw_count:
        log("Evidence store", "FAILED", f"only {len(ARTICLES)} records vs {raw_count} raw news records; store NOT written")
        raise SystemExit(f"FAILED: evidence import lost most of the raw news ({len(ARTICLES)} of {raw_count}). Nothing written.")
    tmp = EVIDENCE_STORE.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for record in ARTICLES.values():
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    tmp.replace(EVIDENCE_STORE)
    log("Evidence store", "SAVED", str(EVIDENCE_STORE), len(ARTICLES))


def links_from_html(html, base):
    from html.parser import HTMLParser

    class Parser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.items = []
            self.href = None
            self.text = []

        def handle_starttag(self, tag, attrs):
            if tag.lower() == "a":
                self.href = dict(attrs).get("href")
                self.text = []

        def handle_data(self, data):
            if self.href is not None:
                self.text.append(data)

        def handle_endtag(self, tag):
            if tag.lower() == "a" and self.href is not None:
                self.items.append((
                    clean(" ".join(self.text)),
                    urljoin(base, self.href)
                ))
                self.href = None

    parser = Parser()
    parser.feed(html)
    return parser.items


def save_file(url, content, source, content_type=""):
    suffix = Path(urlparse(url).path).suffix.lower()
    if suffix not in (".pdf", ".csv", ".xls", ".xlsx", ".zip", ".docx"):
        suffix = ".pdf" if "pdf" in content_type.lower() else ".html"

    name = f"{source}_{uid(url)}{suffix}"
    path = DOCS / name
    path.write_bytes(content)
    return path


def pdf_text(path):
    try:
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
    except ImportError:
        try:
            import pdfplumber
            with pdfplumber.open(path) as pdf:
                return "\n".join(p.extract_text() or "" for p in pdf.pages)
        except ImportError:
            log("PDF extraction", "SKIPPED",
                "Install pypdf or pdfplumber to extract PDF text")
            return ""
    except Exception as exc:
        log("PDF extraction", "FAILED", f"{path.name}: {exc}")
        return ""


def download_document(url, source, title=""):
    r = get(url, source)
    if r is None:
        return

    ctype = r.headers.get("content-type", "")
    path = save_file(r.url, r.content, source, ctype)

    if path.suffix == ".pdf" or "pdf" in ctype.lower():
        text = pdf_text(path)
    elif "html" in ctype.lower():
        text = clean(re.sub(r"<[^>]+>", " ", r.text))
    else:
        text = ""

    if text:
        add_record(
            title or path.name, date.today().isoformat(), source, "fr",
            r.url, text, source, "official_document",
            {"local_path": str(path.relative_to(ROOT))}
        )

    log(source, "DOWNLOADED",
        f"{path.name}; extracted text characters={len(text)}", 1)


# ---------------------------------------------------------
# BCT: financial statistics, exchange-rate and indicator pages
# ---------------------------------------------------------

def scrape_bct():
    print("\n--- BCT ---")

    url = "https://www.bct.gov.tn/bct/siteprod/documents/BSF_fr.pdf"
    r = get(url, "BCT_BSF")

    if r:
        path = PROBE / "BSF_fr.pdf"
        path.write_bytes(r.content)
        text = pdf_text(path)

        if text:
            add_record(
                "BCT Bulletin des statistiques financières",
                date.today(), "bct", "fr", url, text,
                "Banque Centrale de Tunisie", "official_document",
                {"local_path": str(path.relative_to(ROOT))}
            )

        log("BCT_BSF", "DOWNLOADED",
            f"{len(r.content)} bytes; extracted {len(text)} characters", 1)

    for url in (
        "https://www.bct.gov.tn/bct/siteprod/cours.jsp",
        "https://www.bct.gov.tn/bct/siteprod/indicateurs.jsp"
    ):
        r = get(url, "BCT_indicators")
        if r:
            text = clean(re.sub(r"<[^>]+>", " ", r.text))
            add_record(
                "BCT exchange rates and economic indicators",
                date.today(), "bct", "fr", r.url, text,
                "Banque Centrale de Tunisie", "official_page"
            )


# ---------------------------------------------------------
# INS: industrial production, prices, tourism and statistics
# ---------------------------------------------------------

def scrape_ins():
    print("\n--- INS ---")

    urls = [
        "https://www.ins.tn/statistiques/45",
        "https://www.ins.tn/statistiques/72",
        "https://www.ins.tn/statistiques/50"
    ]

    keywords = (
        "production industrielle", "indice de la production",
        "industrie", "ipi", "tourisme", "prix", "production"
    )

    seen = set()

    for url in urls:
        r = get(url, "INS")
        if not r:
            continue

        for title, link in links_from_html(r.text, r.url):
            if link in seen:
                continue

            if not any(k in (title + " " + link).lower() for k in keywords):
                continue

            seen.add(link)
            suffix = Path(urlparse(link).path).suffix.lower()

            if suffix in (".pdf", ".xls", ".xlsx", ".csv", ".zip"):
                download_document(link, "INS", title)
            else:
                add_record(
                    title or "INS statistical page", date.today(),
                    "ins", "fr", link, title, "INS", "official_link"
                )

    log("INS", "DISCOVERED", "Relevant statistical pages and documents",
        len(seen))


# ---------------------------------------------------------
# STEG: reports, key figures and tariffs
# ---------------------------------------------------------

def scrape_steg():
    print("\n--- STEG ---")

    urls = [
        "https://www.steg.com.tn/fr/page/rapports",
        "https://www.steg.com.tn/fr/steg-en-chiffres",
        "https://www.steg.com.tn/fr/page/les-tarifs-d%C3%A9lectricit%C3%A9"
    ]

    seen = set()

    for url in urls:
        r = get(url, "STEG")
        if not r:
            continue

        for title, link in links_from_html(r.text, r.url):
            suffix = Path(urlparse(link).path).suffix.lower()

            if suffix in (".pdf", ".xls", ".xlsx", ".csv", ".zip"):
                if link not in seen:
                    seen.add(link)
                    download_document(link, "steg", title)

            elif any(k in (title + " " + link).lower()
                     for k in ("rapport", "chiffre", "tarif", "statistique")):
                add_record(
                    title, date.today(), "steg", "fr",
                    link, title, "STEG", "official_link"
                )

    log("STEG", "DISCOVERED", "Reports and statistical documents",
        len(seen))


# ---------------------------------------------------------
# Ministry of Energy / ONEM
# ---------------------------------------------------------

def scrape_ministry():
    print("\n--- Ministry of Energy ---")

    urls = [
        "https://www.energiemines.gov.tn/",
        "http://www.energiemines.gov.tn/"
    ]

    r = None
    for url in urls:
        r = get(url, "Energy_Ministry")
        if r:
            break

    if not r:
        return

    terms = (
        "hydrocarb", "electric", "gaz", "energie", "énergie",
        "renouvel", "mines", "strategie", "stratégie",
        "rapport", "production"
    )

    seen = set()

    for title, link in links_from_html(r.text, r.url):
        if link in seen:
            continue

        if not any(k in (title + " " + link).lower() for k in terms):
            continue

        seen.add(link)
        suffix = Path(urlparse(link).path).suffix.lower()

        if suffix in (".pdf", ".xls", ".xlsx", ".csv", ".zip"):
            download_document(link, "energy_ministry", title)
        else:
            add_record(
                title or "Energy Ministry page", date.today(),
                "energy_ministry", "ar", link, title,
                "Ministry of Energy", "official_link"
            )

    log("Energy_Ministry", "DISCOVERED",
        "Energy and mining pages/documents", len(seen))


# ---------------------------------------------------------
# JORT: official legal and regulatory documents
# ---------------------------------------------------------

def scrape_jort():
    print("\n--- JORT ---")

    r = get("http://www.iort.gov.tn/", "JORT")
    if not r:
        return

    if len(r.content) < 1000:
        match = re.search(
            r'(?:url\s*=\s*|location(?:\.href)?\s*=\s*)["\']([^"\']+)',
            r.text, re.I
        )
        if match:
            r = get(urljoin(r.url, match.group(1)), "JORT_redirect")

    if not r:
        return

    text = clean(re.sub(r"<[^>]+>", " ", r.text))
    add_record(
        "Journal Officiel de la République Tunisienne",
        date.today(), "jort", "fr", r.url, text,
        "IORT", "official_page"
    )

    count = 0
    terms = ("journal", "jort", "recherche", "texte",
             "loi", "decret", "décret", "arrete", "arrêté")

    for title, link in links_from_html(r.text, r.url):
        if any(k in (title + " " + link).lower() for k in terms):
            suffix = Path(urlparse(link).path).suffix.lower()
            if suffix in (".pdf", ".doc", ".docx"):
                download_document(link, "jort", title)
                count += 1

    log("JORT", "DISCOVERED", "Portal and linked legal documents", count)


# ---------------------------------------------------------
# Mendeley public dataset
# ---------------------------------------------------------

def scrape_mendeley():
    print("\n--- Mendeley ---")

    dataset = "j4gchzgr9n"
    urls = [
        f"https://data.mendeley.com/public-api/datasets/{dataset}",
        f"https://data.mendeley.com/public-api/datasets/{dataset}/files?folder_id=root&version=1"
    ]

    files = []

    for url in urls:
        r = get(url, "Mendeley", headers={"Accept": "application/json"})
        if not r:
            continue

        try:
            payload = r.json()
            if isinstance(payload, list):
                files.extend(payload)
            elif isinstance(payload, dict):
                files.extend(
                    payload.get("files")
                    or payload.get("data", {}).get("files")
                    or []
                )
        except Exception as exc:
            log("Mendeley", "PARSE_WARN", exc)

    seen = set()

    for item in files:
        name = item.get("filename") or item.get("name") or "dataset.csv"
        url = (
            item.get("download_url")
            or item.get("content_details", {}).get("download_url")
        )

        if not url or url in seen:
            continue

        seen.add(url)
        r = get(url, "Mendeley_file")
        if not r:
            continue

        path = DOCS / re.sub(r"[^A-Za-z0-9._-]", "_", name)
        path.write_bytes(r.content)

        if path.suffix.lower() == ".csv":
            try:
                df = pd.read_csv(path)
                log("Mendeley CSV", "DOWNLOADED",
                    f"{name}; shape={df.shape}", len(df))
            except Exception as exc:
                log("Mendeley CSV", "PARSE_WARN", f"{name}: {exc}")

    log("Mendeley", "COMPLETE" if seen else "FAILED", "Downloaded public dataset files" if seen else "No dataset files downloaded", len(seen))


# ---------------------------------------------------------
# Google News RSS: French, English and Arabic
# ---------------------------------------------------------

def scrape_google_news():
    print("\n--- Google News RSS ---")

    queries = [
        "Tunisia electricity consumption production STEG",
        "Tunisia natural gas supply energy production",
        "Tunisia industrial production tourism economy",
        "Tunisia energy strike outage power plant",
        "Tunisie électricité STEG gaz production industrielle tourisme",
        "تونس الكهرباء الطاقة الغاز الإنتاج الصناعي السياحة"
    ]

    extra = os.getenv("TEI_NEWS_QUERIES", "")
    queries.extend(q.strip() for q in extra.split(";") if q.strip())

    count = 0
    endpoint = "https://news.google.com/rss/search"

    for query in queries:
        for lang, hl, gl, ceid in (
            ("fr", "fr", "TN", "TN:fr"),
            ("en", "en", "TN", "TN:en"),
            ("ar", "ar", "TN", "TN:ar")
        ):
            try:
                r = S.get(
                    endpoint,
                    params={
                        "q": f'{query} after:{START} before:{END}',
                        "hl": hl, "gl": gl, "ceid": ceid
                    },
                    timeout=45
                )
                r.raise_for_status()
                root = ET.fromstring(r.content)

                for item in root.findall(".//item"):
                    title = item.findtext("title", "")
                    link = item.findtext("link", "")
                    pub = normalize_date(item.findtext("pubDate", ""))

                    source_node = item.find("source")
                    publisher = (
                        source_node.text if source_node is not None
                        else "Google News"
                    )

                    add_record(
                        title, pub, "google_news_rss", lang,
                        link, title, publisher, "headline"
                    )
                    count += 1

            except Exception as exc:
                log("Google News", "FAILED", f"{lang}/{query}: {exc}")

            time.sleep(0.2)

    log("Google News", "COLLECTED",
        "RSS headlines; not independently verified events", count)


# ---------------------------------------------------------
# Media Cloud
# ---------------------------------------------------------

def scrape_media_cloud():
    print("\n--- Media Cloud ---")

    if not MC_KEY:
        log("Media Cloud", "SKIPPED",
            "MEDIACLOUD_API_KEY not configured in .env")
        return

    # Media Cloud API v2 story search.
    endpoint = "https://api.mediacloud.org/api/v2/stories_public/list"

    queries = [
        "Tunisia electricity energy STEG",
        "Tunisia natural gas production",
        "Tunisia industrial production tourism economy",
        "Tunisie énergie électricité gaz"
    ]

    count = 0

    for query in queries:
        params = {
            "key": MC_KEY,
            "q": query,
            "start_date": START,
            "end_date": END,
            "rows": 100
        }

        if MC_COLLECTION:
            params["collection_id"] = MC_COLLECTION

        r = get(endpoint, "Media Cloud", params=params)
        if not r:
            continue

        try:
            payload = r.json()
            stories = payload if isinstance(payload, list) else payload.get("stories", [])

            for story in stories:
                add_record(
                    story.get("title", ""),
                    story.get("publish_date", ""),
                    "media_cloud",
                    story.get("language", ""),
                    story.get("url", ""),
                    story.get("title", ""),
                    story.get("media_name", "Media Cloud"),
                    "headline",
                    {"story_id": story.get("id")}
                )
                count += 1

        except Exception as exc:
            log("Media Cloud", "PARSE_WARN", exc)

    log("Media Cloud", "COLLECTED",
        "API story metadata; check API response and account access", count)


# ---------------------------------------------------------
# Coverage table
# ---------------------------------------------------------

def write_coverage():
    rows = []

    for record in ARTICLES.values():
        year = record["published"][:4]
        if year.isdigit():
            rows.append({
                "year": int(year),
                "source": record["source"]
            })

    # NOT mediacloud_coverage_by_year.csv: that file (year, all_stories, topical_stories) is the Media Cloud coverage
    # probe output read by attribution.episode_evidence; overwriting it caused KeyError: 'topical_stories'.
    target = PROCESSED / "news_coverage_by_year_source.csv"

    if rows:
        df = pd.DataFrame(rows)
        coverage = (
            df.groupby(["year", "source"])
            .size().unstack(fill_value=0).reset_index()
        )
        coverage.to_csv(target, index=False)
    else:
        pd.DataFrame(columns=["year"]).to_csv(target, index=False)



MIN_RAW_NEWS = int(os.getenv("TEI_MIN_RAW_NEWS", "10000"))


def check_raw_news_store():
    """Stop early if the scraped-news input is far smaller than expected (damaged or not restored)."""
    raw = NEWS / "articles.jsonl"
    n = sum(1 for line in raw.open(encoding="utf-8") if line.strip()) if raw.exists() else 0
    if n < MIN_RAW_NEWS:
        raise SystemExit(
            f"FAILED: {raw} has {n} records (expected at least {MIN_RAW_NEWS}; the scraped store had about 50,945). "
            "Restore it from git or the backup zip first. If this smaller size is intentional, set TEI_MIN_RAW_NEWS=0.")
    print(f"Raw news store OK: {n} records")


def collect_all_sources():
    print("\n========== SOURCE COLLECTION ==========")
    check_raw_news_store()

    # Institutional sources only.
    scrape_bct()
    scrape_ins()
    scrape_steg()
    scrape_ministry()
    scrape_jort()
    scrape_mendeley()

    # Import previously downloaded news. No news scraping.
    import_existing_news()

    save_records()
    write_coverage()

    pd.DataFrame(LOG).to_csv(
        PROCESSED / "source_collection_log.csv",
        index=False
    )

    print("\nSource collection finished.")
    print("Unified evidence records:", len(ARTICLES))
    print("Output:", EVIDENCE_STORE)


# ---------------------------------------------------------
# M2 attribution
# ---------------------------------------------------------

def build_attribution(anomaly_csv, stl_folder):
    required = [
        "anomaly_episodes.csv",
        "anomaly_windows.csv",
        "climate_monthly_index.csv",
        "economic_monthly_index.csv",
        "acled_monthly_index.csv"
    ]

    missing = [
        name for name in required
        if not (PROCESSED / name).exists()
    ]

    if missing:
        raise FileNotFoundError(
            "Required existing M2/index files are missing: "
            + ", ".join(missing)
        )

    anomalies = load_anomaly_list(str(anomaly_csv))

    episodes = pd.read_csv(
        PROCESSED / "anomaly_episodes.csv",
        parse_dates=["start", "end", "window_start", "window_end"]
    )

    windows = pd.read_csv(
        PROCESSED / "anomaly_windows.csv",
        parse_dates=["month"]
    )

    climate = pd.read_csv(PROCESSED / "climate_monthly_index.csv")
    economy = pd.read_csv(PROCESSED / "economic_monthly_index.csv")
    acled = pd.read_csv(PROCESSED / "acled_monthly_index.csv")

    drivers = build_driver_table(climate, economy, acled)

    coverage_path = PROCESSED / "mediacloud_coverage_by_year.csv"
    coverage = pd.read_csv(coverage_path)
    if not {"year", "topical_stories"} <= set(coverage.columns):
        raise SystemExit(
            f"FAILED: {coverage_path} has columns {list(coverage.columns)}; expected year, all_stories, topical_stories "
            "(Media Cloud coverage probe output). An older version of this script overwrote it. Restore the original "
            "mediacloud_coverage_by_year.csv or regenerate it with scripts/probe_mediacloud_coverage.py.")

    pools = {}

    for series, folder in {
        "consommation": "consumption",
        "production": "production"
    }.items():
        detector = Path(stl_folder) / folder / "detector_stl.csv"

        if not detector.exists():
            raise FileNotFoundError(detector)

        d = pd.read_csv(detector, usecols=["month"])
        pools[series] = pd.DatetimeIndex(
            pd.PeriodIndex(d["month"], freq="M").to_timestamp()
        )

    episode_table = episode_evidence(
        episodes, windows, anomalies, drivers, coverage
    ).merge(
        severity_table(episodes, anomalies),
        on="episode_id"
    )

    episodes_with_tier = episodes.merge(
        episode_table[["episode_id", "severity_tier"]],
        on="episode_id"
    )

    strong_months = months_in_tiers(
        episodes_with_tier, ["confirmed", "strong"]
    )

    strong_anomalies = anomalies[
        [
            (row.type_serie, row.month) in strong_months
            for row in anomalies.itertuples()
        ]
    ]

    tests = pd.concat([
        class_level_tests(anomalies, drivers, pools).assign(subset="all"),
        class_level_tests(
            strong_anomalies, drivers, pools
        ).assign(subset="confirmed_or_strong")
    ], ignore_index=True)

    tests.to_csv(
        PROCESSED / "attribution_class_tests.csv", index=False
    )

    episode_table.to_csv(
        PROCESSED / "attribution_episodes.csv", index=False
    )

    print("\n========== ATTRIBUTION RESULTS ==========")
    print(tests.round(3).to_string(index=False))

    print("\nEpisodes by series and severity:")
    print(
        episode_table.groupby(
            ["series", "severity_tier"]
        ).size().to_string()
    )

    print("\nAttribution complete.")


def import_existing_news():
    """
    Import previously downloaded Google News and Media Cloud data.
    No API calls and no scraping.

    Supported inputs:
      .jsonl, .json, .csv

    Searches recursively under data/raw/news/.
    """

    print("\n--- Importing existing news datasets ---")

    input_dir = NEWS
    # raw/news/articles.jsonl (scraped headlines) is an INPUT here; the unified store is written elsewhere.

    imported = 0
    skipped = 0

    # Avoid reading our own previously generated output.
    files = [
        p for p in input_dir.rglob("*")
        if p.is_file()
        and p.name != "done.jsonl"            # scrape-progress bookkeeping, not articles
        and p.suffix.lower() in (".jsonl", ".json", ".csv")
    ]

    def first_value(record, candidates):
        for key in candidates:
            value = record.get(key)
            if value is not None and str(value).strip():
                return value
        return ""

    def import_record(record, default_source):
        nonlocal imported, skipped

        if not isinstance(record, dict):
            skipped += 1
            return

        # Handle nested article/story structures.
        for nested_key in ("article", "story", "data"):
            nested = record.get(nested_key)
            if isinstance(nested, dict):
                record = {**record, **nested}

        title = first_value(record, [
            "title", "headline", "name"
        ])

        body = first_value(record, [
            "text", "content", "body", "description",
            "full_text", "article_text", "summary"
        ])

        url = first_value(record, [
            "url", "link", "source_url", "canonical_url"
        ])

        published = first_value(record, [
            "published", "published_at", "publish_date",
            "date", "datetime", "seendate", "publication_date"
        ])

        publisher = first_value(record, [
            "publisher", "media_name", "source_name",
            "domain", "outlet"
        ])

        language = first_value(record, [
            "language", "lang"
        ])

        source = first_value(record, [
            "source", "provider", "dataset"
        ]) or default_source

        if not title and not body:
            skipped += 1
            return

        # Preserve the complete original record as metadata.
        add_record(
            title=title or str(body)[:180],
            published=published,
            source=str(source),
            language=str(language),
            url=str(url),
            text=str(body or title),
            publisher=str(publisher or source),
            kind="downloaded_news",
            metadata={
                "original_record": record,
                "imported_from": default_source
            }
        )

        imported += 1

    for path in files:
        default_source = (
            "media_cloud"
            if "media" in path.name.lower()
            or "mediacloud" in str(path).lower()
            else "google_news_rss"
            if "google" in path.name.lower()
            else path.stem
        )

        try:
            if path.suffix.lower() == ".jsonl":
                with path.open("r", encoding="utf-8") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        try:
                            import_record(
                                json.loads(line), default_source
                            )
                        except json.JSONDecodeError:
                            skipped += 1

            elif path.suffix.lower() == ".json":
                with path.open("r", encoding="utf-8") as f:
                    payload = json.load(f)

                if isinstance(payload, list):
                    records = payload
                elif isinstance(payload, dict):
                    records = (
                        payload.get("articles")
                        or payload.get("stories")
                        or payload.get("results")
                        or payload.get("data")
                        or [payload]
                    )
                else:
                    records = []

                if isinstance(records, dict):
                    records = [records]

                for record in records:
                    import_record(record, default_source)

            elif path.suffix.lower() == ".csv":
                df = pd.read_csv(path)

                for record in df.to_dict(orient="records"):
                    import_record(record, default_source)

            log(
                path.name,
                "IMPORTED",
                f"Existing dataset: {path}",
                imported
            )

        except Exception as exc:
            log(path.name, "FAILED", str(exc))

    log(
        "Existing news datasets",
        "COMPLETE" if imported else "FAILED",
        f"Imported={imported}; skipped={skipped}",
        imported
    )

def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    anomaly_csv = Path(sys.argv[1])
    stl_folder = Path(sys.argv[2])

    if not anomaly_csv.exists():
        raise FileNotFoundError(anomaly_csv)

    collect_all_sources()
    build_attribution(anomaly_csv, stl_folder)


if __name__ == "__main__":
    main()
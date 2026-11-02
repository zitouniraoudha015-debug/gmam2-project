#!/usr/bin/env python3
"""
energy-dataset-kit / scrape.py

Pulls RAW (uncleaned) energy, financial, environmental and human-resource data
for the countries in config/countries.csv from public APIs, public files and
Firecrawl-scraped pages. Nothing is cleaned, converted, imputed or deduplicated.
Every output row carries provenance columns (source_url, scraped_at).

Usage:
    python scrape.py all --start 2000 --end 2024
    python scrape.py worldbank eurostat
    python scrape.py firecrawl --force
    python scrape.py owid --countries DZA,MAR

Core sources:  worldbank | eurostat | owid | eia | firecrawl
Export:        export  (page text/tables and manual downloads -> CSV; also runs after firecrawl)
Extra sources: imf | ilostat | nasa_power | ember | comtrade | unesco | gie | entsoe |
               entsog | ree | overpass | downloads      (see extra_sources.py)
"all" runs everything; sources whose API key is missing are skipped with a message.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.robotparser as robotparser
from pathlib import Path
from urllib.parse import urlencode, urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

_lim = sys.maxsize
while True:  # pages can produce very large CSV fields; raise the reader limit safely on every OS
    try:
        csv.field_size_limit(_lim)
        break
    except OverflowError:
        _lim //= 10

ROOT = Path(__file__).resolve().parent
CONFIG, DATA, RAW, LOGS = ROOT / "config", ROOT / "data", ROOT / "raw", ROOT / "logs"
LOG_PATH = LOGS / "request_log.csv"
LOG_FIELDS = ["timestamp_utc", "source", "method", "url", "http_status", "bytes", "sha256", "note"]
ALL_SOURCES = ["worldbank", "eurostat", "owid", "eia", "firecrawl"]

OWID_FILES = {
    "owid_energy": "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv",
    "owid_co2": "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv",
}

SESSION: requests.Session | None = None
REQUEST_TIMEOUT = 60.0
REQUEST_RETRIES = 3
REQUEST_BACKOFF = 1.0
STATS: dict[str, dict[str, int]] = {}


# --------------------------------------------------------------------------- utils
def load_env() -> None:
    p = ROOT / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def utcnow() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fieldnames: list[str] | None = None) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
        fieldnames, seen = [], set()
        for r in rows:
            for k in r:
                if k not in seen:
                    seen.add(k)
                    fieldnames.append(k)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)
    return len(rows)


def redact(url: str) -> str:
    return re.sub(r"(api_key=)[^&]+", r"\1REDACTED", url)


def log(source: str, method: str, url: str, status, nbytes: int, sha: str, note: str = "") -> None:
    LOGS.mkdir(parents=True, exist_ok=True)
    new = not LOG_PATH.exists()
    with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(LOG_FIELDS)
        w.writerow([utcnow(), source, method, redact(url), status, nbytes, sha, note[:300]])
    s = STATS.setdefault(source, {"ok": 0, "fail": 0})
    s["ok" if isinstance(status, int) and 200 <= status < 300 else "fail"] += 1


def make_session() -> requests.Session:
    s = requests.Session()
    retry = Retry(
        total=REQUEST_RETRIES,
        connect=REQUEST_RETRIES,
        read=REQUEST_RETRIES,
        status=REQUEST_RETRIES,
        backoff_factor=REQUEST_BACKOFF,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET", "POST"]),
        respect_retry_after_header=True,
    )
    s.mount("https://", HTTPAdapter(max_retries=retry))
    s.mount("http://", HTTPAdapter(max_retries=retry))
    contact = os.environ.get("CONTACT_EMAIL", "set CONTACT_EMAIL in .env")
    s.headers["User-Agent"] = f"energy-dataset-kit/1.0 (research; {contact})"
    return s


def fetch(source: str, url: str, params=None, method: str = "GET", delay: float = 0.0, **kw):
    """HTTP request with logging. Returns the Response or None on network error."""
    global SESSION
    if SESSION is None:
        SESSION = make_session()
    if delay:
        try:
            time.sleep(delay)
        except KeyboardInterrupt:
            print("\\n[interrupt] Stopped during request delay.", file=sys.stderr)
            raise
    try:
        r = SESSION.request(method, url, params=params, timeout=kw.pop("timeout", REQUEST_TIMEOUT), **kw)
    except requests.Timeout as e:
        log(source, method, url, "TIMEOUT", 0, "", f"{type(e).__name__}: {e}")
        print(f"  ! {source}: request timed out after {REQUEST_TIMEOUT:g}s", file=sys.stderr)
        return None
    except requests.ConnectionError as e:
        log(source, method, url, "CONNECTION_ERROR", 0, "", f"{type(e).__name__}: {e}")
        print(f"  ! {source}: connection error: {str(e)[:120]}", file=sys.stderr)
        return None
    except requests.RequestException as e:
        log(source, method, url, "ERR", 0, "", f"{type(e).__name__}: {e}")
        print(f"  ! {source}: request error {type(e).__name__}: {str(e)[:120]}", file=sys.stderr)
        return None
    sha = hashlib.sha256(r.content).hexdigest()
    log(source, method, r.url, r.status_code, len(r.content), sha, "" if r.ok else r.text[:200])
    if not r.ok:
        print(f"  ! {source}: HTTP {r.status_code} for {r.url[:180]}", file=sys.stderr)
    return r

def save_raw(source: str, filename: str, content: bytes) -> str:
    p = RAW / source / filename
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_bytes(content)
    os.replace(tmp, p)
    return str(p.relative_to(ROOT))


def selected_countries(args) -> list[dict]:
    rows = read_csv(CONFIG / "countries.csv")
    if args.countries:
        want = {c.strip().upper() for c in args.countries.split(",")}
        rows = [r for r in rows if r["iso3"] in want]
    return rows


# --------------------------------------------------------------------------- World Bank
def run_worldbank(args) -> None:
    countries = selected_countries(args)
    codes = ";".join(c["iso3"] for c in countries)
    indicators = read_csv(CONFIG / "indicators_worldbank.csv")
    out: list[dict] = []
    print(f"[worldbank] {len(indicators)} indicators x {len(countries)} countries")
    for ind in indicators:
        page = 1
        while True:
            url = f"https://api.worldbank.org/v2/country/{codes}/indicator/{ind['indicator_id']}"
            params = {"format": "json", "per_page": 1000, "page": page, "date": f"{args.start}:{args.end}"}
            r = fetch("worldbank", url, params, delay=args.delay)
            if r is None or not r.ok:
                break
            save_raw("worldbank", f"{ind['indicator_id']}_p{page}.json", r.content)
            try:
                payload = r.json()
            except ValueError:
                break
            if not isinstance(payload, list) or len(payload) < 2 or payload[1] is None:
                msg = payload[0].get("message") if payload and isinstance(payload[0], dict) else payload
                print(f"  - {ind['indicator_id']}: no data ({str(msg)[:100]})")
                break
            meta, rows = payload
            for row in rows:
                out.append({
                    "theme": ind["theme"],
                    "country_iso3": row.get("countryiso3code"),
                    "country_wb_id": (row.get("country") or {}).get("id"),
                    "country_name": (row.get("country") or {}).get("value"),
                    "indicator_id": (row.get("indicator") or {}).get("id"),
                    "indicator_name": (row.get("indicator") or {}).get("value"),
                    "year": row.get("date"),
                    "value": row.get("value"),
                    "unit": row.get("unit"),
                    "obs_status": row.get("obs_status"),
                    "decimal": row.get("decimal"),
                    "source_url": redact(r.url),
                    "scraped_at": utcnow(),
                })
            if page >= int(meta.get("pages", 1)):
                break
            page += 1
    n = write_csv(DATA / "worldbank_raw.csv", out)
    print(f"[worldbank] wrote data/worldbank_raw.csv ({n} rows)")


# --------------------------------------------------------------------------- Eurostat
def jsonstat_rows(js: dict):
    """Decode a JSON-stat 2.0 cube into flat rows. Values are untouched."""
    ids, sizes, dims = js["id"], js["size"], js["dimension"]
    cats = []
    for d in ids:
        cat = dims[d]["category"]
        idx = cat["index"]
        codes = idx if isinstance(idx, list) else [c for c, _ in sorted(idx.items(), key=lambda kv: kv[1])]
        cats.append((codes, cat.get("label", {})))
    strides, s = [], 1
    for size in reversed(sizes):
        strides.insert(0, s)
        s *= size
    values = js.get("value", {})
    if isinstance(values, list):
        values = {i: v for i, v in enumerate(values) if v is not None}
    status = js.get("status", {})
    if isinstance(status, list):
        status = {i: v for i, v in enumerate(status) if v}
    for flat, v in values.items():
        flat = int(flat)
        rem, row = flat, {}
        for d, (codes, labels), stride in zip(ids, cats, strides):
            i, rem = divmod(rem, stride)
            row[d] = codes[i]
            row[d + "_label"] = labels.get(codes[i], "")
        row["value"] = v
        row["flag"] = status.get(str(flat), status.get(flat, ""))
        yield row


def parse_filters(spec: str) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for part in filter(None, (spec or "").split(";")):
        k, _, vals = part.partition("=")
        for v in vals.split("|"):
            pairs.append((k.strip(), v.strip()))
    return pairs


def run_eurostat(args) -> None:
    countries = [c for c in selected_countries(args) if c["eurostat_geo"]]
    if not countries:
        print("[eurostat] no Eurostat-covered countries selected; skipping")
        return

    base = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
    datasets = read_csv(CONFIG / "eurostat_datasets.csv")
    year_batch = max(1, int(args.eurostat_year_batch))

    # Build the work list once so progress reflects the actual request count.
    jobs = []
    for ds in datasets:
        for c in countries:
            if ds["chunk"] == "year":
                windows = [
                    (str(y), str(min(y + year_batch - 1, args.end)))
                    for y in range(args.start, args.end + 1, year_batch)
                ]
            else:
                windows = [(str(args.start), str(args.end))]
            for since, until in windows:
                jobs.append((ds, c, since, until))

    total = len(jobs)
    print(
        f"[eurostat] {len(datasets)} datasets x {len(countries)} countries "
        f"= {total} requests (year batch: {year_batch})"
    )
    completed = 0

    # Each response is decoded and the CSV is atomically refreshed immediately.
    # Existing valid JSON responses are reused on restart when --no-resume is absent.
    rows_by_dataset: dict[str, list[dict]] = {ds["dataset"]: [] for ds in datasets}
    output_paths = {
        ds["dataset"]: DATA / f"eurostat_{ds['dataset']}_raw.csv"
        for ds in datasets
    }

    for ds, c, since, until in jobs:
        dataset = ds["dataset"]
        geo = c["eurostat_geo"]
        filename = f"{dataset}_{geo}_{since}-{until}.json"
        cache_path = RAW / "eurostat" / filename
        params = [
            ("format", "JSON"), ("lang", "EN"), ("geo", geo),
            ("sinceTimePeriod", since), ("untilTimePeriod", until),
        ] + parse_filters(ds["filters"])
        request_url = base + dataset + "?" + urlencode(params)
        payloads: list[tuple[dict, str]] = []
        from_cache = False

        if not args.no_resume and cache_path.exists():
            try:
                cached = json.loads(cache_path.read_text(encoding="utf-8"))
                if isinstance(cached, dict) and "id" in cached:
                    payloads = [(cached, request_url)]
                    from_cache = True
            except (OSError, UnicodeError, json.JSONDecodeError):
                pass

        # Backward compatibility: reuse all old one-year cache files when a
        # multi-year batch is requested. If even one year is missing, fetch
        # the complete batch instead of silently producing a partial interval.
        if not payloads and not args.no_resume and ds["chunk"] == "year" and since != until:
            old_year_payloads = []
            all_old_years_exist = True
            for year in range(int(since), int(until) + 1):
                old_name = f"{dataset}_{geo}_{year}-{year}.json"
                old_path = RAW / "eurostat" / old_name
                if not old_path.exists():
                    all_old_years_exist = False
                    break
                try:
                    old_js = json.loads(old_path.read_text(encoding="utf-8"))
                    if not isinstance(old_js, dict) or "id" not in old_js:
                        all_old_years_exist = False
                        break
                    old_params = [
                        ("format", "JSON"), ("lang", "EN"), ("geo", geo),
                        ("sinceTimePeriod", str(year)), ("untilTimePeriod", str(year)),
                    ] + parse_filters(ds["filters"])
                    old_url = base + dataset + "?" + urlencode(old_params)
                    old_year_payloads.append((old_js, old_url))
                except (OSError, UnicodeError, json.JSONDecodeError):
                    all_old_years_exist = False
                    break
            if all_old_years_exist and old_year_payloads:
                payloads = old_year_payloads
                from_cache = True

        if not payloads:
            r = fetch("eurostat", base + dataset, params, delay=args.delay)
            if r is None or not r.ok:
                completed += 1
                print(f"[eurostat] progress {completed}/{total} ({completed / max(total, 1):.1%})")
                continue
            try:
                js = r.json()
            except ValueError:
                print(f"  - {dataset} {geo} {since}-{until}: invalid JSON response")
                completed += 1
                print(f"[eurostat] progress {completed}/{total} ({completed / max(total, 1):.1%})")
                continue
            if not isinstance(js, dict) or "id" not in js:
                print(f"  - {dataset} {geo} {since}-{until}: response has no JSON-stat data")
                completed += 1
                print(f"[eurostat] progress {completed}/{total} ({completed / max(total, 1):.1%})")
                continue
            save_raw("eurostat", filename, r.content)
            payloads = [(js, r.url)]

        for js, source_url in payloads:
            if "error" in js or "id" not in js:
                print(f"  - {dataset} {geo} {since}-{until}: {str(js.get('error'))[:120]}")
                continue
            try:
                for row in jsonstat_rows(js):
                    row.update({
                        "dataset": dataset,
                        "theme": ds["theme"],
                        "country_iso3": c["iso3"],
                        "source_url": source_url,
                        "scraped_at": utcnow(),
                    })
                    rows_by_dataset[dataset].append(row)
            except (KeyError, TypeError, ValueError, IndexError) as e:
                print(f"  - {dataset} {geo} {since}-{until}: JSON-stat decode error: {e}")

        # Save after every successful/cached response. If interrupted, completed
        # work remains on disk and is reconstructed from cached JSON next run.
        rows = rows_by_dataset[dataset]
        if rows:
            write_csv(output_paths[dataset], rows)

        completed += 1
        status = "cached" if from_cache else "downloaded"
        print(
            f"[eurostat] {completed}/{total} ({completed / max(total, 1):.1%}) "
            f"{dataset} / {geo} / {since}-{until} [{status}]",
            flush=True,
        )

    for ds in datasets:
        dataset = ds["dataset"]
        n = len(rows_by_dataset[dataset])
        if n:
            write_csv(output_paths[dataset], rows_by_dataset[dataset])
        print(f"[eurostat] {dataset}: {n} rows")


# --------------------------------------------------------------------------- OWID files
def run_owid(args) -> None:
    wanted = {c["iso3"] for c in selected_countries(args)}
    for name, url in OWID_FILES.items():
        print(f"[owid] downloading {name}")
        r = fetch("owid", url, delay=args.delay)
        if r is None or not r.ok:
            continue
        save_raw("owid", f"{name}_full.csv", r.content)  # untouched full file
        text = r.content.decode("utf-8-sig")
        reader = csv.DictReader(text.splitlines())
        rows = []
        for row in reader:
            if row.get("iso_code") in wanted:
                row["source_url"] = url
                row["scraped_at"] = utcnow()
                rows.append(row)
        fields = list(reader.fieldnames or []) + ["source_url", "scraped_at"]
        n = write_csv(DATA / f"{name}_raw.csv", rows, fields)
        print(f"[owid] wrote data/{name}_raw.csv ({n} rows, all original columns kept)")


# --------------------------------------------------------------------------- EIA v2
def run_eia(args) -> None:
    key = os.environ.get("EIA_API_KEY")
    if not key:
        print("[eia] EIA_API_KEY not set; skipping (free key: https://www.eia.gov/opendata/)")
        return
    url = "https://api.eia.gov/v2/international/data/"
    out: list[dict] = []
    length = 5000
    for c in selected_countries(args):
        offset, page = 0, 0
        print(f"[eia] {c['iso3']}")
        while page < args.eia_max_pages:
            params = [("api_key", key), ("frequency", "annual"), ("data[0]", "value"),
                      ("facets[countryRegionId][]", c["iso3"]), ("start", str(args.start)), ("end", str(args.end)),
                      ("sort[0][column]", "period"), ("sort[0][direction]", "asc"),
                      ("offset", str(offset)), ("length", str(length))]
            r = fetch("eia", url, params, delay=args.delay)
            if r is None or not r.ok:
                break
            save_raw("eia", f"{c['iso3']}_offset{offset}.json", r.content)
            try:
                resp = r.json().get("response", {})
            except ValueError:
                break
            data = resp.get("data", [])
            for row in data:
                row.update({"country_iso3": c["iso3"], "source_url": redact(r.url), "scraped_at": utcnow()})
                out.append(row)
            total = int(resp.get("total", 0) or 0)
            offset += length
            page += 1
            if not data or offset >= total:
                break
    n = write_csv(DATA / "eia_international_raw.csv", out) if out else 0
    print(f"[eia] wrote data/eia_international_raw.csv ({n} rows)")


# --------------------------------------------------------------------------- Firecrawl
_robots: dict[str, robotparser.RobotFileParser | None] = {}


def robots_allows(url: str) -> bool:
    u = urlparse(url)
    base = f"{u.scheme}://{u.netloc}"
    if base not in _robots:
        rp = robotparser.RobotFileParser()
        try:
            r = fetch("robots", base + "/robots.txt", timeout=20)
            if r is not None and r.status_code == 200:
                rp.parse(r.text.splitlines())
                _robots[base] = rp
            else:
                _robots[base] = None
        except Exception:
            _robots[base] = None
    rp = _robots[base]
    return True if rp is None else rp.can_fetch("*", url)


def run_firecrawl(args) -> None:
    key = os.environ.get("FIRECRAWL_API_KEY")
    if not key:
        print("[firecrawl] FIRECRAWL_API_KEY not set; skipping")
        return
    wanted = {c["iso3"] for c in selected_countries(args)} | {"ALL"}
    targets = [t for t in read_csv(CONFIG / "firecrawl_targets.csv")
               if t["enabled"].lower() == "yes" and t["country_iso3"] in wanted]
    print(f"[firecrawl] {len(targets)} enabled targets")
    inv_path = DATA / "firecrawl_pages_raw.csv"
    prev = {r["target_url"]: r for r in read_csv(inv_path)} if inv_path.exists() else {}
    out: list[dict] = []
    for t in targets:
        url = t["url"]
        stem = f"{t['country_iso3']}_{hashlib.sha1(url.encode()).hexdigest()[:10]}"
        rec = {"country_iso3": t["country_iso3"], "theme": t["theme"], "publisher": t["publisher"],
               "target_url": url, "final_url": "", "http_status": "", "title": "", "markdown_file": "",
               "html_file": "", "markdown_bytes": 0, "markdown_sha256": "", "scraped_at": utcnow(), "error": ""}
        if not args.ignore_robots and not robots_allows(url):
            rec["error"] = "skipped: disallowed by robots.txt"
            out.append(rec)
            print(f"  - robots.txt disallows {url}")
            continue
        if not args.force and (RAW / "firecrawl" / f"{stem}.md").exists():
            if url in prev:  # keep the earlier inventory row instead of overwriting it with "skipped"
                out.append(prev[url])
            else:
                rec["error"] = "skipped: already scraped (use --force)"
                out.append(rec)
            continue
        r = fetch("firecrawl", "https://api.firecrawl.dev/v1/scrape", method="POST", delay=args.delay,
                  headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                  json={"url": url, "formats": ["markdown", "rawHtml"], "onlyMainContent": False,
                        "waitFor": 1500, "timeout": 60000}, timeout=150)
        if r is None:
            rec["error"] = "network error (see request_log.csv)"
            out.append(rec)
            continue
        if not r.ok:
            rec["http_status"] = r.status_code
            rec["error"] = f"firecrawl HTTP {r.status_code}: {r.text[:150]}"
            out.append(rec)
            continue
        d = (r.json() or {}).get("data", {}) or {}
        meta = d.get("metadata", {}) or {}
        md = (d.get("markdown") or "").encode("utf-8")
        html = (d.get("rawHtml") or "").encode("utf-8")
        rec.update({
            "final_url": meta.get("sourceURL") or meta.get("url") or "",
            "http_status": meta.get("statusCode", ""),
            "title": meta.get("title", ""),
            "markdown_bytes": len(md),
            "markdown_sha256": hashlib.sha256(md).hexdigest(),
            "markdown_file": save_raw("firecrawl", f"{stem}.md", md),
            "html_file": save_raw("firecrawl", f"{stem}.html", html),
            "scraped_at": utcnow(),
        })
        save_raw("firecrawl", f"{stem}.json", r.content)
        out.append(rec)
        print(f"  + {t['country_iso3']} {t['publisher']}: {len(md)} bytes")
    n = write_csv(DATA / "firecrawl_pages_raw.csv", out)
    print(f"[firecrawl] wrote data/firecrawl_pages_raw.csv ({n} rows)")
    export_firecrawl()


# --------------------------------------------------------------------------- export everything to CSV
from html.parser import HTMLParser  # noqa: E402


class _TableParser(HTMLParser):
    """Collects every <table> as rows of (cell_text, is_header). Handles nested tables."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: list = []
        self._ctx: list[dict] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        cur = self._ctx[-1] if self._ctx else None
        if tag in ("script", "style"):
            self._skip += 1
        elif tag == "table":
            self._ctx.append({"rows": [], "row": None, "cell": None})
        elif tag == "tr" and cur is not None:
            cur["row"] = []
        elif tag in ("td", "th") and cur is not None and cur["row"] is not None:
            cur["cell"] = {"text": [], "hdr": tag == "th"}
        elif tag == "br" and cur is not None and cur["cell"] is not None:
            cur["cell"]["text"].append(" ")

    def handle_endtag(self, tag):
        cur = self._ctx[-1] if self._ctx else None
        if tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
        elif tag in ("td", "th") and cur is not None and cur["cell"] is not None and cur["row"] is not None:
            cur["row"].append((" ".join("".join(cur["cell"]["text"]).split()), cur["cell"]["hdr"]))
            cur["cell"] = None
        elif tag == "tr" and cur is not None and cur["row"] is not None:
            cur["rows"].append(cur["row"])
            cur["row"] = None
        elif tag == "table" and cur is not None:
            self.tables.append(self._ctx.pop()["rows"])

    def handle_data(self, data):
        if self._ctx and self._ctx[-1]["cell"] is not None and not self._skip:
            self._ctx[-1]["cell"]["text"].append(data)


def html_tables(html: str) -> list:
    p = _TableParser()
    try:
        p.feed(html)
        p.close()
    except Exception:  # malformed HTML: keep whatever was parsed
        pass
    return [t for t in p.tables if t]


def markdown_tables(text: str) -> list:
    """Pipe tables (what Firecrawl returns for PDFs and many pages). First row is marked as header."""
    tables, cur = [], []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|") and s.count("|") >= 2:
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(c and set(c) <= set(":- ") and "-" in c for c in cells):
                continue  # separator row
            cur.append([(c, not cur) for c in cells])
        elif cur:
            tables.append(cur)
            cur = []
    if cur:
        tables.append(cur)
    return tables


def export_firecrawl() -> None:
    """Turn saved Firecrawl pages into CSV: one row per non-blank text line + one row per table cell."""
    inv = DATA / "firecrawl_pages_raw.csv"
    if not inv.exists():
        print("[export] no firecrawl inventory yet; skipping page export")
        return
    text_rows, cell_rows = [], []
    for rec in read_csv(inv):
        mdp, htp = rec.get("markdown_file"), rec.get("html_file")
        md = (ROOT / mdp).read_text("utf-8", errors="replace") if mdp and (ROOT / mdp).exists() else ""
        html = (ROOT / htp).read_text("utf-8", errors="replace") if htp and (ROOT / htp).exists() else ""
        if not md and not html:
            continue
        base = {"country_iso3": rec["country_iso3"], "publisher": rec["publisher"],
                "target_url": rec["target_url"], "scraped_at": rec["scraped_at"]}
        for n, line in enumerate(md.splitlines(), 1):
            if line.strip():
                text_rows.append({**base, "line_no": n, "text": line})
        tables, fmt = html_tables(html), "html"
        if not tables:
            tables, fmt = markdown_tables(md), "markdown"
        for ti, t in enumerate(tables, 1):
            for ri, row in enumerate(t, 1):
                for ci, (txt, hdr) in enumerate(row, 1):
                    if txt != "":
                        cell_rows.append({**base, "source_format": fmt, "table_index": ti, "row_index": ri,
                                          "col_index": ci, "is_header": int(hdr), "cell_text": txt})
    if text_rows:
        print(f"[export] data/firecrawl_text_raw.csv ({write_csv(DATA / 'firecrawl_text_raw.csv', text_rows)} rows)")
    if cell_rows:
        print(f"[export] data/firecrawl_tables_raw.csv ({write_csv(DATA / 'firecrawl_tables_raw.csv', cell_rows)} cells)")
    if not text_rows and not cell_rows:
        print("[export] no saved page content found")


def _safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_")


def export_manual() -> None:
    """Convert files you downloaded by hand into raw/manual/ to CSV (.csv copied, .xlsx/.xlsm every sheet)."""
    base = RAW / "manual"
    if not base.exists():
        return
    for p in sorted(base.rglob("*")):
        if not p.is_file():
            continue
        ext = p.suffix.lower()
        stamp = {"source_file": str(p.relative_to(ROOT)), "scraped_at": utcnow()}
        if ext == ".csv":
            text = None
            for enc in ("utf-8-sig", "cp1252", "latin-1"):
                try:
                    text = p.read_text(enc)
                    break
                except UnicodeDecodeError:
                    continue
            rows = [{**r, **stamp} for r in csv.DictReader(io.StringIO(text or ""))]
            if rows:
                print(f"[export] data/manual_{_safe(p.stem)}_raw.csv ({write_csv(DATA / f'manual_{_safe(p.stem)}_raw.csv', rows)} rows)")
        elif ext in (".xlsx", ".xlsm"):
            try:
                import openpyxl
            except ImportError:
                print(f"[export] openpyxl not installed; cannot convert {p.name} (pip install openpyxl)")
                continue
            wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
            for ws in wb.worksheets:
                grid = [list(r) for r in ws.iter_rows(values_only=True)]
                width = max((len(r) for r in grid), default=0)
                rows = [{**stamp, "sheet": ws.title, "row_number": i, **{f"c{j + 1}": ("" if v is None else v)
                                                                      for j, v in enumerate(r)}}
                        for i, r in enumerate(grid, 1) if any(v is not None for v in r)]
                if rows:
                    fn = f"manual_{_safe(p.stem)}__{_safe(ws.title)}_raw.csv"
                    fields = list(stamp) + ["sheet", "row_number"] + [f"c{j + 1}" for j in range(width)]
                    print(f"[export] data/{fn} ({write_csv(DATA / fn, rows, fields)} rows)")
        elif ext in (".xls", ".pdf", ".zip"):
            print(f"[export] {p.name}: {ext} cannot be converted automatically (save as .xlsx/.csv, or add the PDF URL to firecrawl_targets.csv)")


def run_export(args) -> None:
    export_firecrawl()
    export_manual()


# --------------------------------------------------------------------------- manifest
def write_manifest() -> None:
    rows = []
    for p in sorted(DATA.glob("*.csv")):
        if p.name == "MANIFEST.csv":
            continue
        with open(p, newline="", encoding="utf-8") as f:
            n = max(sum(1 for _ in f) - 1, 0)
        rows.append({"file": p.name, "rows": n, "bytes": p.stat().st_size,
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "generated_at": utcnow()})
    if rows:
        write_csv(DATA / "MANIFEST.csv", rows)


RUNNERS = {"worldbank": run_worldbank, "eurostat": run_eurostat, "owid": run_owid,
           "eia": run_eia, "firecrawl": run_firecrawl, "export": run_export}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sources", nargs="*", default=["all"], help="source names (see top of file) or 'all'")
    ap.add_argument("--start", type=int, default=2000)
    ap.add_argument("--end", type=int, default=dt.date.today().year)
    ap.add_argument("--countries", help="comma-separated ISO3 subset, e.g. DZA,MAR")
    ap.add_argument("--delay", type=float, default=0.3, help="seconds between requests")
    ap.add_argument("--timeout", type=float, default=60.0, help="HTTP timeout in seconds")
    ap.add_argument("--retries", type=int, default=3, help="HTTP retries for transient failures")
    ap.add_argument("--backoff-factor", type=float, default=1.0, help="exponential retry backoff factor")
    ap.add_argument(
        "--eurostat-year-batch", type=int, default=5,
        help="years per Eurostat request for datasets marked chunk=year (use 1 for old behavior)",
    )
    ap.add_argument("--no-resume", action="store_true", help="ignore cached Eurostat JSON and download again")
    ap.add_argument("--force", action="store_true", help="re-scrape Firecrawl pages already saved")
    ap.add_argument("--ignore-robots", action="store_true", help="do NOT use unless you have permission")
    ap.add_argument("--eia-max-pages", type=int, default=40)
    ap.add_argument("--gie-delay", type=float, default=3.0, help="seconds between GIE requests (rate limited API)")
    ap.add_argument("--overpass-delay", type=float, default=5.0, help="seconds between Overpass queries (be polite)")
    args = ap.parse_args()

    import extra_sources
    extra_sources.init(sys.modules[__name__])
    RUNNERS.update(extra_sources.RUNNERS)
    bad = [s for s in args.sources if s not in RUNNERS and s != "all"]
    if bad:
        ap.error(f"unknown source(s): {bad}. Choose from: {', '.join(RUNNERS)}")
    chosen = ALL_SOURCES + list(extra_sources.RUNNERS) + ["export"] if "all" in args.sources else args.sources
    global REQUEST_TIMEOUT, REQUEST_RETRIES, REQUEST_BACKOFF
    REQUEST_TIMEOUT = max(1.0, args.timeout)
    REQUEST_RETRIES = max(0, args.retries)
    REQUEST_BACKOFF = max(0.0, args.backoff_factor)
    load_env()
    interrupted = False
    try:
        for name in chosen:
            RUNNERS[name](args)
    except KeyboardInterrupt:
        interrupted = True
        print("\n[interrupt] Scraping stopped by user. Saved progress has been preserved.", file=sys.stderr)
    finally:
        write_manifest()
    print("\nRun summary (HTTP requests):")
    for s, v in STATS.items():
        print(f"  {s:<10} ok={v['ok']} failed={v['fail']}")
    print("Details: logs/request_log.csv | Inventory: data/MANIFEST.csv")
    return 130 if interrupted else 0


if __name__ == "__main__":
    sys.exit(main())

r"""python scripts\probe_sources.py
Step A gate for the parked sources. For each candidate site it reports: reachable?,
status, content type, and the document links on the page whose text/URL mentions the
data we need. Writes data/processed/source_probe.csv. Nothing is parsed or trusted yet.
Send me the printed table."""
import csv, re, sys, unicodedata
from pathlib import Path
from urllib.parse import urljoin
import requests
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import SCRAPED_DIR

SOURCES = {
    "ONEM / Energy ministry": ("http://www.energiemines.gov.tn/", ["conjoncture", "observatoire", "onem", "rapport", "donnees ouvertes", "open data", "bilan", "statistique", "texte", "loi", "decret"]),
    "STEG": ("https://www.steg.com.tn/", ["rapport", "statistique", "tarif", "chiffres", "bilan", "production", "reseau"]),
    "BCT (exchange rate, tourism)": ("https://www.bct.gov.tn/", ["taux de change", "cours", "indicateur", "statistique", "tourist", "recette", "bulletin"]),
    "INS (industrial index)": ("https://www.ins.tn/", ["production industrielle", "ipi", "indice", "bulletin", "statistique", "tourisme"]),
    "JORT (official gazette)": ("http://www.iort.gov.tn/", ["journal officiel", "jort", "recherche", "texte", "loi", "decret", "arrete"]),
    "Mendeley official-data set": ("https://data.mendeley.com/datasets/j4gchzgr9n", ["csv", "xlsx", "download", "data"]),
}
HREF = re.compile(r'<a\s[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "")
    return "".join(c for c in t if not unicodedata.combining(c)).lower()


def find_links(html: str, base: str, keywords: list[str], limit: int = 15) -> list[tuple[str, str]]:
    out, seen = [], set()
    for href, text in HREF.findall(html):
        label = re.sub(r"<[^>]+>|\s+", " ", text).strip()
        hay = norm(label + " " + href)
        if any(k in hay for k in keywords):
            url = urljoin(base, href)
            if url not in seen:
                seen.add(url); out.append((label[:70], url))
        if len(out) >= limit:
            break
    return out


def probe(session=requests) -> list[dict]:
    rows = []
    for name, (url, kws) in SOURCES.items():
        row = {"source": name, "url": url, "status": "", "content_type": "", "bytes": 0, "links": []}
        try:
            r = session.get(url, timeout=25, headers={"User-Agent": "Mozilla/5.0 (TEI research probe)"})
            row.update(status=r.status_code, content_type=r.headers.get("content-type", "")[:40], bytes=len(r.content))
            if r.status_code == 200 and "html" in row["content_type"].lower():
                row["links"] = find_links(r.text, r.url, kws)
        except requests.RequestException as e:
            row["status"] = f"ERROR {type(e).__name__}: {str(e)[:80]}"
        rows.append(row)
    return rows


if __name__ == "__main__":
    rows = probe()
    SCRAPED_DIR.mkdir(parents=True, exist_ok=True)
    with open(SCRAPED_DIR / "source_probe.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["source", "url", "status", "content_type", "bytes", "link_text", "link_url"])
        for r in rows:
            for t, u in (r["links"] or [("", "")]):
                w.writerow([r["source"], r["url"], r["status"], r["content_type"], r["bytes"], t, u])
    for r in rows:
        print(f"\n== {r['source']} | {r['url']} | {r['status']} | {r['content_type']} | {r['bytes']} bytes")
        for t, u in r["links"]:
            print(f"   - {t} -> {u}")

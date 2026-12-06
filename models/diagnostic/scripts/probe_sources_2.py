r"""python scripts\probe_sources_2.py
Second probe: opens the specific documents found by probe 1.
  1. BCT BSF_fr.pdf  -> does it contain monthly exchange-rate / tourism tables? (needs pypdf or pdfplumber)
  2. INS theme pages -> where is the industrial production index / tourism?
  3. JORT            -> what is the 159-byte page, and where does it redirect?
  4. Mendeley        -> file list via the public API
Prints a short report; nothing is saved except downloaded PDFs under data/raw/probe/."""
import io, json, re, sys
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).resolve().parent))
from probe_sources import HREF, find_links, norm
from src.config.paths import RAW_DIR

UA = {"User-Agent": "Mozilla/5.0 (TEI research probe)"}
OUT = RAW_DIR / "probe"; OUT.mkdir(parents=True, exist_ok=True)
META = re.compile(r'<meta[^>]+http-equiv=["\']refresh["\'][^>]+content=["\'][^"\']*url=([^"\']+)', re.I)
JSLOC = re.compile(r'(?:window\.|document\.)?location(?:\.href)?\s*=\s*["\']([^"\']+)["\']', re.I)


def redirect_target(html: str) -> str | None:
    m = META.search(html) or JSLOC.search(html)
    return m.group(1) if m else None


def pdf_pages(content: bytes) -> list[str]:
    try:
        from pypdf import PdfReader
        return [(p.extract_text() or "") for p in PdfReader(io.BytesIO(content)).pages]
    except ImportError:
        pass
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            return [(p.extract_text() or "") for p in pdf.pages]
    except ImportError:
        return []


def keyword_pages(pages: list[str], keywords: list[str], max_hits: int = 6) -> list[tuple[int, str]]:
    hits = []
    for i, t in enumerate(pages, 1):
        for line in t.splitlines():
            if any(k in norm(line) for k in keywords):
                hits.append((i, line.strip()[:110])); break
        if len(hits) >= max_hits:
            break
    return hits


def all_links(html: str, base: str, only_ext: tuple[str, ...] = (), limit: int = 80) -> list[tuple[str, str]]:
    """Every link on a page (optionally only files with these extensions), de-duplicated."""
    from urllib.parse import urljoin
    out, seen = [], set()
    for href, text in HREF.findall(html):
        url = urljoin(base, href.replace("&amp;", "&"))
        if only_ext and not url.lower().split("?")[0].endswith(only_ext):
            continue
        if url not in seen and not url.startswith(("javascript", "mailto")):
            seen.add(url); out.append((re.sub(r"<[^>]+>|\s+", " ", text).strip()[:60], url))
    return out[:limit]


def mendeley_files(js: dict) -> list[str]:
    files = js.get("files") or js.get("data", {}).get("files") or []
    return [f"{f.get('filename') or f.get('name')} ({f.get('size', '?')} bytes) {f.get('download_url') or f.get('content_details', {}).get('download_url', '')}" for f in files]


def main():
    print("\n== 1. BCT BSF_fr.pdf")
    try:
        r = requests.get("https://www.bct.gov.tn/bct/siteprod/documents/BSF_fr.pdf", timeout=90, headers=UA)
        (OUT / "BSF_fr.pdf").write_bytes(r.content)
        print(f"   status {r.status_code}, {len(r.content)} bytes, {r.headers.get('content-type')}")
        pages = pdf_pages(r.content)
        print(f"   pages readable: {len(pages)}" + ("" if pages else "  (install pypdf: pip install pypdf)"))
        for p, line in keyword_pages(pages, ["taux de change", "dinar", "usd", "euro", "recettes touristiques", "tourisme"]):
            print(f"   p{p}: {line}")
    except requests.RequestException as e:
        print("   ERROR", e)
    print("\n== 2. INS theme pages")
    for n in (45, 72, 50):
        u = f"https://www.ins.tn/statistiques/{n}"
        try:
            r = requests.get(u, timeout=30, headers=UA)
            ls = find_links(r.text, r.url, ["production industrielle", "industri", "ipi", "tourisme", "energie", "indice de la production"])
            print(f"   {u} -> {r.status_code}, {len(ls)} relevant links")
            for t, l in ls[:8]:
                print(f"     - {t} -> {l}")
        except requests.RequestException as e:
            print("   ERROR", u, e)
    print("\n== 3. JORT")
    try:
        r = requests.get("http://www.iort.gov.tn/", timeout=30, headers=UA, allow_redirects=True)
        print(f"   final url {r.url}, status {r.status_code}, {len(r.content)} bytes; body: {r.text[:300]!r}")
        t = redirect_target(r.text)
        print("   redirect target in page:", t)
        if t:
            r2 = requests.get(requests.compat.urljoin(r.url, t), timeout=30, headers=UA)
            print(f"   -> {r2.url} {r2.status_code} {len(r2.content)} bytes")
            for lt, l in find_links(r2.text, r2.url, ["journal officiel", "jort", "recherche", "texte", "loi", "decret", "arrete", "legislation"])[:10]:
                print(f"     - {lt} -> {l}")
    except requests.RequestException as e:
        print("   ERROR", e)
    print("\n== 4. Mendeley public API")
    for u in ("https://data.mendeley.com/public-api/datasets/j4gchzgr9n", "https://data.mendeley.com/public-api/datasets/j4gchzgr9n/files?folder_id=root&version=1"):
        try:
            r = requests.get(u, timeout=30, headers={**UA, "Accept": "application/json"})
            print(f"   {u} -> {r.status_code}")
            if r.status_code == 200:
                js = r.json()
                js = {"files": js} if isinstance(js, list) else js
                print("     keys:", list(js)[:12]); [print("     file:", x) for x in mendeley_files(js)[:10]]
        except Exception as e:
            print("   ERROR", u, type(e).__name__, str(e)[:80])


def extra_sections():
    docs = (".pdf", ".xls", ".xlsx", ".csv", ".zip")
    print("\n== 5. ONEM / energy ministry: every link on the homepage (no keyword filter)")
    try:
        r = requests.get("http://www.energiemines.gov.tn/", timeout=30, headers=UA)
        print(f"   final url {r.url}, {r.status_code}; redirect hint: {redirect_target(r.text)}")
        for t, u in all_links(r.text, r.url, limit=70):
            print(f"   - {t} -> {u}")
        print("   document files on the page:", [u for _, u in all_links(r.text, r.url, docs)][:10])
    except requests.RequestException as e:
        print("   ERROR", e)
    print("\n== 6. STEG: reports, key figures, tariffs")
    for u in ("https://www.steg.com.tn/fr/page/rapports", "https://www.steg.com.tn/fr/steg-en-chiffres",
              "https://www.steg.com.tn/fr/page/les-tarifs-d%C3%A9lectricit%C3%A9"):
        try:
            r = requests.get(u, timeout=30, headers=UA)
            fl = all_links(r.text, r.url, docs)
            print(f"   {u} -> {r.status_code}, {len(r.content)} bytes, {len(fl)} document files")
            for t, l in fl[:12]:
                print(f"     - {t} -> {l}")
        except requests.RequestException as e:
            print("   ERROR", u, e)
    print("\n== 7. BCT: daily exchange rates and indicators pages")
    for u in ("https://www.bct.gov.tn/bct/siteprod/cours.jsp", "https://www.bct.gov.tn/bct/siteprod/indicateurs.jsp"):
        try:
            r = requests.get(u, timeout=30, headers=UA)
            forms = re.findall(r"<(?:select|input)[^>]+name=[\"']([^\"']+)", r.text, re.I)
            print(f"   {u} -> {r.status_code}, {len(r.content)} bytes; form fields: {sorted(set(forms))[:12]}")
            for t, l in all_links(r.text, r.url, docs)[:8]:
                print(f"     - {t} -> {l}")
        except requests.RequestException as e:
            print("   ERROR", u, e)


if __name__ == "__main__":
    main()
    extra_sections()

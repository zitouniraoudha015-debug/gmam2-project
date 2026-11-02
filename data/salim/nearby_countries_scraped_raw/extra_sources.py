"""
extra_sources.py: additional RAW data sources for scrape.py

Registered automatically by scrape.py. Run them like any other source:

    python scrape.py imf ilostat nasa_power --start 2010 --end 2026

Sources: imf | ilostat | nasa_power | ember | comtrade | unesco | gie | entsoe |
         entsog | ree | overpass | downloads

Same rules as the core kit: nothing is cleaned or converted; every row carries
source_url and scraped_at; every response is stored under raw/<source>/.
Sources that need a key are skipped (with a message) when the key is missing.
"""
from __future__ import annotations

import csv
import datetime as dt
import gzip
import io
import json
import os
import xml.etree.ElementTree as ET

core = None          # set by init(); gives access to scrape.py helpers
CONFIG = DATA = RAW = None


def init(core_module) -> None:
    global core, CONFIG, DATA, RAW
    core, CONFIG, DATA, RAW = core_module, core_module.CONFIG, core_module.DATA, core_module.RAW


# --------------------------------------------------------------------------- helpers
def _cfg(name: str) -> list[dict]:
    return core.read_csv(CONFIG / name)


def _countries(args) -> list[dict]:
    return core.selected_countries(args)


def _json(r):
    try:
        return r.json()
    except ValueError:
        return None


def _scalar(row: dict) -> dict:
    """Keep scalars as they are; nested lists/dicts become JSON text (no information lost)."""
    return {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v) for k, v in row.items()}


def _prov(row: dict, r) -> dict:
    row["source_url"] = core.redact(r.url)
    row["scraped_at"] = core.utcnow()
    return row


def _write(filename: str, rows: list[dict]) -> int:
    if not rows:
        print(f"  (no rows for {filename}; file not written)")
        return 0
    n = core.write_csv(DATA / filename, rows)
    print(f"  wrote data/{filename} ({n} rows)")
    return n


def _need_key(env: str, source: str, where: str) -> str | None:
    key = os.environ.get(env)
    if not key:
        print(f"[{source}] {env} not set; skipping ({where})")
    return key


def _first_list(obj):
    """Return the first list found in a dict (APIs name their payload key differently)."""
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for v in obj.values():
            if isinstance(v, list):
                return v
    return []


# --------------------------------------------------------------------------- IMF DataMapper
def run_imf(args) -> None:
    base = "https://www.imf.org/external/datamapper/api/v1"
    codes = "/".join(c["iso3"] for c in _countries(args))
    meta: dict = {}
    r = core.fetch("imf", f"{base}/indicators", delay=args.delay)
    if r is not None and r.ok:
        core.save_raw("imf", "indicators.json", r.content)
        meta = (_json(r) or {}).get("indicators", {})
    out = []
    print("[imf] indicators")
    for ind in _cfg("imf_indicators.csv"):
        iid = ind["indicator_id"]
        r = core.fetch("imf", f"{base}/{iid}/{codes}", delay=args.delay)
        if r is None or not r.ok:
            continue
        core.save_raw("imf", f"{iid}.json", r.content)
        series = ((_json(r) or {}).get("values") or {}).get(iid, {})
        m = meta.get(iid, {}) or {}
        for iso, years in series.items():
            for y, v in years.items():
                if y.isdigit() and args.start <= int(y) <= args.end:
                    out.append(_prov({"theme": ind["theme"], "country_iso3": iso, "indicator_id": iid,
                                      "indicator_label": m.get("label"), "unit": m.get("unit"),
                                      "dataset": m.get("dataset"), "year": y, "value": v}, r))
    _write("imf_datamapper_raw.csv", out)


# --------------------------------------------------------------------------- ILOSTAT
def run_ilostat(args) -> None:
    prefixes = [x["indicator_prefix"] for x in _cfg("ilostat_indicators.csv") if x["indicator_prefix"]]
    out = []
    for c in _countries(args):
        iso = c["iso3"]
        text = src = None
        attempts = (("https://rplumber.ilo.org/data/ref_area/", {"id": f"{iso}_A", "format": ".csv"}),
                    (f"https://webapps.ilo.org/ilostat-files/WEB_bulk_download/ref_area/{iso}_A.csv.gz", None))
        for url, params in attempts:
            r = core.fetch("ilostat", url, params, delay=args.delay, timeout=300)
            if r is None or not r.ok or not r.content:
                continue
            data = gzip.decompress(r.content) if r.content[:2] == b"\x1f\x8b" else r.content
            core.save_raw("ilostat", f"{iso}_A.csv", data)
            text, src = data.decode("utf-8-sig"), core.redact(r.url)
            break
        if text is None:
            print(f"  - {iso}: no ILOSTAT file retrieved")
            continue
        kept = 0
        for row in csv.DictReader(io.StringIO(text)):
            if prefixes and not any((row.get("indicator") or "").startswith(p) for p in prefixes):
                continue
            t = (row.get("time") or "")[:4]
            if t.isdigit() and not (args.start <= int(t) <= args.end):
                continue
            row.update({"country_iso3": iso, "source_url": src, "scraped_at": core.utcnow()})
            out.append(row)
            kept += 1
        print(f"  {iso}: {kept} rows")
    _write("ilostat_raw.csv", out)


# --------------------------------------------------------------------------- NASA POWER
NASA_PARAMS = "ALLSKY_SFC_SW_DWN,CLRSKY_SFC_SW_DWN,ALLSKY_KT,T2M,WS10M,WS50M"


def run_nasa_power(args) -> None:
    wanted = {c["iso3"] for c in _countries(args)}
    points = [p for p in _cfg("nasa_power_points.csv") if p["iso3"] in wanted]
    start = max(args.start, 1981)
    end = min(args.end, dt.date.today().year - 1)  # POWER lags real time; avoid requesting unpublished years
    monthly, clim = [], []
    print(f"[nasa_power] {len(points)} points, monthly {start}-{end} + climatology")
    for p in points:
        for kind, bucket in (("monthly", monthly), ("climatology", clim)):
            params = {"parameters": NASA_PARAMS, "community": "RE", "latitude": p["lat"],
                      "longitude": p["lon"], "format": "JSON"}
            if kind == "monthly":
                params.update({"start": start, "end": end})
            r = core.fetch("nasa_power", f"https://power.larc.nasa.gov/api/temporal/{kind}/point",
                           params, delay=max(args.delay, 1.0), timeout=180)
            if r is None or not r.ok:
                continue
            core.save_raw("nasa_power", f"{p['iso3']}_{p['label'].replace(' ', '_')}_{kind}.json", r.content)
            j = _json(r) or {}
            units = j.get("parameters") or {}
            for par, series in ((j.get("properties") or {}).get("parameter") or {}).items():
                for period, v in series.items():
                    bucket.append(_prov({"country_iso3": p["iso3"], "point_label": p["label"], "lat": p["lat"],
                                         "lon": p["lon"], "parameter": par,
                                         "units": (units.get(par) or {}).get("units"),
                                         "period": period, "value": v}, r))
    _write("nasa_power_monthly_raw.csv", monthly)
    _write("nasa_power_climatology_raw.csv", clim)


# --------------------------------------------------------------------------- Ember API
def run_ember(args) -> None:
    key = _need_key("EMBER_API_KEY", "ember", "free key: https://ember-energy.org/data/api")
    if not key:
        return
    for ds in _cfg("ember_datasets.csv"):
        out = []
        monthly = ds["resolution"] == "monthly"
        for c in _countries(args):
            params = {"entity_code": c["iso3"], "api_key": key,
                      "start_date": f"{args.start}-01" if monthly else args.start,
                      "end_date": f"{args.end}-12" if monthly else args.end}
            r = core.fetch("ember", f"https://api.ember-energy.org/v1/{ds['dataset']}/{ds['resolution']}",
                           params, delay=args.delay)
            if r is None or not r.ok:
                continue
            core.save_raw("ember", f"{ds['dataset']}_{ds['resolution']}_{c['iso3']}.json", r.content)
            for row in _first_list((_json(r) or {}).get("data", [])):
                out.append(_prov(_scalar(dict(row)), r))
        _write(f"ember_{ds['dataset']}_{ds['resolution']}_raw.csv", out)


# --------------------------------------------------------------------------- UN Comtrade
def run_comtrade(args) -> None:
    key = os.environ.get("COMTRADE_API_KEY")
    if key:
        url, headers = "https://comtradeapi.un.org/data/v1/get/C/A/HS", {"Ocp-Apim-Subscription-Key": key}
        print("[comtrade] using keyed API")
    else:
        url, headers = "https://comtradeapi.un.org/public/v1/preview/C/A/HS", {}
        print("[comtrade] no COMTRADE_API_KEY: using free preview endpoint (max 500 rows per request)")
    cmds = ",".join(x["hs_code"] for x in _cfg("comtrade_commodities.csv"))
    periods = ",".join(str(y) for y in range(args.start, args.end + 1))
    out = []
    for c in _countries(args):
        params = {"reporterCode": c["m49"], "period": periods, "cmdCode": cmds, "flowCode": "M,X",
                  "partnerCode": 0, "partner2Code": 0, "motCode": 0, "customsCode": "C00", "includeDesc": "true"}
        r = core.fetch("comtrade", url, params, delay=max(args.delay, 1.0), headers=headers, timeout=180)
        if r is None or not r.ok:
            continue
        core.save_raw("comtrade", f"{c['iso3']}.json", r.content)
        rows = (_json(r) or {}).get("data") or []
        if len(rows) >= 500 and not key:
            print(f"  ! {c['iso3']}: 500 rows returned; preview cap reached, data may be truncated")
        for row in rows:
            out.append(_prov(_scalar(dict(row)), r))
    _write("comtrade_raw.csv", out)


# --------------------------------------------------------------------------- UNESCO UIS
def run_unesco(args) -> None:
    inds = [x["indicator_id"] for x in _cfg("unesco_indicators.csv")]
    out = []
    for c in _countries(args):
        params = [("indicator", i) for i in inds] + [("geoUnit", c["iso3"]), ("start", args.start), ("end", args.end)]
        r = core.fetch("unesco", "https://api.uis.unesco.org/api/public/data/indicators", params, delay=args.delay)
        if r is None or not r.ok:
            continue
        core.save_raw("unesco", f"{c['iso3']}.json", r.content)
        j = _json(r)
        rows = j.get("records") if isinstance(j, dict) and "records" in j else _first_list(j)
        for row in rows or []:
            out.append(_prov(_scalar(dict(row)), r))
    _write("unesco_uis_raw.csv", out)


# --------------------------------------------------------------------------- GIE AGSI+ / ALSI
def run_gie(args) -> None:
    key = _need_key("GIE_API_KEY", "gie", "free key: register at https://agsi.gie.eu")
    if not key:
        return
    countries = [c for c in _countries(args) if c["eurostat_geo"]]
    for db, base in (("agsi", "https://agsi.gie.eu/api"), ("alsi", "https://alsi.gie.eu/api")):
        out = []
        for c in countries:
            for y in range(args.start, args.end + 1):
                page = 1
                while True:
                    params = {"country": c["iso2"], "from": f"{y}-01-01", "to": f"{y}-12-31",
                              "page": page, "size": 300}
                    r = core.fetch(f"gie_{db}", base, params, delay=args.gie_delay, headers={"x-key": key})
                    if r is None or not r.ok:
                        break
                    core.save_raw(f"gie_{db}", f"{c['iso2']}_{y}_p{page}.json", r.content)
                    j = _json(r) or {}
                    data = j.get("data") or []
                    for d in data:
                        out.append(_prov(_scalar({"country_iso3": c["iso3"], **d}), r))
                    if not data or page >= int(j.get("last_page") or 1):
                        break
                    page += 1
        _write(f"gie_{db}_raw.csv", out)


# --------------------------------------------------------------------------- ENTSO-E
def _tag(e) -> str:
    return e.tag.split("}", 1)[-1]


def entsoe_rows(xml_bytes: bytes):
    """Decode an ENTSO-E GL_MarketDocument. Returns (rows, error_text)."""
    root = ET.fromstring(xml_bytes)
    if _tag(root) == "Acknowledgement_MarketDocument":
        code = text = ""
        for e in root.iter():
            if _tag(e) == "code":
                code = e.text or ""
            elif _tag(e) == "text":
                text = e.text or ""
        return [], f"{code}: {text}"
    rows = []
    for ts in root.iter():
        if _tag(ts) != "TimeSeries":
            continue
        meta = {}
        for ch in ts:
            t = _tag(ch)
            if t == "Period":
                continue
            if t == "MktPSRType":
                for g in ch:
                    meta[_tag(g)] = (g.text or "").strip()
            else:
                meta[t] = (ch.text or "").strip()
        for per in ts:
            if _tag(per) != "Period":
                continue
            pm, pts = {}, []
            for ch in per:
                t = _tag(ch)
                if t == "timeInterval":
                    for g in ch:
                        pm["period_" + _tag(g)] = g.text
                elif t == "resolution":
                    pm["resolution"] = ch.text
                elif t == "Point":
                    pts.append({_tag(g): g.text for g in ch})
            for pt in pts:
                rows.append({**meta, **pm, "position": pt.get("position"), "quantity": pt.get("quantity")})
    return rows, ""


def run_entsoe(args) -> None:
    key = _need_key("ENTSOE_API_KEY", "entsoe", "free token: request via your transparency.entsoe.eu account")
    if not key:
        return
    wanted = {c["iso3"] for c in _countries(args)}
    out = []
    for d in [d for d in _cfg("entsoe_domains.csv") if d["iso3"] in wanted]:
        for y in range(args.start, args.end + 1):
            params = {"securityToken": key, "documentType": "A68", "processType": "A33",
                      "in_Domain": d["eic_domain"], "periodStart": f"{y}01010000", "periodEnd": f"{y + 1}01010000"}
            r = core.fetch("entsoe", "https://web-api.tp.entsoe.eu/api", params, delay=args.delay, timeout=180)
            if r is None or not r.ok:
                continue
            core.save_raw("entsoe", f"A68_{d['iso3']}_{y}.xml", r.content)
            try:
                rows, err = entsoe_rows(r.content)
            except ET.ParseError:
                print(f"  - {d['iso3']} {y}: response is not XML")
                continue
            if err:
                print(f"  - {d['iso3']} {y}: {err[:100]}")
            for row in rows:
                out.append(_prov({"country_iso3": d["iso3"], "eic_domain": d["eic_domain"],
                                  "document": "A68 installed generation capacity per type", **row}, r))
    _write("entsoe_installed_capacity_raw.csv", out)


# --------------------------------------------------------------------------- ENTSOG
def run_entsog(args) -> None:
    base = "https://transparency.entsog.eu/api/v1"
    iso2 = {c["iso2"] for c in _countries(args)}
    r = core.fetch("entsog", f"{base}/Interconnections", {"limit": -1}, delay=args.delay, timeout=300)
    inter = []
    if r is not None and r.ok:
        core.save_raw("entsog", "Interconnections.json", r.content)
        for row in _first_list(_json(r)):
            ends = {str(row.get("fromCountryKey", "")), str(row.get("toCountryKey", ""))}
            if not (ends & iso2) and ("fromCountryKey" in row or "toCountryKey" in row):
                continue
            inter.append(_prov(_scalar(dict(row)), r))
    _write("entsog_interconnections_raw.csv", inter)
    out = []
    for c in [c for c in _countries(args) if c["eurostat_geo"]]:
        for y in range(args.start, args.end + 1):
            params = {"indicator": "Physical Flow", "periodType": "month", "countryKey": c["iso2"],
                      "from": f"{y}-01-01", "to": f"{y}-12-31", "timeZone": "CET", "limit": -1}
            r = core.fetch("entsog", f"{base}/aggregatedData", params, delay=args.delay, timeout=300)
            if r is None or not r.ok:
                continue
            core.save_raw("entsog", f"aggregated_{c['iso2']}_{y}.json", r.content)
            for row in _first_list(_json(r)):
                out.append(_prov(_scalar({"country_iso3": c["iso3"], **row}), r))
    _write("entsog_aggregated_flows_raw.csv", out)


# --------------------------------------------------------------------------- REE REData (Spain)
def ree_rows(j: dict) -> list[dict]:
    widget = (((j or {}).get("data") or {}).get("attributes") or {}).get("title")
    items = (j or {}).get("included") or (((j or {}).get("data") or {}).get("attributes") or {}).get("content") or []
    rows = []
    for it in items:
        a = it.get("attributes") or {}
        for v in a.get("values") or []:
            rows.append({"widget_title": widget, "series_id": it.get("id"), "series_type": it.get("type"),
                         "series_title": a.get("title"), "magnitude": a.get("magnitude"),
                         "value": v.get("value"), "percentage": v.get("percentage"), "datetime": v.get("datetime")})
    return rows


def run_ree(args) -> None:
    if not any(c["iso3"] == "ESP" for c in _countries(args)):
        print("[ree] Spain not selected; skipping")
        return
    out = []
    for w in _cfg("ree_widgets.csv"):
        for y in range(args.start, args.end + 1):
            params = {"start_date": f"{y}-01-01T00:00", "end_date": f"{y}-12-31T23:59", "time_trunc": w["time_trunc"]}
            r = core.fetch("ree", f"https://apidatos.ree.es/en/datos/{w['category']}/{w['widget']}", params,
                           delay=args.delay, headers={"Accept": "application/json"})
            if r is None or not r.ok:
                continue
            core.save_raw("ree", f"{w['category']}_{w['widget']}_{y}.json", r.content)
            for row in ree_rows(_json(r) or {}):
                out.append(_prov({"country_iso3": "ESP", "category": w["category"], "widget": w["widget"], **row}, r))
    _write("ree_redata_raw.csv", out)


# --------------------------------------------------------------------------- Overpass (OpenStreetMap)
PLANT_QUERY = '[out:json][timeout:300];area["ISO3166-1"="{iso2}"]->.a;nwr["power"="plant"](area.a);out tags center;'
COUNT_QUERIES = {
    "power_substation": 'nwr["power"="substation"](area.a);',
    "power_generator": 'nwr["power"="generator"](area.a);',
    "power_line": 'way["power"="line"](area.a);',
    "pipeline_gas": 'way["man_made"="pipeline"]["substance"="gas"](area.a);',
    "pipeline_oil": 'way["man_made"="pipeline"]["substance"="oil"](area.a);',
}


def overpass_plant_rows(j: dict, iso3: str) -> list[dict]:
    rows = []
    for el in (j or {}).get("elements", []):
        tags = el.get("tags") or {}
        center = el.get("center") or {}
        rows.append({"country_iso3": iso3, "osm_type": el.get("type"), "osm_id": el.get("id"),
                     "lat": el.get("lat", center.get("lat")), "lon": el.get("lon", center.get("lon")),
                     "name": tags.get("name"), "operator": tags.get("operator"),
                     "plant_source": tags.get("plant:source"),
                     "plant_output_electricity": tags.get("plant:output:electricity"),
                     "start_date": tags.get("start_date"), "tags_json": json.dumps(tags, ensure_ascii=False)})
    return rows


def run_overpass(args) -> None:
    url = os.environ.get("OVERPASS_URL", "https://overpass-api.de/api/interpreter")
    plants, counts = [], []
    for c in _countries(args):
        iso2, iso3 = c["iso2"], c["iso3"]
        print(f"[overpass] {iso3}")
        r = core.fetch("overpass", url, method="POST", data={"data": PLANT_QUERY.format(iso2=iso2)},
                       delay=args.overpass_delay, timeout=400)
        if r is not None and r.ok:
            core.save_raw("overpass", f"{iso3}_plants.json", r.content)
            for row in overpass_plant_rows(_json(r) or {}, iso3):
                plants.append(_prov(row, r))
        for name, body in COUNT_QUERIES.items():
            q = f'[out:json][timeout:300];area["ISO3166-1"="{iso2}"]->.a;({body});out count;'
            r = core.fetch("overpass", url, method="POST", data={"data": q}, delay=args.overpass_delay, timeout=400)
            if r is None or not r.ok:
                continue
            core.save_raw("overpass", f"{iso3}_{name}_count.json", r.content)
            for el in (_json(r) or {}).get("elements", []):
                if el.get("type") == "count":
                    t = el.get("tags") or {}
                    counts.append(_prov({"country_iso3": iso3, "feature": name, "nodes": t.get("nodes"),
                                         "ways": t.get("ways"), "relations": t.get("relations"),
                                         "total": t.get("total")}, r))
    _write("overpass_power_plants_raw.csv", plants)
    _write("overpass_feature_counts_raw.csv", counts)


# --------------------------------------------------------------------------- direct file downloads
def run_downloads(args) -> None:
    iso3 = {c["iso3"] for c in _countries(args)}
    iso2 = {c["iso2"] for c in _countries(args)}
    for d in [d for d in _cfg("direct_downloads.csv") if d["enabled"].lower() == "yes"]:
        sid = d["source_id"]
        print(f"[downloads] {sid}")
        r = core.fetch("downloads", d["url"], delay=args.delay, timeout=600)
        if r is None or not r.ok:
            continue
        data = gzip.decompress(r.content) if r.content[:2] == b"\x1f\x8b" else r.content
        ext = d["url"].split("?")[0].rsplit(".", 1)[-1].lower()
        core.save_raw("downloads", f"{sid}_full.{ext if ext in ('csv', 'xlsx', 'xls', 'zip', 'json') else 'bin'}", data)
        if ext not in ("csv", "gz", "txt") and not d["url"].lower().split("?")[0].endswith("/exports/csv"):
            print(f"  saved raw file only (not a CSV): raw/downloads/{sid}_full.{ext}")
            continue
        reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig", errors="replace")), delimiter=d["delimiter"] or ",")
        keep = iso3 if d["iso_type"] == "iso3" else iso2 if d["iso_type"] == "iso2" else None
        rows = []
        for row in reader:
            if keep is not None and row.get(d["iso_column"]) not in keep:
                continue
            row.update({"source_id": sid, "source_url": d["url"], "scraped_at": core.utcnow()})
            rows.append(row)
        fields = list(reader.fieldnames or []) + ["source_id", "source_url", "scraped_at"]
        if rows:
            n = core.write_csv(DATA / f"download_{sid}_raw.csv", rows, fields)
            print(f"  wrote data/download_{sid}_raw.csv ({n} rows)")
        else:
            print("  no rows after country filter")


RUNNERS = {
    "imf": run_imf, "ilostat": run_ilostat, "nasa_power": run_nasa_power, "ember": run_ember,
    "comtrade": run_comtrade, "unesco": run_unesco, "gie": run_gie, "entsoe": run_entsoe,
    "entsog": run_entsog, "ree": run_ree, "overpass": run_overpass, "downloads": run_downloads,
}

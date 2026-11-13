"""Automatic checks of every chart written by the kabil batches.   python -m analysis.kabil.check

Checks: JSON loads (no NaN), required fields, series length = x length (or matrix shape for heatmaps),
donut slices positive, a PNG exists for every JSON, index.json matches the files.
Exit code 1 if anything fails.
"""
from __future__ import annotations
import json, sys
from .render import CHARTS

REQUIRED = ["id", "type", "section", "title", "takeaway", "x", "series", "source", "caveats", "annotations"]
TYPES = {"line", "bar", "hbar", "stacked_area", "stacked_bar", "donut", "pie", "heatmap"}


def check() -> list[str]:
    errs: list[str] = []
    files = sorted(p for p in CHARTS.glob("*.json") if p.name != "index.json")
    index = {e["id"]: e for e in json.loads((CHARTS / "index.json").read_text(encoding="utf-8"))}
    for p in files:
        try:
            c = json.loads(p.read_text(encoding="utf-8"), parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
        except Exception as e:                                                      # noqa: BLE001
            errs.append(f"{p.name}: invalid JSON ({e})"); continue
        for k in REQUIRED:
            if k not in c: errs.append(f"{p.name}: missing '{k}'")
        if c.get("type") not in TYPES: errs.append(f"{p.name}: unknown type {c.get('type')}")
        if not (CHARTS / f"{c['id']}.png").exists(): errs.append(f"{p.name}: PNG missing")
        if c["id"] not in index: errs.append(f"{p.name}: not in index.json")
        n = len(c["x"]["values"])
        for s in c["series"]:
            v = s["values"]
            if c["type"] == "heatmap":
                if len(v) != len(c["y"]["values"]) or any(len(r) != n for r in v): errs.append(f"{p.name}: heatmap shape mismatch")
            elif len(v) != n:
                errs.append(f"{p.name}: series '{s['name']}' has {len(v)} values for {n} x values")
            if c["type"] in ("donut", "pie") and any((x is None or x < 0) for x in v): errs.append(f"{p.name}: negative/missing slice")
            if not s.get("unit"): errs.append(f"{p.name}: series '{s['name']}' has no unit")
        if c["type"] in ("donut", "pie") and len(c["x"]["values"]) > 6: errs.append(f"{p.name}: more than 6 slices")
        if len(c["takeaway"]) < 20: errs.append(f"{p.name}: takeaway too short")
    for i in index:
        if not (CHARTS / f"{i}.json").exists(): errs.append(f"index.json lists {i} but the file is gone")
    print(f"{len(files)} charts checked, {len(errs)} problem(s)")
    return errs


if __name__ == "__main__":
    e = check()
    for x in e: print(" -", x)
    sys.exit(1 if e else 0)

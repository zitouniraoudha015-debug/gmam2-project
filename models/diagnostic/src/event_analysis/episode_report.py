"""Per-episode influence dossier: climate + economy + geopolitics (ACLED) + news.

Pure functions over already-built indices so everything is testable offline.
Nothing here asserts causation; the dossier lists aligned evidence and gaps.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

NEWS_TAGS = {
    "electricity_outage": ["coupure", "délestage", "blackout", "outage", "panne", "انقطاع", "عطب"],
    "electricity_sector": ["steg", "électricité", "electricité", "electricity", "كهرباء", "الستاغ"],
    "heat_cold": ["canicule", "chaleur", "froid", "vague de", "heatwave", "heat wave", "cold snap", "حرارة", "موجة"],
    "unrest_strike": ["grève", "manifestation", "émeute", "protest", "strike", "riot", "إضراب", "احتجاج"],
    "fuel_gas_supply": ["gaz", "carburant", "pénurie", "gas", "fuel", "shortage", "algérie", "algeria", "نقص", "غاز"],
    "prices_economy": ["prix", "inflation", "subvention", "price", "subsid", "crisis", "crise", "أسعار", "دعم"],
    "regime_politics": ["constitution", "parlement", "gouvernement", "président saïed", "coup de force", "état d'urgence",
                        "élections", "remaniement", "dissolution", "parliament", "government", "dissolv", "دستور", "البرلمان", "الحكومة", "انتخابات", "حالة الطوارئ"],
    "law_money": ["loi de finances", "fmi", "fonds monétaire", "dinar", "banque centrale", "bct", "dette", "subvention",
                  "imf", "central bank", "finance law", "قانون المالية", "صندوق النقد", "الدينار", "البنك المركزي", "الدعم"],
    "law_energy": ["décret", "tarif", "code des hydrocarbures", "énergies renouvelables", "transition énergétique", "ministère de l'énergie",
                   "energy law", "tariff", "renewable", "مرسوم", "تعريفة", "الطاقات المتجددة", "وزارة الطاقة", "قانون الطاقة"],
    "covid_health": ["covid", "confinement", "lockdown", "couvre-feu", "curfew", "كورونا", "حجر"],
}


SERIES_QUERY = {
    "consommation": "consommation d'électricité Tunisie pic canicule froid coupure STEG demande",
    "production": "production d'électricité Tunisie centrale gaz algérien approvisionnement panne STEG",
}
POLICY_QUERY = "Tunisie loi décret tarif électricité subvention loi de finances FMI gouvernement crise politique énergie"
POLICY_TAGS = {"regime_politics", "law_money", "law_energy"}


def tag_text(text: str) -> list[str]:
    t = (text or "").lower()
    return [k for k, words in NEWS_TAGS.items() if any(w in t for w in words)]


def load_raw_acled(path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df[df["country"].astype(str).str.lower() == "tunisia"].copy()
    df["date"] = pd.to_datetime(df["week"], dayfirst=True, errors="coerce")
    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
    return df.dropna(subset=["date"])


def geopolitics_detail(raw: pd.DataFrame, acled_idx: pd.DataFrame, months: pd.DatetimeIndex) -> dict:
    if len(months) == 0 or months.min() < pd.Timestamp("2013-01-01"):
        return {"available": False, "reason": "ACLED starts 2013-01"}
    if raw.empty:
        return {"available": False, "reason": "Raw ACLED export unavailable"}
    w = raw[raw["month"].isin(months)]
    idx = acled_idx.assign(month=pd.to_datetime(acled_idx["month"])).set_index("month")["events"]
    base = idx[(idx.index < months.min()) & (idx.index >= months.min() - pd.DateOffset(months=24))]
    ev = int(w["events"].sum())
    return {"available": True, "events": ev, "fatalities": int(w["fatalities"].sum()),
            "baseline_monthly_events": float(base.mean()) if len(base) >= 12 else np.nan,
            "window_monthly_events": ev / max(len(months), 1),
            "top_types": w.groupby("event_type")["events"].sum().nlargest(3).to_dict(),
            "top_regions": w.groupby("admin1")["events"].sum().nlargest(3).to_dict()}


def climate_detail(climate: pd.DataFrame, months: pd.DatetimeIndex) -> dict:
    c = climate.assign(month=pd.to_datetime(climate["month"])).set_index("month").reindex(months)
    if c["temp_mean"].isna().all():
        return {"available": False}
    return {"available": True, "temp_anom_mean": float(c["temp_mean_anom"].mean()),
            "temp_anom_max": float(c["temp_mean_anom"].max()), "temp_anom_min": float(c["temp_mean_anom"].min()),
            "cdd_sum": float(c["cdd"].sum()), "hdd_sum": float(c["hdd"].sum()),
            "hot_days": float(c["hot_days"].sum()), "precip_mm": float(c["precip_mm"].sum())}


def economy_detail(econ_m: pd.DataFrame, ctx_row: pd.Series | None, months: pd.DatetimeIndex) -> dict:
    e = econ_m.assign(month=pd.to_datetime(econ_m["month"])).set_index("month").reindex(months)
    out = {"brent_mean": float(e["brent_usd"].mean()) if e["brent_usd"].notna().any() else np.nan,
           "brent_yoy_mean_pct": float(e["brent_usd_yoy_pct"].mean()) if e["brent_usd_yoy_pct"].notna().any() else np.nan}
    if "gas_europe_usd" in e:
        out["gas_mean"] = float(e["gas_europe_usd"].mean()) if e["gas_europe_usd"].notna().any() else np.nan
        out["gas_yoy_mean_pct"] = float(e["gas_europe_usd_yoy_pct"].mean()) if "gas_europe_usd_yoy_pct" in e and e["gas_europe_usd_yoy_pct"].notna().any() else np.nan
    if ctx_row is not None:
        for k, name in [("macro_wb_gdp_growth_annual_pct_start_year", "gdp_growth_pct"),
                        ("macro_wb_inflation_cpi_annual_pct_start_year", "inflation_pct"),
                        ("macro_wb_unemployment_pct_start_year", "unemployment_pct")]:
            out[name] = ctx_row.get(k, np.nan)
    return out


def _f(x, nd=1, suf=""):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{nd}f}{suf}"


def render_episode(ep: pd.Series, ev: pd.Series, windows: pd.DataFrame, clim: dict, econ: dict,
                   geo: dict, news: list[dict], class_note: str,
                   policy_events: list[dict] | None = None, policy_news: list[dict] | None = None,
                   operational_events: list[dict] | None = None) -> str:
    L = [f"#### {ep.episode_id}: {ev.series}, {ev.direction.replace('_', ' ')}", "",
         f"- Window: {pd.Timestamp(ep.window_start):%Y-%m} to {pd.Timestamp(ep.window_end):%Y-%m} "
         f"(2 lead months + {int(ep.n_anomalous_months)} anomalous month(s): {ep.anomalous_months})",
         f"- **M2 severity: {str(ev.severity_tier).upper()}** (max abs STL z = {_f(ev.max_abs_stl_z, 1)}; "
         f"months confirmed by M2: {int(ev.n_confirmed)}; M2 priority {int(ev.m2_best_priority)}; "
         f"up to {int(ev.m2_max_detectors_agree)} of 3 detectors agree)",
         f"- Evidence level: **{ev.evidence_level}**", ""]
    L.append("**Climate** " + (f"temperature anomaly mean {_f(clim['temp_anom_mean'],1,' °C')} "
             f"(range {_f(clim['temp_anom_min'],1)} to {_f(clim['temp_anom_max'],1)}), CDD {_f(clim['cdd_sum'],0)}, "
             f"HDD {_f(clim['hdd_sum'],0)}, hot days {_f(clim['hot_days'],0)}." if clim.get("available") else "no data."))
    L.append(f"\n**Economy** Brent mean {_f(econ.get('brent_mean'),1,' USD')} (YoY {_f(econ.get('brent_yoy_mean_pct'),0,' %')}); "
             f"start-year GDP growth {_f(econ.get('gdp_growth_pct'),1,' %')}, inflation {_f(econ.get('inflation_pct'),1,' %')}, "
             f"unemployment {_f(econ.get('unemployment_pct'),1,' %')}.")
    if "gas_mean" in econ:
        L.append(f"\nEuropean gas price {_f(econ['gas_mean'],1,' USD/MMBtu')} (YoY {_f(econ.get('gas_yoy_mean_pct'),0,' %')}).")
    if "ramadan_share" in econ:
        L.append(f"\n**Calendar** Ramadan covers {econ['ramadan_share']:.0%} of the window's days and Eid holidays {econ['eid_share']:.0%} "
                 "(tabular Islamic calendar, +/- 1-2 days).")
    if geo.get("available"):
        L.append(f"\n**Geopolitics (ACLED)** {geo['events']} events, {geo['fatalities']} fatalities in the window; "
                 f"{_f(geo['window_monthly_events'],1)} events/month vs {_f(geo['baseline_monthly_events'],1)} in the prior 24 months. "
                 f"Main types: {', '.join(f'{k} ({v})' for k, v in geo['top_types'].items())}. "
                 f"Main regions: {', '.join(f'{k} ({v})' for k, v in geo['top_regions'].items())}.")
    else:
        L.append(f"\n**Geopolitics (ACLED)** not available ({geo.get('reason', 'no data')}).")
    if news:
        L.append("\n**News candidates (UNVERIFIED headlines, ranked by retrieval score)**\n")
        for n in news:
            L.append(f"- {n['published']} | {n['title']} ({n.get('publisher') or n.get('domain') or 'n/a'}) "
                     f"[{', '.join(n['tags']) or 'untagged'}] score {n['score']:.2f}  {n['url']}")
    else:
        L.append("\n**News** none retrieved for this window (not scraped yet, or no match).")
    L.append("\n**Policy, law and regime**")
    if policy_events:
        for e in policy_events:
            L.append(f"- {pd.Timestamp(e['date']):%Y-%m-%d} [{e['category']}] {e['title']} (reference list, {'verified' if e.get('verified') else 'UNVERIFIED'})")
    else:
        L.append("- no dated event from the reference list falls in this window.")
    for n in policy_news or []:
        L.append(f"- headline {n['published']} | {n['title']} ({n.get('publisher') or 'n/a'}) [{', '.join(n['tags'])}] score {n['score']:.2f}  {n['url']}")
    L.append("\n**Operational events (plant, grid, fuel supply, tariffs)**")
    if operational_events:
        for e in operational_events:
            d0, d1 = pd.Timestamp(e["date_start"]), pd.Timestamp(e["date_end"])
            when = f"{d0:%Y-%m-%d}" + (f" to {d1:%Y-%m-%d}" if d1 != d0 else "")
            src = f"{e.get('source_name') or 'n/a'}, {e.get('source_url') or 'no url'}"
            L.append(f"- {when} [{e['category']}] {e['title']} ({'VERIFIED' if e.get('verified') else 'UNVERIFIED candidate'}; {src})")
    else:
        L.append("- no operational event on record for this window (the list is hand-curated and may be incomplete; absence is not evidence of absence).")
    flags = []
    if ev.covid_overlap: flags.append("COVID restrictions overlap this window")
    if not ev.news_check_feasible: flags.append("news coverage too thin to verify")
    L.append(f"\n**Reading** {class_note}" + (f" Caveats: {'; '.join(flags)}." if flags else ""))
    return "\n".join(L) + "\n"

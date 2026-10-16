"""
Météo journalière des 24 gouvernorats de la Tunisie (2000 -> aujourd'hui) -> CSV   (version 5)

Source : Open-Meteo Historical Weather API (réanalyse ERA5), gratuite, sans clé,
pour usage non commercial. Pensez à citer Open-Meteo dans votre rapport.
Endpoint : https://archive-api.open-meteo.com/v1/archive

Installation :  pip install requests pandas
Optionnel    :  pip install holidays hijridate     (jours fériés et Ramadan)
Lancement    :  python download_weather_tunisia_v5.py

Nouveautés de la v5 par rapport à la v4 :
  1. Début de la série : 2000-01-01 (au lieu de 2009). Modifiez START pour changer.
  2. Les caches existants sont COMPLÉTÉS vers le passé : si raw/cache/ contient déjà
     2009 -> 2026, le script télécharge seulement 2000 -> 2008 et l'ajoute au début.
     Il continue aussi à mettre à jour la fin des fichiers, comme avant.
  3. Pause adaptative en cas d'erreur 429 : 70 s pour une limite par minute,
     65 min pour une limite horaire, arrêt propre pour une limite journalière.
  4. Période de référence de l'anomalie de température : 2000 -> 2024.

Fichiers produits (identiques à la v4) :
  raw/cache/                      (4 variables d'origine, un fichier par gouvernorat)
  raw/cache_extra/                (variables supplémentaires, un fichier par gouvernorat)
  raw/weather_tunisia_daily.csv
  raw/weather_tunisia_monthly.csv
  raw/weather_tunisia_features_daily.csv
  raw/weather_tunisia_features_monthly.csv

Si le script s'arrête (limite de l'API, coupure réseau), relancez-le : il reprend
là où il s'était arrêté, pour les deux caches.

CONSEIL : faites une copie de sauvegarde du dossier raw avant la première exécution :
  Copy-Item .\\raw .\\raw_backup -Recurse
"""
import json
import os
import time
from datetime import date, timedelta

import pandas as pd
import requests

START = "2000-01-01"
END = (date.today() - timedelta(days=6)).isoformat()   # l'archive a ~5 jours de retard
OUT_DIR = "raw"
CACHE_DIR = os.path.join(OUT_DIR, "cache")              # variables d'origine
CACHE_EXTRA_DIR = os.path.join(OUT_DIR, "cache_extra")  # variables supplémentaires
URL = "https://archive-api.open-meteo.com/v1/archive"

# (nom FR, nom AR, latitude, longitude)
GOVERNORATES = [
    ("Tunis", "تونس", 36.8065, 10.1815),
    ("Ariana", "أريانة", 36.8625, 10.1956),
    ("Ben Arous", "بن عروس", 36.7531, 10.2189),
    ("Manouba", "منوبة", 36.8101, 10.0863),
    ("Nabeul", "نابل", 36.4561, 10.7376),
    ("Zaghouan", "زغوان", 36.4029, 10.1429),
    ("Bizerte", "بنزرت", 37.2744, 9.8739),
    ("Béja", "باجة", 36.7256, 9.1817),
    ("Jendouba", "جندوبة", 36.5011, 8.7802),
    ("Le Kef", "الكاف", 36.1742, 8.7049),
    ("Siliana", "سليانة", 36.0849, 9.3708),
    ("Sousse", "سوسة", 35.8256, 10.6084),
    ("Monastir", "المنستير", 35.7643, 10.8113),
    ("Mahdia", "المهدية", 35.5047, 11.0622),
    ("Sfax", "صفاقس", 34.7406, 10.7603),
    ("Kairouan", "القيروان", 35.6781, 10.0963),
    ("Kasserine", "القصرين", 35.1676, 8.8365),
    ("Sidi Bouzid", "سيدي بوزيد", 35.0382, 9.4849),
    ("Gabès", "قابس", 33.8815, 10.0982),
    ("Médenine", "مدنين", 33.3549, 10.5055),
    ("Tataouine", "تطاوين", 32.9297, 10.4518),
    ("Gafsa", "قفصة", 34.4250, 8.7842),
    ("Tozeur", "توزر", 33.9197, 8.1335),
    ("Kébili", "قبلي", 33.7044, 8.9690),
]

# --- Variables d'origine --------------------------------------------------------
DAILY_VARS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
]

# --- Variables supplémentaires ---------------------------------------------------
# Les noms de la 1re partie figurent dans la documentation Open-Meteo.
# Ceux de la 2e partie sont les noms habituels mais n'ont pas pu être confirmés :
# le script les teste au démarrage et ignore ceux que l'API refuse (il l'affiche).
EXTRA_VARS = [
    "apparent_temperature_max",
    "apparent_temperature_mean",
    "shortwave_radiation_sum",         # MJ/m2, potentiel solaire
    "sunshine_duration",               # secondes -> converti en heures
    "daylight_duration",               # secondes -> converti en heures
    "wind_speed_10m_max",              # km/h, potentiel éolien
    "wind_gusts_10m_max",              # km/h
    "precipitation_hours",
    "et0_fao_evapotranspiration",      # mm
    # --- à confirmer par le test automatique ---
    "relative_humidity_2m_mean",       # %, très utile pour la climatisation
    "dew_point_2m_mean",
    "cloud_cover_mean",
    "wet_bulb_temperature_2m_max",
]

# --- Paramètres des variables calculées ----------------------------------------
CDD_BASES = [18, 24]            # degrés-jours de climatisation
HDD_BASE = 18                   # degrés-jours de chauffage
HEATWAVE_TMAX = 40.0            # seuil de vague de chaleur (°C)
HEATWAVE_DAYS = 3               # nombre minimal de jours consécutifs
CLIMATO_YEARS = (2000, 2024)    # période de référence de l'anomalie

MAX_ATTEMPTS = 15
WAIT_MINUTELY = 70              # secondes (limite par minute)
WAIT_HOURLY = 65 * 60           # secondes (limite horaire)


# =============================================================================
# Téléchargement
# =============================================================================
def fetch(lat, lon, variables, start=START, end=END):
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "daily": ",".join(variables),
        "timezone": "Africa/Tunis",
    }
    for attempt in range(1, MAX_ATTEMPTS + 1):
        r = requests.get(URL, params=params, timeout=120)
        if r.status_code == 200:
            return r.json()["daily"]
        if r.status_code == 429:
            try:
                reason = r.json().get("reason", "")
            except Exception:
                reason = r.text[:200]
            print(f"   Limite de l'API atteinte (429) : {reason}")
            low = reason.lower()
            if "daily" in low:
                raise RuntimeError(
                    "Limite JOURNALIÈRE atteinte. Relancez le script demain : "
                    "les données déjà téléchargées sont conservées dans raw/cache/ "
                    "et raw/cache_extra/.")
            wait = WAIT_HOURLY if "hourly" in low else WAIT_MINUTELY
            print(f"   Pause de {wait // 60} minutes puis nouvel essai ({attempt}/{MAX_ATTEMPTS})...")
            time.sleep(wait)
            continue
        r.raise_for_status()
    raise RuntimeError(
        "Limite de l'API toujours atteinte. Relancez le script plus tard : "
        "les gouvernorats déjà téléchargés sont conservés dans raw/cache/ et raw/cache_extra/."
    )


def build_frame(daily, meta, with_meta):
    name_fr, name_ar, lat, lon = meta
    df = pd.DataFrame(daily).rename(columns={"time": "date"})
    df.insert(0, "governorate", name_fr)
    if with_meta:
        df.insert(1, "governorate_ar", name_ar)
        df.insert(2, "latitude", lat)
        df.insert(3, "longitude", lon)
    return df


def sync_cache(cache_file, meta, variables, with_meta, label):
    """Télécharge, complète le passé (depuis START) et met à jour jusqu'à END."""
    name_fr, _, lat, lon = meta
    if os.path.exists(cache_file):
        df = pd.read_csv(cache_file)
        dates = pd.to_datetime(df["date"])
        first, last = dates.min().date(), dates.max().date()
        parts = [df]

        # 1) Ajouter les années manquantes avant le début du cache
        if first.isoformat() > START:
            end_back = (first - timedelta(days=1)).isoformat()
            print(f"{label} : ajout du passé {START} -> {end_back}")
            back = build_frame(fetch(lat, lon, variables, START, end_back), meta, with_meta)
            parts.append(back[df.columns])
            # Sauvegarde intermédiaire : si le script s'arrête ensuite, le passé est gardé
            tmp = (pd.concat(parts, ignore_index=True)
                     .drop_duplicates("date", keep="last").sort_values("date"))
            tmp.to_csv(cache_file, index=False, encoding="utf-8")
            time.sleep(1)

        # 2) Mettre à jour la fin, comme avant
        start = (last + timedelta(days=1)).isoformat()
        if start <= END:
            print(f"{label} : mise à jour {start} -> {END}")
            new = build_frame(fetch(lat, lon, variables, start, END), meta, with_meta)
            parts.append(new[df.columns])
            time.sleep(1)
        elif len(parts) == 1:
            print(f"{label} : à jour.")

        if len(parts) > 1:
            df = (pd.concat(parts, ignore_index=True)
                    .drop_duplicates("date", keep="last").sort_values("date"))
            df.to_csv(cache_file, index=False, encoding="utf-8")
        return df

    print(f"{label} : téléchargement ...")
    df = build_frame(fetch(lat, lon, variables), meta, with_meta)
    df.to_csv(cache_file, index=False, encoding="utf-8")
    time.sleep(1)  # politesse envers l'API gratuite
    return df


def pick_extra_vars():
    """Teste les noms de variables auprès de l'API et mémorise ceux qui sont acceptés."""
    os.makedirs(CACHE_EXTRA_DIR, exist_ok=True)
    memo = os.path.join(CACHE_EXTRA_DIR, "_vars.json")
    if os.path.exists(memo):
        with open(memo, encoding="utf-8") as f:
            chosen = json.load(f)
        print(f"Variables supplémentaires (mémorisées) : {len(chosen)}")
        return chosen

    _, _, lat, lon = GOVERNORATES[0]
    test = ("2024-01-01", "2024-01-03")
    try:
        fetch(lat, lon, EXTRA_VARS, *test)
        chosen = list(EXTRA_VARS)
    except requests.HTTPError as e:
        if e.response is None or e.response.status_code != 400:
            raise
        print("Certains noms de variables sont refusés, test un par un :")
        chosen = []
        for v in EXTRA_VARS:
            try:
                fetch(lat, lon, [v], *test)
                chosen.append(v)
            except requests.HTTPError as e2:
                if e2.response is None or e2.response.status_code != 400:
                    raise
                print(f"   ignorée (refusée par l'API) : {v}")
    with open(memo, "w", encoding="utf-8") as f:
        json.dump(chosen, f)
    print(f"Variables supplémentaires retenues : {len(chosen)}")
    return chosen


# =============================================================================
# Fichiers de base
# =============================================================================
def write_v3_outputs(daily_df):
    daily_df = daily_df.copy()
    daily_df["date"] = pd.to_datetime(daily_df["date"])

    for base in CDD_BASES:
        daily_df[f"cdd_{base}"] = (daily_df["temperature_2m_mean"] - base).clip(lower=0)

    daily_df["source_name"] = "Open-Meteo Historical Weather API (ERA5)"
    daily_df["source_url"] = URL
    daily_df["collection_date"] = date.today().isoformat()

    daily_df.to_csv(os.path.join(OUT_DIR, "weather_tunisia_daily.csv"),
                    index=False, encoding="utf-8-sig")

    daily_df["month"] = daily_df["date"].dt.to_period("M").astype(str)
    n_days = daily_df.groupby(["month", "governorate"])["date"].transform("count")
    complete = n_days == daily_df["date"].dt.days_in_month
    agg = {v: ("sum" if v == "precipitation_sum" else "mean") for v in DAILY_VARS}
    for base in CDD_BASES:
        agg[f"cdd_{base}"] = "sum"
    monthly = (daily_df[complete].groupby(["month", "governorate"]).agg(agg).reset_index()
               .groupby("month").mean(numeric_only=True).reset_index())
    monthly.to_csv(os.path.join(OUT_DIR, "weather_tunisia_monthly.csv"),
                   index=False, encoding="utf-8-sig")
    print("Fichiers de base écrits (weather_tunisia_daily.csv, weather_tunisia_monthly.csv).")


# =============================================================================
# Variables calculées
# =============================================================================
def add_weather_features(df):
    """Ajoute les variables calculées à partir des colonnes de température."""
    df = df.sort_values(["governorate", "date"]).reset_index(drop=True)
    g = df.groupby("governorate", sort=False)

    for base in CDD_BASES:
        df[f"cdd_{base}"] = (df["temperature_2m_mean"] - base).clip(lower=0)
    df[f"hdd_{HDD_BASE}"] = (HDD_BASE - df["temperature_2m_mean"]).clip(lower=0)
    df["temp_range"] = df["temperature_2m_max"] - df["temperature_2m_min"]

    # Températures retardées : les bâtiments gardent la chaleur, la demande réagit avec retard
    for k in (1, 2, 3):
        df[f"temp_mean_lag{k}"] = g["temperature_2m_mean"].shift(k)
    df["temp_mean_roll3"] = g["temperature_2m_mean"].transform(
        lambda s: s.rolling(3, min_periods=3).mean())
    df["temp_mean_roll7"] = g["temperature_2m_mean"].transform(
        lambda s: s.rolling(7, min_periods=7).mean())

    # Vague de chaleur : Tmax >= seuil pendant au moins HEATWAVE_DAYS jours consécutifs
    hot = df["temperature_2m_max"] >= HEATWAVE_TMAX
    prev = hot.groupby(df["governorate"]).shift(fill_value=False)
    new_run = (hot != prev) | (df["governorate"] != df["governorate"].shift())
    run_id = new_run.cumsum()
    run_len = hot.groupby(run_id).transform("size")
    df["heatwave"] = (hot & (run_len >= HEATWAVE_DAYS)).astype(int)

    # Anomalie : température moyenne moins la normale du même jour calendaire
    md = df["date"].dt.strftime("%m-%d")
    in_ref = df["date"].dt.year.between(*CLIMATO_YEARS)
    clim = (df[in_ref].assign(md=md[in_ref])
            .groupby(["governorate", "md"])["temperature_2m_mean"].mean().rename("_clim"))
    df = df.assign(md=md).join(clim, on=["governorate", "md"])
    df["temp_anomaly"] = df["temperature_2m_mean"] - df["_clim"]
    df = df.drop(columns=["md", "_clim"])

    # Durées en heures
    for col, new in (("sunshine_duration", "sunshine_hours"),
                     ("daylight_duration", "daylight_hours")):
        if col in df.columns:
            df[new] = df[col] / 3600
            df = df.drop(columns=[col])
    return df


def _hijri_month(d):
    """Mois du calendrier hégirien (9 = Ramadan), ou None si la bibliothèque manque."""
    try:
        from hijridate import Gregorian
    except ImportError:
        try:
            from hijri_converter import Gregorian
        except ImportError:
            return None
    return Gregorian(d.year, d.month, d.day).to_hijri().month


def add_calendar(df):
    """Calendrier : week-end, jour férié, Ramadan. Facteurs importants de la demande."""
    d = df["date"]
    df["year"] = d.dt.year
    df["month"] = d.dt.month
    df["day_of_week"] = d.dt.dayofweek          # 0 = lundi
    df["is_weekend"] = (d.dt.dayofweek >= 5).astype(int)   # samedi-dimanche

    unique_dates = pd.Series(d.dt.date.unique())
    try:
        import holidays
        tn = holidays.country_holidays("TN", years=sorted(d.dt.year.unique()))
        flags = {x: int(x in tn) for x in unique_dates}
        df["is_public_holiday"] = d.dt.date.map(flags)
    except Exception as e:
        print(f"   jours fériés ignorés ({type(e).__name__}) : pip install holidays")

    if _hijri_month(date(2024, 3, 15)) is None:
        print("   Ramadan ignoré : pip install hijridate")
    else:
        flags = {x: int(_hijri_month(x) == 9) for x in unique_dates}
        df["is_ramadan"] = d.dt.date.map(flags)   # peut varier d'un jour selon l'observation de la lune
    return df


# =============================================================================
# Agrégation mensuelle des nouvelles variables
# =============================================================================
SUM_COLS = {"precipitation_sum", "precipitation_hours", "shortwave_radiation_sum",
            "et0_fao_evapotranspiration", "cdd_18", "cdd_24", f"hdd_{HDD_BASE}",
            "heatwave", "is_weekend", "is_public_holiday", "is_ramadan"}
MAX_COLS = {"wind_gusts_10m_max", "wet_bulb_temperature_2m_max"}
SKIP_COLS = {"year", "month", "day_of_week", "temp_mean_lag1", "temp_mean_lag2",
             "temp_mean_lag3", "temp_mean_roll3", "temp_mean_roll7",
             "latitude", "longitude"}
RENAME_MONTHLY = {"heatwave": "heatwave_days", "is_weekend": "weekend_days",
                  "is_public_holiday": "holiday_days", "is_ramadan": "ramadan_days"}


def monthly_features(df):
    """Mois complets uniquement ; somme, moyenne ou maximum selon la variable ;
    puis moyenne (non pondérée) sur les gouvernorats."""
    df = df.copy()
    df["ym"] = df["date"].dt.to_period("M").astype(str)
    n_days = df.groupby(["ym", "governorate"])["date"].transform("count")
    df = df[n_days == df["date"].dt.days_in_month]

    cols = [c for c in df.select_dtypes("number").columns if c not in SKIP_COLS]
    agg = {c: ("sum" if c in SUM_COLS else "max" if c in MAX_COLS else "mean") for c in cols}
    out = (df.groupby(["ym", "governorate"]).agg(agg).reset_index()
             .groupby("ym").mean(numeric_only=True).reset_index()
             .rename(columns={"ym": "month", **RENAME_MONTHLY}))
    return out


# =============================================================================
def main():
    os.makedirs(CACHE_DIR, exist_ok=True)
    os.makedirs(CACHE_EXTRA_DIR, exist_ok=True)
    total = len(GOVERNORATES)
    print(f"Période : {START} -> {END}")

    # 1) Variables d'origine
    base_frames = []
    for i, meta in enumerate(GOVERNORATES, start=1):
        cache_file = os.path.join(CACHE_DIR, f"{i:02d}_{meta[0].replace(' ', '_')}.csv")
        base_frames.append(sync_cache(cache_file, meta, DAILY_VARS, True,
                                      f"[{i}/{total}] {meta[0]}"))
    base_df = pd.concat(base_frames, ignore_index=True)
    write_v3_outputs(base_df)

    # 2) Variables supplémentaires Open-Meteo
    extra_vars = pick_extra_vars()
    extra_frames = []
    for i, meta in enumerate(GOVERNORATES, start=1):
        cache_file = os.path.join(CACHE_EXTRA_DIR, f"{i:02d}_{meta[0].replace(' ', '_')}.csv")
        extra_frames.append(sync_cache(cache_file, meta, extra_vars, False,
                                       f"[{i}/{total}] {meta[0]} (extra)"))
    extra_df = pd.concat(extra_frames, ignore_index=True)

    # 3) Fusion + variables calculées
    base_df["date"] = pd.to_datetime(base_df["date"])
    extra_df["date"] = pd.to_datetime(extra_df["date"])
    feat = base_df.drop(columns=["governorate_ar", "latitude", "longitude"]).merge(
        extra_df, on=["governorate", "date"], how="left", validate="one_to_one")
    feat = add_weather_features(feat)
    feat = add_calendar(feat)

    feat.to_csv(os.path.join(OUT_DIR, "weather_tunisia_features_daily.csv"),
                index=False, encoding="utf-8-sig")
    monthly_features(feat).to_csv(os.path.join(OUT_DIR, "weather_tunisia_features_monthly.csv"),
                                  index=False, encoding="utf-8-sig")
    print("Terminé. Nouveaux fichiers : weather_tunisia_features_daily.csv et "
          "weather_tunisia_features_monthly.csv dans le dossier", OUT_DIR)


if __name__ == "__main__":
    main()
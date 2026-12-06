"""python scripts\build_anomaly_windows.py <path to liste_anomalies_a_diagnostiquer.csv>
Writes data/processed/anomaly_episodes.csv and anomaly_windows.csv"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import SCRAPED_DIR
from src.event_analysis.anomaly_windows import load_anomaly_list, build_episodes, build_windows

if len(sys.argv) != 2: sys.exit(__doc__)
a = load_anomaly_list(sys.argv[1]); ep = build_episodes(a); w = build_windows(ep, a)
out = SCRAPED_DIR; out.mkdir(parents=True, exist_ok=True)
ep.to_csv(out / "anomaly_episodes.csv", index=False); w.to_csv(out / "anomaly_windows.csv", index=False)
print(f"{len(a)} anomalous months -> {len(ep)} episodes, {len(w)} window-months")
print(ep.groupby("series").size().to_string())
print("overlapping cons/prod episodes:", int((ep.overlaps_with != "").sum()))

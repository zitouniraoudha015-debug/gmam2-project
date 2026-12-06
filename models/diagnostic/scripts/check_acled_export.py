"""Usage (from TEI/, venv active):
    python scripts\check_acled_export.py data\raw\acled_tunisia.csv
Writes data/processed/acled_monthly_index.csv"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import SCRAPED_DIR
from src.news_intelligence.discovery.acled_export import load_acled_export

if len(sys.argv) != 2:
    sys.exit("Give the path to your ACLED export file.")
df, warns = load_acled_export(sys.argv[1])
out = SCRAPED_DIR; out.mkdir(parents=True, exist_ok=True)
df.to_csv(out / "acled_monthly_index.csv", index=False)
print(f"{len(df)} months written to {out/'acled_monthly_index.csv'}")
for w in warns: print("  -", w)
print(df.tail(6).to_string(index=False))
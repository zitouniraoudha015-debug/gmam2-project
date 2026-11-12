"""Write dashboard/data/kpis.js from kpi_summary.json so the dashboard opens from a plain file (no server)."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
summary = json.loads((ROOT / "data/processed/kpi_summary.json").read_text())
(ROOT / "dashboard/data/kpis.js").write_text("window.KPI_DATA = " + json.dumps(summary, separators=(",", ":")) + ";\n")
print("dashboard/data/kpis.js written")

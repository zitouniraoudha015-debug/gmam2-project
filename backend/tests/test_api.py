from pathlib import Path
import sys
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.app.main import app  # noqa: E402

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok", "years": "2000-2025", "kpis": 6}


def test_list_kpis_returns_six_with_every_year():
    body = client.get("/api/kpis").json()
    assert len(body["kpis"]) == 6 and body["years"] == list(range(2000, 2026))
    assert all(len(k["values"]) == 26 for k in body["kpis"])


def test_get_one_kpi_and_404():
    k = client.get("/api/kpis/load_factor").json()
    assert k["latest"] == 58.77 and k["chart"] == "heatmap"
    r = client.get("/api/kpis/nope")
    assert r.status_code == 404 and "Unknown KPI" in r.json()["detail"]


def test_peers_sorted_and_include_tunisia():
    p = client.get("/api/peers").json()
    assert len(p) == 13 and p == sorted(p, key=lambda x: x["value"]) and "Tunisia" in [x["name"] for x in p]


def test_extras_keys():
    assert set(client.get("/api/extras").json()) == {"intensity_path", "renewable_sources", "peers"}


def test_panel_range_and_validation():
    rows = client.get("/api/panel", params={"start": 2010, "end": 2012}).json()
    assert [r["year"] for r in rows] == [2010, 2011, 2012]
    assert client.get("/api/panel", params={"start": 2020, "end": 2010}).status_code == 422
    assert client.get("/api/panel", params={"start": 1990}).status_code == 422

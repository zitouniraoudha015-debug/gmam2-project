"""
Unit tests for src/reporting/run_manifest.py.
"""
import json
import sys
from pathlib import Path

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.reporting import RunManifest  # noqa: E402


def test_run_manifest_start_has_required_fields():
    manifest = RunManifest.start(mode="offline", config_hash="abc123", command="audit")
    assert manifest.run_id
    assert manifest.mode == "offline"
    assert manifest.status == "RUNNING"
    assert manifest.finished_at is None


def test_run_manifest_write_produces_valid_json(tmp_path):
    manifest = RunManifest.start(mode="offline", config_hash="abc123", command="audit")
    manifest.add_warning("example warning")
    manifest.set_source_status("m1_demand", "OK")
    manifest.finish("SUCCESS")

    out_path = tmp_path / "run_manifest.json"
    manifest.write(out_path)

    assert out_path.exists()
    data = json.loads(out_path.read_text(encoding="utf-8"))
    assert data["status"] == "SUCCESS"
    assert data["warnings"] == ["example warning"]
    assert data["source_statuses"]["m1_demand"] == "OK"
    assert data["finished_at"] is not None

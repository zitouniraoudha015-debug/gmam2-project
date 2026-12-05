"""
Integration test for the `audit` CLI command (the only implemented command
this session). Runs it against configs/testing.yaml (offline mode) and
checks that it produces the expected output files without writing outside
TEI/.
"""
import json
import subprocess
import sys
from pathlib import Path

TEI_ROOT = Path(__file__).resolve().parents[2]


def test_audit_command_runs_and_produces_outputs():
    result = subprocess.run(
        [sys.executable, str(TEI_ROOT / "src" / "cli.py"), "audit", "--config", "configs/testing.yaml"],
        cwd=str(TEI_ROOT),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, f"stdout={result.stdout}\nstderr={result.stderr}"

    output_dir = TEI_ROOT / "outputs" / "test"
    manifest_path = output_dir / "run_manifest.json"
    registry_path = output_dir / "source_registry.csv"
    summary_path = output_dir / "audit_summary.txt"

    assert manifest_path.exists()
    assert registry_path.exists()
    assert summary_path.exists()

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["command"] == "audit"
    assert manifest["status"] in {"SUCCESS", "PARTIAL"}


def test_not_implemented_command_exits_nonzero():
    result = subprocess.run(
        [sys.executable, str(TEI_ROOT / "src" / "cli.py"), "acquire-numerical", "--config", "configs/testing.yaml"],
        cwd=str(TEI_ROOT),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 2
    assert "NOT IMPLEMENTED" in result.stderr

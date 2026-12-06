"""
Path-safety guard.

Purpose: guarantee that TEI never writes outside the TEI/ folder, and never
writes into M1/M2/M3 directories even by accident (e.g. a misconfigured
output path in a YAML file).

Inputs: a candidate output path (str or Path), and the TEI root directory.
Outputs: the resolved, validated absolute Path, or a raised PathSafetyError.

Status: IMPLEMENTED.
"""
from __future__ import annotations

from pathlib import Path


class PathSafetyError(Exception):
    """Raised when a path would write outside the allowed TEI root."""


class PathGuard:
    """Resolves and validates paths so all writes stay inside TEI root."""

    def __init__(self, tei_root: Path):
        self.tei_root = Path(tei_root).resolve()

    def resolve_write_path(self, candidate: str | Path) -> Path:
        """Resolve `candidate` (relative to tei_root if not absolute) and
        verify it stays inside tei_root. Raises PathSafetyError otherwise.
        """
        candidate_path = Path(candidate)
        if not candidate_path.is_absolute():
            candidate_path = self.tei_root / candidate_path
        resolved = candidate_path.resolve()

        try:
            resolved.relative_to(self.tei_root)
        except ValueError:
            raise PathSafetyError(
                f"Refusing to write outside TEI root. "
                f"Attempted path: {resolved} | TEI root: {self.tei_root}"
            )
        return resolved

    def ensure_parent_exists(self, candidate: str | Path) -> Path:
        """Resolve safely, then create parent directories if needed."""
        resolved = self.resolve_write_path(candidate)
        resolved.parent.mkdir(parents=True, exist_ok=True)
        return resolved


DIAGNOSTIC_ROOT = Path(__file__).resolve().parents[2]
TEIP_ROOT = DIAGNOSTIC_ROOT.parents[1]
M2_OUTPUT = TEIP_ROOT / "data" / "models_output" / "m2"
DIAGNOSTIC_OUTPUT = M2_OUTPUT / "diagnostic"
SCRAPED_DIR = DIAGNOSTIC_OUTPUT / "scraped_data"
RAW_DIR = SCRAPED_DIR / "raw"
NEWS_DIR = RAW_DIR / "news"
INTERIM_DIR = SCRAPED_DIR / "interim"
REPORTS_DIR = DIAGNOSTIC_OUTPUT / "diagnostic_system_output"
ANOMALY_CSV = M2_OUTPUT / "fusion" / "liste_anomalies_a_diagnostiquer.csv"
STL_ROOT = M2_OUTPUT / "detectors" / "STL_decomposition" / "output"
POLICY_CSV = TEIP_ROOT / "data" / "models_input" / "m2" / "diagnostic" / "policy_events.csv"
OPERATIONAL_CSV = DIAGNOSTIC_ROOT / "data" / "reference" / "operational_events.csv"


def report_dir() -> Path:
    import os

    override = os.environ.get("TEIP_DIAGNOSTIC_REPORT_DIR")
    return PathGuard(REPORTS_DIR).resolve_write_path(override) if override else REPORTS_DIR


def load_diagnostic_env() -> None:
    from dotenv import load_dotenv

    load_dotenv(DIAGNOSTIC_ROOT / ".env")
    load_dotenv(TEIP_ROOT / ".env")


def stl_files(root: Path) -> dict[str, Path]:
    return {
        "consommation": root / "consumption" / "detector_stl.csv",
        "production": root / "production" / "detector_stl.csv",
    }


def acquisition_session():
    import os

    import requests

    user_agent = os.environ.get("TEIP_USER_AGENT", "").strip()
    if not user_agent:
        raise ValueError("Set TEIP_USER_AGENT before fetching data.")
    session = requests.Session()
    session.headers["User-Agent"] = user_agent
    return session

"""Document locations for the TEIP RAG corpus."""
from hashlib import sha256
from pathlib import Path

TEIP_ROOT = Path(__file__).resolve().parents[3]
DOCUMENT_ROOT = TEIP_ROOT / "data" / "models_input"
MODELS_OUTPUT = TEIP_ROOT / "data" / "models_output"
RAG_OUTPUT = MODELS_OUTPUT / "rag"
EPISODE_REPORT = (MODELS_OUTPUT / "m2" / "diagnostic" / "diagnostic_system_output"
                  / "episode_influence_report.md")
SHARED_FILES = [
    "m1/master_monthly.csv",
    "m2/demand_monthly_countries.csv",
    "m2/master_monthly_tunisia.csv",
    "m3/countries_energy.csv",
    "m3/countries_reference.csv",
    "m3/demand_monthly_countries.csv"
]


def runtime_directory(root: Path, source_file: Path | None = None) -> Path:
    if source_file is not None:
        key = sha256(source_file.resolve().as_posix().encode("utf-8")).hexdigest()[:16]
        return root / ".rag_single_file" / key
    return RAG_OUTPUT if root.resolve() == DOCUMENT_ROOT else root


def document_paths(root: Path):
    if root.resolve() != DOCUMENT_ROOT:
        yield from root.rglob("*")
        return

    for folder in ("datasets", "bilan"):
        yield from (root / "rag" / folder).rglob("*")
    for relative_path in SHARED_FILES:
        yield root / relative_path

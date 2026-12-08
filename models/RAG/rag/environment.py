import os
from pathlib import Path

from rag.corpus_paths import TEIP_ROOT


def load_dotenv(base_dir: Path | None = None) -> None:
    env_path = (base_dir or TEIP_ROOT).resolve() / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name = name.strip()
        value = value.strip().strip('"').strip("'")
        if name and name not in os.environ:
            os.environ[name] = value

"""Run TEIP M3 components in dependency order; does not create a database."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\Adam\Desktop\TEIP")
HERE = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the TEIP M3 CSV pipeline")
    parser.add_argument("--input", type=Path, default=ROOT / "data" / "models_input" / "m3")
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "models_output" / "m3")
    parser.add_argument("--stages", nargs="+", choices=["sarra", "hajer", "rawen", "references"],
                        default=["sarra", "hajer", "rawen", "references"])
    args = parser.parse_args()
    for stage in args.stages:
        module = "teip_build_country_references.py" if stage == "references" else f"{stage}.py"
        cmd = [sys.executable, str(HERE / module), "--input", str(args.input), "--output", str(args.output)]
        print(f"\n[M3] Running {stage}...", flush=True)
        subprocess.run(cmd, check=True)
    print("\n[M3] All selected stages finished.")


if __name__ == "__main__":
    main()

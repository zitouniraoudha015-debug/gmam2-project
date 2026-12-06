"""Relocate existing diagnostic data without overwriting destination files."""
import argparse
import filecmp
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import DIAGNOSTIC_ROOT, INTERIM_DIR, POLICY_CSV, RAW_DIR, REPORTS_DIR, SCRAPED_DIR


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--move", action="store_true", help="Remove old files after verifying the copies.")
    args = parser.parse_args()

    data = DIAGNOSTIC_ROOT / "data"
    moves = {
        data / "processed": SCRAPED_DIR,
        data / "raw": RAW_DIR,
        data / "interim": INTERIM_DIR,
        DIAGNOSTIC_ROOT / "outputs": REPORTS_DIR,
    }
    policy = data / "reference" / "policy_events.csv"
    if not policy.is_file() and not POLICY_CSV.is_file():
        sys.exit(f"Policy input missing: {policy}")

    transfers = [
        (file, destination / file.relative_to(source))
        for source, destination in moves.items()
        for file in source.rglob("*")
        if file.is_file()
    ]
    if policy.is_file() and not POLICY_CSV.exists():
        transfers.append((policy, POLICY_CSV))
    for source, target in transfers:
        if target.exists() and not filecmp.cmp(source, target, shallow=False):
            sys.exit(f"Destination differs from the old file: {target}")

    for source, target in transfers:
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(source, target)
        if not filecmp.cmp(source, target, shallow=False):
            sys.exit(f"Could not verify copy: {target}")
    if args.move:
        for source, target in transfers:
            if target != POLICY_CSV:
                source.unlink()
    print(f"Verified {len(transfers)} file transfers.")
    print(f"Policy input: {POLICY_CSV}")


if __name__ == "__main__":
    main()

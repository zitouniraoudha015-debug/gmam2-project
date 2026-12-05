#!/usr/bin/env python
"""
TEI CLI entry point.

Purpose: single command-line entry point for all TEI operations. Only
`audit` is implemented in this session; every other subcommand prints
"NOT IMPLEMENTED", logs a clear message, and exits with status code 2.

Usage (run from inside TEI/):
    python src/cli.py audit --config configs/testing.yaml
    python src/cli.py acquire-numerical --config configs/testing.yaml  # NOT IMPLEMENTED

Status: `audit` IMPLEMENTED. All other commands NOT IMPLEMENTED.
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

TEI_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = TEI_ROOT / "src"
if str(SRC_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT.parent))

from src.config import load_config, ConfigError  # noqa: E402
from src.reporting import RunManifest  # noqa: E402
from src.integration import (  # noqa: E402
    load_m1_demand,
    load_m2_consumption,
    load_m2_production,
    load_m3_benchmark,
    load_m3_production,
)
from src.source_registry import SourceRegistry, RegistryError  # noqa: E402

NOT_IMPLEMENTED_COMMANDS = [
    "acquire-numerical",
    "acquire-news",
    "extract-events",
    "verify-events",
    "integrate",
    "analyze",
    "report",
    "run-all",
]


def _setup_logging(level: str) -> logging.Logger:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    return logging.getLogger("tei.cli")


def cmd_audit(args: argparse.Namespace) -> int:
    try:
        config = load_config(args.config)
    except ConfigError as exc:
        print(f"CONFIG ERROR: {exc}", file=sys.stderr)
        return 1

    logger = _setup_logging(config.logging_level)
    manifest = RunManifest.start(
        mode=config.run_mode, config_hash=config.config_hash(), command="audit"
    )
    logger.info("Starting audit run_id=%s mode=%s", manifest.run_id, manifest.mode)

    # 1. Validate source registry.
    sources_path = TEI_ROOT / "configs" / "sources.yaml"
    try:
        registry = SourceRegistry.from_yaml(sources_path)
        registry_csv = config.output_dir / "source_registry.csv"
        registry.to_csv(registry_csv)
        logger.info("Source registry OK: %d entries -> %s", len(registry.entries), registry_csv)
        manifest.set_source_status("source_registry", "OK")
    except RegistryError as exc:
        logger.error("Source registry validation failed: %s", exc)
        manifest.add_warning(f"source_registry validation failed: {exc}")
        manifest.set_source_status("source_registry", "FAILED")

    # 2. Attempt to load each known adapter against configured input paths.
    input_paths = config.raw.get("input_paths", {})
    repo_root = TEI_ROOT.parent

    def _resolve(rel: str | None) -> Path | None:
        if not rel:
            return None
        return (TEI_ROOT / rel).resolve()

    adapter_calls = {
        "m1_demand": (load_m1_demand, input_paths.get("m1_master_monthly")),
        "m2_consumption": (load_m2_consumption, input_paths.get("m2_consumption_clean")),
        "m2_production": (load_m2_production, input_paths.get("m2_production_clean")),
        "m3_benchmark": (load_m3_benchmark, input_paths.get("m3_country_benchmark")),
        "m3_production": (load_m3_production, input_paths.get("m3_country_benchmark")),
    }

    summary_lines = [f"TEI audit run_id={manifest.run_id} mode={manifest.mode}", ""]
    any_error = False
    for name, (loader_fn, rel_path) in adapter_calls.items():
        resolved = _resolve(rel_path)
        if resolved is None:
            logger.warning("%s: no path configured, skipping", name)
            manifest.set_source_status(name, "SKIPPED_NO_PATH")
            summary_lines.append(f"- {name}: SKIPPED (no path configured)")
            continue
        try:
            result = loader_fn(resolved)
        except Exception as exc:  # noqa: BLE001
            logger.exception("%s: adapter raised an exception", name)
            manifest.set_source_status(name, "ERROR")
            manifest.add_warning(f"{name} adapter raised: {exc}")
            summary_lines.append(f"- {name}: ERROR ({exc})")
            any_error = True
            continue

        manifest.set_source_status(name, result.status.value)
        summary_lines.append(
            f"- {name}: status={result.status.value} records={len(result.records)} "
            f"source={result.source_path}"
        )
        for note in result.notes:
            summary_lines.append(f"    note: {note}")
        logger.info("%s: status=%s records=%d", name, result.status.value, len(result.records))

    summary_path = config.output_dir / "audit_summary.txt"
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text("\n".join(summary_lines), encoding="utf-8")
    logger.info("Audit summary written to %s", summary_path)

    final_status = "PARTIAL" if (manifest.warnings or any_error) else "SUCCESS"
    manifest.finish(final_status)
    manifest_path = config.output_dir / "run_manifest.json"
    manifest.write(manifest_path)
    logger.info("Run manifest written to %s (status=%s)", manifest_path, final_status)

    return 0 if final_status == "SUCCESS" else 0  # audit reports issues, doesn't fail the command


def cmd_not_implemented(command_name: str, args: argparse.Namespace) -> int:
    logger = logging.getLogger("tei.cli")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    logger.error(
        "Command '%s' is NOT IMPLEMENTED in this session. No action was "
        "taken. See TEI/README.md and the end-of-session report for status.",
        command_name,
    )
    print(f"NOT IMPLEMENTED: {command_name}", file=sys.stderr)
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tei", description="Tunisia Energy Intelligence CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit_parser = subparsers.add_parser("audit", help="Audit existing data and source registry (IMPLEMENTED)")
    audit_parser.add_argument("--config", required=True, help="Path to a YAML config file")
    audit_parser.set_defaults(func=cmd_audit)

    for cmd in NOT_IMPLEMENTED_COMMANDS:
        p = subparsers.add_parser(cmd, help=f"{cmd} (NOT IMPLEMENTED)")
        p.add_argument("--config", required=False, help="Path to a YAML config file")
        p.set_defaults(func=lambda args, _cmd=cmd: cmd_not_implemented(_cmd, args))

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

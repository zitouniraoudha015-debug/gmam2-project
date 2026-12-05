"""
Reporting package.

Purpose: generate run manifests, data quality reports, and (eventually)
final human-readable reports.

Status: run_manifest.py IMPLEMENTED. Final report generation (report.py,
figures, narrative output) NOT IMPLEMENTED.
"""
from .run_manifest import RunManifest

__all__ = ["RunManifest"]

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

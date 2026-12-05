"""
Pytest configuration for TEI tests: ensures the repository root is on
sys.path so `from TEI.src...` imports resolve regardless of working
directory.
"""
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

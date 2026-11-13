"""Shared helpers for chart batches (2+).  Pure functions, no web framework."""
from __future__ import annotations
import traceback, warnings
import numpy as np, pandas as pd
from . import series as S, render as R

warnings.filterwarnings("ignore")
YEAR = dict(label="Year", unit="year")
SRC = "STEG annual reports 2005-2025 (data/kabil)"
GAPS = "Each STEG report covers only a few years, so some years are missing (gaps are not interpolated)."
GAP_YEARS = "Years shown are those present in the reports; nothing is interpolated."


class Batch:
    def __init__(self, name: str):
        self.name, self.entries, self.skipped = name, [], []

    def add(self, spec: dict) -> None:
        self.entries.append(R.emit(spec, batch=self.name))
        print("  ", spec["id"], "|", spec["takeaway"][:120])

    def guard(self, fn):
        """Run one chart builder; a failure is reported (and logged) but does not stop the batch."""
        try:
            fn()
        except Exception as e:                                 # noqa: BLE001
            self.skipped.append((fn.__name__, f"{type(e).__name__}: {e}"))
            print("  SKIPPED", fn.__name__, "->", type(e).__name__, str(e)[:140])
            if "-v" in __import__("sys").argv: traceback.print_exc()

    def finish(self) -> None:
        R.write_index(self.entries)
        S.write_conflicts()
        print(f"{self.name}: {len(self.entries)} charts, {len(self.skipped)} skipped")
        for n, e in self.skipped: print("   skipped:", n, "-", e)


def frame(**kw) -> pd.DataFrame:
    return pd.concat(kw.values(), axis=1, keys=kw.keys()).sort_index()


def fold(labels, values, keep=5):
    """Largest `keep` slices + 'Other' (donut rule: at most 6 slices)."""
    order = np.argsort(values)[::-1]
    L = [labels[i] for i in order]; V = [float(values[i]) for i in order]
    if len(L) > keep + 1:
        L, V = L[:keep] + ["Other"], V[:keep] + [float(sum(V[keep:]))]
    return L, V


def cagr(s: pd.Series) -> float:
    s = s.dropna(); return (s.iloc[-1] / s.iloc[0]) ** (1 / (s.index[-1] - s.index[0])) - 1


def yrs(df: pd.DataFrame, min_cols: int | None = None) -> list[int]:
    n = min_cols or df.shape[1]
    return [int(y) for y in df.index if df.loc[y].notna().sum() >= n]

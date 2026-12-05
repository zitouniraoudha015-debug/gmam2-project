"""Tests for running the M2 detectors on their input data (STL fed by M1 data, robust z, Isolation Forest staging).

Run from the repo root:  python -m pytest backend/tests/test_m2_detectors.py
"""
import importlib.util
import json
import shutil
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from models.m2_anomalies import pipeline, runs
from models.m2_anomalies.detectors import m1_bridge, z_robust_detector

STL_DIR = runs.DET / "stl"
SAVED_STL = pipeline.DETECTORS / "STL_decomposition" / "output"


def _ensure_statsmodels() -> bool:
    """Real statsmodels when installed; otherwise a crude stand-in (plumbing tests only)."""
    try:
        import statsmodels.tsa.seasonal  # noqa: F401
        return False
    except ImportError:
        class FakeSTL:
            def __init__(self, endog, period, seasonal, robust):
                self.y = pd.Series(endog)

            def fit(self, inner_iter, outer_iter):
                y = self.y
                trend = y.rolling(12, center=True, min_periods=1).mean()
                seas = (y - trend).groupby(y.index.month).transform("mean")
                return types.SimpleNamespace(trend=trend, seasonal=seas, resid=y - trend - seas)

        for name in ("statsmodels", "statsmodels.tsa", "statsmodels.tsa.seasonal"):
            sys.modules[name] = types.ModuleType(name)
        sys.modules["statsmodels.tsa.seasonal"].STL = FakeSTL
        return True


def _load_runner():
    _ensure_statsmodels()
    if str(STL_DIR) not in sys.path:
        sys.path.insert(0, str(STL_DIR))
    spec = importlib.util.spec_from_file_location("m2_stl_runner", STL_DIR / "stl_runner.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Scratch(unittest.TestCase):
    """Work on a scratch copy of data/models_output/m2 so committed outputs stay untouched."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        scratch = Path(self._tmp.name) / "m2"
        shutil.copytree(pipeline.OUT, scratch)
        self._saved = (pipeline.OUT, pipeline.DETECTORS, pipeline.FUSION, pipeline.VALIDATION)
        pipeline.OUT, pipeline.DETECTORS = scratch, scratch / "detectors"
        pipeline.FUSION, pipeline.VALIDATION = scratch / "fusion", scratch / "fusion" / "validation"

    def tearDown(self):
        pipeline.OUT, pipeline.DETECTORS, pipeline.FUSION, pipeline.VALIDATION = self._saved
        self._tmp.cleanup()


class InputsFromM1Data(unittest.TestCase):
    def _panel(self, runner, oos):
        return runner.ii.build_panel(dict(
            consumption=runs.STL_IN / "consumption_monthly_cleaned.csv",
            production=runs.STL_IN / "production_monthly_cleaned.csv",
            master=runs.MASTER, oos=oos))

    def test_integrated_series_equal_the_saved_stl_inputs(self):
        runner = _load_runner()
        with tempfile.TemporaryDirectory() as tmp:
            oos = Path(tmp) / "oos.csv"
            info = m1_bridge.build_oos(runs.M1_BACKTEST, oos)
            self.assertEqual(info["n_months"], 42)
            panel = self._panel(runner, oos)
            for kind in ("consumption", "production"):
                built = runner.ii.build_combined(panel, kind).set_index("month")
                saved = pd.read_csv(SAVED_STL / kind / "detector_stl.csv").set_index("month")
                self.assertEqual(len(built), len(saved))
                np.testing.assert_allclose(built[f"{kind}_gwh"], saved["actual_gwh"], rtol=0, atol=1e-3)
                for col in ("value_status", "selected_source", "measurement_basis"):
                    self.assertEqual(built[col].astype(str).tolist(), saved[col].astype(str).tolist(), col)

    def test_m1_backtest_actuals_equal_m1_master_data(self):
        """The M1 output adds the run_id, not new numbers: its actuals are the master's values."""
        bt = pd.read_csv(runs.M1_BACKTEST).drop_duplicates("month")
        master = pd.read_csv(runs.MASTER)[["month", "demand_gwh"]]
        j = bt.merge(master, on="month")
        self.assertEqual(len(j), len(bt))
        self.assertEqual(float((j["actual_gwh"] - j["demand_gwh"]).abs().max()), 0.0)

    def test_without_the_m1_backtest_values_are_identical_and_no_run_id(self):
        runner = _load_runner()
        with tempfile.TemporaryDirectory() as tmp:
            oos = Path(tmp) / "oos.csv"
            m1_bridge.write_empty_oos(oos)
            built = runner.ii.build_combined(self._panel(runner, oos), "consumption").set_index("month")
            saved = pd.read_csv(SAVED_STL / "consumption" / "detector_stl.csv").set_index("month")
            np.testing.assert_allclose(built["consumption_gwh"], saved["actual_gwh"], rtol=0, atol=1e-3)
            late = built.loc["2023-01":]
            self.assertTrue((late["selected_source"] == "m1_master_demand_gwh").all())
            self.assertTrue(late["run_id"].fillna("").eq("").all())

    def test_step_m1_inputs_survives_missing_backtest_but_not_missing_master(self):
        saved = (runs.M1_BACKTEST, runs.OOS, runs.MASTER)
        with tempfile.TemporaryDirectory() as tmp:
            try:
                runs.M1_BACKTEST, runs.OOS = Path(tmp) / "missing.csv", Path(tmp) / "oos.csv"
                self.assertIn("master data alone", runs.step_m1_inputs())
                self.assertEqual(len(pd.read_csv(runs.OOS)), 0)
                runs.MASTER = Path(tmp) / "no_master.csv"
                with self.assertRaises(FileNotFoundError):
                    runs.step_m1_inputs()
            finally:
                runs.M1_BACKTEST, runs.OOS, runs.MASTER = saved


class StlRunner(unittest.TestCase):
    def test_runner_writes_the_schema_fusion_reads(self):
        runner = _load_runner()
        with tempfile.TemporaryDirectory() as tmp:
            oos = Path(tmp) / "oos.csv"
            m1_bridge.build_oos(runs.M1_BACKTEST, oos)
            rc = runner.main(["--cleaned-dir", str(runs.STL_IN), "--master", str(runs.MASTER), "--oos", str(oos),
                              "--out-dir", tmp, "--eval-draws", "2", "--dataset-version", "test"])
            self.assertEqual(rc, 0)
            for kind in ("consumption", "production"):
                d = pd.read_csv(Path(tmp) / kind / "detector_stl.csv")
                for col in ("month", "alert_stl", "alert_level", "z_robust", "value_status", "actual_gwh", "expected_stl_gwh"):
                    self.assertIn(col, d.columns)
                self.assertEqual(len(d), 225)
                unscored = d[d["value_status"].isin(["estimated", "corrected_unverified"])]
                self.assertTrue((unscored["alert_level"] == "not_evaluated").all())
                self.assertTrue(unscored["alert_stl"].isna().all() and unscored["z_robust"].isna().all())
                info = json.loads((Path(tmp) / kind / "run_info_stl.json").read_text())
                self.assertEqual(info["status"], "SUCCEEDED")
                for key in ("run_id", "model_version", "dataset_version"):   # read by pipeline.status()
                    self.assertIn(key, info)
            cons = json.loads((Path(tmp) / "consumption" / "run_info_stl.json").read_text())
            self.assertEqual((cons["n_proxy_months"], cons["measurement_break_months"]), (51, ["2022-04"]))
            self.assertTrue(cons["m1_run_ids"])

    def test_runner_fails_clearly_on_missing_input(self):
        runner = _load_runner()
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(runner.main(["--cleaned-dir", tmp, "--master", "x.csv", "--oos", "y.csv", "--out-dir", tmp]), 2)


class ZRobust(unittest.TestCase):
    def test_rescoring_reproduces_the_saved_workbooks(self):
        for s in z_robust_detector.SERIES:
            scored = z_robust_detector.score(pd.read_excel(runs.Z_IN / f"{s}_residuals.xlsx"))
            saved = pd.read_excel(pipeline.DETECTORS / "z_robust" / f"output_{s}_z_robust.xlsx")
            np.testing.assert_allclose(scored["Z_robuste"], saved["Z_robuste"], atol=1e-9)
            self.assertEqual(scored["Anomalie"].tolist(), saved["Anomalie"].tolist())

    def test_zero_mad_fails(self):
        with self.assertRaises(ValueError):
            z_robust_detector.score(pd.DataFrame({"Residu": [1.0, 1.0, 1.0]}))


class IsolationForestStaging(_Scratch):
    """The real scripts are slow; here fake scripts check staging, copy-in and rollback."""

    def _fake_src(self, tmp: Path, fail: bool) -> Path:
        src = tmp / "src"
        src.mkdir()
        (src / "residuals.py").write_text("print('residuals')\n")
        (src / "isolation_forest.py").write_text("print('if')\n")
        body = ("from pathlib import Path\n"
                "ROOT = Path(__file__).resolve().parents[1]\n"
                "assert (ROOT / 'data/processed/consommation_monthly_clean.csv').is_file()\n"
                "assert (ROOT / 'data/external/production_final_INS.csv').is_file()\n")
        body += "raise SystemExit('boom')\n" if fail else (
            "out = ROOT / 'results/contract'; out.mkdir(parents=True)\n"
            "for n in %r: (out / n).write_text('{\"run_id\": \"fake\", \"status\": \"OK\"}' if n.endswith('json') else 'x\\n')\n"
            % (runs.IF_CONTRACT_FILES,))
        (src / "export_contract.py").write_text(body)
        return src

    def test_success_replaces_the_saved_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            saved = runs.IF_SRC
            try:
                runs.IF_SRC = self._fake_src(Path(tmp), fail=False)
                self.assertIn("fake", runs.step_if())
            finally:
                runs.IF_SRC = saved
        meta = pipeline.DETECTORS / "M2_imen" / "results" / "contract" / "run_metadata.json"
        self.assertEqual(json.loads(meta.read_text())["run_id"], "fake")

    def test_failure_leaves_the_saved_contract_untouched(self):
        contract = pipeline.DETECTORS / "M2_imen" / "results" / "contract"
        before = {p.name: p.read_bytes() for p in contract.iterdir()}
        with tempfile.TemporaryDirectory() as tmp:
            saved = runs.IF_SRC
            try:
                runs.IF_SRC = self._fake_src(Path(tmp), fail=True)
                with self.assertRaises(runs.StepError):
                    runs.step_if()
            finally:
                runs.IF_SRC = saved
        self.assertEqual(before, {p.name: p.read_bytes() for p in contract.iterdir()})

    def test_real_scripts_and_inputs_are_in_place(self):
        for script in runs.IF_SCRIPTS:
            self.assertTrue((runs.IF_SRC / script).is_file(), script)
        self.assertEqual(len(list(runs.IF_RAW.glob("*"))), 2)
        for f in runs.IF_PROCESSED:
            self.assertTrue(f.is_file(), f)


class Orchestration(_Scratch):
    def test_modes(self):
        det, full = runs._new_run("detectors"), runs._new_run("full")
        self.assertEqual({s["name"]: s["status"] for s in det["steps"]}["if"], "SKIPPED")
        self.assertEqual({s["name"]: s["status"] for s in full["steps"]}["if"], "PENDING")
        with self.assertRaises(ValueError):
            runs._new_run("turbo")

    def test_failed_step_stops_the_run_and_later_steps_are_not_run(self):
        saved = runs.STEPS
        try:
            def boom():
                raise FileNotFoundError("no input")
            runs.STEPS = [("m1_inputs", "a", lambda: "ok"), ("stl", "b", boom), ("if", "c", lambda: "x"),
                          ("z_robust", "d", lambda: "x"), ("fusion", "e", lambda: "x")]
            m = runs.run_blocking("detectors")
        finally:
            runs.STEPS = saved
        self.assertEqual(m["status"], "FAILED")
        self.assertEqual([s["status"] for s in m["steps"]], ["SUCCEEDED", "FAILED", "SKIPPED", "NOT_RUN", "NOT_RUN"])
        self.assertIn("no input", m["steps"][1]["message"])
        self.assertEqual(runs.latest_run()["status"], "FAILED")

    def test_background_run_holds_the_shared_lock_and_finishes(self):
        saved = runs.STEPS
        try:
            runs.STEPS = [(n, n, (lambda: (time.sleep(0.3), "ok")[1])) for n, *_ in saved]
            first = runs.request_run("detectors")
            self.assertTrue(first["accepted"])
            self.assertFalse(runs.request_run("detectors")["accepted"])          # one run at a time
            self.assertEqual(pipeline.refresh("fusion"), {"accepted": False, "reason": "locked"})
            for _ in range(100):
                if runs.latest_run()["status"] != "RUNNING":
                    break
                time.sleep(0.1)
        finally:
            runs.STEPS = saved
        self.assertEqual(runs.latest_run()["status"], "SUCCEEDED")
        self.assertTrue(pipeline._lock.acquire(blocking=False))                    # lock released
        pipeline._lock.release()

    def test_manifest_polling_never_sees_a_partial_file(self):
        saved = runs.STEPS
        bad = 0
        try:
            runs.STEPS = [(n, n, (lambda: (time.sleep(0.05), "ok")[1])) for n, *_ in saved]
            runs.request_run("detectors")
            while True:
                r = runs.latest_run()
                bad += r is None
                if r is not None and r["status"] != "RUNNING":
                    break
        finally:
            runs.STEPS = saved
        self.assertEqual(bad, 0)

    def test_refresh_modes_and_default_behaviour(self):
        with self.assertRaises(ValueError):
            pipeline.refresh("turbo")
        r = pipeline.refresh()                                                     # default = fusion only
        self.assertTrue(r["accepted"] and r["to_diagnose"]["n_rows"] == 79)


if __name__ == "__main__":
    unittest.main()

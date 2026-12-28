"""Independent batch-model parity and state-machine tests; synthetic data only."""
import ctypes as ct
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import numpy as np

STUDY = Path(__file__).resolve().parents[1]
EMBEDDED = STUDY / "embedded"
PERIOD = 20_000
READY, WARMUP, GAP, BAD_SAMPLE, BAD_PREDICTION, BAD_ARGUMENT = range(6)
F32 = np.ctypeslib.ndpointer(dtype=np.float32, ndim=1, flags="C_CONTIGUOUS")


class StreamTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        dll = Path(cls.tmp.name) / "stream.so"
        subprocess.run([
            os.environ.get("CC", "cc"), "-std=c11", "-O2", "-Wall", "-Wextra",
            "-Werror", "-pedantic", "-fPIC", "-shared", "-I", str(EMBEDDED),
            str(EMBEDDED / "knee_affine.c"), str(EMBEDDED / "knee_stream.c"),
            str(Path(__file__).with_name("stream_ffi.c")), "-o", str(dll)
        ], check=True)
        cls.lib = ct.CDLL(str(dll))
        cls.lib.test_state_create.restype = ct.c_void_p
        cls.lib.test_state_destroy.argtypes = [ct.c_void_p]
        cls.lib.test_state_destroy.restype = None
        cls.lib.test_state_size.restype = ct.c_size_t
        cls.lib.knee_stream_reset.argtypes = [ct.c_void_p]
        cls.lib.knee_stream_reset.restype = None
        cls.lib.knee_stream_push.argtypes = [ct.c_void_p, ct.c_uint32, F32, F32]
        cls.lib.knee_stream_push.restype = ct.c_int
        cls.models = json.loads((STUDY / "results/ridge_export.json").read_text())

    def setUp(self):
        self.state = self.lib.test_state_create()
        self.assertTrue(self.state)
        self.addCleanup(self.lib.test_state_destroy, self.state)

    def push(self, time, row, expected):
        out = np.full(2, 123.0, dtype=np.float32)
        status = self.lib.knee_stream_push(
            self.state, time % 2**32, np.asarray(row, dtype=np.float32), out)
        self.assertEqual(status, expected)
        if status != READY:
            self.assertTrue(np.isnan(out).all())
        else:
            self.assertTrue(np.isfinite(out).all())
        return out

    def warm(self, start, row):
        for i in range(10):
            self.push(start + i * PERIOD, row, WARMUP)
        return start + 10 * PERIOD

    def test_batch_oracle_random_and_distinct_axis_sweep(self):
        # Independent formulation mirrors NumPy's published feature construction,
        # not the C ring indexing. Synthetic inputs are not participant records.
        rng = np.random.default_rng(20261228)
        generated = (rng.normal(size=(4096, 6)) *
                     np.array([1, 2, 3, 50, 70, 90])).astype(np.float32)
        generated[:32] = np.arange(32)[:, None] * (np.arange(6) + 1)
        lag = np.rint(np.array([0, .05, .1, .15, .2]) * 50).astype(int)
        self.assertEqual(lag.tolist(), [0, 2, 5, 8, 10])
        ix = np.arange(10, len(generated))
        features = np.column_stack([generated[ix - delay] for delay in lag])
        expected = np.column_stack([
            ((features.astype(float) - model["mean"]) / model["scale"])
            @ np.asarray(model["coefficient"]) + model["intercept"]
            for model in (self.models["flexion_deg"], self.models["net_torque_Nm_kg"])
        ])
        start = 2**32 - 150_000  # wrap occurs during the initial window
        rows = [self.push(start + i * PERIOD, r, READY if i >= 10 else WARMUP)
                for i, r in enumerate(generated)]
        error = np.max(np.abs(np.asarray(rows[10:]) - expected), axis=0)
        self.assertTrue(np.all(error < 1e-3), error)
        print(f"stream parity: {len(expected)} synthetic ready outputs; "
              f"max errors [deg, N m/kg] = {error.tolist()}; "
              f"host state bytes = {self.lib.test_state_size()}")

    def test_gap_duplicate_backwards_and_explicit_session_reset(self):
        row = np.zeros(6)
        for delta in (0, -PERIOD, PERIOD + 1, 2 * PERIOD):
            self.lib.knee_stream_reset(self.state)
            now = self.warm(100_000, row)
            self.push(now, row, READY)
            now += delta
            self.push(now, row, GAP)
            for i in range(1, 10):
                self.push(now + i * PERIOD, row, WARMUP)
            self.push(now + 10 * PERIOD, row, READY)
        self.lib.knee_stream_reset(self.state)
        self.push(0, row, WARMUP)

    def test_all_axes_nonfinite_and_recovery(self):
        good = np.ones(6)
        for axis in range(6):
            for invalid in (float("nan"), float("inf"), -float("inf")):
                self.lib.knee_stream_reset(self.state)
                now = self.warm(0, good)
                self.push(now, good, READY)
                bad = good.copy()
                bad[axis] = invalid
                self.push(now + PERIOD, bad, BAD_SAMPLE)
                now = self.warm(now + 2 * PERIOD, good)
                self.push(now, good, READY)

    def test_overflow_rejected_and_resets_history(self):
        row = np.zeros(6, dtype=np.float32)
        row[2] = np.finfo(np.float32).max
        now = self.warm(0, row)
        self.push(now, row, BAD_PREDICTION)
        now = self.warm(now + PERIOD, np.zeros(6))
        self.push(now, np.zeros(6), READY)


if __name__ == "__main__":
    unittest.main(verbosity=2)

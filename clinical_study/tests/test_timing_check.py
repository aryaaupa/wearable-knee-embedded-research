"""Synthetic tests only: timing sign, boundary, matched support and permutations."""
import sys
from pathlib import Path
import unittest
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from timing_check import estimate_lag, paired_features, repeatability, SPEEDS, LAGS50


class TimingTests(unittest.TestCase):
    def test_known_delays_both_signs_and_criteria(self):
        t = np.linspace(0,4,300)
        reference = np.exp(-((t-1.1)/.18)**2)+.7*np.exp(-((t-2.35)/.36)**2)
        for shift in (-23,0,17):
            imu=np.roll(reference,shift)*2.5+3
            for method in ("norm","derivative"):
                self.assertEqual(estimate_lag(imu,reference,method)["lag_ticks_100hz"],shift)

    def test_minimum_common_support(self):
        t = np.linspace(0,10,89)
        result = estimate_lag(np.sin(t),np.sin(t))
        self.assertGreaterEqual(result["overlap_samples"],int(np.ceil(.6*len(t))))

    def test_reject_constant_and_nans(self):
        with self.assertRaises(ValueError):
            estimate_lag(np.ones(100),np.ones(100))
        with self.assertRaises(ValueError):
            estimate_lag(np.r_[np.nan,np.ones(99)],np.ones(100))

    def test_shifted_features_share_reference_times(self):
        x=np.tile(np.arange(80)[:,None],(1,6))
        y=np.arange(80)
        f, target=paired_features({"x50":x,"y50":y,"end_time_s":79/50,"cycle":0},[0,4,-6])
        for shift,features in zip([0,4,-6],f):
            np.testing.assert_array_equal(features[:,::6],target[:,None]+shift-LAGS50)

    def test_repeat_permutation_is_within_person(self):
        rows=[]
        for s in range(1,11):
            for j,speed in enumerate(SPEEDS):
                for repeat in range(3):
                    rows.append({"subject":s,"speed":speed,"norm":{"lag_ms":s*100+j*50+repeat}})
        result=repeatability(rows,repetitions=500)
        self.assertAlmostEqual(result["observed_mean_pairwise_abs_shift_difference_ms"],4/3)
        self.assertGreater(result["permutation_mean_ms"],result["observed_mean_pairwise_abs_shift_difference_ms"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

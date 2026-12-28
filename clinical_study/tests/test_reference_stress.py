"""Synthetic implementation checks: no participant measurements."""
import sys
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from reference_stress import evaluate, decisions, scores

class TestReferenceStress(unittest.TestCase):
    def test_shift_sign_and_exact_support(self):
        t=np.linspace(0,10,600)
        g=(1+np.exp(-(t-3)**2/.2)+.7*np.exp(-(t-6)**2/.6))[:,None]*np.array([[1.,0.,0.]])
        ref=np.linalg.norm(g,axis=1)
        for shift in [-20,-10,0,10,20]:
            z=evaluate(g,ref,shift)
            self.assertEqual(z["lag"],shift)
            self.assertEqual(z["derivative_lag"],shift)
            self.assertAlmostEqual(z["peak"],1)
    def test_constant_rejected(self):
        with self.assertRaises(ValueError):
            scores(np.ones(400),np.ones(400))
    def test_gate_abstains_on_each_condition(self):
        q=pd.DataFrame([dict(peak=.95,gap=.2,agreement=0,boundary=False),
                        dict(peak=.85,gap=.2,agreement=0,boundary=False),
                        dict(peak=.95,gap=.1,agreement=0,boundary=False),
                        dict(peak=.95,gap=.2,agreement=3,boundary=False),
                        dict(peak=.95,gap=.2,agreement=0,boundary=True)])
        np.testing.assert_array_equal(decisions(q,(.9,.15,1)),[True,False,False,False,False])
        self.assertFalse(decisions(q,None).any())

if __name__=="__main__":unittest.main()

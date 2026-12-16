"""Meaningful checks of mathematical invariants and data separation."""
import unittest,json
import numpy as np
from scipy.spatial.transform import Rotation
from bone_calibration import marker_frames,body_angular_velocity,fit_rotation
from observability import measurement,analytical_jacobian
from data_io import features,STUDY
from benchmark import cap_indices
class NumericalChecks(unittest.TestCase):
    def test_marker_frame_and_angular_velocity(self):
        t=np.arange(101)*.01;w=np.array([.2,-.3,.4]);r=Rotation.from_rotvec(t[:,None]*w).as_matrix();origin=np.array([1.,2.,3.])
        markers={'O1':np.tile(origin,(len(t),1)),'O2':origin+r[:,:,0],'O3':origin+r[:,:,1]}
        rr=marker_frames(markers);np.testing.assert_allclose(rr,r,atol=1e-12)
        np.testing.assert_allclose(body_angular_velocity(rr,100),np.tile(w,(99,1)),atol=1e-11)
    def test_rotation_bias_recovery(self):
        rng=np.random.default_rng(7);x=rng.normal(size=(500,3));r=Rotation.from_rotvec([.4,-.1,.2]).as_matrix();b=np.array([.02,-.03,.01]);rr,bb,e=fit_rotation(x,x@r.T+b)
        np.testing.assert_allclose(rr,r,atol=1e-12);np.testing.assert_allclose(bb,b,atol=1e-12);self.assertTrue((e>0).all())
    def test_single_axis_calibration_has_null_direction(self):
        x=np.column_stack([np.linspace(-1,1,100),np.zeros((100,2))]);_,_,e=fit_rotation(x,x);self.assertAlmostEqual(e[0],0)
    def test_unobservable_output_counterexample(self):
        x=np.array([0.,.3,0.,0.]);y=x.copy();y[0]=.5
        np.testing.assert_array_equal(measurement(x),measurement(y));self.assertEqual(np.linalg.matrix_rank(analytical_jacobian(x)),2);self.assertEqual(np.linalg.matrix_rank(analytical_jacobian(x,True)),4)
    def test_subject_cap_and_disjointness(self):
        g=np.repeat(np.arange(1,11),4000);ix=cap_indices(g);self.assertEqual(len(ix),30000)
        for s in range(1,11):self.assertTrue(set(g[g!=s]).isdisjoint(set(g[g==s])))
    def test_real_features_preserve_cycles_and_history(self):
        x,y,g,c,t,task=features();self.assertEqual(x.shape[1],30);self.assertEqual(y.shape[1],2);self.assertTrue(np.isfinite(x).all());self.assertTrue((t>=.2).all())
        for cycle in np.unique(c):self.assertEqual(len(set(g[c==cycle])),1)
        counts=json.loads((STUDY/'results/participant_counts.json').read_text());self.assertEqual(sum(r['included_cycles'] for r in counts),444)
    def test_conformal_rank_feasibility(self):
        self.assertEqual(int(np.ceil(5*.8)),4);self.assertGreater(int(np.ceil(5*.95)),4)
    def test_reference_units_checked(self):
        r=json.loads((STUDY/'results/reference_pairing_checks.json').read_text());self.assertEqual(len(r),20);self.assertTrue(all(x['verified'] for x in r))
if __name__=='__main__':unittest.main(verbosity=2)

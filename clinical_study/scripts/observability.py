"""Analytical-model verification; no simulated subject or ligament-force claim."""
import json
import numpy as np
from data_io import STUDY

def measurement(x,dual=False):
    # x = [femur angle, shank angle, femur angular speed, shank angular speed]
    f,s,wf,ws=x;hs=[9.80665*np.sin(s),9.80665*np.cos(s),ws]
    return np.array(([9.80665*np.sin(f),9.80665*np.cos(f),wf]+hs) if dual else hs)

def analytical_jacobian(x,dual=False):
    f,s,_,_=x;h=np.array([[0,9.80665*np.cos(s),0,0],[0,-9.80665*np.sin(s),0,0],[0,0,0,1.]])
    if dual:h=np.vstack([[[9.80665*np.cos(f),0,0,0],[-9.80665*np.sin(f),0,0,0],[0,0,1.,0]],h])
    return h

def main():
    rng=np.random.default_rng(20261216);maximum=0;ranks=[]
    for x in rng.normal(size=(100,4)):
        for dual in [False,True]:
            step=1e-6;h=np.column_stack([(measurement(x+np.eye(4)[j]*step,dual)-measurement(x-np.eye(4)[j]*step,dual))/(2*step) for j in range(4)])
            maximum=max(maximum,float(np.abs(h-analytical_jacobian(x,dual)).max()));ranks.append((dual,int(np.linalg.matrix_rank(h,tol=1e-6))))
    assert maximum<1e-7
    assert all(rank==(4 if dual else 2) for dual,rank in ranks)
    a=np.array([0,.4,0,0]);b=a.copy();b[0]=np.deg2rad(20)
    assert np.array_equal(measurement(a),measurement(b))
    # A simple co-contraction null direction for a NET torque equation.
    # r_q,r_h are arbitrary positive symbolic-model coefficients, not anatomy.
    rq,rh=.04,.03;A=np.array([[rq,-rh]]);null=np.array([rh/rq,1.])
    null_residual=float(np.abs(A@null).max());assert null_residual<1e-12
    out={'model':'Planar gravity + gyro, independent unknown segment drives; ideal sensor frames known','random_states':100,'finite_difference_max_absolute_error':maximum,'state_dimension':4,'shank_only_rank':2,'dual_segment_rank':4,'counterexample_knee_angle_separation_deg':20,'counterexample_measurement_difference':float(np.max(np.abs(measurement(a)-measurement(b)))),'deterministic_worst_case_error_lower_bound_deg':10,'net_torque_cocontraction_null_residual':null_residual,'scope':'Restricted kinematic measurement model. Does not prove unobservability for all assumed dynamics or all IMU trajectories; no ACL force predicted.'}
    (STUDY/'results/observability_verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()

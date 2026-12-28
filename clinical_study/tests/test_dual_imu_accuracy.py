"""Small synthetic convention checks; the independent data results are separate."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from scipy.spatial.transform import Rotation
from dual_imu_accuracy import projected_flexion,basis,fused_angles,CAL
from source_accuracy_audit import rigid_rotations

a=Rotation.identity(3);b=Rotation.from_euler('z',np.array([0,-30,-65])[:,None],degrees=True)
np.testing.assert_allclose(projected_flexion(a,b),[0,30,65],atol=1e-10)
acc=np.tile([0,9.80665,0],(CAL,1));gyro=np.column_stack([np.zeros(CAL),np.zeros(CAL),np.sin(np.arange(CAL)*.1)])
frame,energy=basis(acc,gyro)
np.testing.assert_allclose(frame,np.eye(3),atol=1e-9);assert energy>.999
np.testing.assert_allclose(fused_angles(acc,gyro*0,np.full(CAL,1/60),[(.2,0.)]),0,atol=1e-9)
p=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1]])
r=Rotation.from_euler('z',np.array([0,30,65])[:,None],degrees=True)
q=np.stack([R.apply(p)+[1,2,3] for R in r])
np.testing.assert_allclose(rigid_rotations(q),r.as_matrix(),atol=1e-10)
print('Passed synthetic flexion sign, calibration basis, neutral fusion, and rigid marker rotation checks.')

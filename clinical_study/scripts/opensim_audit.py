"""Execute the supplied anatomically grounded model without inferring ACL force.
Forward position sweep and virtual IMUs are kinematic scenarios, not injury events.
"""
import hashlib,json
from pathlib import Path
import numpy as np,pandas as pd
import opensim as osim
from scipy.spatial.transform import Rotation
from data_io import ROOT,STUDY

def rotation(frame,state):
    r=frame.getTransformInGround(state).R()
    return np.array([[r.get(i,j) for j in range(3)] for i in range(3)])

def main():
    osim.Logger.setLevelString('Error')
    file=ROOT/'data/locomotion/P01/RawData/Level Ground/P01_LG_ScaledModel.osim'
    model=osim.Model(str(file));model.setUseVisualizer(False);state=model.initSystem();coords=model.getCoordinateSet()
    for i in range(coords.getSize()):coords.get(i).setValue(state,0,False)
    knee=coords.get('knee_angle_r');joint=model.getJointSet().get('knee_r')
    lig=[];force_types={}
    for i in range(model.getForceSet().getSize()):
        f=model.getForceSet().get(i);typ=f.getConcreteClassName();force_types[typ]=force_types.get(typ,0)+1
        if 'Ligament' in typ:lig.append(f.getName())
    rows=[]
    for angle in np.linspace(0,110,111):
        knee.setValue(state,-np.deg2rad(angle),False);model.realizePosition(state)
        tr=joint.getChildFrame().getTransformInGround(state);pa=joint.getParentFrame().getTransformInGround(state)
        # Transform between actual knee frames, including prescribed translations.
        rp=rotation(joint.getParentFrame(),state)
        delta=np.array([tr.p().get(i)-pa.p().get(i) for i in range(3)])
        p=rp.T@delta
        r={'flexion_deg':angle,'joint_tx_m':p[0],'joint_ty_m':p[1],'joint_tz_m':p[2]}
        for name in ['rect_fem_r','vas_int_r','bifemlh_r','semimem_r']:
            r[name+'_moment_arm_m']=model.getMuscles().get(name).computeMomentArm(state,knee)
        rows.append(r)
    pd.DataFrame(rows).to_csv(STUDY/'results/opensim_knee_sweep.csv',index=False)
    # Smooth closed-chain-unconstrained single-coordinate scenario, femur fixed.
    time=np.arange(0,5.001,.01);angle=55-45*np.cos(2*np.pi*time/2.5)
    bodies={name:model.getBodySet().get(name) for name in ['femur_r','tibia_r']};poses={k:[] for k in bodies};positions={k:[] for k in bodies}
    for t,a in zip(time,angle):
        state.setTime(float(t));knee.setValue(state,-np.deg2rad(a),False);model.realizePosition(state)
        for name,body in bodies.items():
            poses[name].append(rotation(body,state));p=body.findStationLocationInGround(state,osim.Vec3(.02,-.2,0));positions[name].append([p.get(i) for i in range(3)])
    out={'time_s':time,'flexion_deg':angle}
    for name in bodies:
        rr=np.array(poses[name]);p=np.array(positions[name]);acc=np.gradient(np.gradient(p,.01,axis=0,edge_order=2),.01,axis=0,edge_order=2)
        acc=np.einsum('nji,nj->ni',rr,acc-np.array([0,-9.80665,0]))
        omega=np.zeros_like(p);omega[1:-1]=Rotation.from_matrix(np.einsum('nji,njk->nik',rr[:-2],rr[2:])).as_rotvec()/.02;omega[0]=omega[1];omega[-1]=omega[-2]
        for j,ax in enumerate('xyz'):out[f'{name}_specific_force_{ax}_m_s2']=acc[:,j];out[f'{name}_gyro_{ax}_rad_s']=omega[:,j]
    pd.DataFrame(out).to_csv(STUDY/'results/opensim_virtual_imu.csv',index=False)
    metadata={'opensim_version':osim.GetVersion(),'model_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'model_license':'CC BY 3.0, explicitly stated in model credits','coordinates':coords.getSize(),'right_knee_independent_coordinates':joint.numCoordinates(),'right_knee_coordinate':knee.getName(),'right_knee_coordinate_range_rad':[knee.getRangeMin(),knee.getRangeMax()],'muscles':model.getMuscles().getSize(),'force_types':force_types,'ligament_elements':lig,'claim':'Executed forward geometry and virtual sensing only. No inverse problem solved, muscle recruitment inferred, ACL force/strain computed, or synthetic-to-real validation established. Supplied IK/ID references were computed by dataset authors. Prescribed translations are deterministic model functions, not independent measured laxity.'}
    assert joint.numCoordinates()==1 and not lig
    (STUDY/'results/opensim_model_audit.json').write_text(json.dumps(metadata,indent=2)+'\n');print(json.dumps(metadata,indent=2))
if __name__=='__main__':main()

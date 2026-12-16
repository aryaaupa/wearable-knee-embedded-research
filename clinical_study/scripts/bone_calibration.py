"""Optical-to-IMU gyro calibration with independent-trial evaluation on one limb.
Independent implementation using SO(3) increments and the orthogonal Procrustes
solution; the supplied all-trial calibration is never used to fit/test models.
"""
from pathlib import Path
import json
import numpy as np,pandas as pd
from scipy.io import loadmat
from scipy.spatial.transform import Rotation
from data_io import ROOT,STUDY

def marker_frames(markers):
    a,b,c=[np.asarray(markers[k],float) for k in ['O1','O2','O3']]
    x=b-a;x/=np.linalg.norm(x,axis=1,keepdims=True)
    y=c-a;y-=x*np.sum(x*y,axis=1,keepdims=True);y/=np.linalg.norm(y,axis=1,keepdims=True)
    z=np.cross(x,y);return np.stack([x,y,z],axis=-1)

def body_angular_velocity(R,fs):
    forward=np.einsum('nji,njk->nik',R[1:-1],R[2:])
    backward=np.einsum('nji,njk->nik',R[1:-1],R[:-2])
    return (Rotation.from_matrix(forward).as_rotvec()-Rotation.from_matrix(backward).as_rotvec())*fs/2

def fit_rotation(x,y):
    # Column model: y=R x+b. Row implementation y=x R^T+b.
    xc=x-x.mean(0);yc=y-y.mean(0);u,_,vt=np.linalg.svd(yc.T@xc)
    rr=u@np.diag([1,1,np.linalg.det(u@vt)])@vt
    bias=y.mean(0)-rr@x.mean(0)
    info=np.eye(3)*np.sum(xc**2)-xc.T@xc
    return rr,bias,np.linalg.eigvalsh(info)

def load_trial(file,segment):
    d=loadmat(file,simplify_cells=True);imu=d['imu'][segment];fs=float(imu['fs'])
    rr=marker_frames(d['traj'][segment]['o'])
    x=np.column_stack([imu['Gyr_'+c] for c in 'XYZ']);n=min(len(x),len(rr));rr=rr[:n];x=x[:n]
    y=body_angular_velocity(rr,fs);x=x[1:-1]
    if not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError(f'Nonfinite {file}')
    # Exclude source pseudo-static periods by a fixed optical angular-speed floor.
    active=np.linalg.norm(y,axis=1)>.1
    return x[active],y[active],{'samples_total':n,'samples_active':int(active.sum()),'length_difference':len(imu['Gyr_X'])-len(d['traj'][segment]['o']['O1'])}

def main():
    files=sorted((ROOT/'data/invitro').glob('*.mat'));files=[f for f in files if f.name!='align.mat']
    cache={};inventory=[]
    for file in files:
        for segment in ['femur','tibia']:
            x,y,meta=load_trial(file,segment);cache[(file.stem,segment)]=(x,y)
            inventory.append({'trial':file.stem,'segment':segment,**meta})
    rows=[];calibration=[];reference=[]
    selected=[f'{p}_15_m_110' for p in ['V','H','M']]
    for segment in ['femur','tibia']:
        # All-data fit is descriptive, expressly not an external reference.
        xa=np.vstack([v[0] for (k,s),v in cache.items() if s==segment]);ya=np.vstack([v[1] for (k,s),v in cache.items() if s==segment]);rall,_,_=fit_rotation(xa,ya)
        for cal in selected:
            x,y=cache[(cal,segment)];r,b,eig=fit_rotation(x,y)
            cal_error=float(np.rad2deg(Rotation.from_matrix(r@rall.T).magnitude()))
            calibration.append({'calibration_trial':cal,'segment':segment,'active_samples':len(x),'information_eigenvalues':eig.tolist(),'relative_min_information':float(eig[0]/eig.sum()),'condition_number':float(eig[-1]/eig[0]),'all_data_rotation_distance_deg_descriptive':cal_error,'rotation':r.tolist(),'bias':b.tolist()})
            for (trial,s),(xt,yt) in cache.items():
                if s!=segment or trial in selected:continue
                yp=xt@r.T+b;error=yp-yt
                rows.append({'calibration_trial':cal,'segment':segment,'test_trial':trial,'test_plane':trial[0],'samples':len(xt),'vector_rmse_rad_s':float(np.sqrt(np.mean(np.sum(error**2,axis=1))))})
    pd.DataFrame(rows).to_csv(STUDY/'results/bone_calibration_metrics.csv',index=False)
    for name,obj in [('bone_calibration',calibration),('bone_inventory',inventory)]:
        (STUDY/f'results/{name}.json').write_text(json.dumps(obj,indent=2)+'\n')
    print(pd.DataFrame(rows).groupby(['segment','calibration_trial']).vector_rmse_rad_s.agg(['mean','median','max']).to_string())
if __name__=='__main__':main()

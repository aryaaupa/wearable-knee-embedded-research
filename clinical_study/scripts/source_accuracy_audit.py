"""Raw-source pairing diagnostic, no target-dependent alignment corrections."""
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import ZipFile
import json,hashlib
import numpy as np,pandas as pd
from scipy.io import loadmat
from scipy.signal import resample_poly
from data_io import ROOT,STUDY,AXES,read_table,workspace_tables,cycles
from bone_calibration import body_angular_velocity
from timing_check import correlation

def mot(z,n):
    s=z.read(n).decode('utf-8-sig')
    return pd.read_csv(StringIO(s.split('endheader',1)[1]),sep=r'\s+')
def trc(z,n):
    lines=z.read(n).decode('utf-8-sig').splitlines()
    h=lines[3].split('\t')
    cols={name.strip():i for i,name in enumerate(h) if name.strip() and i>=2}
    data=pd.read_csv(StringIO('\n'.join(lines[5:])),sep='\t',header=None)
    names=['R.Shank.Upper','R.Shank.Front','R.Shank.Rear','R.Ankle.Med','R.Ankle.Lat']
    return data.iloc[:,1].to_numpy(float),np.stack([data.iloc[:,cols[k]:cols[k]+3].to_numpy(float) for k in names],axis=1)
def source_match(t,refs):
    times=t['time'];matches=[]
    for name,r in refs.items():
        k=np.searchsorted(r.time.to_numpy(),times[0]-1e-7)
        if k+len(times)>len(r):continue
        q=r.iloc[k:k+len(times)]
        if not np.allclose(q.time,times,atol=1e-7,rtol=0):continue
        if all(np.allclose(q[col],t[col],atol=1e-6,rtol=0) for col in ('knee_angle_r','hip_flexion_r','pelvis_tx')):matches.append(name)
    return matches
def rigid_rotations(points):
    if not np.isfinite(points).all():raise ValueError('nonfinite markers')
    pts=points-points.mean(1,keepdims=True);a=pts[0]
    if np.linalg.matrix_rank(a)<2:raise ValueError('degenerate template')
    H=np.einsum('ni,tnj->tij',a,pts)
    u,_,vt=np.linalg.svd(H)
    sign=np.linalg.det(vt.transpose(0,2,1)@u.transpose(0,2,1))
    eye=np.broadcast_to(np.eye(3),(len(pts),3,3)).copy();eye[:,2,2]=sign
    return vt.transpose(0,2,1)@eye@u.transpose(0,2,1)
def main():
    import opensim as osim
    from opensim_audit import rotation
    osim.Logger.setLevelString('Error')
    out=ROOT/'build/accuracy-audit';out.mkdir(exist_ok=True,parents=True)
    folders={'Self_Selected_Speed':'LG_Walk_SelfSelected','Slow_Speed':'LG_Walk_Slow','Fast_Speed':'LG_Walk_Fast'}
    rows=[]
    for s in range(1,11):
        person=f'P{s:02d}';base=ROOT/'data/locomotion'/person
        d=loadmat(base/(person+'.mat'),simplify_cells=True);pool=workspace_tables(d);p=d[person]
        model=osim.Model(str(next((base/'RawData/Level Ground').glob('*LG_ScaledModel.osim'))))
        state=model.initSystem();coords=model.getCoordinateSet();tibia=model.getBodySet().get('tibia_r')
        with ZipFile(base.parent/(person+'.zip')) as z:
            names=[n for n in z.namelist() if n.startswith(person+'/') and n.lower().endswith('_ik.mot') and any('/'+v+'/' in n for v in folders.values())]
            refs={n:mot(z,n) for n in names}
            left={}
            for path,c in cycles(p['LeftFoot_GaitCycle_Data']):
                if path[:2]!=('Level_Ground','Walking'):continue
                tab=read_table(c['IK'],pool);m=source_match(tab,refs)
                if len(m)==1:left[m[0]]=(tab,c)
            for path,c in cycles(p['RightFoot_GaitCycle_Data']):
                if path[:2]!=('Level_Ground','Walking'):continue
                tab=read_table(c['IK'],pool);m=source_match(tab,refs)
                r={'subject':s,'speed':path[2],'repeat':int(path[3]),'raw_matches':len(m)}
                rows.append(r)
                if len(m)!=1:continue
                raw=m[0];r['source_trial']=Path(raw).name
                x=np.column_stack([c['RightLeg_IMU'][k] for k in AXES])
                if raw in left:
                    lt,lc=left[raw];y=np.column_stack([lc['RightLeg_IMU'][k] for k in AXES])
                    delta=int(round((tab['time'][0]-lt['time'][0])*2000))
                    start=max(0,-delta);end=min(len(x),len(y)-delta)
                    if end>start:
                        r['overlap_samples']=int(end-start)
                        r['overlap_native_equal_fraction']=float((x[start:end]==y[start+delta:end+delta]).mean())
                trcfile=raw[:-7]+'_filtered.trc'
                if trcfile not in z.namelist():r['marker_status']='missing filtered TRC';continue
                try:
                    t,mrk=trc(z,trcfile);idx=np.searchsorted(t,tab['time'][0]-1e-7);n=len(tab['time'])
                    if not np.allclose(t[idx:idx+n],tab['time'],atol=1e-6,rtol=0):raise ValueError('TRC/MOT times differ')
                    R=rigid_rotations(mrk[idx:idx+n])
                    marker=np.linalg.norm(body_angular_velocity(R,100),axis=1)
                    rr=[]
                    for i in range(n):
                        for j in range(coords.getSize()):
                            co=coords.get(j);nm=co.getName()
                            co.setValue(state,float(tab[nm][i] if nm in ('pelvis_tx','pelvis_ty','pelvis_tz') else np.deg2rad(tab[nm][i])),False)
                        model.realizePosition(state);rr.append(rotation(tibia,state))
                    sim=np.linalg.norm(body_angular_velocity(np.asarray(rr),100),axis=1)
                    imu=np.linalg.norm(resample_poly(x[:,3:],1,20,axis=0)[1:n-1],axis=1)*np.pi/180
                    assert len(imu)==len(marker)==len(sim)
                    # Fixed two-sample extra crop to reduce differentiation/resampling end effects.
                    a,b,k=[q[2:-2] for q in (marker,sim,imu)]
                    r.update(marker_status='matched',marker_ik_corr=correlation(a,b),marker_imu_corr=correlation(a,k),ik_imu_corr=correlation(b,k),
                             marker_ik_rmse_rad_s=float(np.sqrt(np.mean((a-b)**2))),marker_imu_rmse_rad_s=float(np.sqrt(np.mean((a-k)**2))))
                except (ValueError,IndexError,KeyError) as e:r['marker_status']=str(e)
        print(person,len(rows),flush=True)
    df=pd.DataFrame(rows);df.to_csv(out/'original_source_audit.csv',index=False)
    print(df.raw_matches.value_counts());print(df.marker_status.value_counts());print(df.groupby('subject')[['overlap_native_equal_fraction','marker_ik_corr','marker_imu_corr','ik_imu_corr']].mean())
    print(df[['overlap_native_equal_fraction','marker_ik_corr','marker_imu_corr','ik_imu_corr']].mean(),flush=True)
if __name__=='__main__':main()

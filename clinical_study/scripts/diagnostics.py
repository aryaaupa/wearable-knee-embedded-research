"""Post-estimation diagnostics, retaining primary outcomes and every trial."""
import json,zipfile
from io import BytesIO
import numpy as np,pandas as pd
from scipy.io import loadmat
from data_io import ROOT,STUDY,workspace_tables,read_table,cycles
from bone_calibration import marker_frames,body_angular_velocity

def storage(text):
    lines=text.splitlines();k=lines.index('endheader');names=lines[k+1].split();a=np.loadtxt(BytesIO(('\n'.join(lines[k+2:])).encode()))
    return names,a

def main():
    # Verify decoded processed references against source raw files in each archive.
    checks=[]
    for s in range(1,11):
        name=f'P{s:02d}';data=loadmat(ROOT/f'data/locomotion/{name}/{name}.mat',simplify_cells=True);pool=workspace_tables(data)
        first=data[name]['RightFoot_GaitCycle_Data']['Level_Ground']['Walking']['Self_Selected_Speed'][0]
        tables={k:read_table(first[k],pool) for k in ['IK','ID']}
        with zipfile.ZipFile(ROOT/f'data/locomotion/{name}.zip') as z:
            for typ,ext,key,rawkey in [('IK','_ik.mot','knee_angle_r','knee_angle_r'),('ID','_id.sto','knee_r_moment','knee_angle_r_moment')]:
                tab=tables[typ];key=key if key in tab else rawkey;matched=[]
                for f in z.namelist():
                    if f.startswith(f'{name}/RawData/Level Ground/LG_Walk_SelfSelected/') and f.lower().endswith(ext):
                        names,a=storage(z.read(f).decode());ix=np.searchsorted(a[:,0],tab['time']);ix=np.minimum(ix,len(a)-1)
                        if np.allclose(a[ix,0],tab['time'],atol=1e-6) and np.allclose(a[ix,names.index(rawkey)],tab[key],atol=1e-6):matched.append(f)
                checks.append({'subject':name,'kind':typ,'matching_source_files':matched,'verified':bool(matched)})
                if not matched:raise ValueError(f'Raw reference match failed {name} {typ}')
    (STUDY/'results/reference_pairing_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    # Optical-derivative spikes are reported, never retrospectively excluded.
    rows=[]
    for file in sorted((ROOT/'data/invitro').glob('*.mat')):
        if file.name=='align.mat':continue
        d=loadmat(file,simplify_cells=True)
        for seg in ['femur','tibia']:
            imu=d['imu'][seg];rr=marker_frames(d['traj'][seg]['o']);x=np.column_stack([imu['Gyr_'+c] for c in 'XYZ']);n=min(len(x),len(rr));y=body_angular_velocity(rr[:n],float(imu['fs']));gx=np.linalg.norm(x[1:n-1],axis=1);gy=np.linalg.norm(y,axis=1)
            rows.append({'trial':file.stem,'segment':seg,'optical_speed_max_rad_s':float(gy.max()),'gyro_speed_max_rad_s':float(gx.max()),'optical_over_20_rad_s_samples':int((gy>20).sum()),'samples':len(gy)})
    pd.DataFrame(rows).to_csv(STUDY/'results/bone_reference_diagnostics.csv',index=False)
    p=pd.read_parquet(STUDY/'results/primary_predictions.parquet');out=[]
    for (s,method,target,task),q in p.groupby(['subject','method','target','task']):
        out.append({'subject':int(s),'method':method,'target':target,'task':task,'rmse':float(np.sqrt(np.mean((q.prediction-q.reference)**2))),'reference_min':float(q.reference.min()),'reference_max':float(q.reference.max()),'samples':len(q)})
    pd.DataFrame(out).to_csv(STUDY/'results/task_metrics.csv',index=False)
    print('source checks passed',sum(c['verified'] for c in checks),'/',len(checks))
    print(pd.DataFrame(rows).sort_values('optical_speed_max_rad_s',ascending=False).head(8).to_string(index=False))
if __name__=='__main__':main()

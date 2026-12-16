"""Post-analysis synchronization diagnostic using independent sensor channels.
No alignment parameter is fitted to improve model test performance.
"""
import json
import numpy as np,pandas as pd,opensim as osim
from scipy.signal import resample_poly
from scipy.stats import pearsonr
from data_io import ROOT,STUDY,workspace_tables,read_table
from opensim_audit import rotation
from bone_calibration import body_angular_velocity

def main():
    osim.Logger.setLevelString('Error');rows=[];traces=[]
    for s in range(1,11):
        subject=f'P{s:02d}';data=__import__('scipy.io',fromlist=['loadmat']).loadmat(ROOT/f'data/locomotion/{subject}/{subject}.mat',simplify_cells=True);pool=workspace_tables(data)
        cycle=data[subject]['RightFoot_GaitCycle_Data']['Level_Ground']['Walking']['Self_Selected_Speed'][0]
        table=read_table(cycle['IK'],pool)
        files=list((ROOT/f'data/locomotion/{subject}/RawData/Level Ground').glob('*.osim'))
        files=[p for p in files if 'sidestep' not in p.name.lower()]
        assert len(files)==1,files
        m=osim.Model(str(files[0]));state=m.initSystem();cs=m.getCoordinateSet();body=m.getBodySet().get('tibia_r');rr=[]
        for i in range(len(table['time'])):
            for j in range(cs.getSize()):
                coord=cs.get(j);value=float(table[coord.getName()][i]);coord.setValue(state,value if coord.getName() in ['pelvis_tx','pelvis_ty','pelvis_tz'] else np.deg2rad(value),False)
            m.realizePosition(state);rr.append(rotation(body,state))
        ref=body_angular_velocity(np.array(rr),100);imu=cycle['RightLeg_IMU'];x=np.column_stack([imu['Gyro'+c] for c in 'XYZ']);x=resample_poly(x,1,20,axis=0);n=min(len(x)-2,len(ref));xr=np.linalg.norm(x[1:n+1],axis=1);yr=np.linalg.norm(ref[:n],axis=1)
        corr=float(pearsonr(xr,yr).statistic);scale=float(np.dot(xr,yr)/np.dot(xr,xr))
        rows.append({'subject':subject,'samples':n,'norm_correlation_zero_lag':corr,'descriptive_native_to_rad_s_scale':scale,'status':'post-analysis diagnostic, not calibration or test-data correction'})
        traces.append(pd.DataFrame({'subject':subject,'sample':np.arange(n),'gyro_native_norm':xr,'IK_tibia_angular_speed_rad_s':yr}))
        print(subject,'norm correlation',corr,flush=True)
    (STUDY/'results/physical_pairing.json').write_text(json.dumps(rows,indent=2)+'\n');pd.concat(traces).to_csv(STUDY/'results/physical_pairing_traces.csv',index=False)
if __name__=='__main__':main()

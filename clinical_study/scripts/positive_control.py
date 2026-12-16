"""Post-analysis independent positive control for the rigid-marker gyro diagnostic.
Not an external knee-estimation dataset: no forces or clinical outcomes analyzed.
"""
import json,re
import numpy as np,pandas as pd
from scipy.io import loadmat
from scipy.stats import pearsonr
from data_io import ROOT,STUDY
from bone_calibration import marker_frames,body_angular_velocity
from benchmark import bootstrap

def main():
    rows=[];fail=[]
    for file in sorted((ROOT/'data/multisensor').rglob('*_qtm_walk.mat')):
        try:
            d=loadmat(file,simplify_cells=True);d=next(v for k,v in d.items() if not k.startswith('_'));names=list(d['markerName']);arr=d['data'];imu=pd.read_csv(file.with_name(file.name.replace('_qtm_walk.mat','_imu_walk.csv')))
            assert int(d['freq'])==100
            if len(imu)!=len(arr):raise ValueError('Array lengths differ')
            frame=imu['frame'].to_numpy();a=int(d['other']['frame_init']);b=int(d['other']['frame_end'])
            if frame[0]!=a or frame[-1]!=b:raise ValueError('Published frame range mismatch')
            if not np.array_equal(frame,np.arange(a,b+1)):raise ValueError('Nonconsecutive frames')
            mm={key:arr[:,3*names.index(name):3*names.index(name)+3] for key,name in [('O1','top_right'),('O2','top_left'),('O3','top_imu')]}
            if any(not np.isfinite(v).all() or np.any(np.all(v==0,axis=1)) for v in mm.values()):raise ValueError('Nonfinite/zero marker trajectory')
            rr=marker_frames(mm);w=body_angular_velocity(rr,100);g=imu[['gyro x','gyro y','gyro z']].to_numpy()[1:-1]*np.pi/180
            if not np.isfinite(g).all():raise ValueError('Nonfinite IMU')
            corr=float(pearsonr(np.linalg.norm(w,axis=1),np.linalg.norm(g,axis=1)).statistic)
            subject=int(re.search(r'user(\d+)',file.name)[1]);day=int(re.search(r'day(\d+)',file.name)[1]);rows.append({'subject':subject,'day':day,'trial':file.stem,'samples':len(w),'norm_correlation_zero_lag':corr})
        except (ValueError,AssertionError,KeyError) as e:fail.append({'trial':file.name,'reason':str(e)})
    df=pd.DataFrame(rows);df.to_csv(STUDY/'results/positive_control_trials.csv',index=False)
    person=df.groupby('subject').norm_correlation_zero_lag.mean();person.rename('mean_zero_lag_correlation').to_csv(STUDY/'results/positive_control_participants.csv')
    out={'protocol_status':'Post-primary diagnostic, not confirmatory study','participants':len(person),'included_trials':len(rows),'excluded_trials':fail,'participant_mean_correlation':bootstrap(person),'median_trial_correlation':float(df.norm_correlation_zero_lag.median()),'min_trial_correlation':float(df.norm_correlation_zero_lag.min()),'max_trial_correlation':float(df.norm_correlation_zero_lag.max()),'scope':'Independent positive control for mathematical/marker signal comparison. Different sensors/protocol. Correlation is not absolute agreement, diagnostic accuracy or external validation of the fitted knee model.'}
    (STUDY/'results/positive_control_summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='excluded_trials'},indent=2));print('Excluded trials',len(fail))
if __name__=='__main__':main()

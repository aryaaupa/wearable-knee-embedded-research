"""Independent TUK walking benchmark; optical labels never enter IMU-only models.

The source HDF5 has N inertial interval samples and N+1 optical poses. Optical
pose arrays use skeleton order; inertial arrays use listIMUIDs. We pair gyro
interval i with optical pose i+1 (end of interval); no test-derived shift.
Sagittal projection is the signed angle of the proximal shank y-axis in the
thigh x-y plane, not a general 3D joint coordinate system or a clinical endpoint.
"""
from pathlib import Path
from zipfile import ZipFile
import hashlib,io,json,re
import numpy as np,pandas as pd
import h5py
from scipy.spatial.transform import Rotation
from scipy.signal import lfilter
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import HistGradientBoostingRegressor
from data_io import ROOT
from timing_check import correlation

FS=60; CAL=10*FS; LAGS=np.array([0,3,6,12,18,24]); SEED=20261228
ARCHIVE=ROOT/'data/tuk/HDF5_6_min_walking_test.zip'
MD5='f086c39d38bce8bd165b7c19cd7f9e95'
OUT=ROOT/'build/accuracy-audit'
TUNES=[(tau,k) for tau in (.08,.2,.5,1.,2.,4.) for k in (0.,.15,.35)]
SEGMENTS=('RightUpperLeg','RightLowerLeg')

def unit(v):
    n=np.linalg.norm(v)
    if not np.isfinite(n) or n<1e-8:raise ValueError('degenerate calibration vector')
    return v/n

def projected_flexion(a,b):
    rel=(a.inv()*b).as_matrix()
    return np.rad2deg(np.arctan2(rel[:,0,1],rel[:,1,1]))

def basis(acc,gyro):
    # Source starts in neutral pose. First 0.25 s for gravity, first ten
    # seconds for functional PCA; evaluation starts strictly after that.
    y=unit(np.median(acc[:15],axis=0))
    g=gyro[:CAL]-gyro[:CAL].mean(0)
    g=g-(g@y)[:,None]*y
    _,sing,v=np.linalg.svd(g,full_matrices=False)
    z=unit(v[0]);z*=1 if z[2]>=0 else -1  # documented nominal sensor +z sign convention, checked on dev
    x=unit(np.cross(y,z));z=unit(np.cross(x,y))
    return np.stack((x,y,z),axis=1),float(sing[0]**2/max(1e-12,(sing**2).sum()))

def fused_angles(a,g,dt,grid=TUNES):
    """Complementary pitch in the segment x/y plane; calibrated IMU signals only."""
    obs=np.unwrap(np.arctan2(a[:,0],a[:,1])); w=g[:,2]
    k=np.asarray([x[1] for x in grid]);tau=np.asarray([x[0] for x in grid])
    alpha=1-np.exp(-dt[:,None]/tau[None,:])
    dyn=np.abs(np.linalg.norm(a,axis=1)/9.80665-1)
    rel=np.exp(-(dyn[:,None]/np.maximum(k[None,:],1e-6))**2)
    rel[:,k==0]=1.
    gain=alpha*rel
    # Wrap angle innovation; avoid a discontinuity across +/- pi.
    est=np.empty((len(obs),len(grid)));est[0]=np.median(obs[:15])
    for i in range(1,len(obs)):
        prior=est[i-1]+w[i]*dt[i]
        innovation=(obs[i]-prior+np.pi)%(2*np.pi)-np.pi
        est[i]=prior+gain[i]*innovation
    return est

def load_trial(z,name,include_physics=True):
    with h5py.File(io.BytesIO(z.read(name)),'r') as h:
        d=h['data'];sk=h['skeleton'];si=list(sk.attrs['listSegNames']);ii=list(d.attrs['listIMUIDs'])
        t=d['time'][:];n=len(t);dt=np.r_[1/FS,np.diff(t)]
        if n<=CAL+LAGS.max() or not np.isfinite(dt).all():raise ValueError('invalid time interval')
        invalid=(dt<=.005)|(dt>=.04)
        if invalid.mean()>.001:raise ValueError('more than 0.1% irregular intervals')
        # Sparse zero/near-zero timestamp increments; keep indexed synchronized poses.
        # Replace only invalid dt by nominal 60-Hz interval; no optical angle used.
        dt[invalid]=1/FS
        ac=d['acc_i'][:].reshape(n,7,3);gy=d['gyr_i'][:].reshape(n,7,3)
        bias=d['gyr_biases_i'][:]
        q=d['quat_ns'][:].reshape(n+1,7,4);qi=d['quat_ni'][:].reshape(n+1,7,4)
        if not np.isfinite(np.concatenate([ac.ravel(),gy.ravel(),q.ravel(),qi.ravel()])).all():raise ValueError('nonfinite source')
        raw=[];canonical=[];oracle=[];rot=[];diag=[]
        for seg in SEGMENTS:
            j=ii.index(seg);s=si.index(seg);r=Rotation.from_quat(q[:,s],scalar_first=True);rot.append(r)
            pose=Rotation.from_quat(qi[:,s],scalar_first=True)
            rv=(pose[:-1].inv()*pose[1:]).as_rotvec()/dt[:,None]
            # Source independent sensor bias from pre-trial static acquisition.
            a=ac[:,j];g=gy[:,j]-bias[j]
            B,pca=basis(a,g);a0=a@B;g0=g@B
            cal=Rotation.from_quat(sk['segment_'+seg]['quat_si'][()],scalar_first=True)
            ar=cal.apply(a);gr=cal.apply(g)
            diag.append({'segment':seg,'gyro_norm_corr':correlation(np.linalg.norm(g,axis=1),np.linalg.norm(rv,axis=1)),
                         'gyro_vector_rmse_rad_s':float(np.sqrt(np.mean(np.sum((g-rv)**2,axis=1)))),
                         'static_gyro_norm_rad_s':float(np.median(np.linalg.norm(g[:15],axis=1))),
                         'functional_axis_energy_fraction':pca,
                         'mount_z_dot_canonical_z':float(np.dot(B[:,2],cal.inv().apply([0,0,1]))),
                         'optical_pose_mount_rotation_deg':float(np.rad2deg(np.mean((pose.inv()*r*cal).magnitude())))})
            raw.append(np.column_stack((a,g)));canonical.append(np.column_stack((a0,g0)))
            oracle.append((ar,gr))
        y=projected_flexion(rot[0],rot[1])[1:]
        if not np.isfinite(y).all():raise ValueError('nonfinite target')
        # Respect the independent optical time convention and common support.
        ix=np.arange(CAL+LAGS.max(),n,2)
        raw_features=[np.column_stack([v[ix-l] for l in LAGS]) for v in raw]
        can_features=[np.column_stack([v[ix-l] for l in LAGS]) for v in canonical]
        f=[fused_angles(v[:,:3],v[:,3:],dt) for v in canonical] if include_physics else None
        # Separate oracle optical-derived *mount* calibration, never use reference angle series for fusion.
        fo=[fused_angles(a,g,dt,[(.5,0.),(.5,.15)]) for a,g in oracle] if include_physics else None
        return {'subject':int(re.search(r'P(\d+)_',name)[1]),'session':'retest' if 'Retest' in name else 'test',
                'name':name,'target':y[ix],'time':t[ix]-t[0],'raw':raw_features,'canonical':can_features,
                'physics':np.rad2deg(f[0][ix]-f[1][ix]) if include_physics else None,'oracle':np.rad2deg(fo[0][ix]-fo[1][ix]) if include_physics else None,'diag':diag,'n_source':n,'repaired_timestamp_intervals':int(invalid.sum())}

def rmse(y,p):return float(np.sqrt(np.mean((y-p)**2)))

def subject_metric(rows,pred):
    ids=sorted({x['subject'] for x in rows});out=[]
    for s in ids:
        sub=[r for r in rows if r['subject']==s]
        y=np.concatenate([r['target'] for r in sub]);p=np.concatenate([pred(r) for r in sub])
        out.append(rmse(y,p))
    return np.asarray(out)

def ci(x):
    x=np.asarray(x);rng=np.random.default_rng(SEED);v=x[rng.integers(0,len(x),(10000,len(x)))].mean(1)
    return {'mean':float(x.mean()),'ci95':[float(q) for q in np.quantile(v,[.025,.975])],'n':int(len(x))}

def fit_ml(rows,key,dual,method):
    def feat(r):
        a=r[key];return np.column_stack(a) if dual else a[1]
    # Equal per-session sample cap, deterministic uniform indexing; no held-out data.
    X=[];Y=[]
    for r in rows:
        ix=np.linspace(0,len(r['target'])-1,min(2500,len(r['target'])),dtype=int)
        X.append(feat(r)[ix]);Y.append(r['target'][ix])
    x=np.vstack(X);y=np.concatenate(Y)
    if method=='ridge':m=make_pipeline(StandardScaler(),Ridge(alpha=10.))
    else:m=HistGradientBoostingRegressor(max_iter=120,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=10,learning_rate=.1,early_stopping=False,random_state=SEED)
    m.fit(x,y)
    return lambda r:m.predict(feat(r))

def main():
    OUT.mkdir(exist_ok=True,parents=True)
    with ARCHIVE.open('rb') as f:
        assert hashlib.file_digest(f,'md5').hexdigest()==MD5,'archive mismatch'
    with ARCHIVE.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    rows=[];exclusions=[]
    with ZipFile(ARCHIVE) as z:
        names=sorted(n for n in z.namelist() if re.search(r'P\d+_(Retest|Test_1)_6_min_walking_test\.h5$',n))
        for name in names:
            try:r=load_trial(z,name);rows.append(r);print(name,len(r['target']),flush=True)
            except (ValueError,KeyError) as e:exclusions.append({'name':name,'reason':str(e)})
    ids=sorted({r['subject'] for r in rows});dev_ids=ids[::2];test_ids=ids[1::2]
    assert len(ids)==25 and len(rows)==50 and not exclusions,(ids,exclusions)
    dev=[r for r in rows if r['subject'] in dev_ids];test=[r for r in rows if r['subject'] in test_ids]
    # Fixed and adaptive fusion tuned separately on development people only.
    scores=[float(subject_metric(dev,lambda r,i=i:r['physics'][:,i]).mean()) for i in range(len(TUNES))]
    fidx=min((i for i,(_,k) in enumerate(TUNES) if k==0),key=lambda i:scores[i])
    aidx=min((i for i,(_,k) in enumerate(TUNES) if k>0),key=lambda i:scores[i])
    predictors={'mean':lambda r:np.full(len(r['target']),np.mean([z['target'].mean() for z in dev])),
                'physics_fixed':lambda r:r['physics'][:,fidx],'physics_adaptive':lambda r:r['physics'][:,aidx],
                'oracle_mount_fixed':lambda r:r['oracle'][:,0],'oracle_mount_adaptive':lambda r:r['oracle'][:,1]}
    for key in ['raw','canonical']:
        for dual in [False,True]:
            for method in ('ridge','boosting'):
                name=f'{key}_{"dual" if dual else "shank"}_{method}'
                predictors[name]=fit_ml(dev,key,dual,method);print('fitted',name,flush=True)
    # Hybrid residual correction: use selected physics estimator plus both
    # calibrated causal histories. Train residual using development people only.
    def hybrid_features(r):
        return np.column_stack([*r['canonical'],r['physics'][:,aidx]])
    x=[];e=[]
    for r in dev:
        ix=np.linspace(0,len(r['target'])-1,min(2500,len(r['target'])),dtype=int)
        x.append(hybrid_features(r)[ix]);e.append((r['target']-r['physics'][:,aidx])[ix])
    hm=HistGradientBoostingRegressor(max_iter=120,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=10,learning_rate=.1,early_stopping=False,random_state=SEED).fit(np.vstack(x),np.concatenate(e))
    predictors['hybrid_residual']=lambda r:r['physics'][:,aidx]+hm.predict(hybrid_features(r))
    print('fitted hybrid residual',flush=True)
    metrics=[];example=[]
    # Predictions only from fixed trained models; report all prespecified candidates.
    for key,pred in predictors.items():
        for group,rs in [('development',dev),('heldout',test)]:
            for r in rs:
                p=pred(r);y=r['target'];metrics.append({'method':key,'split':group,'subject':r['subject'],'session':r['session'],'n':len(y),'mse':float(np.mean((y-p)**2)),'mae':float(np.mean(np.abs(y-p))),'rmse':rmse(y,p),'bias':float(np.mean(p-y))})
                if group=='heldout' and r['subject']==test_ids[0] and r['session']=='test':
                    for j in range(min(900,len(y))):example.append({'method':key,'time_s':float(r['time'][j]),'reference_deg':float(y[j]),'prediction_deg':float(p[j])})
    df=pd.DataFrame(metrics)
    def person_rmse(q):
        return q.groupby('subject').apply(lambda z:np.sqrt(np.average(z.mse,weights=z.n)),include_groups=False)
    held=df[df.split=='heldout'];summary={key:ci(person_rmse(held[held.method==key]).to_numpy()) for key in predictors}
    contrasts={}
    for key in ['raw','canonical']:
        for method in ['ridge','boosting']:
            aa=person_rmse(held[held.method==f'{key}_shank_{method}']);bb=person_rmse(held[held.method==f'{key}_dual_{method}']);contrasts[f'{key}_{method}_shank_minus_dual']=ci((aa-bb).to_numpy())
    contrasts['fixed_minus_adaptive']=ci((person_rmse(held[held.method=='physics_fixed'])-person_rmse(held[held.method=='physics_adaptive'])).to_numpy())
    dg=pd.DataFrame([{'subject':r['subject'],'session':r['session'],'split':'development' if r['subject'] in dev_ids else 'heldout',**z} for r in rows for z in r['diag']])
    dg.to_csv(OUT/'tuk_signal_diagnostics.csv',index=False)
    df.to_csv(OUT/'tuk_metrics.csv',index=False);pd.DataFrame(example).to_csv(OUT/'tuk_example.csv',index=False)
    report={'archive_md5':MD5,'archive_sha256':sha,'recordings':len(rows),'source_samples':sum(r['n_source'] for r in rows),
            'timestamp_repairs':{r['name']:r['repaired_timestamp_intervals'] for r in rows if r['repaired_timestamp_intervals']},
            'evaluation_samples':int(sum(len(r['target']) for r in rows)),'heldout_evaluation_samples':int(sum(len(r['target']) for r in test)),
            'development_people':dev_ids,'heldout_people':test_ids,'exclusions':exclusions,
            'fusion_grid':[{'tau_s':t,'norm_reliability_k':k,'dev_participant_rmse':s} for (t,k),s in zip(TUNES,scores)],
            'fixed_selected':TUNES[fidx],'adaptive_selected':TUNES[aidx],'heldout_participant_rmse':summary,'paired_rmse_improvements':contrasts,
            'signal_diagnostics_means':dg.groupby('segment')[['gyro_norm_corr','gyro_vector_rmse_rad_s','static_gyro_norm_rad_s','functional_axis_energy_fraction','mount_z_dot_canonical_z']].mean().to_dict(orient='index'),
            'interpretation':'New independent healthy six-minute walking cohort; errors for sagittal projected optical angle, not original paper corrected, no clinical validation. Optical-derived mount calibrations designated oracle.'}
    (OUT/'tuk_accuracy.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)

if __name__=='__main__':main()

"""Participant-held-out index-shift/wrong-pair stress test; no clinical claims."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.stats import pearsonr
from bone_calibration import marker_frames, body_angular_velocity
from timing_check import smooth_derivative

ROOT=Path(__file__).resolve().parents[2]
STUDY=ROOT/'clinical_study'
CAP=40
SHIFTS=(-20,-10,0,10,20)
TOL=2
SEED=20261228


def scores(a,b):
    """Lag >0 pairs reference[t] with gyro[t+lag]; same reference support."""
    if len(a)!=len(b) or len(a)<=2*CAP+40:
        raise ValueError('Insufficient equal-length traces')
    v=np.lib.stride_tricks.sliding_window_view(a,len(a)-2*CAP).copy()
    y=b[CAP:-CAP].copy()
    v-=v.mean(axis=1,keepdims=True)
    y-=y.mean()
    den=np.sqrt(np.sum(v*v,axis=1)*np.sum(y*y))
    corr=np.divide(v@y,den,out=np.full(len(den),-np.inf),where=den>0)
    if not np.isfinite(corr).any():
        raise ValueError('Constant timing trace')
    i=max(range(len(corr)),key=lambda j:(corr[j],-abs(j-CAP),-(j-CAP)))
    other=np.abs(np.arange(len(corr))-i)>5
    peak=float(corr[i])
    gap=float(peak-np.max(corr[other]))
    return i-CAP,peak,gap


def evaluate(gyro,ref,shift):
    n=min(len(gyro),len(ref));m=max(abs(s) for s in SHIFTS)
    gyro=gyro[:n];ref=ref[:n]
    a=np.linalg.norm(gyro[m-shift:n-m-shift],axis=1)
    b=ref[m:n-m]
    lag,peak,gap=scores(a,b)
    dlag,dpeak,_=scores(smooth_derivative(a),smooth_derivative(b))
    return dict(lag=lag,peak=peak,gap=gap,derivative_lag=dlag,derivative_peak=dpeak,
                agreement=abs(lag-dlag),boundary=abs(lag)==CAP or abs(dlag)==CAP,
                index_error=abs(lag-shift))


def collect():
    expected=pd.read_csv(STUDY/'results/positive_control_trials.csv').set_index('trial')
    archive=json.loads((STUDY/'results/multisensor_download.json').read_text())
    z=ROOT/'data/multisensor'/archive['file']
    if not z.exists():
        raise FileNotFoundError('Acquire the original control archive first')
    with z.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=archive['sha256']:
            raise ValueError('Control archive checksum changed')
    data={}
    for file in sorted((ROOT/'data/multisensor').rglob('*_qtm_walk.mat')):
        if file.stem not in expected.index:
            continue
        if file.stem in data:
            raise ValueError('Duplicate trial')
        d=loadmat(file,simplify_cells=True)
        d=next(v for k,v in d.items() if not k.startswith('_'))
        arr=d['data'];names=list(d['markerName'])
        imu=pd.read_csv(file.with_name(file.name.replace('_qtm_walk.mat','_imu_walk.csv')))
        frame=imu['frame'].to_numpy()
        assert int(d['freq'])==100 and len(imu)==len(arr)
        assert np.array_equal(frame,np.arange(int(d['other']['frame_init']),int(d['other']['frame_end'])+1))
        markers={key:arr[:,3*names.index(name):3*names.index(name)+3]
                 for key,name in [('O1','top_right'),('O2','top_left'),('O3','top_imu')]}
        w=body_angular_velocity(marker_frames(markers),100)
        g=imu[['gyro x','gyro y','gyro z']].to_numpy()[1:-1]*np.pi/180
        assert np.isfinite(w).all() and np.isfinite(g).all()
        ref=np.linalg.norm(w,axis=1)
        corr=float(pearsonr(ref,np.linalg.norm(g,axis=1)).statistic)
        r=expected.loc[file.stem]
        assert len(w)==r.samples and abs(corr-r.norm_correlation_zero_lag)<1e-10
        data[file.stem]=(int(r.subject),int(r.day),g,ref)
    assert set(data)==set(expected.index) and len(data)==491
    return data,archive['sha256']


def decisions(df,threshold):
    if threshold is None:
        return np.zeros(len(df),dtype=bool)
    c,g,a=threshold
    return (df.peak.to_numpy()>=c)&(df.gap.to_numpy()>=g)&(df.agreement.to_numpy()<=a)&(~df.boundary.to_numpy())


def rates(df,accepted,wrong):
    d=df.copy();d['accepted']=accepted
    d['good']=accepted & (d.index_error.to_numpy()<=TOL)
    d['unsafe']=accepted & (d.index_error.to_numpy()>TOL)
    cols=['accepted'] if wrong else ['accepted','good','unsafe']
    q=d.groupby('subject')[cols].mean()
    out={k:float(v) for k,v in q.mean().items()}
    if not wrong:
        out['conditional_accuracy_ratio']=out['good']/out['accepted'] if out['accepted'] else None
    return out


def tune(df):
    good=df[df.condition!='wrong'];wrong=df[df.condition=='wrong']
    # Convert repeated perturbations to equal-participant-weighted rates.
    def weights(d):
        counts=d.groupby('subject').subject.transform('size').to_numpy()
        return 1/(counts*d.subject.nunique())
    wg,ww=weights(good),weights(wrong)
    ok=good.index_error.to_numpy()<=TOL
    best=None;bestkey=(-1.,)
    for t in itertools.product([.5,.65,.75,.85,.9,.95],[0,.01,.03,.05,.1,.15],[1,2,5,10]):
        accept=decisions(good,t);wrong_accept=decisions(wrong,t)
        good_rate=float(np.sum(wg*accept*ok));unsafe=float(np.sum(wg*accept*~ok))
        fp=float(np.sum(ww*wrong_accept))
        if unsafe>.05 or fp>.10:
            continue
        key=(good_rate,-fp,-unsafe,t[0],t[1],-t[2])
        if key>bestkey:
            bestkey=key;best=t
    return best


def run():
    data,sha=collect()
    ids=sorted({v[0] for v in data.values()});dev=ids[::2];test=ids[1::2]
    assert len(dev)==13 and len(test)==12
    rows=[];groups={}
    for trial,(person,day,g,ref) in sorted(data.items()):
        groups.setdefault((person,day),[]).append(trial)
        seed=int.from_bytes(hashlib.sha256((str(SEED)+trial).encode()).digest()[:8],'big')
        rng=np.random.default_rng(seed)
        noisy=1.2*(g+rng.normal(0,.15*np.sqrt(np.mean(np.sum(g*g,axis=1))),size=g.shape))
        for condition,gyro in [('clean',g),('noisy',noisy)]:
            for shift in SHIFTS:
                rows.append(dict(subject=person,day=day,trial=trial,
                                 condition=condition,shift_ticks=shift,**evaluate(gyro,ref,shift)))
    skipped=0
    for (p,d),trials in groups.items():
        if len(trials)<2:
            skipped+=len(trials);continue
        for i,t in enumerate(trials):
            partner=trials[(i+1)%len(trials)]
            rows.append(dict(subject=p,day=d,trial=t,condition='wrong',shift_ticks=0,
                             **evaluate(data[t][2],data[partner][3],0)))
    df=pd.DataFrame(rows);df['split']=np.where(df.subject.isin(dev),'development','heldout')
    threshold=tune(df[df.split=='development'])
    df['gate_accept']=decisions(df,threshold)
    summary={}
    for split in ['development','heldout']:
        part=df[df.split==split];summary[split]={}
        for condition in ['clean','noisy','wrong']:
            z=part[part.condition==condition]
            summary[split][condition]=dict(rows=len(z),participants=int(z.subject.nunique()),
                 baseline=rates(z,np.ones(len(z),bool),condition=='wrong'),
                 gate=rates(z,z.gate_accept.to_numpy(),condition=='wrong'))
    report={"evidence_class":"synthetic index shifts and wrong-trial pairing on independently recorded real signals",
            "archive_sha256":sha,"trials":len(data),"development_ids":dev,"heldout_ids":test,
            "fixed_lag_limit_ms":CAP*10,"shift_increments_ms":[v*10 for v in SHIFTS],
            "index_error_tolerance_ms":TOL*10,"seed":SEED,"wrong_skipped":skipped,
            "chosen_threshold":None if threshold is None else dict(min_norm_peak=threshold[0],
                min_peak_separation=threshold[1],max_method_disagreement_ms=threshold[2]*10),
            "summary":summary,"limitations":"Known added index shift, not independently established physical lag. Repeated perturbations and negative controls are clustered by participant. Gate is exploratory and not a validated error/coverage guarantee."}
    return report,df


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'build/reference_stress')
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    report,df=run()
    (a.output/'reference_stress.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    df.to_csv(a.output/'reference_stress_trials.csv',index=False)
    print(json.dumps(report,indent=2,allow_nan=False))

"""Participant-independent raw-IMU benchmark; protocol and outputs are auditable."""
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GroupKFold
from sklearn.ensemble import HistGradientBoostingRegressor
from data_io import features,STUDY
SEED=20261216
TARGETS=['flexion_deg','net_torque_Nm_kg']

def cap_indices(groups,limit=3000):
    return np.concatenate([ix[np.linspace(0,len(ix)-1,min(limit,len(ix)),dtype=int)] for g in np.unique(groups) if len(ix:=np.flatnonzero(groups==g))])

def ridge_fit(x,y,g):
    scores={a:[] for a in [.1,10.,1000.]}
    for train,val in GroupKFold(n_splits=3).split(x,y,g):
        assert set(g[train]).isdisjoint(set(g[val]))
        for a in scores:
            m=make_pipeline(StandardScaler(),Ridge(alpha=a)).fit(x[train],y[train]);e=m.predict(x[val])-y[val]
            scores[a].extend([np.mean(e[g[val]==s]**2) for s in np.unique(g[val])])
    a=min(scores,key=lambda z:np.mean(scores[z]));m=make_pipeline(StandardScaler(),Ridge(alpha=a)).fit(x,y)
    return m,a

def fit_predict(x,y,g,xt,method):
    ix=cap_indices(g);xx=x[ix];yy=y[ix];gg=g[ix]
    if method=='mean':return np.full(len(xt),yy.mean()),{'alpha':None},None
    if method=='ridge':m,alpha=ridge_fit(xx,yy,gg)
    elif method=='boosting':
        m=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=10,learning_rate=.1,early_stopping=False,random_state=SEED).fit(xx,yy);alpha=None
    else:raise ValueError(method)
    return m.predict(xt),{'alpha':alpha,'training_samples':len(ix)},m

def metrics(y,p):
    e=p-y;den=np.sum((y-y.mean())**2)
    return {'rmse':float(np.sqrt(np.mean(e**2))),'mae':float(np.mean(np.abs(e))),'r2':float(1-np.sum(e**2)/den) if den else None,'samples':len(y)}

def bootstrap(a):
    a=np.array(a,float);r=np.random.default_rng(SEED);v=np.mean(a[r.integers(0,len(a),size=(10000,len(a)))],axis=1)
    return {'mean':float(a.mean()),'ci_low':float(np.quantile(v,.025)),'ci_high':float(np.quantile(v,.975)),'unit':'participant','n':len(a)}

def run():
    rows=[];tuning=[];predrows=[];model_export={}
    x,y,g,c,t,task=features();xr,*_=features(rotate=True)
    for subject in range(1,11):
        test=g==subject;train=~test;assert set(g[test]).isdisjoint(set(g[train]))
        for method in ['mean','ridge','boosting']:
            for j,target in enumerate(TARGETS):
                pp,meta,m=fit_predict(x[train],y[train,j],g[train],x[test],method)
                rows.append({'experiment':'primary','subject':subject,'method':method,'target':target,'rate':50,'config':'all',**metrics(y[test,j],pp)})
                tuning.append({'experiment':'primary','subject':subject,'target':target,'method':method,**meta})
                predrows.append(pd.DataFrame({'subject':subject,'cycle':c[test],'time':t[test],'task':task[test],'target':target,'method':method,'reference':y[test,j],'prediction':pp}))
                if m is not None:
                    shift=m.predict(xr[test]);rows.append({'experiment':'rotation15deg','subject':subject,'method':method,'target':target,'rate':50,'config':'all',**metrics(y[test,j],shift)})
                if method=='ridge' and subject==10:
                    scaler=m[0];reg=m[1];model_export[target]={'mean':scaler.mean_.tolist(),'scale':scaler.scale_.tolist(),'coefficient':reg.coef_.tolist(),'intercept':float(reg.intercept_),'alpha':meta['alpha'],'training_subjects':list(range(1,10)),'test_subject':10}
        # Same unseen-person boundary under a predeclared movement-family shift.
        shift_train=train & (task!='Stairs_Ambulation');shift_test=test & (task=='Stairs_Ambulation')
        if not shift_test.any():raise ValueError('No stairs test observations')
        for method in ['ridge','boosting']:
            for j,target in enumerate(TARGETS):
                pp,meta,_=fit_predict(x[shift_train],y[shift_train,j],g[shift_train],x[shift_test],method)
                rows.append({'experiment':'unseen_stairs','subject':subject,'method':method,'target':target,'rate':50,'config':'all',**metrics(y[shift_test,j],pp)})
        print('outer fold',subject,'complete',flush=True)
    pd.concat(predrows).to_parquet(STUDY/'results/primary_predictions.parquet',index=False)
    # Fixed model capacity, sensing grid, nested participant tuning.
    for rate in [25,50,100]:
        for config in ['acc','gyro','all']:
            xx,yy,gg,*_=features(rate,config)
            for subject in range(1,11):
                train=gg!=subject;test=~train
                for j,target in enumerate(TARGETS):
                    if rate==50 and config=='all':
                        r=next(r for r in rows if r['experiment']=='primary' and r['method']=='ridge' and r['subject']==subject and r['target']==target)
                        rows.append({**r,'experiment':'grid'});continue
                    pp,meta,_=fit_predict(xx[train],yy[train,j],gg[train],xx[test],'ridge')
                    rows.append({'experiment':'grid','subject':subject,'method':'ridge','target':target,'rate':rate,'config':config,**metrics(yy[test,j],pp)})
                    tuning.append({'experiment':'grid','subject':subject,'target':target,'rate':rate,'config':config,**meta})
            print('grid',rate,config,'complete',flush=True)
    df=pd.DataFrame(rows);df.to_csv(STUDY/'results/participant_metrics.csv',index=False)
    (STUDY/'results/tuning.json').write_text(json.dumps(tuning,indent=2)+'\n')
    (STUDY/'results/ridge_export.json').write_text(json.dumps(model_export,indent=2)+'\n')
    summary=[]
    for (exp,method,target,rate,conf),group in df.groupby(['experiment','method','target','rate','config']):
        summary.append({'experiment':exp,'method':method,'target':target,'rate':int(rate),'config':conf,**bootstrap(group.rmse)})
    differences=[]
    for target in TARGETS:
        q=df[(df.experiment=='primary')&(df.target==target)].pivot(index='subject',columns='method',values='rmse')
        differences.append({'contrast':'boosting_minus_ridge','target':target,**bootstrap(q.boosting-q.ridge)})
    (STUDY/'results/benchmark_summary.json').write_text(json.dumps({'summary':summary,'paired_differences':differences,'seed':SEED},indent=2)+'\n')
    # Participant-level conformal; no calibration/test points used for model selection.
    uncertainty=[]
    tr=g<=5;ca=(g>=6)&(g<=9);te=g==10
    for j,target in enumerate(TARGETS):
        _,meta,m=fit_predict(x[tr],y[tr,j],g[tr],x[ca],'ridge')
        pred=m.predict(x[ca]);err=np.abs(pred-y[ca,j]);scores=[float(err[g[ca]==s].max()) for s in range(6,10)]
        rank=int(np.ceil((len(scores)+1)*(1-.2)));assert rank==4
        q=sorted(scores)[rank-1]
        for name,xx in [('unperturbed',x),('rotation15deg',xr)]:
            pp=m.predict(xx[te]);covered=np.abs(pp-y[te,j])<=q
            uncertainty.append({'target':target,'condition':name,'alpha':meta['alpha'],'calibration_subjects':[6,7,8,9],'train_subjects':[1,2,3,4,5],'test_subject':10,'calibration_max_scores':scores,'nominal':.8,'half_width':q,'pointwise_coverage':float(covered.mean()),'simultaneous_participant_covered':bool(covered.all()),'test_samples':len(pp),'rmse':metrics(y[te,j],pp)['rmse']})
    (STUDY/'results/uncertainty.json').write_text(json.dumps(uncertainty,indent=2)+'\n')
    print('BENCHMARK COMPLETE',flush=True)
if __name__=='__main__':run()

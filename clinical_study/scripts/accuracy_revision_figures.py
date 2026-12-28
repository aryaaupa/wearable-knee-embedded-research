"""Reproduce figures and participant-level secondary summaries from saved outputs."""
from pathlib import Path
import json,shutil
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from dual_imu_accuracy import ROOT,OUT,ci

D=ROOT/'clinical_study/accuracy_revision';F=D/'figures';F.mkdir(parents=True,exist_ok=True)
q=pd.read_csv(OUT/'original_source_audit.csv');d=pd.read_csv(OUT/'tuk_metrics.csv');a=json.loads((OUT/'tuk_accuracy.json').read_text());dg=pd.read_csv(OUT/'tuk_signal_diagnostics.csv');ex=pd.read_csv(OUT/'tuk_example.csv')
held=d[d.split=='heldout']
p=held.groupby(['method','subject']).apply(lambda z:np.sqrt(np.average(z.mse,weights=z.n)),include_groups=False).unstack(0)
secondary={'original_source_audit':{'unique_raw_IK_matches':int(q.raw_matches.sum()),'cycles':len(q),'overlap_pairs':int(q.overlap_native_equal_fraction.count()),'overlapping_native_imu_samples':int(q.overlap_samples.sum()),'all_six_channel_overlap_exact':bool((q.overlap_native_equal_fraction==1).all()),'marker_trials':int(q.marker_ik_corr.count()),'marker_missing':int(q.marker_ik_corr.isna().sum()),'participant_mean_correlations':q.groupby('subject')[['marker_ik_corr','marker_imu_corr','ik_imu_corr']].mean().mean().to_dict()},
    'hybrid_comparisons':{},'session_mean_RMSE':held.groupby(['method','session']).rmse.mean().unstack().to_dict(orient='index'),
    'hybrid_worst_participant':float(p.hybrid_residual.max()),'hybrid_best_participant':float(p.hybrid_residual.min())}
for k in ['raw_shank_boosting','canonical_shank_boosting','canonical_dual_boosting','physics_fixed','physics_adaptive']:
    v=p[k]-p.hybrid_residual;secondary['hybrid_comparisons'][k]={**ci(v.to_numpy()),'people_improved':int((v>0).sum())}
(D/'secondary_summary.json').write_text(json.dumps(secondary,indent=2)+'\n')
for f in ['original_source_audit.csv','tuk_metrics.csv','tuk_signal_diagnostics.csv','tuk_accuracy.json']:
    shutil.copyfile(OUT/f,D/f)
p.to_csv(D/'tuk_heldout_participant_rmse.csv')
# Keep a single illustrative trace, derived from one preselected held-out person,
# not raw inertial or optical pose records.
ex=ex[ex.time_s<ex.time_s.min()+10].copy();ex.to_csv(D/'tuk_example_trace.csv',index=False)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelsize':10,'figure.dpi':160,'pdf.fonttype':42})
navy='#17395c';teal='#008a83';gray='#8b94a0';red='#b84a43'
def save(fig,n):
    fig.savefig(F/(n+'.png'),dpi=300,bbox_inches='tight',facecolor='white');fig.savefig(F/(n+'.pdf'),bbox_inches='tight',facecolor='white');plt.close(fig)
# Figure 1: audit, participant-level. Optical-source and raw agreement separately.
fig,ax=plt.subplots(1,2,figsize=(7.1,3.3),gridspec_kw={'width_ratios':[1.25,1]})
z=q.groupby('subject')[['marker_ik_corr','marker_imu_corr','ik_imu_corr']].mean()
for k,lab,col,mark in [('marker_ik_corr','Optical markers vs IK',teal,'o'),('marker_imu_corr','Optical markers vs gyro',red,'s')]:
 ax[0].plot(z.index,z[k],marker=mark,color=col,ls='none',label=lab,ms=5)
ax[0].axhline(0,color=gray,lw=.8);ax[0].set(xlabel='Original participant',ylabel='Angular-speed correlation',ylim=(-.55,1.08),xticks=range(1,11));ax[0].legend(fontsize=8,loc='lower left',frameon=False)
for i,(seg,lab) in enumerate([('RightUpperLeg','Thigh'),('RightLowerLeg','Shank')]):
 qq=dg[dg.segment==seg].groupby('subject').gyro_norm_corr.mean()
 ax[1].scatter(np.full(len(qq),i)+np.linspace(-.1,.1,len(qq)),qq,s=15,color=teal,alpha=.65)
 ax[1].plot([i-.2,i+.2],[qq.mean()]*2,color=navy,lw=2)
ax[1].set(xticks=[0,1],xticklabels=['Thigh','Shank'],ylim=(-.55,1.08),ylabel='Gyro vs optical-cluster speed');ax[1].axhline(0,color=gray,lw=.8)
ax[0].set_title('A  Original source audit',loc='left',fontweight='bold');ax[1].set_title('B  Independent cohort',loc='left',fontweight='bold')
fig.tight_layout();save(fig,'reference_audit')
# Figure 2 comparison
order=[('raw_shank_ridge','Shank, ridge'),('raw_dual_ridge','Dual, ridge'),('canonical_dual_ridge','Calibrated dual, ridge'),('raw_shank_boosting','Shank, boosting'),('raw_dual_boosting','Dual, boosting'),('canonical_dual_boosting','Calibrated dual, boosting'),('physics_fixed','Dual fusion, fixed gain'),('physics_adaptive','Dual fusion, adaptive gain'),('hybrid_residual','Hybrid residual')]
fig,ax=plt.subplots(figsize=(7.2,4.4))
for i,(key,name) in enumerate(order):
 v=a['heldout_participant_rmse'][key];mu=v['mean'];lo,hi=v['ci95'];color=teal if key=='hybrid_residual' else navy
 ax.errorbar(mu,i,xerr=[[mu-lo],[hi-mu]],fmt='o',color=color,capsize=3,ms=6)
 ax.text(hi+.13,i,f'{mu:.2f}°',va='center',fontsize=9,color=color)
ax.set(yticks=np.arange(len(order)),yticklabels=[n for _,n in order],xlabel='Participant-average RMSE (degrees)',xlim=(0,15));ax.invert_yaxis();ax.grid(axis='x',alpha=.16);fig.tight_layout();save(fig,'heldout_models')
# Figure 3 trace and paired participant errors
fig,ax=plt.subplots(2,1,figsize=(7.1,5.3),gridspec_kw={'height_ratios':[1,1.1]})
v=ex[ex.method=='hybrid_residual'];ax[0].plot(v.time_s-v.time_s.min(),v.reference_deg,color=navy,label='Optical reference',lw=1.5)
for key,lab,col in [('raw_shank_boosting','Shank boosting',gray),('hybrid_residual','Hybrid residual',teal)]:
 v=ex[ex.method==key];ax[0].plot(v.time_s-v.time_s.min(),v.prediction_deg,color=col,label=lab,lw=1.1)
ax[0].set(xlabel='Time after evaluation start (s)',ylabel='Projected flexion (°)',title='A  First 10 s of prespecified held-out P02 test session');ax[0].legend(loc='upper right',fontsize=8,frameon=False,ncol=3)
for j,s in enumerate(p.index):
 x=p.loc[s,'raw_shank_boosting'];y=p.loc[s,'hybrid_residual'];ax[1].plot([0,1],[x,y],color=gray,alpha=.65,lw=1);ax[1].scatter([0,1],[x,y],c=[gray,teal],s=22)
ax[1].set(xlim=(-.27,1.27),xticks=[0,1],xticklabels=['Shank boosting','Hybrid residual'],ylabel='Participant RMSE (°)',title='B  Paired errors across 12 held-out participants')
fig.tight_layout(h_pad=1.6);save(fig,'trace_and_pairs')
# Figure 4 repeated session results for two main dual models.
fig,ax=plt.subplots(1,2,figsize=(7.1,3.4),sharex=True,sharey=True)
for i,(k,l) in enumerate([('canonical_dual_ridge','Calibrated dual ridge'),('hybrid_residual','Hybrid residual')]):
 zz=held[held.method==k].pivot(index='subject',columns='session',values='rmse')
 ax[i].plot([0,13],[0,13],ls='--',color=gray,lw=1)
 ax[i].scatter(zz.test,zz.retest,color=teal if i else navy,s=28)
 for s in zz.index:
  if max(zz.loc[s])>8:ax[i].annotate(f'P{s:02}',(zz.loc[s,'test'],zz.loc[s,'retest']),xytext=(4,3),textcoords='offset points',fontsize=8)
 ax[i].set(title=l,xlabel='Test session RMSE (°)',xlim=(0,13),ylim=(0,13))
ax[0].set_ylabel('Retest session RMSE (°)');fig.tight_layout();save(fig,'test_retest')
print(json.dumps(secondary,indent=2))

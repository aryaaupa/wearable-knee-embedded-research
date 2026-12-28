"""Make revision figures and descriptive participant bootstrap from executed receipts."""
from pathlib import Path
import json
import hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'clinical_study'
N=D/'nbt_revision'
F=N/'figures'; F.mkdir(exist_ok=True)
RESULTS=ROOT/'build/reference_stress'
A=json.loads((RESULTS/'reference_stress.json').read_text())
raw=pd.read_csv(RESULTS/'reference_stress_trials.csv')
assert len(raw)==5401 and set(raw.query('split=="heldout"').subject)==set(A['heldout_ids'])
T=json.loads((D/'results/timing_report.json').read_text())
rng=np.random.default_rng(20261228)
records=[]
for (split,condition,person),q in raw.groupby(['split','condition','subject']):
    accepted=q.gate_accept.to_numpy(bool)
    eligible=q.index_error.to_numpy()<=2
    records.append(dict(split=split,condition=condition,subject=int(person),n=len(q),
        accepted=float(accepted.mean()),accepted_correct=float((accepted&eligible).mean()) if condition!='wrong' else None,
        accepted_index_error=float((accepted&~eligible).mean()) if condition!='wrong' else None,
        baseline_index_correct=float(eligible.mean()) if condition!='wrong' else None))
out=pd.DataFrame(records)
out.to_csv(N/'reference_stress_participants.csv',index=False)
A['participant_bootstrap_descriptive']={}
for condition in ['clean','noisy','wrong']:
    q=out[(out['split']=='heldout') & (out['condition']==condition)]
    vals=q.accepted.to_numpy();ix=rng.integers(0,len(vals),(10000,len(vals)))
    A['participant_bootstrap_descriptive'][condition]={'mean_acceptance':float(vals.mean()),'interval_95':np.quantile(vals[ix].mean(1),[.025,.975]).tolist()}
# Post-hoc comparator added after the primary stress experiment, with the
# same development-only selection constraints and candidate correlation grid.
def peak_rates(d, threshold):
    g=d[d.condition!='wrong'].copy();w=d[d.condition=='wrong'].copy()
    g['accept']=g.peak>=threshold;g['good']=g.accept&(g.index_error<=2)
    g['unsafe']=g.accept&(g.index_error>2);w['accept']=w.peak>=threshold
    a,b=g.groupby('subject')[['good','unsafe']].mean().mean()
    c=w.groupby('subject').accept.mean().mean()
    return float(a),float(b),float(c)
dev=raw[raw.split=='development'];test=raw[raw.split=='heldout']
options=[]
for c in [.5,.65,.75,.85,.9,.95]:
    good,unsafe,wrong=peak_rates(dev,c)
    if unsafe<=.05 and wrong<=.1:
        options.append((good,-wrong,-unsafe,c))
peak_threshold=max(options)[3] if options else None
A['posthoc_peak_only_ablation']={'selected_development_threshold':peak_threshold,
 'decision_differences_all_cases':int((raw.gate_accept != (raw.peak>=peak_threshold)).sum()) if peak_threshold is not None else int(raw.gate_accept.sum()),
 'heldout':{}}
for condition in ['clean','noisy','wrong']:
    q=test[test.condition==condition].copy()
    q['accept']=q.peak>=peak_threshold if peak_threshold is not None else False
    A['posthoc_peak_only_ablation']['heldout'][condition]={'participant_mean_acceptance':float(q.groupby('subject').accept.mean().mean())}
A['source_trial_table_sha256']=hashlib.sha256((RESULTS/'reference_stress_trials.csv').read_bytes()).hexdigest()
(N/'reference_stress.json').write_text(json.dumps(A,indent=2,allow_nan=False)+'\n')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.labelsize':9,'xtick.labelsize':8,'ytick.labelsize':8,'pdf.fonttype':42,
                     'svg.fonttype':'none','figure.dpi':140})
blue='#176D91'; orange='#C16437'; gray='#58636C'; green='#197A64'
def save(fig,name):
    for ext in ['pdf','png','svg']:
        fig.savefig(F/f'{name}.{ext}',dpi=350,bbox_inches='tight',pad_inches=.12)
    plt.close(fig)
def label(ax,s):ax.text(-.15,1.1,s,transform=ax.transAxes,fontweight='bold',fontsize=12,va='top')
# Timing evidence: observed vs permutation, explicitly paired subject medians, RMSE differences.
fig=plt.figure(figsize=(8.4,5.2),layout='constrained');gs=fig.add_gridspec(2,2,width_ratios=[1.13,1]);axes=[fig.add_subplot(gs[0,0]),fig.add_subplot(gs[:,1]),fig.add_subplot(gs[1,0])]
ax=axes[0];label(ax,'a')
for i,(name,s) in enumerate([('Variable range',T['within_subject_speed_repeatability']),('Fixed within-person',T['fixed_within_person_search_range_sensitivity']['repeatability'])]):
    obs=s['observed_mean_pairwise_abs_shift_difference_ms'];mean=s['permutation_mean_ms'];lo,hi=s['permutation_95_percent_range_ms']
    ax.scatter(obs,i,color=blue,zorder=3,s=32);ax.errorbar(mean,i,xerr=[[mean-lo],[hi-mean]],fmt='s',color=gray,capsize=3,ms=5)
ax.set_yticks([0,1],['Variable range','Fixed within-person']);ax.invert_yaxis();ax.set_xlabel('Within-speed shift difference (ms)');ax.set_xlim(0,185);ax.grid(axis='x',alpha=.2)
ax.legend(handles=[Line2D([0],[0],marker='o',color=blue,label='Observed',ls=''),Line2D([0],[0],marker='s',color=gray,label='Permutation',ls='')],loc='center right',frameon=False,fontsize=7)
ax=axes[1];label(ax,'b');q=T['method_comparison']
for i,r in enumerate(q):
    a,b=r['norm_median_ms'],r['derivative_median_ms']
    ax.plot([a,b],[i,i],color='#AAB3B9',lw=1)
    ax.scatter(a,i,color=blue,s=17,zorder=3);ax.scatter(b,i,color=orange,s=17,marker='D',zorder=3)
ax.axvline(0,color=gray,lw=.8,ls=':');ax.set_yticks(range(10),[f'P{i:02d}' for i in range(1,11)]);ax.invert_yaxis();ax.set_xlabel('Median lag estimate (ms)')
ax.legend(handles=[Line2D([0],[0],marker='o',color=blue,label='Norm',ls=''),Line2D([0],[0],marker='D',color=orange,label='Derivative',ls='')],loc='lower left',frameon=False,fontsize=7)
ax=axes[2];label(ax,'c');ax.axvline(0,color=gray,lw=1,ls='--')
R=T['matched_support_ridge_evaluation']
for j,key in enumerate(['training_only_shift','reference_calibrated_shift']):
    dif=np.array([a[key]['uncorrected']['rmse_deg']-a[key]['corrected']['rmse_deg'] for a in R['folds']])
    ax.scatter(dif,np.ones(10)*j+np.linspace(-.11,.11,10),s=13,alpha=.65,color=blue)
    s=R['summary'][key];m=s['mean_paired_improvement_deg'];lo,hi=s['descriptive_participant_bootstrap_95_percent_interval_deg']
    ax.errorbar(m,j,xerr=[[m-lo],[hi-m]],fmt='D',color='black',ms=5,capsize=4)
ax.set_yticks([0,1],['Training only','Reference-assisted']);ax.invert_yaxis();ax.set_xlabel('Paired RMSE improvement (deg)');ax.grid(axis='x',alpha=.2)
save(fig,'timing_and_calibration')
# Gate: compare participant-normalized outcomes and wrong-pair acceptance.
fig,axes=plt.subplots(1,2,figsize=(8.8,4.0),gridspec_kw={'width_ratios':[1.15,1]},layout='constrained')
ax=axes[0];label(ax,'a')
conds=['clean','noisy','wrong'];labels=['Clean shift','Noisy shift','Wrong pair']
for j,c in enumerate(conds):
    s=A['summary']['heldout'][c]
    if c!='wrong':
        categories=[s['gate']['good'],s['gate']['unsafe'],1-s['gate']['accepted']]
    else:categories=[0,s['gate']['accepted'],1-s['gate']['accepted']]
    left=0
    for v,color in zip(categories,[green,orange,'#DCE3E7']):
        ax.barh(j,v*100,left=left*100,color=color,height=.56);left+=v
    a=s['gate']['accepted']*100
    ax.text(99,j,f'{a:.1f}% accepted',ha='right',va='center',fontsize=8,color='#26323A')
ax.set_yticks(range(3),labels);ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xlabel('Participant-mean outcome (%)')
ax.legend(handles=[plt.Rectangle((0,0),1,1,color=green,label='Accepted in tolerance'),plt.Rectangle((0,0),1,1,color=orange,label='Accepted error / wrong pair'),plt.Rectangle((0,0),1,1,color='#DCE3E7',label='Abstained')],loc='lower left',bbox_to_anchor=(0,-.40),frameon=False,ncol=1,fontsize=7)
ax=axes[1];label(ax,'b')
for j,c in enumerate(conds):
    q=out[(out['split']=='heldout')&(out['condition']==c)]
    x=q.accepted.to_numpy()*100
    ax.scatter(x,np.ones(len(x))*j+np.linspace(-.12,.12,len(x)),s=15,color=blue,alpha=.65)
    s=A['participant_bootstrap_descriptive'][c];m=s['mean_acceptance']*100;lo,hi=np.array(s['interval_95'])*100
    ax.errorbar(m,j,xerr=[[m-lo],[hi-m]],fmt='D',color='black',ms=5,capsize=3)
ax.set_yticks(range(3),labels);ax.invert_yaxis();ax.set_xlim(-3,105);ax.set_xlabel('Held-out participant acceptance (%)');ax.grid(axis='x',alpha=.2)
save(fig,'reference_gate_stress')
print(json.dumps(A['participant_bootstrap_descriptive'],indent=2))

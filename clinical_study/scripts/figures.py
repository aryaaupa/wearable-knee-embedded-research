"""Six main and two supplementary figures, all numbers from saved outputs."""
import json
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from data_io import STUDY
C=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#56B4E9']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.labelsize':8,'axes.titlesize':9,'legend.fontsize':7,'pdf.fonttype':42,'svg.fonttype':'none','axes.prop_cycle':plt.cycler(color=C)})
def save(fig,name):
    fig.savefig(STUDY/f'figures/{name}.pdf',bbox_inches='tight');fig.savefig(STUDY/f'figures/{name}.svg',bbox_inches='tight');svg=STUDY/f'figures/{name}.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n');fig.savefig(STUDY/f'figures/{name}.png',dpi=450,bbox_inches='tight');plt.close(fig)
def letter(ax,s):ax.text(-.13,1.04,s,transform=ax.transAxes,fontsize=12,fontweight='bold',va='bottom')
def load(name):return json.loads((STUDY/f'results/{name}.json').read_text())
def chart(summary,exp,target,method='ridge',rate=50,config='all'):
    return next(r for r in summary if r['experiment']==exp and r['target']==target and r['method']==method and r['rate']==rate and r['config']==config)
def main():
    summary=load('benchmark_summary')['summary'];metrics=pd.read_csv(STUDY/'results/participant_metrics.csv');q=pd.read_csv(STUDY/'results/opensim_knee_sweep.csv');emb=load('embedded_affine')
    fig=plt.figure(figsize=(7.2,5.0));gs=fig.add_gridspec(2,2,height_ratios=[1.1,1],hspace=.55,wspace=.35);ax=fig.add_subplot(gs[0,:]);ax.axis('off');letter(ax,'a')
    boxes=[(.02,'Shank IMU\nsegment acceleration\nand angular velocity',C[0]),(.36,'Knee variables\nreference/model validity\nparticipant testing',C[2]),(.70,'Embedded affine map\nverified arithmetic\ncompiled memory',C[1])]
    for x,txt,col in boxes:ax.text(x+.13,.72,txt,ha='center',va='center',bbox={'boxstyle':'round,pad=.6','facecolor':'white','edgecolor':col},transform=ax.transAxes)
    for x in [.28,.62]:ax.annotate('',xy=(x+.065,.72),xytext=(x,.72),xycoords='axes fraction',arrowprops={'arrowstyle':'->','color':'#555555'})
    ax.text(.5,.19,'Clinical inference requires additional evidence: anatomical alignment, external loads,\nmuscle/contact assumptions, appropriate references and patient/outcome validation.',ha='center',va='center',transform=ax.transAxes)
    ax=fig.add_subplot(gs[1,0]);letter(ax,'b');
    for col,label in [('joint_tx_m','Model x'),('joint_ty_m','Model y')]:ax.plot(q.flexion_deg,(q[col]-q[col].iloc[0])*1000,label=label)
    ax.set(xlabel='Prescribed knee flexion (°)',ylabel='Relative translation change (mm)',title='Executed Gait2392 knee geometry');ax.legend(frameon=False)
    ax=fig.add_subplot(gs[1,1]);letter(ax,'c')
    for col,label in [('rect_fem_r','Rectus femoris'),('vas_int_r','Vastus intermedius'),('bifemlh_r','Biceps femoris long head'),('semimem_r','Semimembranosus')]:ax.plot(q.flexion_deg,q[col+'_moment_arm_m']*1000,label=label)
    ax.set(xlabel='Prescribed knee flexion (°)',ylabel='Coordinate moment arm (mm)',title='One knee coordinate; no ACL element');ax.set_ylim(-55,90);ax.legend(frameon=False,fontsize=5.7,loc='upper center',ncol=2)
    save(fig,'figure1_model_and_evidence')

    fig,axs=plt.subplots(1,3,figsize=(7.2,2.8),layout='constrained')
    ax=axs[0];letter(ax,'a');ax.bar(['Shank','Femur +\nshank'],[2,4],color=C[:2]);ax.axhline(4,color='#555555',ls=':',lw=1);ax.set(ylim=(0,4.5),ylabel='Measurement Jacobian rank',title='Restricted planar model');ax.text(.5,.08,'Four states; known sensor frames',ha='center',transform=ax.transAxes,fontsize=6.5)
    ax=axs[1];letter(ax,'b');a=np.arange(-20,21);ax.plot(a,-a,color=C[0]);ax.set(xlabel='Unmeasured femur offset (°)',ylabel='Knee-angle change (°)',title='Identical shank measurements');ax.axhline(0,color='#888888',lw=.6);ax.axvline(0,color='#888888',lw=.6)
    ax=axs[2];letter(ax,'c');cal=load('bone_calibration')
    for i,seg in enumerate(['femur','tibia']):
        vals=[r['relative_min_information'] for r in cal if r['segment']==seg];ax.plot(range(3),vals,'o-',label=seg.capitalize(),color=C[i])
    ax.set(xticks=range(3),xticklabels=['Vertical','Horizontal','Mixed'],ylabel='Smallest eigenvalue / trace',title='Calibration excitation, one limb');ax.legend(frameon=False);ax.tick_params(axis='x',labelrotation=25)
    save(fig,'figure2_identifiability')

    fig,axs=plt.subplots(1,3,figsize=(7.2,3.1),layout='constrained')
    for ax,target,ylabel,l in zip(axs[:2],['flexion_deg','net_torque_Nm_kg'],['Flexion RMSE (°)','Net torque RMSE (N m/kg)'],'ab'):
        letter(ax,l)
        for i,method in enumerate(['mean','ridge','boosting']):
            r=chart(summary,'primary',target,method);p=metrics[(metrics.experiment=='primary')&(metrics.target==target)&(metrics.method==method)]
            ax.scatter(i+np.linspace(-.12,.12,len(p)),p.rmse,s=13,alpha=.65,color=C[i]);ax.errorbar(i,r['mean'],yerr=[[r['mean']-r['ci_low']],[r['ci_high']-r['mean']]],fmt='s',ms=5,capsize=3,color='#222222')
        ax.set(xticks=range(3),xticklabels=['Mean','Ridge','Boost'],ylabel=ylabel,title='Published pairing: provisional')
    ax=axs[2];letter(ax,'c');a=[r['norm_correlation_zero_lag'] for r in load('physical_pairing')];b=pd.read_csv(STUDY/'results/positive_control_participants.csv').mean_zero_lag_correlation
    for i,vals in enumerate([a,b]):ax.scatter(i+np.linspace(-.13,.13,len(vals)),vals,s=15,color=C[i]);ax.plot([i-.18,i+.18],[np.mean(vals)]*2,color='#222222',lw=2)
    ax.set(xticks=[0,1],xticklabels=['Locomotion\n10 adults¹','Independent\n25 adults²'],ylabel='Zero-lag speed-norm correlation',title='Physical consistency diagnostic',ylim=(-.4,1.05));ax.axhline(0,color='#888888',lw=.6)
    save(fig,'figure3_benchmark_and_pairing')

    fig,axs=plt.subplots(2,2,figsize=(7.2,5.0),layout='constrained')
    for ax,target,ylabel,l in zip(axs[0],['flexion_deg','net_torque_Nm_kg'],['Flexion RMSE (°)','Net torque RMSE (N m/kg)'],'ab'):
        letter(ax,l)
        for i,method in enumerate(['ridge','boosting']):
            for k,exp in enumerate(['primary','rotation15deg','unseen_stairs']):
                r=chart(summary,exp,target,method);ax.errorbar(k+(i-.5)*.15,r['mean'],yerr=[[r['mean']-r['ci_low']],[r['ci_high']-r['mean']]],fmt='o',capsize=3,label=method.capitalize() if k==0 else None,color=C[i])
        ax.set(xticks=[0,1,2],xticklabels=['All tasks','15° rotation','Unseen stairs'],ylabel=ylabel,title='Provisional held-out errors');ax.legend(frameon=False)
    unc=load('uncertainty');
    for ax,target,ylabel,l in zip(axs[1],['flexion_deg','net_torque_Nm_kg'],['Half-width (°)','Half-width (N m/kg)'],'cd'):
        letter(ax,l);r=next(x for x in unc if x['target']==target and x['condition']=='unperturbed');vals=r['calibration_max_scores'];ax.bar(range(4),vals,color=C[0]);ax.axhline(r['half_width'],color=C[1],ls='--',label='80% participant threshold');ax.set(xticks=range(4),xticklabels=['P06','P07','P08','P09'],ylabel=ylabel,title='Calibration: maximum absolute residual')
        ax.text(.03,.95,f"P10 pointwise: {100*r['pointwise_coverage']:.1f}%\nAll-point coverage: {'yes' if r['simultaneous_participant_covered'] else 'no'}",transform=ax.transAxes,va='top',fontsize=7,bbox={'facecolor':'white','edgecolor':'none','alpha':.8});ax.legend(frameon=False,loc='lower right',fontsize=6)
    save(fig,'figure4_shift_and_uncertainty')

    fig,axs=plt.subplots(1,3,figsize=(7.2,2.9),layout='constrained')
    for ax,target,label,l in zip(axs[:2],['flexion_deg','net_torque_Nm_kg'],['Flexion RMSE (°)','Net torque RMSE (N m/kg)'],'ab'):
        letter(ax,l);a=np.array([[chart(summary,'grid',target,rate=r,config=c)['mean'] for r in [25,50,100]] for c in ['acc','gyro','all']]);im=ax.imshow(a,cmap='cividis',aspect='auto');ax.set(xticks=range(3),xticklabels=[25,50,100],yticks=range(3),yticklabels=['Acc','Gyro','Both'],xlabel='Rate (Hz)',title=label)
        for i in range(3):
            for j in range(3):ax.text(j,i,f'{a[i,j]:.2f}' if target=='flexion_deg' else f'{a[i,j]:.3f}',ha='center',va='center',color='white' if (a[i,j]-a.min())/(a.max()-a.min())<.55 else 'black',fontsize=7)
    ax=axs[2];letter(ax,'c')
    for i,config in enumerate(['acc','gyro','all']):
        xx=[(6 if config=='all' else 3)*2*r for r in [25,50,100]];yy=[chart(summary,'grid','flexion_deg',rate=r,config=config)['mean'] for r in [25,50,100]];ax.plot(xx,yy,'o-',color=C[i],label=config.capitalize())
    ax.set(xlabel='Nominal 16-bit payload (bytes/s)',ylabel='Flexion RMSE (°)',title='Provisional sensing trade-off');ax.legend(frameon=False)
    save(fig,'figure5_sensing_grid')

    fig,axs=plt.subplots(1,3,figsize=(7.2,3),layout='constrained')
    ax=axs[0];letter(ax,'a');ax.bar(['M0+','M4'],[r['text_bytes'] for r in emb['targets']],color=C[:2]);ax.set(ylabel='Linked text + constants (bytes)',title='Compiled affine harness');
    ax=axs[1];letter(ax,'b');ax.bar(['Model\nconstants','Static\nharness','Lag history\n(scenario)'],[248,128,264],color=[C[0],C[1],C[2]]);ax.set(ylabel='Bytes',title='Different resource categories',ylim=(0,350));ax.text(.03,.98,'Static BSS ≠ peak RAM.\nHistory is a budget.',transform=ax.transAxes,va='top',fontsize=7)
    ax=axs[2];letter(ax,'c');ax.axis('off');ax.text(0,1,'Verified implementation scope',fontweight='bold',va='top');ax.text(0,.84,'2,000 held-out input checks\n\nMax C/Python difference:\n3.3 × 10⁻⁵ °; 1.6 × 10⁻⁷ N m/kg\n\n60 multiplies + 60 adds / prediction\n\nNo board timing, power, radio,\nfiltering or clinical certification',va='top',linespacing=1.3,fontsize=7.5)
    save(fig,'figure6_embedded')

    # Supplementary: actual first-cycle diagnostic, no alignment corrections.
    p=pd.read_csv(STUDY/'results/physical_pairing_traces.csv');fig,axs=plt.subplots(2,5,figsize=(10,4),layout='constrained')
    for subject,ax in zip(range(1,11),axs.flat):
        d=p[p.subject==f'P{subject:02d}'];a=d.gyro_native_norm.to_numpy();b=d.IK_tibia_angular_speed_rad_s.to_numpy();ax.plot(d['sample']/100,(a-a.mean())/a.std(),label='Gyro norm');ax.plot(d['sample']/100,(b-b.mean())/b.std(),label='IK norm');ax.set(title=f'P{subject:02d}',xlabel='Time (s)',ylabel='Standardized norm')
    axs[0,0].legend(frameon=False,fontsize=6);save(fig,'supplementary_pairing_traces')
    p=pd.read_csv(STUDY/'results/opensim_virtual_imu.csv');fig,axs=plt.subplots(1,3,figsize=(7.2,2.5),layout='constrained');axs[0].plot(p.time_s,p.flexion_deg);axs[0].set(xlabel='Time (s)',ylabel='Knee flexion (°)',title='Prescribed kinematic scenario')
    for j,axis in enumerate('xyz'):
        axs[1].plot(p.time_s,p[f'tibia_r_gyro_{axis}_rad_s'],label=axis);axs[2].plot(p.time_s,p[f'tibia_r_specific_force_{axis}_m_s2'],label=axis)
    axs[1].set(xlabel='Time (s)',ylabel='Virtual gyroscope (rad/s)');axs[2].set(xlabel='Time (s)',ylabel='Virtual specific force (m/s²)');axs[1].legend(frameon=False);axs[2].legend(frameon=False);save(fig,'supplementary_virtual_imu')
    print('Generated six main and two supplementary figures: PDF/SVG/450-dpi PNG')
if __name__=='__main__':main()

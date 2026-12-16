import json
import pandas as pd
from data_io import STUDY
p=STUDY/'manuscript/supplementary.md';s=p.read_text().split('<!-- GENERATED_TABLES -->')[0]+'<!-- GENERATED_TABLES -->\n\n'
d=pd.read_csv(STUDY/'results/participant_metrics.csv');d=d[d.experiment=='primary']
for target,title in [('flexion_deg','Flexion RMSE (degrees)'),('net_torque_Nm_kg','Net generalized torque RMSE (N m/kg)')]:
    v=d[d.target==target].pivot(index='subject',columns='method',values='rmse')[['mean','ridge','boosting']]
    v.columns=['Training mean','Ridge','Boosting'];v.index=[f'P{i:02d}' for i in v.index];v.index.name='Participant'
    s+='### Supplementary Table 1: '+title+'\n\n'+v.round(3).to_markdown()+'\n\n'
a=json.loads((STUDY/'results/physical_pairing.json').read_text());s+='### Supplementary Table 2: fixed-cycle physical diagnostic\n\n'+pd.DataFrame([{'Participant':r['subject'],'Zero-lag norm correlation':r['norm_correlation_zero_lag']} for r in a]).round(4).to_markdown(index=False)+'\n\n'
a=json.loads((STUDY/'results/bone_calibration.json').read_text());s+='### Supplementary Table 3: calibration excitation\n\n'+pd.DataFrame([{'Calibration':r['calibration_trial'],'Segment':r['segment'],'N active':r['active_samples'],'min / trace':r['relative_min_information'],'Condition number':r['condition_number']} for r in a]).round(4).to_markdown(index=False)+'\n\n'
a=json.loads((STUDY/'results/positive_control_summary.json').read_text());s+='### Supplementary Table 4: all independent-control exclusions\n\n'+pd.DataFrame(a['excluded_trials']).to_markdown(index=False)+'\n\n'
s+='All 444 primary cycles passed numerical inclusion. The eight control exclusions used unequal array lengths, not correlation or prediction error. Source archive contained 499 matching walking marker files, although the original publication describes 500 trials. No missing file was synthesized.\n';p.write_text(s)

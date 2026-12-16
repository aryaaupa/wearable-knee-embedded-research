"""Legal public Figshare acquisition for an independent sensor/marker check."""
import json,sys,zipfile
from pathlib import Path
from acquire import ROOT,STUDY,get
meta=json.loads((STUDY/'literature/figshare_14727231.json').read_text());f=meta['files'][0];r=get(('multisensor',f))
p=ROOT/'data/multisensor'/f['name']
with zipfile.ZipFile(p) as z:
    names=z.namelist();(STUDY/'results/multisensor_archive_inventory.json').write_text(json.dumps(names,indent=2)+'\n')
    # Extract only walking MAT marker trajectories and MCU IMU CSVs.
    for n in names:
        if not n.startswith('__') and ('_qtm_walk.mat' in n or '_imu_walk.csv' in n):z.extract(n,p.parent)
(STUDY/'results/multisensor_download.json').write_text(json.dumps(r,indent=2)+'\n')
print('Archive verified and walking files extracted',len(names))

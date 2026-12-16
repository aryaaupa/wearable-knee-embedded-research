"""Strict reader for the published v5-MAT MCOS table layout and paired cycles.
The MCOS schema is dataset-specific; unknown layouts raise, rather than guessing.
"""
from io import BytesIO
from pathlib import Path
import hashlib, json, re
import numpy as np
from scipy.io import loadmat
from scipy.io.matlab._mio5 import MatFile5Reader
from scipy.signal import resample_poly
ROOT=Path(__file__).resolve().parents[2]
STUDY=ROOT/'clinical_study'
AXES=['AccX','AccY','AccZ','GyroX','GyroY','GyroZ']

def workspace_tables(data):
    b=data['__function_workspace__'].tobytes()
    if b[:8]!=b'\x00\x01IM\x00\x00\x00\x00':raise ValueError('Unsupported MCOS header')
    r=MatFile5Reader(BytesIO(b[8:]),byte_order='<',struct_as_record=False,squeeze_me=True)
    r.initialize_read();h,_=r.read_var_header();obj=r.read_var_array(h).MCOS[0]
    if obj['s2']!=b'FileWrapper__':raise ValueError('Unknown file wrapper')
    return obj['arr']

def read_table(ref,pool):
    obj=ref[0]
    if obj['s1']!=b'MCOS' or obj['s2']!=b'table':raise ValueError('Not a table')
    descriptor=obj['arr'].ravel()
    if len(descriptor)!=6 or descriptor[2]!=1 or descriptor[3]!=1:raise ValueError('Not a scalar table')
    idx=int(descriptor[4]);offset=2+7*(idx-1)
    cols=pool[offset];names=pool[offset+5];nrows=int(pool[offset+2]);ncols=int(pool[offset+4])
    if len(cols)!=ncols or len(names)!=ncols:raise ValueError('MCOS columns inconsistent')
    if not all(isinstance(n,str) for n in names):raise ValueError('Invalid table names')
    arr=np.column_stack([np.atleast_1d(c) for c in cols])
    if arr.shape!=(nrows,ncols):raise ValueError('MCOS rows inconsistent')
    return {name:arr[:,j] for j,name in enumerate(names)}

def cycles(node,path=()):
    if isinstance(node,dict):
        if 'RightLeg_IMU' in node:yield path,node
        else:
            for k,v in node.items():yield from cycles(v,path+(k,))
    elif isinstance(node,list):
        for i,v in enumerate(node):yield from cycles(v,path+(str(i),))

def prepare():
    dest=ROOT/'data/processed';dest.mkdir(parents=True,exist_ok=True)
    inventory=[];exclusions=[];counts=[];people=[]
    all_x=[];all_y=[];all_sid=[];all_cid=[];all_t=[];all_task=[];cid=0
    for s in range(1,11):
        subject=f'P{s:02d}';file=ROOT/f'data/locomotion/{subject}/{subject}.mat'
        data=loadmat(file,simplify_cells=True);pool=workspace_tables(data);p=data[subject]
        info=p['Participant_Information'];mass=float(re.search(r'[\d.]+',str(info['Weight']))[0])
        people.append({'subject':subject,**info,'mass_kg':mass})
        n0=0;n1=0;seen=set()
        for path,cycle in cycles(p['RightFoot_GaitCycle_Data']):
            n0+=1;name='/'.join(path)
            try:
                ik=read_table(cycle['IK'],pool);id_=read_table(cycle['ID'],pool)
                if not np.allclose(ik['time'],id_['time'],atol=1e-8):raise ValueError('IK/ID times mismatch')
                x=np.column_stack([cycle['RightLeg_IMU'][a] for a in AXES]).astype(float)
                tt=ik['time']-ik['time'][0];n=len(tt)
                if n<40:raise ValueError('Cycle shorter than 0.4 s')
                if abs(len(x)/20-n)>1:raise ValueError('IMU/reference duration mismatch')
                if not np.allclose(np.diff(tt),.01,atol=1e-6):raise ValueError('Reference is not 100 Hz')
                moment_key='knee_r_moment' if 'knee_r_moment' in id_ else 'knee_angle_r_moment'
                y=np.column_stack([-ik['knee_angle_r'],-id_[moment_key]/mass])
                if not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError('Nonfinite data')
                digest=hashlib.sha256(x.tobytes()).hexdigest()
                if digest in seen:raise ValueError('Exact duplicate IMU cycle')
                seen.add(digest)
                xx=resample_poly(x,up=1,down=20,axis=0);n=min(len(xx),n)
                x100=xx[:n];y100=y[:n];tt=tt[:n]
                inventory.append({'subject':subject,'cycle':cid,'path':name,'n_imu':len(x),'n_reference':len(y),'n_paired_100hz':n,'imu_sha256':digest})
                all_x.append(x100);all_y.append(y100);all_sid.extend([s]*n);all_cid.extend([cid]*n);all_t.extend(tt);all_task.extend([path[0]]*n)
                cid+=1;n1+=1
            except (ValueError,KeyError,IndexError) as e:exclusions.append({'subject':subject,'path':name,'reason':str(e)})
        counts.append({'subject':subject,'available_cycles':n0,'included_cycles':n1});print(subject,n1,'/',n0,flush=True)
    np.savez_compressed(dest/'locomotion_100hz.npz',x=np.vstack(all_x),y=np.vstack(all_y),subject=np.array(all_sid),cycle=np.array(all_cid),time=np.array(all_t),task=np.array(all_task))
    for name,rows in [('cycle_inventory',inventory),('exclusions',exclusions),('participant_counts',counts),('participant_metadata',people)]:
        (STUDY/f'results/{name}.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('prepared',cid,'cycles',sum(len(x) for x in all_x),'100-Hz pairs')

def features(rate=50,config='all',rotate=False):
    d=np.load(ROOT/'data/processed/locomotion_100hz.npz');outs=[]
    columns={'acc':[0,1,2],'gyro':[3,4,5],'all':list(range(6))}[config]
    lag=np.rint(np.array([0,.05,.1,.15,.2])*rate).astype(int)
    angle=np.deg2rad(15);R=np.array([[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]])
    for cid in np.unique(d['cycle']):
        ix=np.flatnonzero(d['cycle']==cid);x=d['x'][ix].copy();y=d['y'][ix];t=d['time'][ix]
        if rotate:x[:,:3]=x[:,:3]@R.T;x[:,3:]=x[:,3:]@R.T
        x=resample_poly(x,rate,100,axis=0) if rate!=100 else x
        tt=np.arange(len(x))/rate
        keep=np.flatnonzero((tt>=.2)&(tt<=t[-1]-.1))
        xx=np.column_stack([x[keep-l][:,columns] for l in lag])
        yy=np.column_stack([np.interp(tt[keep],t,y[:,j]) for j in range(2)])
        if len(keep):outs.append((xx,yy,np.full(len(keep),d['subject'][ix[0]]),np.full(len(keep),cid),tt[keep],np.full(len(keep),d['task'][ix[0]])))
    return tuple(np.concatenate([o[j] for o in outs],axis=0) for j in range(6))
if __name__=='__main__':prepare()

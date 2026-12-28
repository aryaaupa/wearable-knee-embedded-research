"""Compact C affine kernel for prespecified calibrated dual-IMU ridge comparator."""
import ctypes,json,subprocess
from zipfile import ZipFile
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from dual_imu_accuracy import ROOT,OUT,ARCHIVE,load_trial,rmse

def main():
    report=json.loads((OUT/'tuk_accuracy.json').read_text())
    dev_ids=report['development_people'];test_ids=report['heldout_people'];rows=[]
    with ZipFile(ARCHIVE) as z:
        for n in sorted(z.namelist()):
            if n.endswith('.h5'):rows.append(load_trial(z,n,include_physics=False))
    x=[];y=[];xs=[];ys=[];ss=[]
    for r in rows:
        features=np.column_stack(r['canonical'])
        if r['subject'] in dev_ids:
            ix=np.linspace(0,len(r['target'])-1,min(2500,len(r['target'])),dtype=int)
            x.append(features[ix]);y.append(r['target'][ix])
        else:
            xs.append(features);ys.append(r['target']);ss.append(np.full(len(features),r['subject']))
    x=np.vstack(x);y=np.concatenate(y);xs=np.vstack(xs);ys=np.concatenate(ys);ss=np.concatenate(ss)
    pipe=make_pipeline(StandardScaler(),Ridge(alpha=10.)).fit(x,y)
    z=pipe.predict(xs)
    actual=np.mean([rmse(ys[ss==s],z[ss==s]) for s in test_ids])
    assert abs(actual-report['heldout_participant_rmse']['canonical_dual_ridge']['mean'])<1e-7
    sc,rg=pipe[0],pipe[1];coef=rg.coef_/sc.scale_;intercept=float(rg.intercept_-np.dot(coef,sc.mean_))
    out=ROOT/'clinical_study/accuracy_revision/embedded';out.mkdir(parents=True,exist_ok=True)
    fmt=lambda x:format(float(x),'.9e')+'f'
    c='''/* Generated from the development-only TUK dual-IMU ridge comparator. */
#include <stddef.h>
static const float w[72] = {
'''+',\n'.join(', '.join(map(fmt,coef[i:i+6])) for i in range(0,72,6))+'''
};
float dual_knee_deg(const float x[72]) {
    float y = '''+fmt(intercept)+''';
    for (size_t i=0;i<72;++i) y += w[i]*x[i];
    return y;
}
'''
    (out/'dual_ridge.c').write_text(c)
    (out/'dual_ridge.h').write_text('#pragma once\nfloat dual_knee_deg(const float x[72]);\n')
    lib=OUT/'dual_ridge.so'
    subprocess.run(['gcc','-O2','-std=c11','-fPIC','-shared',str(out/'dual_ridge.c'),'-o',str(lib)],check=True)
    f=ctypes.CDLL(str(lib)).dual_knee_deg;f.argtypes=[np.ctypeslib.ndpointer(dtype=np.float32,ndim=1,flags='C_CONTIGUOUS')];f.restype=ctypes.c_float
    ix=np.linspace(0,len(xs)-1,4096,dtype=int);xx=xs[ix].astype(np.float32);p=np.asarray([f(a) for a in xx]);err=p-z[ix]
    result={'features':72,'parameters':73,'coefficient_bytes_float32':292,'host_test_inputs':4096,
            'max_abs_C_vs_Python_deg':float(np.abs(err).max()),'rmse_C_vs_Python_deg':float(np.sqrt(np.mean(err**2))),
            'heldout_participant_mean_RMSE_deg':float(actual),'training_people':dev_ids,'heldout_people':test_ids,
            'feature_order':'thigh then shank; for each, lag 0,3,6,12,18,24 ticks; accel XYZ (m/s²), gyro XYZ (rad/s) in static-gravity/PCA calibrated frames',
            'limitations':'C affine map only; calibration, buffering, sampling, physical board execution and hybrid tree model are not included in this kernel.'}
    assert result['max_abs_C_vs_Python_deg']<1e-3,result
    (out/'dual_ridge_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()

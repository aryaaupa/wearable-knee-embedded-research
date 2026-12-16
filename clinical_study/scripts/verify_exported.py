"""Data-free CI: shipped artifact hashes and C arithmetic, not clinical validity."""
import ctypes,hashlib,json,subprocess,tempfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'clinical_study'
def main():
    manifest=json.loads((D/'results/artifact_sha256.json').read_text())
    for name,expected in manifest.items():
        actual=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
        if actual!=expected:raise ValueError('Artifact differs from executed manifest: '+name)
    models=json.loads((D/'results/ridge_export.json').read_text());rng=np.random.default_rng(20261216)
    first=next(iter(models.values()));x=np.asarray(first['mean'])+rng.uniform(-3,3,size=(2048,30))*np.asarray(first['scale'])
    expected=np.column_stack([((x-np.asarray(v['mean']))/np.asarray(v['scale']))@np.asarray(v['coefficient'])+v['intercept'] for v in models.values()])
    with tempfile.TemporaryDirectory(prefix='knee-ci-') as tmp:
        lib=Path(tmp)/'libaffine.so';subprocess.run(['gcc','-std=c11','-O2','-Wall','-Wextra','-Werror','-shared','-fPIC',str(D/'embedded/knee_affine.c'),'-o',str(lib)],check=True)
        fn=ctypes.CDLL(str(lib)).knee_affine_predict;fn.argtypes=[np.ctypeslib.ndpointer(dtype=np.float32,ndim=1,flags='C_CONTIGUOUS'),np.ctypeslib.ndpointer(dtype=np.float32,ndim=1,flags='C_CONTIGUOUS')];out=[]
        for row in x:
            a=np.empty(2,dtype=np.float32);fn(row.astype(np.float32),a);out.append(a)
    err=np.max(np.abs(np.array(out)-expected),axis=0);assert np.all(err<1e-3),err
    print(json.dumps({'hashes_verified':len(manifest),'synthetic_arithmetic_inputs':len(x),'max_C_vs_standardized_float64_error':err.tolist(),'clinical_validity_checked':False,'board_execution':False},indent=2))
if __name__=='__main__':main()

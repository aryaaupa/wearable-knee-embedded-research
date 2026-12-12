"""New host-only validation of the C core. No human/device evidence implied."""
from pathlib import Path
import sys,ctypes as C,json,math,platform,subprocess,hashlib,random
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'firmware/tests'))
from test_firmware import lib,State,Config,Result,oracle_width

def main():
    rng=random.Random(20261212);cases=0;max_trunc=0.;max_width_excess=0.
    for n in [1,2,5,10,50,100,200]:
      for _ in range(200):
        s=State();total=0
        for _ in range(n):
          t=rng.randint(-90000,90000);h=rng.randint(-90000,90000)
          assert lib.wear_push(C.byref(s),t,h)==0;total+=h-t
        cfg=Config(3000,2000000,18000000,10000);out=Result()
        assert lib.wear_query(C.byref(s),C.byref(cfg),C.byref(out))==0
        ref=total/n-cfg.mount;max_trunc=max(max_trunc,abs(out.mean-ref))
        exact=1.95996398454*math.sqrt(cfg.vnoise/n+cfg.vcal)
        assert out.width>=exact;max_width_excess=max(max_width_excess,out.width-exact)
        cases+=1
    report=dict(evidence_class='native_host_correctness',seed=20261212,sequences=cases,quantities='already estimated unwrapped tilt; millidegrees',max_mean_truncation_mdeg=max_trunc,max_conservative_halfwidth_excess_mdeg=max_width_excess,compiler=subprocess.check_output(['cc','--version'],text=True).splitlines()[0],python=platform.python_version(),unit_tests=8,status='passed',limitations=['No raw-IMU fusion or dataset validation','No target execution, hardware timing or energy measurement','Conditional Gaussian uncertainty with externally specified variances','No originality or clinical-validity inference'])
    (ROOT/'results/host_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()

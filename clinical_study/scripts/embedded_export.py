"""Export P10-held-out ridge and verify C float32 against Python float64.
This exports the fitted lag-feature affine map, not an acquisition/fusion stack.
"""
import ctypes,hashlib,json,subprocess
from pathlib import Path
import numpy as np
from data_io import ROOT,STUDY,features

def main():
    model=json.loads((STUDY/'results/ridge_export.json').read_text());dest=STUDY/'embedded';dest.mkdir(exist_ok=True)
    co=[];bi=[]
    for v in model.values():
        w=np.array(v['coefficient'])/np.array(v['scale']);b=v['intercept']-w@np.array(v['mean']);co.append(w);bi.append(b)
    co=np.array(co);bi=np.array(bi)
    def literal(v):return f'{v:.9e}f'
    weights=',\n'.join('  {'+', '.join(literal(z) for z in row)+'}' for row in co)
    source='''/* Generated from ridge_export.json. Train P01-P09; held-out P10.
 * Input: 30 lag features in dataset-native units at 50 Hz, order [lag, 6 axes].
 * Output: flexion deg; flexion-positive net torque N m/kg.
 * Offline filters/segmentation and clinical validity are not implemented here.
 */
#include <stddef.h>
const float knee_weights[2][30] = {\n'''+weights+'\n};\nconst float knee_intercept[2] = {'+', '.join(literal(z) for z in bi)+'''};
void knee_affine_predict(const float x[30], float y[2]) {
    for (size_t k=0;k<2;k++) {
        float sum=knee_intercept[k];
        for (size_t j=0;j<30;j++) sum += knee_weights[k][j]*x[j];
        y[k]=sum;
    }
}
'''
    c=dest/'knee_affine.c';c.write_text(source)
    (dest/'knee_affine.h').write_text('#ifndef KNEE_AFFINE_H\n#define KNEE_AFFINE_H\nvoid knee_affine_predict(const float x[30], float y[2]);\n#endif\n')
    build=ROOT/'build/clinical';build.mkdir(parents=True,exist_ok=True)
    lib=build/'libknee.so';cmd=['gcc','-std=c11','-O2','-Wall','-Wextra','-Werror','-pedantic','-shared','-fPIC',str(c),'-o',str(lib)];subprocess.run(cmd,check=True)
    fn=ctypes.CDLL(str(lib)).knee_affine_predict
    fn.argtypes=[np.ctypeslib.ndpointer(dtype=np.float32,ndim=1,flags='C_CONTIGUOUS'),np.ctypeslib.ndpointer(dtype=np.float32,ndim=1,flags='C_CONTIGUOUS')]
    x,y,g,*_=features();xx=x[g==10];xx=xx[np.linspace(0,len(xx)-1,min(2000,len(xx)),dtype=int)];out=[]
    for row in xx:
        v=np.zeros(2,dtype=np.float32);fn(row.astype(np.float32),v);out.append(v)
    ref=xx@co.T+bi;diff=np.max(np.abs(np.array(out)-ref),axis=0);assert np.all(diff<1e-3),diff
    records=[];prefix=ROOT/'.toolchains/xpack-arm-none-eabi-gcc-14.2.1-1.1/bin/arm-none-eabi-'
    harness=dest/'harness.c';harness.write_text('''#include "knee_affine.h"
static volatile float input_signal[30];
static volatile float result[2];
void _start(void) {
    float x[30],y[2];
    for(unsigned j=0;j<30;j++) x[j]=input_signal[j];
    knee_affine_predict(x,y);
    result[0]=y[0];result[1]=y[1];
    for(;;) {}
}
__attribute__((section(".vectors"),used)) const unsigned vectors[]={0x20008000u,(unsigned)_start};
''')
    for cpu in ['cortex-m0plus','cortex-m4']:
        path=build/cpu;path.mkdir(exist_ok=True);objs=[];commands=[]
        flags=['-std=c11','-Os','-mthumb','-mcpu='+cpu,'-mfloat-abi=soft','-ffreestanding','-fno-builtin','-fstack-usage','-ffunction-sections','-fdata-sections','-Wall','-Wextra','-Werror']
        for src in [c,harness]:
            obj=path/(src.stem+'.o');command=[str(prefix)+'gcc',*flags,'-c',str(src),'-o',str(obj)];subprocess.run(command,check=True);commands.append(command);objs.append(str(obj))
        elf=path/'knee.elf';command=[str(prefix)+'gcc','-mthumb','-mcpu='+cpu,'-mfloat-abi=soft','-nostdlib','-Wl,--gc-sections','-T'+str(ROOT/'firmware/linker.ld'),*objs,'-lgcc','-o',str(elf)];subprocess.run(command,check=True);commands.append(command)
        size=subprocess.check_output([str(prefix)+'size',str(elf)],text=True);text,data,bss,*_=size.splitlines()[-1].split()
        unresolved=subprocess.check_output([str(prefix)+'nm','-u',str(elf)],text=True);assert not unresolved.strip()
        stack={}
        for su in path.glob('*.su'):
            for line in su.read_text().splitlines():
                item=line.split('\t');stack[item[0].split(':')[-1]]={'bytes':int(item[1]),'kind':item[2]}
        records.append({'cpu':cpu,'text_bytes':int(text),'data_bytes':int(data),'bss_bytes':int(bss),'application_stack_frames':stack,'elf_sha256':hashlib.sha256(elf.read_bytes()).hexdigest(),'commands':commands,'evidence_class':'compiler_derived_synthetic_harness','abi':'software floating point'})
    result={'training_subjects':list(range(1,10)),'test_subject':10,'host_check_samples':len(xx),'max_absolute_C_vs_float64_error':diff.tolist(),'tolerance':1e-3,'parameters_float32':62,'parameter_bytes':248,'multiply_operations_per_prediction':60,'add_operations_per_prediction':60,'lag_history_for_streaming_50hz_bytes_analytical':264,'feature_array_bytes':120,'output_array_bytes':8,'targets':records,'limitations':'No on-board execution, timing, energy, acquisition, filters, streaming-history code or calibrated clinical uncertainty. Stack frames are not peak RAM. M4 uses soft float, not M4F hardware.'}
    (STUDY/'results/embedded_affine.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='targets'},indent=2))
if __name__=='__main__':main()

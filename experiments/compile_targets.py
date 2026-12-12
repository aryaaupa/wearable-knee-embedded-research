"""Freestanding cross-compilation with measured object metadata, no cycle guesses."""
from pathlib import Path
import argparse,subprocess,json,hashlib,platform,re,os
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--toolchain',type=Path,required=True);a=p.parse_args()
    prefix=a.toolchain.resolve()/'bin'/'arm-none-eabi-'
    cc=str(prefix)+'gcc';size=str(prefix)+'size';objdump=str(prefix)+'objdump';nm=str(prefix)+'nm'
    version=subprocess.check_output([cc,'--version'],text=True).splitlines()[0]
    if '14.2.1' not in version:raise SystemExit('Expected GCC 14.2.1; record/approve a version change before comparing results.')
    records=[]
    for cpu in ['cortex-m0plus','cortex-m4']:
      for mode in ['mean_only','conditional_interval']:
        out=ROOT/'build'/cpu/mode;out.mkdir(parents=True,exist_ok=True)
        flags=['-std=c11','-Os','-g0','-mthumb','-mcpu='+cpu,'-mfloat-abi=soft','-ffreestanding','-fno-builtin','-ffunction-sections','-fdata-sections','-fstack-usage','-Wall','-Wextra','-Werror','-Ifirmware/include']
        if mode=='mean_only':flags.append('-DMEAN_ONLY')
        objs=[];commands=[]
        for name in ['wearable','harness']:
          obj=out/(name+'.o');cmd=[cc,*flags,'-c',f'firmware/src/{name}.c','-o',str(obj)]
          subprocess.run(cmd,cwd=ROOT,check=True);commands.append(cmd);objs.append(str(obj))
        elf=out/'harness.elf'
        cmd=[cc,'-mthumb','-mcpu='+cpu,'-mfloat-abi=soft','-nostdlib','-Wl,--gc-sections','-Wl,-Map='+str(out/'harness.map'),'-Tfirmware/linker.ld',*objs,'-lgcc','-o',str(elf)]
        subprocess.run(cmd,cwd=ROOT,check=True);commands.append(cmd)
        sz=subprocess.check_output([size,str(elf)],text=True);dis=subprocess.check_output([objdump,'-d',str(elf)],text=True);symbols=subprocess.check_output([nm,'--size-sort','--print-size',str(elf)],text=True)
        undefined=subprocess.check_output([nm,'-u',str(elf)],text=True);assert not undefined.strip(),undefined
        (out/'size.txt').write_text(sz);(out/'disassembly.txt').write_text(dis);(out/'symbols.txt').write_text(symbols)
        text,data,bss,*_=sz.splitlines()[-1].split();stack={}
        for su in out.glob('*.su'):
          for line in su.read_text().splitlines():
            fields=line.split('\t')
            if len(fields)>=3:stack[fields[0].split(':')[-1]]={'bytes':int(fields[1]),'kind':fields[2]}
        record=dict(cpu=cpu,mode=mode,compiler=version,evidence_class='compiler_derived_only',text_bytes=int(text),data_bytes=int(data),bss_bytes=int(bss),flash_section_bytes=int(text)+int(data),static_ram_section_bytes=int(data)+int(bss),application_stack_frames=stack,linked_runtime_helpers_have_no_stack_certificate=True,unresolved_symbols=False,elf_sha256=hashlib.sha256(elf.read_bytes()).hexdigest(),commands=commands)
        records.append(record)
    (ROOT/'results/target_compilation.json').write_text(json.dumps({'host':platform.platform(),'targets':records,'interpretation':'Common 128 KiB flash / 32 KiB SRAM compiler envelope; neither target is board-ready acquisition firmware. Stack frames are per application function, not whole-program peak RAM. No measured/emulated cycles, latency, energy or MCU execution.'},indent=2))
    lines=['# Executed ARM compilation report','',f'Toolchain: {version}. All four freestanding ELF images linked without unresolved symbols. These are compiler-derived resource results, not device measurements.','', '| ISA | Build | Text (bytes) | Data | BSS | Flash sections | Static RAM sections |','|---|---|---|---|---|---|---|']
    for r in records:lines.append(f'| {r["cpu"]} | {r["mode"]} | {r["text_bytes"]} | {r["data_bytes"]} | {r["bss_bytes"]} | {r["flash_section_bytes"]} | {r["static_ram_section_bytes"]} |')
    lines+=['','The conditional-interval implementation includes integer uncertainty arithmetic and an accept/abstain flag. Mean-only uses the same arithmetic mean and calibration offset without the interval. This is a resource ablation, not evidence that the uncertainty rule is novel or clinically useful. Both use software floating-point ABI and integer code; this does not benchmark Cortex-M4F hardware floating-point performance.','', 'A shared linker envelope is used to isolate compiler/ISA differences. The vector table and synthetic workload are not a vendor BSP. Application frame sizes omit compiler-runtime helper frames, interrupts, acquisition, radio, RTOS and fusion; do not call static data or these frames peak system RAM. Instruction listings are included locally, but static instructions are not dynamic cycle counts. Full command lines, source hashes/ELF hashes and frame listings are recorded in results/target_compilation.json.','', 'No source of physical board performance was available. Latency and energy remain unmeasured; no analytical energy values are invented.']
    (ROOT/'reports/TARGET_COMPILATION.md').write_text('\n'.join(lines)+'\n')
    for r in records:print(r['cpu'],r['mode'],'text',r['text_bytes'],'BSS',r['bss_bytes'])
if __name__=='__main__':main()

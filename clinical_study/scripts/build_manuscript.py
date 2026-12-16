"""Build editable LaTeX and DOCX plus PDF; no journal upload or declaration."""
from pathlib import Path
import json,re,subprocess,hashlib
D=Path(__file__).resolve().parents[1];m=D/'manuscript'
base=['--standalone','--resource-path=.:..','--metadata=mainfont:DejaVu Serif']
for name in ['main','supplementary']:
    source=m/(name+'.md');args=base.copy()
    if name=='main':args+=['--citeproc','--bibliography=references.bib','--csl=nature.csl']
    for ext in ['tex','docx']:
        cmd=['pandoc',source.name,*args,'-o',name+'.'+ext];subprocess.run(cmd,cwd=m,check=True,capture_output=True,text=True)
    latex=m/(name+'.tex');s=latex.read_text()
    # Use supplied vector figures in PDF while DOCX retains its PNG illustrations.
    s=re.sub(r'(\{\.\./figures/[^{}]+)\.png\}',r'\1.pdf}',s);s=s.replace('\\begin{document}','\\setlength{\\emergencystretch}{3em}\n\\begin{document}');latex.write_text(s)
    for _ in range(2):
        result=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error',name+'.tex'],cwd=m,capture_output=True,text=True)
        if result.returncode:raise RuntimeError(result.stdout[-6000:])
    print('Built',name,'PDF / LaTeX / DOCX')
s=(m/'main.md').read_text();abstract=s.split('## Abstract\n\n')[1].split('<!-- MAIN_TEXT_START -->')[0];main=s.split('<!-- MAIN_TEXT_START -->')[1].split('<!-- MAIN_TEXT_END -->')[0]
report={'abstract_whitespace_words':len(abstract.split()),'main_whitespace_words':len(main.split()),'abstract_has_citations':bool(re.search(r'\[@',abstract)),'main_display_items':6,'guideline_status':'Checked against official NBT initial submission/content-type requirements retrieved 14 December 2026; this is not editorial approval. Nature CSL is an independently maintained formatting aid, not official production formatting.','artifacts':{str(p.relative_to(D)):hashlib.sha256(p.read_bytes()).hexdigest() for p in m.iterdir() if p.suffix in ['.pdf','.docx','.tex','.bib']}}
assert report['abstract_whitespace_words']<=150 and report['main_whitespace_words']<=3000 and not report['abstract_has_citations']
(D/'results/manuscript_build.json').write_text(json.dumps(report,indent=2)+'\n')

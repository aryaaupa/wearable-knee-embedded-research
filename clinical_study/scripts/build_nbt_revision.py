"""Build new Article-style PDF and editable TeX from Markdown, without old artifacts."""
from pathlib import Path
import hashlib,json,re,subprocess,tempfile,shutil
D=Path(__file__).resolve().parents[1];N=D/'nbt_revision'
def run():
    for name in ('manuscript','supplementary'):
        args=['pandoc',name+'.md','--standalone','--resource-path=.:..']
        if name=='manuscript':
            args+=['--citeproc','--bibliography=../manuscript/references.bib','--bibliography=additional_references.bib','--csl=../manuscript/nature.csl']
        subprocess.run([*args,'--metadata=mainfont:DejaVu Serif','-o',name+'.tex'],cwd=N,check=True,capture_output=True,text=True)
        # Preserve editable Word and TeX; render the Word document with
        # LibreOffice for the initial-submission PDF. PNG equivalents of vector
        # plots are high resolution and match the TeX figure files.
        source=(N/(name+'.md')).read_text()
        source=re.sub(r'(\]\([^()]+)\.pdf(\))',r'\1.png\2',source)
        word_args=['pandoc','--standalone','--resource-path=.:..','--reference-doc=../manuscript/main.docx']
        if name=='manuscript':
            word_args+=['--citeproc','--bibliography=../manuscript/references.bib','--bibliography=additional_references.bib','--csl=../manuscript/nature.csl']
        doc=N/(name+'.docx')
        subprocess.run([*word_args,'-o',str(doc)],cwd=N,input=source,text=True,check=True,capture_output=True)
        from docx import Document
        from docx.shared import Inches,Pt
        d=Document(doc)
        for section in d.sections:
            section.page_width=Inches(8.5);section.page_height=Inches(11)
            section.top_margin=section.bottom_margin=Inches(.8)
            section.left_margin=section.right_margin=Inches(.85)
        for p in d.paragraphs:
            if p.text.startswith(('Fig. 1 |','Fig. 2 |','Fig. 3 |','Fig. 4 |','Fig. 5 |')):
                p.paragraph_format.keep_with_next=True
                p.paragraph_format.keep_together=True
            if p.style and p.style.name.startswith('Heading'):
                p.paragraph_format.keep_with_next=True
        d.save(doc)
        import os
        root=os.environ.get('CODEX_PRIMARY_RUNTIME','')
        soffice=shutil.which('soffice') or str(Path(root)/'dependencies/bin/override/soffice')
        if not Path(soffice).exists():
            raise RuntimeError('Bundled LibreOffice is required')
        r=subprocess.run([soffice,'--headless','--convert-to','pdf','--outdir',str(N),str(doc)],capture_output=True,text=True)
        if r.returncode or not (N/(name+'.pdf')).exists():raise RuntimeError(r.stdout+r.stderr)
    source=(N/'manuscript.md').read_text()
    abstract=source.split('## Abstract\n\n')[1].split('<!-- MAIN_TEXT_START -->')[0].split()
    main=source.split('<!-- MAIN_TEXT_START -->')[1].split('<!-- MAIN_TEXT_END -->')[0].split()
    report={'abstract_whitespace_words':len(abstract),'main_text_whitespace_words':len(main),'main_display_items':len(re.findall(r'\*\*Fig\. [1-5] \|',source)),
            'format_guidance':'Nature Biotechnology Article initial submission guidance checked 2026-12-28; not editorial or scientific acceptance.',
            'pdf_render':'Pandoc Word rendered via LibreOffice; editable Word, Markdown and TeX supplied.',
            'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in N.glob('*') if p.suffix in ('.pdf','.docx','.tex','.md','.bib','.json','.csv') and p.name!='revision_build.json'}}
    assert report['abstract_whitespace_words']<=150 and report['main_text_whitespace_words']<=3000 and report['main_display_items']==5
    (N/'revision_build.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='sha256'},indent=2))
if __name__=='__main__':run()

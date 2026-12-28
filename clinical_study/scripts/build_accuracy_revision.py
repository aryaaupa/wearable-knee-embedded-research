"""Regenerate the Word, TeX and PDF review documents from Markdown."""
from pathlib import Path
import re, subprocess, tempfile
from docx import Document
from docx.shared import Inches, Pt

D=Path(__file__).resolve().parents[1]/'accuracy_revision'
for name in ('manuscript','supplementary'):
    source=(D/(name+'.md')).read_text()
    subprocess.run(['pandoc','--standalone','--resource-path=.:..','-o',name+'.tex'],input=source,text=True,cwd=D,check=True)
    source=re.sub(r'(\]\([^()]+)\.pdf(\))',r'\1.png\2',source)
    subprocess.run(['pandoc','--standalone','--resource-path=.:..','--reference-doc=../manuscript/main.docx','-o',name+'.docx'],input=source,text=True,cwd=D,check=True)
    doc=Document(D/(name+'.docx'))
    for s in doc.sections:
        s.page_width=Inches(8.5);s.page_height=Inches(11)
        s.top_margin=s.bottom_margin=Inches(.8)
        s.left_margin=s.right_margin=Inches(.85)
    for p in doc.paragraphs:
        if p.style and p.style.name.startswith('Heading'):
            p.paragraph_format.keep_with_next=True
        if p.text.startswith(('Fig. 1.','Fig. 2.','Fig. 3.','Fig. 4.')):
            p.paragraph_format.keep_together=True
            p.paragraph_format.keep_with_next=True
            if not p.text.startswith('Fig. 1.'):
                p.paragraph_format.page_break_before=True
    doc.save(D/(name+'.docx'))
    with tempfile.TemporaryDirectory() as t:
        pdf=Path(t)/(name+'.pdf')
        subprocess.run(['soffice','--headless','--convert-to','pdf','--outdir',t,str(D/(name+'.docx'))],check=True)
        (D/(name+'.pdf')).write_bytes(pdf.read_bytes())

"""Build an explicitly labelled assessment PDF/DOCX, never a fake manuscript."""
from pathlib import Path
import subprocess,json,zipfile,hashlib,os
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'submission/nature_biotechnology'
def main():
    cache=ROOT/'build/.cache';cache.mkdir(parents=True,exist_ok=True);os.environ.setdefault('XDG_CACHE_HOME',str(cache))
    content='---\ntitle: "Nature Biotechnology readiness assessment"\nsubtitle: "Not a submission-ready manuscript"\ndate: "14 December 2026"\n---\n\n'
    content+=(D/'READINESS_ASSESSMENT.md').read_text().replace('# Nature Biotechnology readiness assessment\n','',1)
    content+='\n\\newpage\n\n'+(D/'RECORDED_EVIDENCE.md').read_text()
    content+='\n\\newpage\n\n'+(D/'SUBMISSION_CHECKLIST.md').read_text()
    p=D/'ASSESSMENT_REPORT.md';p.write_text(content)
    cmds=[['pandoc',str(p),'-o',str(D/'ASSESSMENT_REPORT.docx')],['pandoc',str(p),'--pdf-engine=xelatex','-V','mainfont=DejaVu Serif','-V','fontsize=11pt','-V','geometry:margin=24mm','-o',str(D/'ASSESSMENT_REPORT.pdf')]]
    for cmd in cmds:subprocess.run(cmd,cwd=ROOT,check=True)
    checks={'readiness_status':'not ready; scientific/manuscript prerequisites unresolved','files':{}}
    for name in ['ASSESSMENT_REPORT.md','ASSESSMENT_REPORT.pdf','ASSESSMENT_REPORT.docx','readiness_audit.json','CLAIM_EVIDENCE.csv']:
      q=D/name;checks['files'][name]={'bytes':q.stat().st_size,'sha256':hashlib.sha256(q.read_bytes()).hexdigest()}
    subprocess.run(['pdftotext',str(D/'ASSESSMENT_REPORT.pdf'),str(D/'assessment_extracted.txt')],check=True)
    text=(D/'assessment_extracted.txt').read_text()
    assert 'Not a submission-ready manuscript' in text
    assert 'not ready' in text.lower() and '1,400' in text
    from docx import Document
    doc=Document(D/'ASSESSMENT_REPORT.docx');assert any('readiness' in p.text.lower() for p in doc.paragraphs)
    checks['pdf_text_checked']=True;checks['docx_open_checked']=True
    (D/'artifact_checks.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
if __name__=='__main__':main()

"""Curated bibliographic metadata from PubMed XML, not generated citations."""
from pathlib import Path
import xml.etree.ElementTree as E,json,csv
D=Path(__file__).resolve().parents[1]
def text(n):return ''.join(n.itertext()).strip() if n is not None else ''
def escape(s):
    for a,b in [('&',r'\&'),('%',r'\%'),('_',r'\_'),('#',r'\#')]:s=s.replace(a,b)
    return s
records={}
for file in list((D/'literature').glob('*records.xml'))+[D/'literature/orthopedic_foundations.xml']:
    for a in E.parse(file).findall('.//PubmedArticle'):
        pmid=text(a.find('./MedlineCitation/PMID'));art=a.find('./MedlineCitation/Article')
        doi=next((text(v) for v in a.findall('.//ArticleId') if v.attrib.get('IdType')=='doi'),'')
        if not doi:continue
        authors=[]
        for au in art.findall('./AuthorList/Author'):
            last=text(au.find('LastName'));given=text(au.find('ForeName')) or text(au.find('Initials'))
            if last:authors.append(f'{last}, {given}')
            elif au.find('CollectiveName') is not None:authors.append('{'+text(au.find('CollectiveName'))+'}')
        date=art.find('./Journal/JournalIssue/PubDate');year=text(date.find('Year')) or text(date.find('MedlineDate'))[:4]
        rec={'key':'pmid'+pmid,'pmid':pmid,'doi':doi,'title':text(art.find('ArticleTitle')).rstrip('.'),'journal':text(art.find('Journal/Title')),'year':year,'volume':text(art.find('Journal/JournalIssue/Volume')),'pages':text(art.find('Pagination/StartPage')) or text(art.find('Pagination/MedlinePgn')),'authors':authors,'verification':'PubMed ArticleId DOI + indexed article metadata','source':'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/','review_depth':'metadata/abstract; full text only for the two acquired dataset papers'}
        records[pmid]=rec
out=sorted(records.values(),key=lambda r:int(r['pmid']))
(D/'literature/verified_bibliography.json').write_text(json.dumps(out,indent=2)+'\n')
with open(D/'literature/verified_bibliography.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=[k for k in out[0] if k!='authors'],lineterminator='\n');w.writeheader();w.writerows({k:v for k,v in r.items() if k!='authors'} for r in out)
bib=[]
for r in out:
    vals={'title':'{'+escape(r['title'])+'}','author':escape(' and '.join(r['authors'])),'journal':escape(r['journal']),'year':r['year'],'volume':r['volume'],'pages':r['pages'],'doi':r['doi'],'url':r['source']}
    bib.append('@article{'+r['key']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in vals.items() if v)+'\n}')
(D/'manuscript/references.bib').write_text('\n\n'.join(bib)+'\n')
print('Verified DOI-bearing references',len(out))
# Engineering sources independently verified by exact DOI metadata.
extra=D/'literature/engineering_verified.json'
if extra.exists():
    with open(D/'manuscript/references.bib','a') as f:
        for r in json.loads(extra.read_text()):
            if 'error' in r:continue
            vals={'title':'{'+escape(r['title'])+'}','author':escape(' and '.join(r['authors'])),'journal':escape(r['journal']),'year':str(r['year']),'volume':r['volume'],'pages':r['pages'],'doi':r['doi'],'url':r['source']}
            f.write('\n@article{'+r['key']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in vals.items() if v)+'\n}\n')

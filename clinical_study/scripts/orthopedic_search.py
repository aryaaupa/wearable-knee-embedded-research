import json,time,urllib.request,urllib.parse
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'literature'
qs=['"functional anatomy"[Title] AND "anterior cruciate"[Title]','"Combined knee loading states"[Title]','"neuromuscular training"[Title] AND "anterior cruciate ligament"[Title] AND "meta-analysis"[Title]','"hamstrings"[Title] AND "quadriceps"[Title] AND "anterior cruciate ligament"[Title] AND "forces"[Title]']
ids=[];out=[]
for q in qs:
 u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode({'db':'pubmed','term':q,'retmode':'json','retmax':3,'sort':'relevance'})
 try:
  with urllib.request.urlopen(u,timeout=50) as f:r=json.load(f)
  ids+=r['esearchresult']['idlist'];out.append({'query':q,'count':r['esearchresult']['count'],'ids':r['esearchresult']['idlist']})
 except Exception as e:out.append({'query':q,'error':str(e)})
 time.sleep(1)
(D/'orthopedic_targeted_search.json').write_text(json.dumps(out,indent=2)+'\n')
if ids:
 u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?'+urllib.parse.urlencode({'db':'pubmed','id':','.join(ids),'retmode':'xml'})
 with urllib.request.urlopen(u,timeout=60) as f:(D/'orthopedic_targeted_records.xml').write_bytes(f.read())
 print('Retrieved',len(set(ids)),'additional orthopedic records')

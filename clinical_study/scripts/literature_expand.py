"""Retrieve authoritative PubMed metadata for targeted orthopedic foundations."""
import json,time,urllib.request,urllib.parse,xml.etree.ElementTree as E
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'literature'
queries={
'hewett2005':'10.1177/0363546504269591[doi]',
'dataset_human':'10.1038/s41597-023-02679-x[doi]',
'dataset_bone':'10.1038/s41597-021-00995-8[doi]',
'acl_anatomy':'(anterior cruciate ligament anatomy functional biomechanics review)[Title/Abstract]',
'quadriceps_hamstrings':'(quadriceps hamstrings anterior cruciate ligament loading cadaveric)[Title/Abstract]',
'neuromuscular':'(neuromuscular training anterior cruciate ligament injury prevention meta analysis)[Title/Abstract]'}
ids=[];search=[]
for label,q in queries.items():
 u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode({'db':'pubmed','term':q,'retmode':'json','retmax':3})
 try:
  with urllib.request.urlopen(u,timeout=40) as f:r=json.load(f)
  ids+=r['esearchresult']['idlist'];search.append({'label':label,'query':q,'result':r})
 except Exception as e:search.append({'label':label,'query':q,'error':str(e)})
 time.sleep(.5)
(D/'expanded_search.json').write_text(json.dumps(search,indent=2)+'\n')
if ids:
 u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?'+urllib.parse.urlencode({'db':'pubmed','id':','.join(ids),'retmode':'xml'})
 with urllib.request.urlopen(u,timeout=60) as f:body=f.read()
 (D/'expanded_records.xml').write_bytes(body)
 print('Fetched',len(ids),'records')

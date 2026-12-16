"""Verify engineering/software/data-paper identities through DOI metadata."""
import json,time,urllib.request,urllib.parse
from pathlib import Path
D=Path(__file__).resolve().parents[1]
entries={'multisensor2022':'10.1038/s41597-022-01638-2','opensim2018':'10.1371/journal.pcbi.1006223','observability2022':'10.1016/j.conengprac.2022.105206','pip2022':'10.1109/CVPR52688.2022.01282','sparse2025':'10.3389/fbioe.2025.1507162'}
out=[]
for key,doi in entries.items():
 file=D/'sources'/f'{key}_crossref.json'
 try:
  if file.exists():r=json.loads(file.read_text())
  else:
   with urllib.request.urlopen('https://api.crossref.org/works/'+urllib.parse.quote(doi,safe=''),timeout=60) as f:r=json.load(f)
   file.write_text(json.dumps(r,indent=2))
  m=r['message'];authors=[a.get('family','')+', '+a.get('given','') for a in m.get('author',[])];out.append({'key':key,'doi':m['DOI'],'title':m['title'][0],'authors':authors,'journal':m.get('container-title',[''])[0],'year':m.get('published',m.get('issued'))['date-parts'][0][0],'volume':m.get('volume',''),'pages':m.get('page',''),'source':m['URL'],'verification':'Exact DOI Crossref metadata'})
 except Exception as e:out.append({'key':key,'doi':doi,'error':str(e)})
 time.sleep(1)
(D/'literature/engineering_verified.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))

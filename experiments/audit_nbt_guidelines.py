"""Retrieve official journal guidance; cache source bodies locally, not on GitHub."""
from pathlib import Path
from html.parser import HTMLParser
import urllib.request,urllib.parse,hashlib,json,datetime,concurrent.futures
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'submission/nature_biotechnology/sources'
URLS={
 'aims':'https://www.nature.com/nbt/aims',
 'authors':'https://www.nature.com/nbt/for-authors',
 'content_types':'https://www.nature.com/nbt/content',
 'submission_guidelines':'https://www.nature.com/nbt/submission-guidelines',
 'preparing':'https://www.nature.com/nbt/submission-guidelines/preparing-your-submission',
 'initial_submission':'https://www.nature.com/nbt/submission-guidelines/initial-formatting',
 'presubmission':'https://www.nature.com/nbt/submission-guidelines/presubmission-enquiries',
 'formatting':'https://www.nature.com/nbt/submission-guidelines/aip-and-formatting',
 'editorial_process':'https://www.nature.com/nbt/submission-guidelines/editorial-process',
 'editorial_policies':'https://www.nature.com/nbt/editorial-policies',
 'ai_policy':'https://www.nature.com/nature-portfolio/editorial-policies/ai',
 'reporting_summary':'https://www.nature.com/documents/nr-reporting-summary.pdf',
}
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.main=0;self.main_tag=None;self.skip=0;self.parts=[];self.links=[];self.current=None;self.labels=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if not self.main and (tag=='main' or a.get('role')=='main'):self.main=1;self.main_tag=tag
  elif self.main and tag==self.main_tag:self.main+=1
  if tag in ('script','style'):self.skip+=1
  if self.main and tag=='a':self.current=a.get('href');self.labels=[]
  if self.main and tag in ('h1','h2','h3','p','li','tr','br'):self.parts.append('\n')
 def handle_endtag(self,tag):
  if self.main and tag=='a' and self.current:self.links.append({'href':self.current,'label':' '.join(self.labels).strip()});self.current=None
  if tag in ('script','style'):self.skip=max(0,self.skip-1)
  if tag==self.main_tag:self.main=max(0,self.main-1)
 def handle_data(self,d):
  if self.main and not self.skip:
   self.parts.append(d.strip()+' ')
   if self.current:self.labels.append(d.strip())
def get(item):
 key,url=item;record={'key':key,'requested_url':url,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'ResearchGuidelineAudit/1.0'})
  with urllib.request.urlopen(req,timeout=45) as r:body=r.read();record.update(status=r.status,final_url=r.geturl(),content_type=r.headers.get('Content-Type'))
  record.update(bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
  suffix='.pdf' if body.startswith(b'%PDF') else '.html';(DEST/(key+suffix)).write_bytes(body)
  if suffix=='.html':
   p=Extract();p.feed(body.decode(errors='replace'));text='\n'.join(' '.join(x.split()) for x in ''.join(p.parts).split('\n') if x.strip());(DEST/(key+'.txt')).write_text(text);record['main_text_characters']=len(text);record['official_links']=[{'label':x['label'],'url':urllib.parse.urljoin(url,x['href'])} for x in p.links if x['href'] and any(s in x['href'] for s in ['for-authors','submission','content','reporting','policy','policies'])]
  record['verification_note']='HTTP retrieval, not editorial endorsement; inspect source text before extracting requirements.'
 except Exception as e:record.update(status='failed',error=str(e))
 print(key,record['status'],flush=True);return record
def main():
 DEST.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:records=list(ex.map(get,URLS.items()))
 (DEST.parent/'official_source_audit.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':main()

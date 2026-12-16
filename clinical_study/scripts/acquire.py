"""Download documented public files, verifying publisher MD5 and local SHA256.
No access-control workaround; all requests use public Figshare download URLs.
"""
import argparse, concurrent.futures, hashlib, json, urllib.request, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT/'clinical_study'
def digest(path, kind='md5'):
    h=hashlib.new(kind)
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(2**20),b''): h.update(b)
    return h.hexdigest()
def get(item):
    group,f=item
    path=ROOT/'data'/group/f['name'];path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists() or digest(path)!=f['computed_md5']:
        tmp=path.with_suffix(path.suffix+'.part')
        with urllib.request.urlopen(f['download_url'],timeout=120) as response,open(tmp,'wb') as out:
            while b:=response.read(2**20):out.write(b)
        if digest(tmp)!=f['computed_md5']:raise ValueError(f'Checksum mismatch: {path}')
        tmp.replace(path)
    record={'group':group,'file':f['name'],'bytes':path.stat().st_size,'publisher_md5':f['computed_md5'],'sha256':digest(path,'sha256'),'url':f['download_url']}
    if group=='locomotion' and path.suffix=='.zip':
        subject=path.stem
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if n==f'{subject}/{subject}.mat' or (n.endswith('.osim') and 'Level Ground/' in n):
                    z.extract(n,path.parent)
    print('verified',group,f['name'],flush=True)
    return record
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--group',choices=['locomotion','invitro','all'],default='all');a=parser.parse_args()
    jobs=[]
    if a.group in ['locomotion','all']:
        meta=json.loads((STUDY/'literature/figshare_22227337.json').read_text())
        jobs += [('locomotion',f) for f in meta['files'] if f['name'].startswith('P') and f['name'].endswith('.zip')]
    if a.group in ['invitro','all']:
        for idx in [14170700,14170712,14170715,14170718,14170733,14170562]:
            meta=json.loads((STUDY/f'literature/figshare_{idx}.json').read_text());jobs += [('invitro',f) for f in meta['files']]
    manifest=STUDY/'results/download_manifest.json'
    records=json.loads(manifest.read_text()) if manifest.exists() else []
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for record in pool.map(get,jobs):
            records=[r for r in records if (r['group'],r['file'])!=(record['group'],record['file'])]+[record]
            manifest.write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':main()

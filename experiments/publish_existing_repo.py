"""Publish to an explicitly supplied empty GitHub repository; never creates one.

Uses the configured gh/Git credentials without reading or printing secrets.
No force push, visibility change, or upload of ignored local runtime files.
"""
from pathlib import Path
import argparse,subprocess,json,re
ROOT=Path(__file__).resolve().parents[1]
def run(cmd):return subprocess.check_output(cmd,cwd=ROOT,text=True).strip()
def main():
    p=argparse.ArgumentParser();p.add_argument('repository',help='Explicit owner/name or https://github.com/owner/name URL');p.add_argument('--allow-public',action='store_true',help='Use only for a public repository explicitly supplied as the upload destination. Does not change visibility.');a=p.parse_args()
    name=a.repository.removeprefix('https://github.com/').removesuffix('.git').strip('/')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',name):raise SystemExit('Invalid GitHub repository URL/name.')
    meta=json.loads(run(['gh','api','repos/'+name]))
    if not meta.get('permissions',{}).get('push'):raise SystemExit('GitHub has not confirmed write permission; do not retry a denied push without checking access.')
    if not meta.get('private') and not a.allow_public:raise SystemExit('Public destination: pass --allow-public only after the user has supplied/authorized that upload destination. Visibility is not changed.')
    if run(['git','status','--porcelain']):raise SystemExit('Commit/preserve local changes before publishing.')
    url=meta['clone_url']
    if run(['git','ls-remote',url]):raise SystemExit('Repository is not empty. Preserve its history and integrate on a separate branch rather than overwriting.')
    subprocess.run(['git','push',url,'HEAD:refs/heads/main'],cwd=ROOT,check=True)
    local=run(['git','rev-parse','HEAD']);remote=run(['git','ls-remote',url,'refs/heads/main']).split()[0]
    assert local==remote,'Remote commit mismatch'
    print(json.dumps({'repository':meta['html_url'],'branch':'main','commit':remote,'verified':True,'previous_archive_restored':(ROOT/'research_checkpoint').exists()},indent=2))
if __name__=='__main__':main()

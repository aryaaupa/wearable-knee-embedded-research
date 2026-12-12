"""Recover the exact previous archive without overwriting new embedded work."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,zipfile,tempfile,shutil,json
ROOT=Path(__file__).resolve().parents[1]
EXPECTED='8d179c00829cd9fdc252034b3e3d17760652073f50860b845fd45752333c95cf'
def main():
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);a=p.parse_args()
    actual=hashlib.sha256(a.archive.read_bytes()).hexdigest()
    if actual!=EXPECTED:raise SystemExit('Checksum mismatch: this is not the recorded checkpoint. Preserve it and review rather than silently importing.')
    dest=ROOT/'research_checkpoint'
    if dest.exists():raise SystemExit('research_checkpoint already exists; refusing to overwrite it.')
    with zipfile.ZipFile(a.archive) as z:
      infos=z.infolist()
      if sum(i.file_size for i in infos)>200_000_000:raise SystemExit('Unexpected uncompressed size.')
      for i in infos:
        path=PurePosixPath(i.filename)
        if path.is_absolute() or '..' in path.parts or '\\' in i.filename or not path.parts or path.parts[0]!='research_project':raise SystemExit('Unsafe/unexpected archive member: '+i.filename)
        if i.external_attr>>16 & 0o170000==0o120000:raise SystemExit('Symlinks are not accepted.')
        if any(s in path.parts for s in ['.git','.venv','.env']):raise SystemExit('Unexpected private/runtime member.')
      with tempfile.TemporaryDirectory(dir=ROOT) as td:
        z.extractall(td);shutil.move(str(Path(td)/'research_project'),dest)
    (ROOT/'reports/checkpoint_import.json').write_text(json.dumps({'sha256':actual,'verified':True,'destination':'research_checkpoint','original_artifacts_revalidated':False,'note':'Archive identity verified. Reexecute original tests and inspect original artefacts before asserting their findings.'},indent=2))
    print('Imported exact archive under research_checkpoint/. Scientific validation is a separate step.')
if __name__=='__main__':main()

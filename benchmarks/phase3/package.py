"""Create local archives from the measured workspace. Never publishes."""
from pathlib import Path
import subprocess,zipfile,hashlib,json,sys
root=Path.cwd()
out=root/'dist/phase3-handoff'
out.mkdir(exist_ok=True)
files=[Path(p.decode())for p in subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z']).split(b'\0')if p]
files=[p for p in files if not any(x.startswith('tmp') for x in p.parts) and '__pycache__' not in p.parts]
assert len(files)==len(set(files))
for p in files:
 assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root)
 assert p.parts[0] not in ('dist','.tools','.git')
 assert p.suffix not in ('.pem','.pfx','.exe','.env')
binary=Path('dist/v0.1.0-dev.3')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for line in (binary/'SHA256SUMS').read_text().splitlines():
 h,name=line.split()
 assert sha(binary/name)==h
def pack(name,items):
 target=out/name
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in items:z.write(p,p.as_posix())
 with zipfile.ZipFile(target)as z:
  assert z.testzip()is None
  assert all(z.read(p.as_posix())==p.read_bytes()for p in items)
 print(name,len(items),target.stat().st_size,flush=True)
if __name__=='__main__':
 pack('RunWitness-0.1.0-dev.3-source.zip',files)
 tools=sorted(p for p in binary.iterdir()if p.is_file())
 pack('RunWitness-0.1.0-dev.3-tools.zip',tools+[Path('LICENSE')])
 pack('RunWitness-0.1.0-dev.3-evidence.zip',[p for p in files if p.parts[0]in ('benchmarks','schemas')or p.as_posix().startswith('docs/research/')])
 pack('RunWitness-0.1.0-dev.3-full.zip',files+tools)
 with (out/'SHA256SUMS').open('x',encoding='ascii',newline='\n')as f:
  for p in sorted(out.glob('*.zip')):f.write(sha(p)+'  '+p.name+'\n')


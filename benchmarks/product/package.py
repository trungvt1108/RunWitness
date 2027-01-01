"""Create and verify local handoff archives. Contains no publication command."""
from pathlib import Path
import subprocess,json,hashlib,zipfile,re,sys
root=Path.cwd().resolve();out=root/'dist/product-handoff'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
control=json.loads(Path('benchmarks/product/control.json').read_bytes())
files={Path(p.decode())for p in subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z']).split(b'\0')if p}
files.update(Path(p)for p in control['files'])
files.add(Path('benchmarks/product/quality-windows-final/coverage.out'))
files=sorted(files)
secret=re.compile(rb'(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)')
for p in files:
 if not p.is_file()or p.is_symlink()or not p.resolve().is_relative_to(root):raise ValueError('unsafe source path '+str(p))
 if p.parts[0]in ('dist','.tools','.git','evidence')or '__pycache__'in p.parts or p.suffix in ('.exe','.dll','.pem','.pfx','.env','.key'):raise ValueError('excluded source '+str(p))
 if p.name.startswith('.env'):raise ValueError('environment file')
 if secret.search(p.read_bytes()):raise ValueError('credential-shaped bytes '+str(p))
binary=Path('dist/v0.1.0-beta.1');tools=sorted(p for p in binary.iterdir()if p.is_file())
for line in (binary/'SHA256SUMS').read_text().splitlines():
 digest,name=line.split();assert sha(binary/name)==digest
records=[]
out.mkdir(exist_ok=False)
def pack(name,items):
 target=out/name
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in items:z.write(p,p.as_posix())
 with zipfile.ZipFile(target)as z:
  assert z.testzip()is None and len(z.namelist())==len(set(z.namelist()))==len(items)
  for p in items:assert z.read(p.as_posix())==p.read_bytes()
 records.append(dict(name=name,files=len(items),bytes=target.stat().st_size,sha256=sha(target)))
 print(name,len(items),target.stat().st_size,flush=True)
pack('RunWitness-0.1.0-beta.1-source.zip',files)
pack('RunWitness-0.1.0-beta.1-tools.zip',tools+[Path('LICENSE')])
pack('RunWitness-0.1.0-beta.1-evidence.zip',[p for p in files if p.parts[0]in ('benchmarks','schemas')or p.as_posix().startswith('docs/research/')or p.as_posix()=='docs/FINAL-PRODUCT-REPORT.vi.md'])
historical=[Path('dist/phase4-handoff/RunWitness-0.1.0-dev.4-source.zip'),Path('dist/v0.1.0-dev.3/runwitness-windows-amd64.exe'),Path('dist/v0.1.0-dev.4/runwitness-windows-amd64.exe')]
assert sha(historical[0])==control['source_archive_sha256']
pack('RunWitness-0.1.0-beta.1-historical-controls.zip',historical)
pack('RunWitness-0.1.0-beta.1-full.zip',files+tools+historical)
(out/'SHA256SUMS').write_text(''.join(x['sha256']+'  '+x['name']+'\n'for x in records),encoding='ascii',newline='\n')
(out/'ARTIFACTS.json').write_text(json.dumps(dict(version='0.1.0-beta.1',source_files=len(files),credential_pattern_scan='PASS; no credential-shaped bytes in source members',archives=records),indent=2)+'\n',encoding='utf8')
print('Prepared local archives only; no push or publication')

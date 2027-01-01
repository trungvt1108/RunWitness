"""Recursive public-tree hygiene check, including compressed research members."""
from pathlib import Path
import io,json,gzip,zipfile,subprocess,re,sys,hashlib
root=Path.cwd();failures=[];files=0;containers=0
credential=re.compile(rb'(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)')
private_path=re.compile(rb'(?i)(?:[c-z]:(?:\\\\|\\|/)(?:users|project)(?:\\\\|\\|/)|(?<![a-z0-9:/])/(?:Users|home)/(?!runner/)[a-z0-9_.-]+/)')
signed_url=re.compile(rb'https?[^\s"<>]{0,2000}[?&](?:sig|signature|x-amz-signature|token|jwt|se)=[^\s"<>]*',re.I)
def check(name,data,depth=0):
 global containers
 if depth>6:raise ValueError('container nesting limit')
 if data[:2]==b'\x1f\x8b':return check(name+'!gzip',gzip.decompress(data),depth+1)
 if data[:4]==b'PK\x03\x04':
  containers+=1
  with zipfile.ZipFile(io.BytesIO(data))as z:
   for item in z.infolist():
    if not item.is_dir():check(name+'!'+item.filename,z.read(item),depth+1)
  return
 if credential.search(data):failures.append((name,'credential-shaped bytes'))
 if private_path.search(data):failures.append((name,'private local absolute path'))
 for url in signed_url.findall(data):
  if url!=b'https://example.org/?'+b'signature=hidden' or not name.endswith('incidents/pack_test.go'):failures.append((name,'signed URL'))
if (root/'.git').exists():
 names=[x.decode()for x in subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z']).split(b'\0')if x]
else:
 names=[p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()and not any(x in ('dist','.tools','.git','__pycache__')for x in p.relative_to(root).parts)and not p.name.startswith('runwitness-ci')and p.suffix!='.pyc']
if len(names)<100:raise ValueError('incomplete public source population')
for name in sorted(set(names)):
 p=root/name
 if p.is_symlink()or not p.is_file()or not p.resolve().is_relative_to(root.resolve()):raise ValueError('unsafe path '+name)
 if p.name.startswith('.env')or p.suffix in ('.exe','.dll','.pem','.pfx','.key'):failures.append((name,'excluded source member'))
 if p.stat().st_size>10*1024*1024:failures.append((name,'generated member exceeds public source budget'))
 check(name,p.read_bytes());files+=1
if failures:
 for name,kind in failures:print(kind+': '+name)
 raise SystemExit(1)
print('PASS public source hygiene:',files,'files,',containers,'recursive archives; no credential patterns, private host paths or live signed URLs. Inert test URL explicitly classified.')

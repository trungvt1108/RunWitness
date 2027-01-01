"""Restore the full handoff into a new directory and verify actual files/commands."""
from pathlib import Path
import hashlib,json,zipfile,subprocess,os,stat,time
root=Path.cwd().resolve();handoff=root/'dist/product-handoff';out=root/'dist/product-archive-verify';out.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
records=[]
for line in (handoff/'SHA256SUMS').read_text().splitlines():
 want,name=line.split();assert sha(handoff/name)==want
 with zipfile.ZipFile(handoff/name)as z:assert z.testzip()is None
full=handoff/'RunWitness-0.1.0-beta.1-full.zip'
with zipfile.ZipFile(full)as z:
 for item in z.infolist():
  dest=(out/item.filename).resolve()
  if not dest.is_relative_to(out)or stat.S_ISLNK(item.external_attr>>16):raise ValueError('unsafe member')
 z.extractall(out)
 for item in z.infolist():assert (out/item.filename).read_bytes()==z.read(item.filename)
binary=out/'dist/v0.1.0-beta.1/runwitness-windows-amd64.exe'
env=os.environ.copy()
for key in ('GH_TOKEN','GITHUB_TOKEN'):env.pop(key,None)
def run(args,ok=(0,)):
 start=time.perf_counter_ns();p=subprocess.run(list(map(str,args)),cwd=out,env=env,capture_output=True,timeout=600)
 records.append(dict(command=list(map(str,args)),code=p.returncode,ns=time.perf_counter_ns()-start,stdout=p.stdout.decode('utf8','replace'),stderr=p.stderr.decode('utf8','replace')))
 if p.returncode not in ok:raise ValueError(records[-1])
run(['go','mod','verify']);run(['go','test','./...']);run(['go','vet','./...']);run(['go','run','./scripts/checkdocs'])
run(['python','benchmarks/product/check.py',binary]);run(['python','benchmarks/product/verify-original.py']);run(['python','benchmarks/phase4/live/verify.py'])
for line in (out/'dist/v0.1.0-beta.1/SHA256SUMS').read_text().splitlines():
 digest,name=line.split();assert sha(out/'dist/v0.1.0-beta.1'/name)==digest
run([binary,'doctor','--offline']);run([binary,'demo','--offline','--output','restored-case']);run([binary,'triage','restored-case'])
digest=sha(out/'restored-case/manifest.json');run([binary,'verify','restored-case','--strict','--digest',digest]);run([binary,'verify','restored-case','--strict','--digest','0'*64],ok=(4,))
result=dict(status='PASS',archive=full.name,sha256=sha(full),checked_archive_hashes=5,extracted_members=len(z.infolist()),commands=records)
(handoff/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
(handoff/'VERIFY.txt').write_text('PASS:5 archive checksums and CRCs; full clean restoration; modules/tests/vet/docs; frozen product and historical observer checks; binary checksums; offline demo,queue,external digest and wrong-digest rejection.\n',encoding='utf8')
print('Clean full archive verification PASS',sha(full))

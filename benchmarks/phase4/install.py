from pathlib import Path
import subprocess,tempfile,json,hashlib,os
h=Path('benchmarks/phase4');binary=Path('dist/v0.1.0-dev.4/runwitness-windows-amd64.exe').resolve()
record=[]
def run(args,ok=(0,),cwd=None,env=None):
 p=subprocess.run(args,cwd=cwd,env=env,capture_output=True,timeout=120)
 record.append(dict(command=list(map(str,args)),code=p.returncode,stdout=p.stdout.decode('utf8','replace'),stderr=p.stderr.decode('utf8','replace')))
 assert p.returncode in ok,record[-1]
 return p
with tempfile.TemporaryDirectory()as tmp:
 env=os.environ.copy();env.pop('GH_TOKEN',None);env.pop('GITHUB_TOKEN',None);env['GOBIN']=tmp
 run(['go','install','-mod=readonly','-trimpath','-buildvcs=false','./cmd/runwitness'],env=env)
 installed=Path(tmp)/'runwitness.exe'
 assert hashlib.sha256(installed.read_bytes()).digest()==hashlib.sha256(binary.read_bytes()).digest()
 run([installed,'version'],env=env)
 run([installed,'doctor','--offline'],env=env)
 run([installed,'demo','--offline','--output','fresh'],cwd=tmp,env=env)
 digest=hashlib.sha256((Path(tmp)/'fresh/manifest.json').read_bytes()).hexdigest()
 run([installed,'verify','fresh','--strict','--digest',digest],cwd=tmp,env=env)
 run([installed,'verify','fresh','--strict','--digest','0'*64],ok=(4,),cwd=tmp,env=env)
(h/'checks-final/install.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print('Clean Windows installation, offline demo, digest and tampering passed')

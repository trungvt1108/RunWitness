"""Capture reproducible local quality command results without credentials in logs."""
from pathlib import Path
import subprocess,os,json,hashlib,time,sys
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
env=os.environ.copy()
for key in ('GH_TOKEN','GITHUB_TOKEN'):env.pop(key,None)
if os.name=='nt':
 compiler=Path('.tools/llvm-mingw-20261215-ucrt-x86_64/bin/clang.exe').resolve()
 env['CC']=str(compiler);env['CGO_ENABLED']='1'
commands=[
 ['go','test','./...','-coverpkg=./...','-coverprofile='+str(out/'coverage.out')],
 ['go','test','-race','./...'],['go','vet','./...'],
 [str(Path('.tools/golangci-lint.exe').resolve()),'run'],
 [str(Path('.tools/govulncheck.exe').resolve()),'./...'],
]
for package,target in [('internal/parser','FuzzLog'),('internal/collector','FuzzArchive'),('internal/model','FuzzDecode'),('internal/analysis','FuzzUnauthenticatedLogCannotUpgrade')]:
 commands.append(['go','test','./'+package,'-run=^$','-fuzz=^'+target+'$','-fuzztime=5s','-parallel=2'])
rows=[]
for index,cmd in enumerate(commands):
 begin=time.perf_counter_ns();p=subprocess.run(cmd,env=env,capture_output=True,timeout=600)
 raw=p.stdout+b'\n'+p.stderr;name=str(index)+'.log';(out/name).write_bytes(raw)
 rows.append(dict(command=cmd,code=p.returncode,ns=time.perf_counter_ns()-begin,log=name,sha256=hashlib.sha256(raw).hexdigest()))
 (out/'checks.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
 print(index,p.returncode,cmd[:3],flush=True)
 if p.returncode:print(raw.decode('utf8','replace')[-2500:],flush=True)
if any(x['code']for x in rows):raise SystemExit(1)

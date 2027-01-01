"""Record actual local checks with commands, exit status and output."""
from pathlib import Path
import subprocess,os,json,time,sys
here=Path(__file__).resolve().parent
out=here/(sys.argv[2] if len(sys.argv)>2 else 'checks');out.mkdir(exist_ok=True)
commands={
 'windows':['go','test','-count=1','./...'],
 'vet':['go','vet','./...'],
 'lint':['.tools/golangci-lint.exe','run'],
 'vuln':['.tools/govulncheck.exe','./...'],
 'coverage':['go','test','-count=1','-coverpkg=./...','-coverprofile=dist/phase4/coverage.out','./...'],
 'race':['go','test','-race','-count=1','./...'],
 'fuzz-parser':['go','test','./internal/parser','-run','^$','-fuzz','FuzzLog','-fuzztime','10s','-parallel','2'],
 'fuzz-model':['go','test','./internal/model','-run','^$','-fuzz','FuzzDecode','-fuzztime','10s','-parallel','2'],
 'fuzz-collector':['go','test','./internal/collector','-run','^$','-fuzz','FuzzArchive','-fuzztime','10s','-parallel','2'],
 'fuzz-policy':['go','test','./internal/analysis','-run','^$','-fuzz','Fuzz','-fuzztime','10s','-parallel','2']
}
name=sys.argv[1];cmd=commands[name];env=os.environ.copy()
if name=='race':
 env['CGO_ENABLED']='1'
 env['CC']=str(next(Path('.tools').glob('llvm*/bin/x86_64-w64-mingw32-clang.exe')).resolve())
begin=time.perf_counter()
p=subprocess.run(cmd,capture_output=True,env=env,timeout=300)
record=dict(command=cmd,exit=p.returncode,seconds=time.perf_counter()-begin,stdout=p.stdout.decode('utf8','replace'),stderr=p.stderr.decode('utf8','replace'))
(out/(name+'.json')).write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(name,p.returncode,record['seconds'],record['stdout'][-200:],record['stderr'][-200:])
raise SystemExit(p.returncode)


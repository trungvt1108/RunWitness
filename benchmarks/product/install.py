"""Clean Windows installation and all local analyst workflow commands."""
from pathlib import Path
import tempfile,subprocess,json,hashlib,os
import jsonschema
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
binary=Path('dist/v0.1.0-beta.1/runwitness-windows-amd64.exe').resolve();root=Path.cwd();records=[]
schema=json.loads(Path('schemas/report.schema.json').read_bytes())
def run(cmd,cwd,ok=(0,)):
 p=subprocess.run(list(map(str,cmd)),cwd=cwd,env=env,capture_output=True,timeout=120)
 records.append(dict(command=list(map(str,cmd)),code=p.returncode,stdout=p.stdout.decode('utf8','replace'),stderr=p.stderr.decode('utf8','replace')))
 if p.returncode not in ok:raise ValueError(records[-1])
 return p.stdout
with tempfile.TemporaryDirectory()as tmp:
 env=os.environ.copy()
 for key in ('GH_TOKEN','GITHUB_TOKEN'):env.pop(key,None)
 env['GOBIN']=tmp;env['CGO_ENABLED']='0'
 run(['go','mod','verify'],root)
 run(['go','install','-mod=readonly','-trimpath','-buildvcs=false','./cmd/runwitness'],root)
 exe=Path(tmp)/'runwitness.exe'
 if sha(exe)!=sha(binary):raise ValueError('install differs from measured binary')
 for args in [('version',),('doctor','--offline'),('incidents','list'),('incidents','validate',str(root/'benchmarks/samples/incident.json')),('demo','--offline','--output','case'),('triage','case'),('coverage','case'),('gaps','case')]:run([exe,*args],tmp)
 r=json.loads(run([exe,'report','case','--json'],tmp));jsonschema.Draft202012Validator(schema).validate(r)
 queue=json.loads(run([exe,'triage','case','--json'],tmp))
 for lead in r['leads']:run([exe,'explain',lead['id'],'--bundle','case'],tmp)
 for form in ('text','json','html','markdown'):run([exe,'export','case','--format',form,'--output','report.'+form],tmp)
 run([exe,'analyze','case'],tmp,ok=(3,));run([exe,'compare','case','case'],tmp)
 digest=sha(Path(tmp)/'case/manifest.json')
 run([exe,'verify','case','--strict','--digest',digest],tmp)
 run([exe,'verify','case','--strict','--digest','0'*64],tmp,ok=(4,))
 run([exe,'collect','--repo','OWNER/REPO','--incident','tj-actions-2025','--output','network-blocked','--offline'],tmp,ok=(5,))
 run([exe,'scan','--repo','OWNER/REPO','--offline'],tmp,ok=(5,))
 if (Path(tmp)/'report.json').read_bytes()!=(Path(tmp)/'case/report.json').read_bytes():raise ValueError('export mismatch')
jsonschema.Draft202012Validator.check_schema(schema)
Path('benchmarks/product/install-windows.json').write_text(json.dumps(dict(candidate_sha256=sha(binary),schema='PASS',records=records),indent=2)+'\n',encoding='utf8')
print('Windows clean install, command examples, output formats, schema and digest checks passed')

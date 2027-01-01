"""Record real CLI output; compact JSON projections are explicitly labelled."""
from pathlib import Path
import subprocess,json,hashlib,tempfile,os
binary=Path('dist/v0.1.0-beta.1/runwitness-windows-amd64.exe').resolve()
events=[];calls=[]
def frame(at,command,output):
 events.append([at,'o','\x1b[2J\x1b[H$ '+command+'\r\n'+output.replace('\n','\r\n')])
def call(*args):
 p=subprocess.run([str(binary),*args],cwd=work,capture_output=True,env=env,timeout=30)
 if p.returncode not in (0,1,2,3):raise ValueError(p.stderr)
 calls.append(dict(args=args,code=p.returncode,stdout_sha256=hashlib.sha256(p.stdout).hexdigest(),stderr_sha256=hashlib.sha256(p.stderr).hexdigest()))
 return p.stdout.decode('utf8')
with tempfile.TemporaryDirectory()as work:
 env={k:os.environ[k]for k in ('SystemRoot','TEMP','TMP')if k in os.environ};env.update(PATH='',NO_COLOR='1')
 frame(0,'runwitness doctor --offline',call('doctor','--offline'))
 call('demo','--offline','--quiet','--output','demo-case')
 report=json.loads(call('report','demo-case','--json'))
 text='Real demo report, selected fields:\n'
 for f in report['findings']:
  text+=f"run {f['run']}.{f['attempt']} job {f['job']} | {f['execution']} | {f['verdict']}\n  SHA {f['sha'] or '(unresolved)'}\n"
 text+='\nJob inventory from the same report:\n'
 text+='\n'.join(f"run {j['run']}.{j['attempt']} job {j['job']} {j['name']}"for j in report['jobs'])
 frame(4,'runwitness demo --offline --output demo-case; report demo-case --json [selected fields]',text)
 frame(12,'runwitness triage demo-case',call('triage','demo-case'))
 lead=report['leads'][0]['id'];detail=json.loads(call('explain',lead,'--bundle','demo-case'))
 frame(18,'runwitness explain '+lead+' --bundle demo-case [selected fields]',json.dumps({k:detail['lead'][k]for k in ('id','priority','source_trust','evidence','next')},indent=2))
 digest=hashlib.sha256((Path(work)/'demo-case/manifest.json').read_bytes()).hexdigest()
 frame(24,'runwitness verify demo-case --strict --digest '+digest,call('verify','demo-case','--strict','--digest',digest))
 frame(28,'runwitness version',call('version'))
header=dict(version=2,width=112,height=27,timestamp=1798800000,env=dict(TERM='xterm-256color'),title='RunWitness offline triage; real CLI with labelled projections')
cast=Path('docs/media/product.cast');cast.write_text('\n'.join(json.dumps(x,ensure_ascii=False)for x in [header,*events])+'\n',encoding='utf8',newline='\n')
meta=dict(candidate_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),cast_sha256=hashlib.sha256(cast.read_bytes()).hexdigest(),calls=calls,projection='Only report/explain JSON fields are selected for readability; no output is invented.',audio=False)
Path('docs/media/product-recording.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
print('Recorded',len(calls),'real calls; timeline28s plus final frame')

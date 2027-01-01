"""Run the actual native binary and verify an offline analyst handoff."""
from pathlib import Path
import hashlib,json,os,platform,subprocess,tempfile
root=Path.cwd();binary=(root/('runwitness-ci.exe'if os.name=='nt'else 'runwitness-ci')).resolve()
rows=[]
with tempfile.TemporaryDirectory()as temp:
 def run(*args,ok=(0,)):
  p=subprocess.run([str(binary),*args],cwd=temp,capture_output=True,timeout=60)
  if p.returncode not in ok:raise ValueError((args,p.returncode,p.stderr.decode('utf8','replace')))
  rows.append(dict(args=args,code=p.returncode,stdout_sha256=hashlib.sha256(p.stdout).hexdigest()))
  return p.stdout
 doctor=json.loads(run('doctor','--offline','--json'))
 run('demo','--offline','--output','case')
 report=json.loads(run('report','case','--json'));run('triage','case');run('triage','case','--json')
 run('explain',report['leads'][0]['id'],'--bundle','case');run('coverage','case');run('gaps','case')
 run('export','case','--format','html','--output','report.html');run('export','case','--format','markdown','--output','report.md')
 digest=hashlib.sha256((Path(temp)/'case/manifest.json').read_bytes()).hexdigest()
 run('verify','case','--strict','--digest',digest);run('verify','case','--strict','--digest','0'*64,ok=(4,))
 if report['affected']or report['decision']!='ABSTAIN':raise ValueError('unsupported forensic assertion')
body=dict(platform=doctor,candidate_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),native_runtime='PASS',commands=rows)
print(json.dumps(body,indent=2))
summary=os.environ.get('GITHUB_STEP_SUMMARY')
if summary:
 with open(summary,'a',encoding='utf8')as f:f.write('Native runtime PASS: '+doctor['os']+'/'+doctor['arch']+'; offline demo, lead trace, reports and digest verification.\n\nBinary SHA-256: `'+body['candidate_sha256']+'`\n')

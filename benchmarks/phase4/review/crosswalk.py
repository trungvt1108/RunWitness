"""Reconstruct all retired phase3 failures without changing their oracle."""
from pathlib import Path
import json,gzip,csv,hashlib,subprocess,tempfile,sys
from concurrent.futures import ThreadPoolExecutor

here=Path(__file__).resolve().parent
p3=here.parents[1]/'phase3'
root=here.parents[2]
out=Path(sys.argv[2]) if len(sys.argv)>2 else here/'results'
binary=Path(sys.argv[1]).resolve()
load=lambda p:json.loads(p.read_bytes())
raw=lambda p:list(map(json.loads,gzip.open(p)))
legacy=list(csv.DictReader((p3.parent/'phase2/v2/independent/scores.csv').open()))
legacyraw=raw(p3/'v3/legacy/evidence.jsonl.gz')
legacycases=raw(p3.parent/'phase2/independent/cases.jsonl.gz')
index={a['id']:a for a in map(json.loads,(p3/'blind/final/index.jsonl').read_bytes().splitlines())}
schedule=list(map(json.loads,(p3/'blind/private/final.schedule.jsonl').read_bytes().splitlines()))
prior=raw(p3/'v3/final/evidence.jsonl.gz')
cases=[]
for s,a in zip(schedule,prior,strict=True):
 assert s['id']==a['id']
 if a['handler']!='positive' or s['actual']['entered']:continue
 key=a['id']
 item=index[key]
 source=(p3/'blind/final'/item['source']).read_bytes()
 incident=load(p3/'blind/final'/item['incident'])
 if not incident['sources']:incident['sources']=['https://example.org/research/offline-projection']
 cases.append(dict(id=key,kind='false_positive_16',family=s['family'],source=source,incident=incident,prior=a,schedule=s['schedule'],actual=s['actual'],oracle='abstain'))
assert len(cases)==16
for s,a,y in zip(legacy,legacyraw,legacycases,strict=True):
 assert s['id']==a['id']==y['id']
 if s['label']!='abstain' or a['main']=='abstain':continue
 cases.append(dict(id=s['id'],kind='cross_model_80',family=s['family'],source=json.dumps(y['data']).encode(),incident=y['incident'],prior=a,schedule={},actual=y['execution'],oracle=s['label']))
assert len(cases)==96

def analyze(c):
 with tempfile.TemporaryDirectory()as tmp:
  d=Path(tmp)
  (d/'input.json').write_bytes(c['source'])
  (d/'incident.json').write_text(json.dumps(c['incident']),encoding='utf8')
  proc=subprocess.run([binary,'import','input.json','--incident','incident.json','--step-model','--json','--output','case'],cwd=d,capture_output=True,timeout=40)
  assert proc.returncode in range(4),(c['id'],proc.stderr)
  r=json.loads(proc.stdout)
  findings=r['findings']
  oldbinary=(root/'dist/v0.1.0-dev.3/runwitness-windows-amd64.exe').resolve()
  before=subprocess.run([oldbinary,'import','input.json','--incident','incident.json','--step-model','--json','--output','before'],cwd=d,capture_output=True,timeout=40)
  assert before.returncode in range(4)
  oldreport=json.loads(before.stdout)
  claim=[f for f in oldreport['findings']if f['verdict']=='KNOWN_BAD_EXECUTION']
  if c['kind']=='cross_model_80':claim=oldreport['findings']
  jobs=[j for run in json.loads(c['source'])['runs']for a in run['history']for j in a['jobs']]
  observations=[dict(job=j['id'],steps=j['steps'],log_status=j['log_status'],log=j.get('log',''))for j in jobs]
  reason=[]
  if c['family'] in ('equal_times','precision','timestamp_boundary'):
   reason.append('Plaintext group ordinal and quantized times cannot authenticate a unique invocation or ordering.')
  if c['family'] in ('refs','matrix'):
   reason.append('Per-reference log identity and service step labels admit competing assignments.')
  if c['family'] in ('lost_attempt','subset_retry','cancel_uncertain'):
   reason.append('Open attempt or cancellation inventory prevents scope closure.')
  if c['family'] in ('cleanup_failure','partial_log'):
   reason.append('Lifecycle or missing channel remains unobserved. A success/failure row cannot attest code entry.')
  reason.append('No independently authenticated entry receipt is present. The source reports telemetry only.')
  row=dict(case=c['id'],group=c['kind'],family=c['family'],actual=json.dumps(c['actual'],separators=(',',':')),schedule=json.dumps(c['schedule'],separators=(',',':')),observable_evidence=json.dumps(observations,separators=(',',':')),claimed_action='|'.join(f.get('action','') for f in claim),claimed_sha='|'.join(f.get('sha')or ''for f in claim),claimed_stage='|'.join(f.get('stage')or ''for f in claim),supporting_evidence=json.dumps(dict(findings=claim,evidence=oldreport['evidence']),separators=(',',':')),contradictions=json.dumps(c['prior']['reasons']),invalid_join=' '.join(reason),original=c['prior']['handler']if c['kind']=='false_positive_16'else c['prior']['main'],corrected=r['decision'].lower(),corrected_main=r['main_decision'].lower(),conditional=r['conditional_main_dispatch'].lower(),source_trust='PLAINTEXT_UNAUTHENTICATED',assumptions='code entry; authentic actor; complete inventory; trustworthy ordering',regression_test='TestPlaintextNeverAuthenticatesEntry; TestUncertaintyAndDuplicatesCannotCreateSafety',binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest())
  assert row['corrected']!='positive' and row['corrected_main']!='positive'
  if c['kind']=='cross_model_80':assert row['corrected_main']=='abstain'
  return row,r
if __name__=='__main__':
 if not __debug__:raise ValueError('assertions required')
 out.mkdir(exist_ok=True)
 assert not list(out.iterdir()),'Choose a new empty report directory'
 with ThreadPoolExecutor(4)as pool:results=list(pool.map(analyze,cases))
 for kind in ['false_positive_16','cross_model_80']:
  rows=[r for r,_ in results if r['group']==kind]
  with (out/(kind+'.csv')).open('x',encoding='utf8',newline='')as fp:
   w=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
 with gzip.GzipFile(str(out/'reports.jsonl.gz'),'xb',mtime=0)as fp:
  for row,r in results:fp.write((json.dumps(dict(id=row['case'],report=r),separators=(',',':'))+'\n').encode())
 print('Validated 16 retired false positives and 80 cross-model mandatory withholds.')


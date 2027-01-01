"""Offline validation of the sealed synthetic observer and exact mutation budget."""
from pathlib import Path
import hashlib,json,csv,collections
here=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
def check():
 seal=(here/'observer-SEAL.sha256').read_text().split()[0]
 assert hashlib.sha256((here/'observer-manifest.json').read_bytes()).hexdigest()==seal
 manifest=read(here/'observer-manifest.json')
 for name,sha in manifest['files'].items():
  path=here/name
  assert path.resolve().is_relative_to(here)
  assert hashlib.sha256(path.read_bytes()).hexdigest()==sha,name
 mutations=[json.loads(b)for b in (here/'mutations.jsonl').read_bytes().splitlines()]
 assert collections.Counter(a['kind']for a in mutations)=={'dispatch':48,'rerun':8,'cancel':8}
 assert len({a['trial']for a in mutations if a['kind']=='dispatch'})==48
 assert len({a['run']for a in mutations if a['kind']=='rerun'})==8
 runs=read(here/'runs.json')
 assert len(runs)==48 and len({x['run']['id']for x in runs})==48
 assert all(x['run']['status']=='completed' for x in runs)
 assert sum(x['run']['run_attempt']for x in runs)==56
 oracle=read(here/'oracle.json')
 with (here/'oracle-jobs.csv').open(encoding='utf8',newline='')as f:table=list(csv.DictReader(f))
 assert len(table)==sum(len(x['jobs'])for x in oracle)==96
 assert sum(x['carried']=='True' for x in table)==8
 counts=collections.Counter()
 for row in table:
  run=next(r for r in oracle if r['run']==int(row['run']))
  job=next(j for j in run['jobs']if j['job']==int(row['job'])and j['attempt']==int(row['attempt']))
  stages=collections.Counter(x['stage']for x in job['observed'])
  assert job['log_sha256']==row['digest']
  assert all(int(row[k])==stages[k]for k in ('pre','main','post','composite'))
  if row['carried']=='True':
   old=next(j for j in run['jobs']if j['attempt']<job['attempt'] and j['name']==job['name'])
   assert old['log_sha256']==job['log_sha256'] and (old['started'],old['completed'])==(job['started'],job['completed'])
   assert job['completed']<job['attempt_started']
  for stage in ('pre','main','post','composite'):counts[('carried_'if row['carried']=='True'else 'new_')+stage]+=stages[stage]
 summary=read(here/'summary.json')
 assert dict(counts)==summary['stages']
 assert len(list(here.glob('*.archive.json')))==56
 print('Verified 48 dispatches + 8 reruns, 56 archive receipts, 96 active observations, 8 historical carried rows.')
if __name__=='__main__':
 if not __debug__:raise SystemExit('assertions required')
 check()

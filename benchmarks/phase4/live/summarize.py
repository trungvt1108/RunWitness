"""Recompute the independent synthetic observer from retained receipts."""
from pathlib import Path
import json,csv,collections,hashlib,sys
here=Path(__file__).resolve().parent
raw=Path('dist/phase4-live')
def read(p):return json.loads(p.read_bytes())
def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n',encoding='utf8')
def main():
 oracle=read(here/'oracle.json')
 plan=read(here/'plan.json')
 mutations=[json.loads(l)for l in (here/'mutations.jsonl').read_bytes().splitlines()]
 assert len(oracle)==48 and len({r['run']for r in oracle})==48
 assert collections.Counter(t['kind']for t in mutations)['dispatch']==48
 assert collections.Counter(t['kind']for t in mutations)['rerun']==8
 assert sum(t['attempts']for t in oracle)==56
 jobs=[];counter=collections.Counter();carried=0
 for run in oracle:
  for j in run['jobs']:
   path=raw/(str(j['job'])+'.log')
   if path.exists():assert hashlib.sha256(path.read_bytes()).hexdigest()==j['log_sha256']
   older=next((k for k in run['jobs']if k['attempt']<j['attempt'] and k['name']==j['name'] and k['log_sha256']==j['log_sha256'] and k['started']==j['started']and k['completed']==j['completed']),None)
   carry=older is not None and j['completed']<j['attempt_started']
   carried+=carry
   assert j['head']==plan['workflow_sha']
   assert j['listed_attempt']==j['attempt']
   phases=collections.Counter(x['stage']for x in j['observed'])
   for stage in ['pre','main','post','composite']:
    counter[('carried_'if carry else 'new_')+stage]+=phases[stage]
   jobs.append(dict(trial=run['trial'],mode=run['mode'],run=run['run'],attempt=j['attempt'],job=j['job'],name=j['name'],conclusion=j['conclusion'],carried=carry,pre=phases['pre'],main=phases['main'],post=phases['post'],composite=phases['composite'],digest=j['log_sha256']))
 with (here/'oracle-jobs.csv').open('w',newline='',encoding='utf8')as f:
  w=csv.DictWriter(f,list(jobs[0]));w.writeheader();w.writerows(jobs)
 totals=dict(dispatches=48,reruns=8,attempts=56,cancellations=sum(t['kind']=='cancel'for t in mutations),active_job_receipts=len(jobs),carried_active=carried,stages=dict(counter),run_conclusions=dict(collections.Counter(r['status']for r in oracle)),modes=dict(collections.Counter(r['mode']for r in oracle)),jobs_by_mode={m:len([j for j in jobs if j['mode']==m])for m in plan_modes(plan)})
 write(here/'summary.json',totals)
 print(json.dumps(totals,indent=2))
def plan_modes(p):return sorted({r['mode']for r in p['rows']})
if __name__=='__main__':main()

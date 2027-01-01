"""Authorized Phase4 scheduler. Mutations are bounded by the durable ledger."""
from pathlib import Path
import json,subprocess,time,uuid,hashlib,re,sys,concurrent.futures,zipfile,io
repo='trungvt1108/runwitness-lab'
here=Path(__file__).resolve().parent
raw=Path('dist/phase4-live')
here.mkdir(parents=True,exist_ok=True)
raw.mkdir(parents=True,exist_ok=True)
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf8')
def api(route,method='GET',body=None):
 args=['gh','api','repos/'+repo+('/'+route if route else ''),'--method',method,'--allow-escape-sequences']
 if body is not None:args+=['--input','-']
 p=subprocess.run(args,input=json.dumps(body).encode() if body else None,capture_output=True,timeout=90)
 if p.returncode:raise RuntimeError(method+' '+route+' '+p.stderr.decode('utf8','replace')[-130:])
 return p.stdout
def get(route):return json.loads(api(route))
def sha(b):return hashlib.sha256(b).hexdigest()
def append(x):
 with (here/'mutations.jsonl').open('a',encoding='utf8')as f:f.write(json.dumps(x)+'\n')
def schedule():
 assert get('')['visibility']=='public'
 plan=here/'plan.json'
 if not plan.exists():
  token='p4-'+uuid.uuid4().hex[:12]
  rows=[dict(trial=token+'-'+str(k).zfill(2),mode=mode,variant=('cancel' if k%2==0 else 'failure') if mode=='post' else 'plain') for k,mode in enumerate(['normal','spoof','duplicate','nested','post','partial']*8)]
  write(plan,dict(repo=repo,count=48,reruns=8,runner='ubuntu-latest',action_sha='4fbc38b06d0b2eeb5a9da18af51921189b62e936',workflow_sha='936f0d626b04c002fd670c2b4a5702c72ce2f9f8',rows=rows))
 rows=json.loads(plan.read_bytes())['rows']
 ledger=here/'mutations.jsonl'
 done=[json.loads(x)for x in ledger.read_bytes().splitlines()]if ledger.exists()else []
 for row in rows:
  if any(x.get('trial')==row['trial'] and x['kind']=='dispatch'for x in done):continue
  assert len([x for x in done if x['kind']=='dispatch'])<48
  record=dict(kind='dispatch',time=time.time(),**row)
  append(record);done.append(record)
  api('actions/workflows/phase4.yml/dispatches','POST',dict(ref='main',inputs=row))
  print('dispatched',row['trial'],flush=True)
 partial=set(x['run']for x in done if x['kind']=='rerun')
 canceled=set(x['run']for x in done if x['kind']=='cancel')
 started=time.time()
 while True:
  population=get('actions/workflows/phase4.yml/runs?per_page=100')['workflow_runs']
  found={row['trial']:next((r for r in population if r['display_title']=='RW4 '+row['trial']+' '+row['mode']),None)for row in rows}
  for row in rows:
   run=found[row['trial']]
   if not run:continue
   rid=run['id']
   if row['mode']=='post' and row['variant']=='cancel' and rid not in canceled and run['status']=='in_progress':
    jobs=get('actions/runs/'+str(rid)+'/jobs?per_page=100')['jobs']
    if any(any(s['name']=='Shared label' and s['status']=='completed'for s in j.get('steps',[]))for j in jobs):
     append(dict(kind='cancel',run=rid,time=time.time()));canceled.add(rid)
     api('actions/runs/'+str(rid)+'/cancel','POST')
   if row['mode']=='partial' and run['status']=='completed' and run['run_attempt']==1 and rid not in partial:
    assert len(partial)<8
    if run['conclusion']!='failure':raise RuntimeError('partial must fail first')
    append(dict(kind='rerun',run=rid,time=time.time()));partial.add(rid)
    api('actions/runs/'+str(rid)+'/rerun-failed-jobs','POST')
  complete=[r for r in found.values()if r and r['status']=='completed' and (r['display_title'].split()[-1]!='partial' or r['run_attempt']==2)]
  print('complete',len(complete),'of 48','reruns',len(partial),'cancel',len(canceled),flush=True)
  write(here/'runs.json',[dict(trial=row['trial'],mode=row['mode'],variant=row['variant'],run=found[row['trial']])for row in rows])
  if len(complete)==48 and len(partial)==8:break
  if time.time()-started>3600:raise RuntimeError('bounded monitoring interval elapsed')
  time.sleep(20)
 collect()
def collect():
 rows=json.loads((here/'runs.json').read_bytes())
 def one(row):
  run=row['run'];rid=run['id'];observations=[]
  write(raw/(str(rid)+'.run.json'),get('actions/runs/'+str(rid)))
  for n in range(1,run['run_attempt']+1):
   route='actions/runs/'+str(rid)+'/attempts/'+str(n)
   meta=get(route)
   jobs=get(route+'/jobs?per_page=100')
   write(raw/(str(rid)+'-'+str(n)+'.attempt.json'),meta)
   write(raw/(str(rid)+'-'+str(n)+'.jobs.json'),jobs)
   archive=api(route+'/logs')
   (raw/(str(rid)+'-'+str(n)+'.zip')).write_bytes(archive)
   with zipfile.ZipFile(io.BytesIO(archive))as z:
    members=[dict(name=i.filename,size=i.file_size,sha256=sha(z.read(i)))for i in z.infolist()]
   for job in jobs['jobs']:
    if job['conclusion']=='skipped':continue
    body=api('actions/jobs/'+str(job['id'])+'/logs')
    (raw/(str(job['id'])+'.log')).write_bytes(body)
    entries=[]
    for line in body.decode('utf8','replace').splitlines():
     m=re.match(r'^(\S+) RW4_ORACLE (pre|main|post|composite) entered$',line)
     if m:entries.append(dict(time=m[1],stage=m[2]))
    observations.append(dict(run=rid,attempt=n,attempt_started=meta['run_started_at'],job=job['id'],name=job['name'],conclusion=job['conclusion'],started=job['started_at'],completed=job['completed_at'],head=job['head_sha'],listed_attempt=job.get('run_attempt'),log_sha256=sha(body),observed=entries,steps=job.get('steps',[])))
   write(here/(str(rid)+'-'+str(n)+'.archive.json'),dict(run=rid,attempt=n,sha256=sha(archive),members=members))
  return dict(trial=row['trial'],mode=row['mode'],variant=row['variant'],run=rid,attempts=run['run_attempt'],workflow=run['path'],head=run['head_sha'],status=run['conclusion'],jobs=observations)
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  outcomes=list(pool.map(one,rows))
 write(here/'oracle.json',outcomes)
 print('collected',len(outcomes),'runs',sum(x['attempts']for x in outcomes),'attempts',sum(len(x['jobs'])for x in outcomes),'active rows',flush=True)
if __name__=='__main__':
 if '--collect' in sys.argv:collect()
 else:schedule()

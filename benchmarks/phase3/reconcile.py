"""Read only the scheduled lab runs. Never persist raw job or archive bodies."""
import json,base64,sys,hashlib,csv,subprocess as sp,zipfile,io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
lab=here.parent/'phase2/v2/live'
target="trungvt1108/runwitness-lab"
rows=list(csv.DictReader(open(lab/'attempts.csv')))
source=json.loads((lab/'case/source.json').read_bytes())
assert source['repo']==target
def fetch(route):
    args=['gh','api','repos/'+target+'/'+route,'--allow-escape-sequences']
    p=sp.run(args,capture_output=True,timeout=60)
    if p.returncode: raise RuntimeError('unable to read '+route)
    return p.stdout
def sha(x):return hashlib.sha256(x).hexdigest()

def check(run):
    prefix='actions/runs/'+str(run['id'])
    traces=[]
    for attempt in run["history"]:
        n=attempt["number"]
        path=prefix+'/attempts/'+str(n)
        meta=json.loads(fetch(path))
        assert meta['id']==run['id'] and meta['run_attempt']==n and meta['head_sha']==run['head']
        live=json.loads(fetch(path+'/jobs?per_page=100'))['jobs']
        assert {item['id'] for item in live}=={item['id'] for item in attempt['jobs']}
        observations=dict(parent=run['id'],head=run['head'],attempt=n,path=meta['path'],started=meta['run_started_at'],jobs=[])
        if run['attempts']==1:
            for w in meta.get("referenced_workflows",[]):
                if not w['path'].startswith(target+'/.github/workflows/') or w['sha']!=run['head']:raise ValueError('no cross-repo')
                name=w['path'].split('@')[0].split('/')[-1]
                content=json.loads(fetch('contents/.github/workflows/'+name+'?ref='+w['sha']))
                body=base64.b64decode(content['content'])
                assert sha(body.replace(b'\r\n',b'\n'))==sha((here/'workflows'/name).read_bytes().replace(b'\r\n',b'\n'))
                observations["callee"]=dict(path=name,sha=w['sha'],content_sha256=sha(body))
        else:
            archive=fetch(path+'/logs')
            z=zipfile.ZipFile(io.BytesIO(archive))
            observations.update(archive_sha=sha(archive),roots={f.filename:sha(z.read(f)) for f in z.infolist() if '/' not in f.filename and f.filename.endswith('.txt')})
        for job in live:
            if job['conclusion']=='skipped':continue
            archived=next(j for j in attempt['jobs'] if j['id']==job['id'])
            digest=sha(fetch('actions/jobs/'+str(job['id'])+'/logs'))
            observations['jobs'].append(dict(id=job['id'],listed=job.get('run_attempt'),parent=job['run_id'],head=job['head_sha'],started=job['started_at'],finished=job['completed_at'],name=job['name'],digest=digest,original=archived.get('digest'),unchanged=digest==archived.get('digest')))
        traces.append(observations)
    return traces

if __name__=='__main__':
    cases=[r for r in source['runs'] if any(int(x['run'])==r['id'] and x['mode'] in ('reuse','partial') for x in rows)]
    assert len(cases)==8
    with ThreadPoolExecutor(3) as pool:
        results=sum(pool.map(check,cases),[])
    with (Path(sys.argv[1]) if len(sys.argv)>1 else here/'historical.json').open('x',encoding="utf8",newline="\n") as fp:
        json.dump(results,fp,indent=2)
    print(len(results),sum(len(r['jobs']) for r in results),sum(j['unchanged'] for r in results for j in r['jobs']))

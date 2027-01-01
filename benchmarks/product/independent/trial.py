"""Run an isolated CLI split without reading labels or schedule data."""
from pathlib import Path
import concurrent.futures,gzip,hashlib,json,os,subprocess,sys,tempfile,time
ROOT=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def wire(x):return(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def write(path,data):
    with path.open('xb')as f:f.write(wire(data))
def measure(binary,item,base):
    a,b=(base/item['source']).read_bytes(),(base/item['incident']).read_bytes()
    if sha(a)!=item['source_sha256']or sha(b)!=item['incident_sha256']:raise ValueError('input changed')
    with tempfile.TemporaryDirectory()as tmp:
        p=Path(tmp);(p/'source.json').write_bytes(a);(p/'incident.json').write_bytes(b)
        env={k:os.environ[k]for k in ('SystemRoot','TEMP','TMP')if k in os.environ}
        env.update(PATH='',HOME=tmp,USERPROFILE=tmp)
        begin=time.perf_counter_ns()
        try:r=subprocess.run([binary,'import','source.json','--incident','incident.json','--output','case','--json'],cwd=p,env=env,capture_output=True,timeout=45)
        except (OSError,subprocess.TimeoutExpired):return dict(id=item['id'],error='crash')
        if r.returncode not in (0,1,2,3):return dict(id=item['id'],error='import_failure',code=r.returncode,diagnostic=r.stderr.decode('utf8','replace')[:200])
        try:
            report=json.loads(r.stdout)
            if report['decision']not in ('POSITIVE','NEGATIVE','ABSTAIN')or not isinstance(report['leads'],list):raise ValueError()
        except (ValueError,KeyError,TypeError):return dict(id=item['id'],error='invalid')
        return dict(id=item['id'],code=r.returncode,ns=time.perf_counter_ns()-begin,stdout_sha256=sha(r.stdout),report=report)
def run(binary,split,out):
    binary=Path(binary).resolve();out=Path(out)
    if split not in ('validation','final'):raise ValueError('split')
    base=ROOT/split;items=[json.loads(x)for x in (base/'index.jsonl').read_bytes().splitlines()]
    count=dict(validation=96,final=384)[split]
    if len(items)!=count or len({x['id']for x in items})!=count:raise ValueError('population')
    seal=(ROOT/'SEAL.sha256').read_text().split()[0]
    if sha((ROOT/'manifest.json').read_bytes())!=seal:raise ValueError('seal')
    out.mkdir(parents=True,exist_ok=False)
    lock=dict(split=split,count=count,candidate_sha256=sha(binary.read_bytes()),seal_sha256=seal,adapter_sha256=sha(Path(__file__).read_bytes()))
    write(out/'lock.json',lock)
    with concurrent.futures.ThreadPoolExecutor(4)as pool,gzip.GzipFile(str(out/'raw.jsonl.gz'),'xb',mtime=0)as raw,(out/'predictions.jsonl').open('xb')as predictions:
        for result in pool.map(lambda row:measure(str(binary),row,base),items):
            raw.write(wire(result))
            if 'error'not in result:predictions.write(wire(result))
    if sha(binary.read_bytes())!=lock['candidate_sha256']:raise ValueError('candidate changed')
    with gzip.open(out/'raw.jsonl.gz')as f:rows=[json.loads(x)for x in f]
    errors=[x for x in rows if 'error'in x]
    write(out/'closures.json',dict(valid=not errors,count=len(rows),crashes=sum(x['error']=='crash'for x in errors),import_failures=sum(x['error']=='import_failure'for x in errors),invalid=sum(x['error']=='invalid'for x in errors),missing=len(errors),duplicates=0,raw_sha256=sha((out/'raw.jsonl.gz').read_bytes()),predictions_sha256=sha((out/'predictions.jsonl').read_bytes())))
    print(split,len(rows),'records',len(errors),'errors')
    if errors:raise SystemExit(2)
if __name__=='__main__':
    if not __debug__:raise ValueError('assertions required')
    run(*sys.argv[1:])


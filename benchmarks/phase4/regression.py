"""Run retired Phase2/3 populations against a locked binary, then compare saved obligations."""
from pathlib import Path
import argparse,json,gzip,hashlib,subprocess,tempfile,time,os,concurrent.futures,collections,csv
here=Path(__file__).resolve().parent
root=here.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
def records(split):
 if split=='phase2':
  for x in map(json.loads,gzip.open(root/'benchmarks/phase2/independent/cases.jsonl.gz')):
   yield x['id'],json.dumps(x['data']).encode(),json.dumps(x['incident']).encode()
 else:
  base=root/'benchmarks/phase3/blind/final'
  for x in map(json.loads,(base/'index.jsonl').read_bytes().splitlines()):
   a,b=(base/x['source']).read_bytes(),(base/x['incident']).read_bytes()
   assert sha(a)==x['source_sha256']and sha(b)==x['incident_sha256']
   yield x['id'],a,b
def measure(binary,record):
 key,source,incident=record
 p=json.loads(incident)
 if not p['sources']:p['sources']=['https://example.org/research/offline-projection']
 with tempfile.TemporaryDirectory()as tmp:
  d=Path(tmp)
  (d/'source.json').write_bytes(source);(d/'incident.json').write_text(json.dumps(p),encoding='utf8')
  begin=time.perf_counter_ns()
  proc=subprocess.run([binary,'import','source.json','--incident','incident.json','--output','case','--json','--step-model'],cwd=d,capture_output=True,timeout=45,env={k:os.environ[k]for k in ('SystemRoot','TEMP','TMP')if k in os.environ})
  if proc.returncode not in (0,1,2,3):raise ValueError((key,proc.returncode,proc.stderr[:160]))
  report=json.loads(proc.stdout)
  return dict(id=key,ns=time.perf_counter_ns()-begin,code=proc.returncode,report=report,digest=sha(proc.stdout))
def main():
 p=argparse.ArgumentParser();p.add_argument('binary',type=Path);p.add_argument('split',choices=['phase2','phase3']);p.add_argument('output',type=Path);a=p.parse_args()
 binary=a.binary.resolve();before=sha(binary.read_bytes());data=list(records(a.split))
 assert len(data)==dict(phase2=1728,phase3=1408)[a.split]
 a.output.mkdir(parents=True,exist_ok=False)
 lock=dict(binary=before,split=a.split,count=len(data),harness=sha(Path(__file__).read_bytes()),inputs=sha(b''.join((key+sha(x)+sha(y)).encode()for key,x,y in data)))
 (a.output/'lock.json').write_text(json.dumps(lock,indent=2),encoding='utf8')
 with concurrent.futures.ThreadPoolExecutor(4)as pool,gzip.GzipFile(str(a.output/'raw.jsonl.gz'),'xb',mtime=0)as f:
  for x in pool.map(lambda row:measure(str(binary),row),data):f.write((json.dumps(x,separators=(',',':'))+'\n').encode())
 assert before==sha(binary.read_bytes())
 rows=list(map(json.loads,gzip.open(a.output/'raw.jsonl.gz')))
 assert len(rows)==len(data)and len({x['id']for x in rows})==len(data)
 counts=collections.Counter(x['report']['decision']for x in rows)
 (a.output/'closure.json').write_text(json.dumps(dict(count=len(rows),raw=sha((a.output/'raw.jsonl.gz').read_bytes()),decisions=dict(counts),errors=0),indent=2),encoding='utf8')
 print(a.split,len(rows),dict(counts))
if __name__=='__main__':
 if not __debug__:raise ValueError('assertions required')
 main()


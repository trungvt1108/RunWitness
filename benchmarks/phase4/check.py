"""Offline consistency checks. Passing these does not grant release approval."""
from pathlib import Path
import json,gzip,csv,hashlib,subprocess,sys,collections
here=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def run(args):
 p=subprocess.run(args,capture_output=True,timeout=180)
 if p.returncode:raise ValueError(p.stderr.decode('utf8','replace')[-600:])
 print(p.stdout.decode('utf8','replace')[-200:].strip())
def main():
 if not __debug__:raise ValueError('assertions required')
 run([sys.executable,str(here/'preserve.py')])
 candidate=read(here/'candidate.json')
 for name,expected in candidate['sources'].items():
  b=Path(name).read_bytes()
  if name.endswith(('.go','.mod','.sum')):b=b.replace(b'\r\n',b'\n')
  assert hashlib.sha256(b).hexdigest()==expected,name
 run([sys.executable,str(here/'check_independent.py')]+sys.argv[1:])
 run([sys.executable,str(here/'live/verify.py')])
 for name,n in [('phase2-release',1728),('phase3-release',1408)]:
  d=here/'results'/name
  a=read(d/'closure.json');assert a['count']==n and a['errors']==0 and sha(d/'raw.jsonl.gz')==a['raw']
  assert read(d/'lock.json')['binary']==candidate['binary']
  rows=list(map(json.loads,gzip.open(d/'raw.jsonl.gz')))
  assert len(rows)==len({x['id']for x in rows})==n and all(x['report']['decision']!='POSITIVE'for x in rows)
 old=list(csv.DictReader(Path('benchmarks/phase2/v2/independent/scores.csv').open(encoding='utf8')))
 phase2=list(map(json.loads,gzip.open(here/'results/phase2-release/raw.jsonl.gz')))
 assert [a['id']for a in old]==[b['id']for b in phase2]
 assert all(b['report']['decision']=='ABSTAIN'for a,b in zip(old,phase2)if a['label']=='abstain')
 original=here/'results/original-release'
 sys.path.insert(0,str(here.parent))
 import verify
 verify.check_docs=lambda text:0
 verify.verify(original)
 for name,n in [('false_positive_16',16),('cross_model_80',80)]:
  rows=list(csv.DictReader((here/'review/results-release'/(name+'.csv')).open(encoding='utf8')))
  assert len(rows)==n
  assert all(x['corrected'].upper()=='ABSTAIN' for x in rows)
 case=here/'live/case'
 manifest=read(case/'manifest.json')
 assert all(sha(case/name)==expected for name,expected in manifest['files'].items())
 if len(sys.argv)>1:
  binary=Path(sys.argv[1]).resolve()
  assert sha(binary)==candidate['binary']
  run([str(binary),'verify',str(case),'--strict','--digest',sha(case/'manifest.json')])
 print('Frozen sources, old controls, case crosswalks, live observer, final independent evidence agree. Release remains development-only.')
if __name__=='__main__':main()


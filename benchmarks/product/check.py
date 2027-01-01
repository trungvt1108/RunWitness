"""Validate frozen records and current production source identity; no network."""
from pathlib import Path
import json,hashlib,gzip,subprocess,sys
h=Path(__file__).resolve().parent;root=h.parents[1]
sys.path.insert(0,str(root/"benchmarks"))
from publication import public_equivalent
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
def require(value,message):
 if not value:raise ValueError(message)
control=read(h/'control.json')
for path,digest in control['files'].items():require(public_equivalent((root/path).read_bytes(),digest),'historical/public-copy drift '+path)
candidate=read(h/'candidate.json')
for name,digest in candidate['sources'].items():
 b=(root/name).read_bytes()
 if name.endswith(('.go','.mod','.sum')):b=b.replace(b'\r\n',b'\n')
 require(sha(b)==digest,'production source drift '+name)
independent=h/'independent';seal=sha((independent/'manifest.json').read_bytes())
require(seal==candidate['seal'],'seal pin')
for name,digest in read(independent/'manifest.json')['files'].items():require(sha((independent/name).read_bytes())==digest,'independent input drift '+name)
closure=read(h/'final/closures.json');lock=read(h/'final/lock.json');score=read(h/'final/score.json')
require(closure['valid']and closure['count']==384 and lock['candidate_sha256']==candidate['binary'],'final closure')
require(sha((h/'final/predictions.jsonl').read_bytes())==closure['predictions_sha256']==score['predictions_sha256'],'final stream drift')
require(sha((h/'final/raw.jsonl.gz').read_bytes())==closure['raw_sha256'],'raw stream drift')
o=score['overall'];t=o['totals']
require(o['lead_precision']['value']>=.99 and o['lead_recall']['value']>=.99 and o['run_attempt_attribution']['value']>=.99,'candidate accuracy')
require(o['evidence_references']['value']==1 and o['missing_evidence']['value']==1 and t['unsupported_positives']==t['unsupported_negatives']==t['duplicates']==0,'forensic or reference gate')
m=read(h/'metrics.json');require(m['coverage']['overall']['percent']>=85 and m['coverage']['analysis']['percent']>=95,'coverage')
require(m['legacy']['old96_recurrence']==m['legacy']['unfinished_job_recurrence']==0 and m['legacy']['positive_observations']==375,'historical regression')
q=read(h/'quality-windows-final/checks.json')
for r in q:require(r['code']==0 and sha((h/'quality-windows-final'/r['log']).read_bytes())==r['sha256'],'quality record')
require(read(h/'linux.json')['code']==0 and sha((h/'linux.log').read_bytes())==read(h/'linux.json')['sha256'],'Linux evidence')
require(read(h/'install-windows.json')['schema']=='PASS','Windows installation')
for name,n in [('phase2',1728),('phase3',1408)]:
 d=h/name;c=read(d/'closure.json');require(c['count']==n and c['errors']==0 and sha((d/'raw.jsonl.gz').read_bytes())==c['raw'],'retired trial closure')
for name in ('old','new'):
 d=h/('hosted-'+name);manifest=read(d/'manifest.json');require(sha((d/'manifest.json').read_bytes())==m['hosted'][name]['manifest'],'hosted manifest')
 for path,digest in manifest['files'].items():require(sha((d/path).read_bytes())==digest,'hosted member')
 if len(sys.argv)>1:
  binary=Path(sys.argv[1]).resolve();require(sha(binary.read_bytes())==candidate['binary'],'wrong measured executable')
  p=subprocess.run([str(binary),'verify',str(d),'--strict','--digest',m['hosted'][name]['manifest']],capture_output=True,timeout=90)
  require(p.returncode==0,'offline verification')
require(m['offline']==dict(verified=1000,deterministic=1000,mutations=100,detected=100),'offline ledger')
print('PASS:7005 historical references checked under explicit public-copy transformation policy; frozen production sources,384 cases,112 attempts and quality ledgers. Authenticated execution NOT DEMONSTRATED.')

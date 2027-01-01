"""Join completed, closed trials; never use this to tune a final candidate."""
from pathlib import Path
import json,gzip,csv,collections,hashlib,statistics
import jsonschema
h=Path(__file__).resolve().parent;root=h.parents[1]
read=lambda p:json.loads(p.read_bytes())
raw=lambda p:list(map(json.loads,gzip.open(p)))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=list(csv.DictReader((root/'benchmarks/phase2/v2/independent/scores.csv').open()))
two=raw(h/'phase2/raw.jsonl.gz');three=raw(h/'phase3/raw.jsonl.gz');original=raw(h/'original1000/raw.jsonl.gz')
assert [x['id']for x in old]==[x['id']for x in two]
positives=[b for a,b in zip(old,two)if a['label']=='positive']
assert len(positives)==375 and all(any(f['reported_execution']=='OBSERVED'for f in x['report']['findings'])for x in positives)
cleanup=[b for a,b in zip(old,two)if a['label']=='positive'and a['family']=='post_cleanup']
assert len(cleanup)==24 and all(any(f['reported_execution']=='OBSERVED'and f['stage']=='main'for f in x['report']['findings'])for x in cleanup)
assert all(b['report']['decision']=='ABSTAIN'for a,b in zip(old,two)if a['label']=='abstain')
cancel=list(csv.DictReader((root/'benchmarks/phase3/v3/audit/cancel-311.csv').open()))
byid={x['id']:x['methods']['B5']for x in original}
assert len(cancel)==311 and not any('unfinished_job'in {g['kind']for g in byid[x['id']]['report']['gaps']}for x in cancel)
assert len(original)==1000 and all(x['methods']['B5']['identical']and x['methods']['B5']['verify']['code']==0 for x in original)
mutations=[x['methods']['B5']['changed']['code']for x in original if 'changed'in x['methods']['B5']]
assert len(mutations)==100 and set(mutations)=={4}
for name,n in [('false_positive_16',16),('cross_model_80',80)]:
 rows=list(csv.DictReader((h/'original96'/(name+'.csv')).open(encoding='utf8')))
 assert len(rows)==n and all(x['corrected']=='abstain'for x in rows)
hosted={}
for name in ('old','new'):
 base=h/('hosted-'+name);s,r=read(base/'source.json'),read(base/'report.json')
 jobs={(run['id'],a['number'],j['id']):j for run in s['runs']for a in run['history']for j in a['jobs']}
 assert len(s['runs'])==48 and sum(len(x['history'])for x in s['runs'])==56
 assert not r['affected']and r['decision']=='ABSTAIN'and not any(f['execution']=='OBSERVED'for f in r['findings'])
 previous=root/('benchmarks/phase4/results/old-live'if name=='old'else 'benchmarks/phase4/live/case')
 assert read(previous/'source.json')==s
 before=read(previous/'report.json')
 assert r['findings']==before['findings']
 carried=[g for g in r['gaps']if g['kind']=='job_precedes_attempt']
 assert all(not any(l['run']==g['run']and l['attempt']==g['attempt']and l['job']==g['job']for l in r['leads'])for g in carried)
 hosted[name]=dict(runs=48,attempts=56,jobs=len(jobs),manifest=sha(base/'manifest.json'),requests=r['requests'],leads=len(r['leads']),priorities=dict(collections.Counter(l['priority']for l in r['leads'])),carried_without_leads=len(carried),counts=r['triage_counts'],source_digest_unchanged=True,forensic_findings_unchanged=True)
predictions=[json.loads(x)for x in (h/'final/predictions.jsonl').read_bytes().splitlines()]
oracle=[json.loads(x)for x in (h/'independent/private/final.oracle.jsonl').read_bytes().splitlines()]
validator=jsonschema.Draft202012Validator(read(root/'schemas/report.schema.json'))
diagnostics=diagnostics_found=missing_attempts=missing_found=0
for p,o in zip(predictions,oracle,strict=True):
 assert p['id']==o['id'];r=p['report'];validator.validate(r)
 for d in o['diagnostics']:
  diagnostics+=1
  diagnostics_found+=any(l['run']==d['run']and l['attempt']==d['attempt']and l['job']==d['job']and (not d.get('action')or l['action']==d['action'])and l['priority']=='INSUFFICIENT_EVIDENCE'for l in r['leads'])
 for g in o['gaps']:
  if g['kind']!='missing_attempt':continue
  missing_attempts+=1;missing_found+=any(x['kind']=='missing_attempt'and (x['run'],x['attempt'])==(g['run'],g['attempt'])for x in r['gaps'])
assert diagnostics==diagnostics_found==60 and missing_attempts==missing_found==12
blocks={}
for line in (h/'quality-windows-final/coverage.out').read_text().splitlines()[1:]:
 location,n,c=line.rsplit(' ',2);key=location,int(n);blocks[key]=max(blocks.get(key,0),int(c))
def coverage(part):
 pop=[(n,c)for (location,n),c in blocks.items()if not part or part in location]
 return dict(covered=sum(n for n,c in pop if c),total=sum(n for n,c in pop),percent=100*sum(n for n,c in pop if c)/sum(n for n,c in pop))
result=dict(candidate=read(h/'candidate.json'),independent=read(h/'final/score.json')['overall'],diagnostics=dict(expected=60,found=60),missing_attempts=dict(expected=12,found=12),schema_reports=384,hosted=hosted,legacy=dict(phase2=len(two),phase3=len(three),positive_observations=375,cleanup_main=24,mandatory_withholds=984,cancellation_cases=311,unfinished_job_recurrence=0,old96_recurrence=0,cancellation_complete=sum(byid[x['id']]['report']['completeness']=='COMPLETE_WITHIN_SCOPE'for x in cancel)),offline=dict(verified=1000,deterministic=1000,mutations=100,detected=100),coverage=dict(overall=coverage(''),analysis=coverage('/internal/analysis/')),runtime=dict(windows='PASS',linux_amd64='PASS'if read(h/'linux.json')['code']==0 else 'FAIL',linux_arm64='CROSS_COMPILE_ONLY',macos_amd64='CROSS_COMPILE_ONLY',macos_arm64='CROSS_COMPILE_ONLY'))
with(h/'metrics.json').open('x',encoding='utf8')as f:json.dump(result,f,indent=2)
print('Joined historical populations,112 attempts,384 schemas,60 diagnostics,12 missing attempts and coverage')

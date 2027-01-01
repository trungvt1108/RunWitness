from pathlib import Path
import json,csv,gzip,collections,hashlib
h=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
raw=lambda p:list(map(json.loads,gzip.open(p)))
r=read(h/'live/case/report.json');s=read(h/'live/case/source.json')
o=list(csv.DictReader((h/'live/oracle-jobs.csv').open()))
index={(run['id'],a['number'],j['id']):j for run in s['runs']for a in run['history']for j in a['jobs']}
rows=[]
for t in o:
 key=tuple(int(t[k])for k in ('run','attempt','job'))
 j=index[key]
 assert j['digest']==t['digest']
 facts=[f for f in r['findings']if (f['run'],f['attempt'],f['job'])==key]
 carried=t['carried']=='True'
 if carried:assert not facts
 rows.append(dict(run=key[0],attempt=key[1],job=key[2],carried=carried,main_markers=int(t['main']),pre_markers=int(t['pre']),post_markers=int(t['post']),main_reported=sum(f['stage']=='main'and f['execution']=='REPORTED'for f in facts),pre_reported=sum(f['stage']=='pre'and f['execution']=='REPORTED'for f in facts),confirmed=sum(f['execution']=='OBSERVED'for f in facts)))
assert len(rows)==96 and sum(x['carried']for x in rows)==8 and not any(x['confirmed']for x in rows)
with(h/'live/detector-join.csv').open('w',encoding='utf8',newline='')as f:
 w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
score=read(h/'results/independent-v3-final/score.json')
pred=[json.loads(b)for b in (h/'results/independent-v3-final/predictions.jsonl').read_bytes().splitlines()]
actual=[json.loads(b)for b in (h/'independent-v3/private/final.schedule.jsonl').read_bytes().splitlines()]
oracle=[json.loads(b)for b in (h/'independent-v3/private/final.oracle.jsonl').read_bytes().splitlines()]
assert [x['id']for x in pred]==[x['id']for x in actual]==[x['id']for x in oracle]
secondary=collections.Counter(str(a['actual']['main'])+'/'+p['conditional_main_dispatch']for a,p in zip(actual,pred))
legacy=list(csv.DictReader(Path('benchmarks/phase2/v2/independent/scores.csv').open()))
phase2=raw(h/'results/phase2-release/raw.jsonl.gz')
phase3=raw(h/'results/phase3-release/raw.jsonl.gz')
matrix=collections.Counter(a['label']+'/'+b['report']['decision']for a,b in zip(legacy,phase2))
assert not any(b['report']['decision']!='ABSTAIN'for a,b in zip(legacy,phase2)if a['label']=='abstain')
metrics=dict(live=dict(jobs=len(index),active=len(rows),carried=8,requests=r['requests'],decision=r['decision'],reported_main=sum(x['main_reported']for x in rows),reported_pre=sum(x['pre_reported']for x in rows),confirmed=0,manifest=hashlib.sha256((h/'live/case/manifest.json').read_bytes()).hexdigest()),phase2=dict(matrix=matrix),phase3=dict(decisions=collections.Counter(a['report']['decision']for a in phase3)),independent=score['default'],conditional_vs_latent=dict(secondary))
p=h/'results/metrics.json';p.write_text(json.dumps(metrics,indent=2,sort_keys=True)+'\n',encoding='utf8')
print(json.dumps(metrics,indent=2))

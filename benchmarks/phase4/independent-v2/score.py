"""Score only a sealed complete handoff. Never repairs a missing prediction."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
LABELS=('positive','negative','abstain')


def require(value,message):
    if not value:raise ValueError(message)


def sha(value):return hashlib.sha256(value).hexdigest()


def read(path):return json.loads(path.read_bytes())


def unique(pairs):
    result={}
    for k,v in pairs:
        require(k not in result,'duplicate JSON key')
        result[k]=v
    return result


def rows(data):
    require(data.endswith(b'\n')and b'\r'not in data,'expected LF records')
    return [json.loads(line,object_pairs_hook=unique)for line in data.splitlines()]


def ratio(n,d):return dict(n=n,d=d,value=n/d if d else 'NA')


def matrix(pairs):
    counter=Counter(pairs)
    cells={a:{b:counter[a,b]for b in LABELS}for a in LABELS}
    p=sum(cells[a]['positive']for a in LABELS)
    n=sum(cells[a]['negative']for a in LABELS)
    target=sum(cells['positive'].values())
    absent=sum(cells['negative'].values())
    withheld=sum(cells['abstain'].values())
    total=target+absent+withheld
    return dict(count=total,matrix=cells,precision=ratio(cells['positive']['positive'],p),
                positive_recall=ratio(cells['positive']['positive'],target),negative_recall=ratio(cells['negative']['negative'],absent),
                decidable_coverage=ratio(sum(cells[a][b]for a in ('positive','negative')for b in ('positive','negative')),target+absent),
                unsupported_positives=cells['negative']['positive']+cells['abstain']['positive'],
                unsupported_negatives=cells['positive']['negative']+cells['abstain']['negative'],
                required_withhold=ratio(cells['abstain']['abstain'],withheld),overall_coverage=ratio(p+n,total))


def score(directory,candidate,held):
    for name in ('score.json','failures.json'):
        require(not(directory/name).exists(),'existing score')
    lock,closure=read(directory/'lock.json'),read(directory/'closures.json')
    require(lock['candidate_sha256']==candidate and lock['manifest_sha256']==held,'candidate or seal mismatch')
    split=lock['split']
    require(split in ('validation','final'),'invalid split')
    count={'validation':96,'final':480}[split]
    require(closure['valid']is True and closure['count']==count,'incomplete batch')
    require(all(type(closure[k])is int and closure[k]==0 for k in ('crashes','import_failures','missing','duplicates','invalid')),'batch errors')
    pred_bytes=(directory/'predictions.jsonl').read_bytes()
    require(sha(pred_bytes)==closure['predictions_sha256'],'prediction digest mismatch')
    pred=rows(pred_bytes)
    require(len(pred)==count and len({r['id']for r in pred})==count,'wrong prediction population')
    for r in pred:
        require(set(r)=={'id','decision','conditional_main_dispatch','main_decision'},'prediction fields')
        require(r['decision']in LABELS and r['main_decision']in LABELS and r['conditional_main_dispatch']in LABELS+(None,),'invalid decision')
    manifest_bytes=(ROOT/'manifest.json').read_bytes()
    require(sha(manifest_bytes)==held,'manifest mismatch')
    manifest=json.loads(manifest_bytes)
    for name,h in manifest['files'].items():
        path=(ROOT/name).resolve()
        require(path.is_relative_to(ROOT),'escaped seal')
        require(sha(path.read_bytes())==h,'changed sealed file '+name)
    index=rows((ROOT/split/'index.jsonl').read_bytes())
    require([r['id']for r in index]==[r['id']for r in pred],'wrong prediction key order')
    oracle=rows((ROOT/'private'/(split+'.oracle.jsonl')).read_bytes())
    actual=rows((ROOT/'private'/(split+'.schedule.jsonl')).read_bytes())
    require([r['id']for r in oracle]==[r['id']for r in pred]==[r['id']for r in actual],'private join mismatch')
    by_family=defaultdict(list)
    failures=[]
    for p,o,a in zip(pred,oracle,actual,strict=True):
        by_family[a['family']].append((o['default'],p['decision']))
        if p['decision']!=o['default'] or p['main_decision']!=o['default']:
            failures.append(dict(id=p['id'],family=a['family'],default_expected=o['default'],decision=p['decision'],main_decision=p['main_decision'],actual=a['actual'],reason=o['reason']))
    report=dict(candidate_sha256=candidate,manifest_sha256=held,predictions_sha256=sha(pred_bytes),split=split,
                default=matrix((o['default'],p['decision'])for p,o in zip(pred,oracle)),
                safe_main=matrix((o['default'],p['main_decision'])for p,o in zip(pred,oracle)),
                conditional_agreement=ratio(sum(o['conditional_main']==p['conditional_main_dispatch']for p,o in zip(pred,oracle)),count),
                latent_main_recall=ratio(sum(a['actual']['main']and p['decision']=='positive'for p,a in zip(pred,actual)),sum(a['actual']['main']for a in actual)),
                by_family={k:matrix(v)for k,v in sorted(by_family.items())},positive_performance_gate='NOT DEMONSTRATED',failures=len(failures))
    for name,value in [('failures.json',failures),('score.json',report)]:
        with(directory/name).open('x',encoding='utf8',newline='\n')as out:json.dump(value,out,indent=2,sort_keys=True)
    print(split,count,'cases,',len(failures),'default or safe-main differences; positive gate NOT DEMONSTRATED')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('directory',type=Path)
    p.add_argument('--candidate-sha256',required=True)
    p.add_argument('--held-seal',required=True)
    args=p.parse_args()
    score(args.directory,args.candidate_sha256,args.held_seal)

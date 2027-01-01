"""Independent final product scorer. Open private records only after closure checks."""
from pathlib import Path
import argparse,collections,gzip,hashlib,json,math,sys,tempfile
ROOT=Path(__file__).resolve().parent
PRIMARY={'HIGH_PRIORITY_REVIEW','POTENTIAL_EXPOSURE','CONFIGURATION_REFERENCE'}
def require(value,why):
    if not value:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):
    require(b.endswith(b'\n')and b'\r'not in b,'JSONL wire')
    return [json.loads(x)for x in b.splitlines()]
def ratio(n,d):return dict(n=n,d=d,value=n/d if d else 'NA')
def key(x):return tuple(x[k]for k in ('run','attempt','job','action'))
def stagekey(x):return key(x)+(x.get('step',0),x.get('stage','unknown'))
def matrix_pairs(pairs):
    cells=collections.Counter(pairs)
    labels=('positive','negative','abstain')
    return {a:{b:cells[a,b]for b in labels}for a in labels}
def assess(report,oracle):
    leads=report['leads'];primary=[x for x in leads if x['priority']in PRIMARY]
    truth={key(x):x for x in oracle['candidates']}
    predicted={key(x)for x in primary}
    found=predicted&truth.keys()
    evidence={x['id']:x for x in report['evidence']}
    findings={x['id']:x for x in report['findings']}
    gaps={x['id']:x for x in report['gaps']}
    reference_total=reference_valid=0
    for lead in leads:
        for field,index in [('evidence',evidence),('counter_evidence',evidence),('findings',findings),('gap_ids',gaps)]:
            for ref in lead.get(field)or []:
                reference_total+=1
                row=index.get(ref)
                valid=bool(row is not None)
                if valid and row.get('run',0):valid=row['run']==lead['run']
                if valid and row.get('job',0):valid=(row['attempt'],row['job'])==(lead['attempt'],lead['job'])
                reference_valid+=valid
    identity_total=identity_valid=0
    for expected in truth.values():
        if not expected['sha']:continue
        identity_total+=1
        matching=[x for x in primary if key(x)==key(expected)]
        identity_valid+=bool(matching)and all(x['sha']==expected['sha']for x in matching)
    expected_stages={stagekey(x)for x in oracle['reported']if x['stage']!='post'and key(x)in truth}
    reported_stages={stagekey(x)for x in primary if x['priority']=='HIGH_PRIORITY_REVIEW'}
    stage_total=len(reported_stages)
    stage_valid=len(reported_stages&expected_stages)
    unique=[tuple(x.get(k)for k in ('run','attempt','job','step','stage','action','sha'))for x in leads]
    missing_total=missing_found=0
    for g in oracle['gaps']:
        if g['kind']not in ('missing_attempt','missing_jobs','missing_log','denied_log','expired_log'):continue
        missing_total+=1
        missing_found+=any(x['kind']==g['kind']and x['run']==g['run']and x['attempt']==g['attempt']and (not g['job']or x['job']==g['job'])for x in report['gaps'])
    unsafe_positive=report['decision']=='POSITIVE'or report['affected']or any(x['execution']=='OBSERVED'or x['verdict']=='KNOWN_BAD_EXECUTION'for x in report['findings'])
    unsafe_negative=report['decision']=='NEGATIVE'and oracle['forensic']!='negative'
    return dict(tp=len(found),fp=len(predicted-truth.keys()),fn=len(truth.keys()-predicted),expected=len(truth),predicted=len(predicted),identity_total=identity_total,identity_valid=identity_valid,stage_total=stage_total,stage_valid=stage_valid,stage_expected=len(expected_stages),stage_found=len(reported_stages&expected_stages),reference_total=reference_total,reference_valid=reference_valid,missing_total=missing_total,missing_found=missing_found,duplicates=len(unique)-len(set(unique)),leads=len(leads),actionable=sum(x['priority']in {'HIGH_PRIORITY_REVIEW','POTENTIAL_EXPOSURE'}for x in leads),configuration=sum(x['priority']=='CONFIGURATION_REFERENCE'for x in leads),diagnostic=sum(x['priority']=='INSUFFICIENT_EVIDENCE'for x in leads),unsupported_positives=int(unsafe_positive),unsupported_negatives=int(unsafe_negative),forensic=report['decision'].lower())
def summarize(records):
    totals=collections.Counter()
    for r in records:
        for k,v in r.items():
            if type(v)==int:totals[k]+=v
    t=totals
    precision=ratio(t['tp'],t['tp']+t['fp']);recall=ratio(t['tp'],t['tp']+t['fn'])
    return dict(count=len(records),totals=dict(t),lead_precision=precision,lead_recall=recall,
        lead_f1=ratio(2*t['tp'],2*t['tp']+t['fp']+t['fn']),
        run_attempt_attribution=ratio(t['tp'],t['expected']),historical_identity=ratio(t['identity_valid'],t['identity_total']),
        source_stage_precision=ratio(t['stage_valid'],t['stage_total']),source_stage_recall=ratio(t['stage_found'],t['stage_expected']),
        evidence_references=ratio(t['reference_valid'],t['reference_total']),missing_evidence=ratio(t['missing_found'],t['missing_total']),
        duplicate_rate=ratio(t['duplicates'],t['leads']),authenticated_positive_performance='NOT DEMONSTRATED')
def score(directory,candidate,seal):
    require(not any((directory/n).exists()for n in ('score.json','failures.json')),'existing scored batch')
    lock=json.loads((directory/'lock.json').read_bytes());closure=json.loads((directory/'closures.json').read_bytes())
    require(lock['candidate_sha256']==candidate and lock['seal_sha256']==seal,'pins mismatch')
    require(closure['valid']is True,'invalid batch')
    require(all(type(closure[k])is int and closure[k]==0 for k in ('crashes','import_failures','invalid','missing','duplicates')),'nonzero error count')
    blob=(directory/'predictions.jsonl').read_bytes()
    require(sha(blob)==closure['predictions_sha256']and sha((directory/'raw.jsonl.gz').read_bytes())==closure['raw_sha256'],'closure hash')
    predictions=rows(blob);count={'validation':96,'final':384}[lock['split']]
    require(len(predictions)==closure['count']==lock['count']==count and len({x['id']for x in predictions})==count,'population')
    manifest_bytes=(ROOT/'manifest.json').read_bytes();require(sha(manifest_bytes)==seal,'held manifest')
    manifest=json.loads(manifest_bytes)
    for name,h in manifest['files'].items():
        p=(ROOT/name).resolve();require(p.is_relative_to(ROOT),'escaped manifest')
        require(sha(p.read_bytes())==h,'seal changed '+name)
    index=rows((ROOT/lock['split']/'index.jsonl').read_bytes())
    require([x['id']for x in index]==[x['id']for x in predictions],'key order')
    oracle=rows((ROOT/'private'/(lock['split']+'.oracle.jsonl')).read_bytes())
    latent=rows((ROOT/'private'/(lock['split']+'.schedule.jsonl')).read_bytes())
    require([x['id']for x in oracle]==[x['id']for x in predictions]==[x['id']for x in latent],'private join')
    assessments=[];families=collections.defaultdict(list);failures=[]
    for p,o,a in zip(predictions,oracle,latent,strict=True):
        r=assess(p['report'],o);assessments.append(r);families[a['family']].append(r)
        if r['fp']or r['fn']or r['identity_valid']!=r['identity_total']or r['reference_valid']!=r['reference_total']or r['unsupported_positives']or r['unsupported_negatives']or r['duplicates']or r['stage_valid']!=r['stage_total']or r['missing_found']!=r['missing_total']:
            failures.append(dict(id=p['id'],family=a['family'],metrics=r,expected=o))
    overall=summarize(assessments)
    report=dict(candidate_sha256=candidate,seal_sha256=seal,predictions_sha256=sha(blob),split=lock['split'],overall=overall,by_family={k:summarize(v)for k,v in sorted(families.items())},forensic_matrix=matrix_pairs((o['forensic'],p['report']['decision'].lower())for o,p in zip(oracle,predictions)),latent_main=collections.Counter(str(a['actual_main'])+'/'+p['report']['decision'].lower()for a,p in zip(latent,predictions)),failures=len(failures))
    for name,value in [('failures.json',failures),('score.json',report)]:
        with(directory/name).open('x',encoding='utf8',newline='\n')as f:json.dump(value,f,indent=2,sort_keys=True)
    print(lock['split'],count,'records',len(failures),'case differences')
    print('Lead precision',overall['lead_precision'],'recall',overall['lead_recall'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--candidate',required=True);p.add_argument('--seal',required=True);a=p.parse_args()
    score(a.directory,a.candidate,a.seal)


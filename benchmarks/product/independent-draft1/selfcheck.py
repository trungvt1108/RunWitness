"""Scoring self-checks use synthetic records only, never final labels."""
from score import summarize,assess,ratio
def report():
    return dict(decision='ABSTAIN',affected=False,findings=[dict(id='F1',run=1,attempt=1,job=3,execution='REPORTED',verdict='KNOWN_BAD_DOWNLOAD')],
        evidence=[dict(id='E1',run=1,attempt=1,job=3)],gaps=[],leads=[dict(id='L1',repo='client/repo',run=1,attempt=1,job=3,step=2,stage='main',action='lab/probe@v1',sha='a'*40,priority='HIGH_PRIORITY_REVIEW',findings=['F1'],evidence=['E1'],gap_ids=[],counter_evidence=[])])
def oracle():
    return dict(candidates=[dict(run=1,attempt=1,job=3,action='lab/probe@v1',sha='a'*40)],reported=[dict(run=1,attempt=1,job=3,action='lab/probe@v1',step=2,stage='main')],gaps=[],forensic='abstain')
r=assess(report(),oracle())
assert r['tp']==1 and r['fp']==r['fn']==0 and r['reference_valid']==r['reference_total']==2 and r['stage_valid']==1
s=summarize([r]);assert s['lead_precision']==ratio(1,1)and s['historical_identity']==ratio(1,1)
x=report();x['leads'][0]['job']=4
bad=assess(x,oracle());assert bad['fp']==bad['fn']==1 and bad['reference_valid']==0
x=report();x['leads'][0]['sha']='b'*40
assert assess(x,oracle())['identity_valid']==0
x=report();x['leads'].append(x['leads'][0].copy())
assert assess(x,oracle())['duplicates']==1
x=report();x['decision']='POSITIVE';assert assess(x,oracle())['unsupported_positives']==1
x=report();x['decision']='NEGATIVE';assert assess(x,oracle())['unsupported_negatives']==1
x=report();x['leads']=[];assert assess(x,oracle())['fn']==1
empty=summarize([])
assert empty['lead_precision']['value']==empty['lead_recall']['value']=='NA'
print('Scorer candidate precision/recall, SHA, stage, references, duplicates and unsupported directions self-check passed.')


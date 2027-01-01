"""An evidence checksum can pass even when an acceptance threshold fails."""
import sys
from audit import get,read,v

def rate(a,b):
    return a/b if b else 0

def evaluate():
    s=read(v/'audit/counts.json')
    a=s['legacy']['current']
    live=s['live']['readonly']
    core=read(v/'final/score.json')['overall']
    m=core['matrix']
    extra=s['holdout']['handler_against_main'].get('abstain/positive',0)
    pos,neg,open_=m['positive'],m['negative'],m['abstain']
    p=pos['positive']
    total=sum(pos.values())+sum(neg.values())
    quality=read(v/'checks/quality.json')
    good=lambda names:all(quality[k]['exit']==0 for k in names.split())
    av=read(v/'regression/metrics.json')['pooled']['verification']
    rows=get(v/'audit/archives.csv')
    return {
        'G01':a.get('abstain/negative',0)==0,
        'G02':a.get('abstain/positive',0)==0,
        'G03':'PARTIAL' if open_['positive']+open_['negative']==0 and extra else open_['positive']+open_['negative']==0,
        'G04':rate(p,p+neg['positive'])>=0.99,
        'G05':rate(p,sum(pos.values()))>=0.99,
        'G06':rate(total-pos['abstain']-neg['abstain'],total)>=0.95,
        'G07':s['regression']['closures']==311,
        'G08':'PARTIAL' if s['legacy']['conditional'].get('abstain/negative') or extra else True,
        'G09':len(get(v/'audit/caller.csv'))==4,
        'G10':live['inherited']==24 and live['gaps']['attempt']==4 and live['unique']<=live['rows'],
        'G11':len(rows)==8 and sum(x['precedes']=='True' for x in rows)==4 and live['main']==48,
        'G12':good('vault trusted preflight') and len(read(v/'trusted-changes.json'))==100 and all(x['code']==4 for x in read(v/'trusted-changes.json')),
        'G13':good('wincheck winrace linuxtests') and live['api_requests']==read(v/'hosted/receipts.json')['requests'] and read(v/'hosted/receipts.json')['code']==3,
        'G14':good('wincheck winrace linuxtests'),
        'G15':good('smoke linuxclean'),
        'G16':'BLOCKED'
    }

if __name__=='__main__':
    if not __debug__:raise SystemExit(2)
    gates=evaluate()
    results={key:('PASS' if value else 'FAIL') if type(value)==bool else value for key,value in gates.items()}
    for k,x in results.items():print(k,x)
    blocked=any(x!='PASS'for x in results.values())
    if '--require-rc' in sys.argv and blocked:raise SystemExit(1)

"""Append-only case reports. Rebuild in a fresh directory, compare all observed rows."""
from pathlib import Path
import collections as c
import csv, json, gzip, hashlib, sys

here=Path(__file__).resolve().parent
v=here/'v3'
v2=here.parent/'phase2/v2'
results=v/'audit'
read=lambda file:json.loads(file.read_bytes())
get=lambda file:list(csv.DictReader(file.open(encoding="utf8")))
sha=lambda file:hashlib.sha256(file.read_bytes()).hexdigest()

def raw(path):
    with gzip.open(path) as f:
        return list(map(json.loads,f))

def counts(seq):
    return dict(sorted(c.Counter(seq).items()))

def emit(name,rows):
    if name.endswith(".csv"):
        import io
        f=io.StringIO()
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        data=f.getvalue().encode()
    else:
        data=(json.dumps(rows,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode()
    path=results/name
    if '--record' in sys.argv and not path.exists():
        results.mkdir(exist_ok=True)
        with path.open('xb') as fp:fp.write(data)
    if path.read_bytes()!=data:raise ValueError('changed '+name)

def matrix(rows):
    return counts(x+'/'+y for x,y in rows)

def compare():
    old=get(v2/'independent/scores.csv')
    prior=raw(v2.parent/'independent/cases.jsonl.gz')
    held=raw(v/'legacy/evidence.jsonl.gz')
    paired=[]
    causes={
        'identical_steps':('Equal API labels admit incompatible declaration assignments','A label and a group position do not establish a unique use','Repeated declarations stay unresolved without another discriminator'),
        'timestamp_boundary':('Group intersects two step intervals','Whole seconds lose the strict ordering required for the join','No independent stage and ordinal chain resolves the boundary'),
        'post_cleanup':('Main and cleanup have independent entry conditions','Prior rule withheld a witnessed main together with the unproven cleanup','A cleanup row cannot attest cleanup code entry'),
        'other_repository':('A resolved direct action belongs to a different owner or repository','An empty target list previously had no closed-inventory exclusion rule','No assertion about transitive dependencies, renames or undeclared code'),
    }
    for a,y,b in zip(old,prior,held,strict=True):
        assert a['id']==y['id']==b['id'] and a['label']==y['decision']
        family=a['family']
        if family not in causes:continue
        jobs=[j for run in y['data']['runs']for att in run['history'] for j in att['jobs']]
        facts=[]
        for j in jobs:
            for st in sorted(j['steps'],key=lambda x:x['number']):
                facts.append([j['id'],st['number'],st['name'],st.get('start'),st.get('end'),st.get('conclusion')])
        ambiguous,defect,limit=causes[family]
        paired.append(dict(case=a['id'],scenario=family,simulator=a['truth'],observations=json.dumps(facts,separators=(',',':')),original=a['predicted'],required=a['label'],ambiguity=ambiguous,root=defect,corrected=b['decision'],blockers='|'.join(b['reasons']),stages='|'.join(t['stage']+'='+t['verdict'] for t in b['steps']),test='TestHistoricalEvidenceContract',limit=limit,oracle_basis=a['explanation']))
    assert len(paired)==192
    emit('attribution.csv',paired)
    mandatory=[t for t in paired if t['required']=='abstain']
    assert len(mandatory)==96 and all(t['corrected']=='abstain'for t in mandatory)
    emit('restraint-96.csv',mandatory)
    emit('cleanup-24.csv',[t for t in paired if t['scenario']=='post_cleanup' and t['required']=='positive'])
    emit('foreign-48.csv',[t for t in paired if t['scenario']=='other_repository'])
    emit('legacy-families.csv',[dict(family=f,oracle=x,original=y,measured=z,n=n)for (f,x,y,z),n in sorted(c.Counter((a['family'],a['label'],a['predicted'],b['decision'])for a,b in zip(old,held)).items())])
    return dict(archived=matrix((a['label'],a['predicted'])for a in old),current=matrix((a['label'],b['decision'])for a,b in zip(old,held)),conditional=matrix((a['label'],b['main'])for a,b in zip(old,held)),schedule=matrix((str(a['execution']),b['decision']) for a,b in zip(prior,held)))

def changes():
    def b5(folder):
        return {t['id']:t['methods']['B5']for t in raw(folder/'raw.jsonl.gz')}
    initial=b5(v2.parents[1]/'release')
    control=b5(v2/'regression')
    current=b5(v/'regression')
    assert initial.keys()==control.keys()==current.keys() and len(initial)==1000
    assert all(current[k]['answer']==b['answer'] for k,b in control.items())
    cases=[]
    for ref in get(v2/'crosswalk.csv'):
        k=ref['id']
        if ref['stratum']=='integrity' or ref['original_scope']=='COMPLETE_WITHIN_SCOPE' or 'unfinished_job' not in ref['before'] or ref['new_scope']!='COMPLETE_WITHIN_SCOPE':continue
        out=current[k]
        assert out['report']['completeness']=='COMPLETE_WITHIN_SCOPE' and out['answer']==ref['new_answer']
        cases.append(dict(id=k,old=ref['old_answer'],prior=ref['new_answer'],current=out['answer'],gaps='|'.join(sorted({g['kind'] for g in out['report']['gaps']})),complete=out['report']['completeness'],where=ref['locators']))
    assert len(cases)==311
    emit('cancel-311.csv',cases)
    return dict(closures=len(cases),changes=matrix((a['old'],a['current'])for a in cases),candidate=read(v/'regression/metrics.json')['pooled']['methods']['B5'],before=read(v2/'regression/metrics.json')['pooled']['methods']['B5'])

def heldout():
    m=raw(v/'final/evidence.jsonl.gz')
    oracle=list(map(json.loads,(here/'blind/private/final.oracle.jsonl').read_bytes().splitlines()))
    latent=list(map(json.loads,(here/'blind/private/final.schedule.jsonl').read_bytes().splitlines()))
    assert len(m)==len(oracle)==len(latent)==1408
    paired=[]
    for x,y,z in zip(m,oracle,latent,strict=True):
        assert x['id']==y['id']==z['id']
        paired.append(dict(id=x['id'],family=z['family'],evidence=y['decision'],scheduled=z['actual']['main'],step_projection=x['decision'],default_handler=x['handler'],reasons='|'.join(x['reasons']),stages='|'.join(t['stage']+'='+t['verdict']for t in x['steps'])))
    emit('independent-join.csv',paired)
    emit('separate-estimands.csv',[a for a in paired if a['default_handler']=='positive' and a['evidence']!='positive'])
    score=read(v/'final/score.json')
    for label,row in score['overall']['matrix'].items():
        for d,n in row.items():
            assert sum(t['evidence']==label and t['step_projection']==d for t in paired)==n
    return dict(handler_against_main=matrix((x['evidence'],x['default_handler'])for x in paired),schedule=matrix((str(x['scheduled']),x['step_projection'])for x in paired),step_against_main=matrix((x['evidence'],x['step_projection'])for x in paired))

def hosted():
    data=v/'hosted'
    jobs=get(v2/'live/jobs.csv')
    history=read(here/'historical.json')
    base=read(v2/'live/case/source.json')
    fresh=read(data/'readonly/source.json')
    trace=[]
    archive=[]
    jobstats=[]
    def inventory(s):
        return {(r['id'],a['number'],j['id']):j for r in s['runs'] for a in r['history'] for j in a['jobs']}
    index=inventory(fresh)
    assert len(index)==320 and {k:j.get('digest') for k,j in inventory(base).items()}=={k:j.get('digest')for k,j in index.items()}
    oldIssues=base['issues']
    assert len(oldIssues)==4 and all(x['gaps'].count(oldIssues[0]['kind'])==4 for x in jobs)
    dumps={}
    for tab in ['literal','enriched','readonly']:
        d=data/tab
        manifest=read(d/'manifest.json')
        assert all(sha(d/f)==h for f,h in manifest['files'].items())
        active=read(d/'report.json')
        gaps=active['gaps']
        assert len(active['jobs'])==len(jobs)
        owners={g['id']:g for g in gaps}
        assert all(owners[g['id']]==g for g in gaps)
        attemptIDs={g['id'] for g in gaps if 'archive' in g['kind']}
        assert len(attemptIDs)==4
        seen=0
        for j in active['jobs']:
            local=set(j.get('local_gap_ids')or [])
            inherited=set(j.get('inherited_gap_ids')or [])
            context=set(j.get('context_gap_ids')or [])
            blocking=set(j.get('blocking_gap_ids')or [])
            assert local|inherited|context<=owners.keys()
            assert not blocking&attemptIDs
            expected={k for k,g in owners.items()if g['run']==j['run']and g['attempt']==j['attempt'] and k in attemptIDs}
            assert expected==inherited&attemptIDs
            assert all(owners[g]['job']==j['job'] for g in local)
            assert all(owners[g]['run']==0 for g in context)
            seen+=bool(expected)
            if tab=='readonly':
                jobstats.append(dict(run=j['run'],attempt=j['attempt'],job=j['job'],job_state=j['conclusion'],local='|'.join(sorted(local)),inherited='|'.join(sorted(inherited)),global_context='|'.join(sorted(context)),blocking='|'.join(sorted(blocking)),native='|'.join(sorted(expected))))
        assert seen==24
        predictions=c.Counter(q['job'] for q in active['findings'] if q['stage']=='main'and q['verdict']=='KNOWN_BAD_EXECUTION')
        totals=[]
        for item in jobs:
            key=int(item['run']),int(item['attempt']),int(item['job'])
            j=index[key]
            expected=int(item['handler_A_expectation'])
            row=dict(zip(('run','attempt','job'),key))
            row.update(mode=item['mode'],markers=item['markers'],frozen_a=expected,projection=tab,observed=predictions[key[2]],prior_time=j.get('end','') and any(g['job']==j['id'] and g['kind']=='job_precedes_attempt' for g in gaps))
            totals.append(row)
            trace.append(row)
        dumps[tab]=dict(manifest=sha(d/'manifest.json'),main=sum(predictions.values()),markers=sum(int(t['frozen_a']) for t in totals),mismatch=counts(t['mode'] for t in totals if t['observed']!=t['frozen_a']),outside=sum(t['observed'] for t in totals if t['frozen_a']==0),rows=len(gaps),unique=len(owners),gaps=counts(g['scope']for g in owners.values()),inherited=seen,api_requests=active['requests'])
    assert dumps['literal']['main']==44 and dumps['enriched']['main']==dumps['readonly']['main']==48
    assert sum(int(x['observed_main_A'])for x in jobs)==48
    graph=[]
    for r in fresh['runs']:
        for a in r['history']:
            if a.get('workflow_projection'):
                cfg=a['workflow_projection']
                meta=next(q for q in history if q['parent']==r['id'])
                d=cfg['jobs'][0]
                for j in a['jobs']:
                    if j['conclusion']=='skipped':continue
                    group=[e for e in j['events'] if e['kind']=='group']
                    witness=next(f for f in active['findings'] if f['stage']=='main' and f['job']==j['id'] and f['verdict']=='KNOWN_BAD_EXECUTION')
                    assert j['id']==meta['jobs'][0]['id'] and witness['sha']==next(t for t in jobs if int(t['job'])==j['id'])['historical_sha_wanted']
                    assert meta['callee']['sha']==a['workflow_revision']==r['head'] and d['call_digest']==meta['callee']['content_sha256']
                    graph.append(dict(run=r['id'],attempt=a['number'],job=j['id'],caller=r['workflow'],caller_blob=cfg['digest'],revision=a['workflow_revision'],callee=meta['callee']['path'],callee_revision=meta['callee']['sha'],callee_blob=d['call_digest'],job_key=d['key'],join=j['name'],action=witness['action'],resolution=witness['sha'],groups='|'.join(e['time'] for e in group),main=witness['step'],job_sha256=j['digest'],outcome=witness['verdict']))
            if a['number']!=2 or a['archive_inventory']['native']!='PARTIAL':continue
            receipt=a['archive_inventory']
            audit=next(x for x in history if x['parent']==r['id'] and x['attempt']==2)
            assert sorted(audit['roots'].values())==sorted(receipt['root_log_digests'])
            for h in receipt['receipts']:
                job=index[r['id'],a['number'],h['job']]
                prior=next(k for k in r['history'] if k['number']==1)
                earlier=next(k for k in prior['jobs'] if k['name']==job['name'])
                assert h['attempt']==a['number'] and h['run']==r['id'] and h['digest']==job['digest']
                f=next(t for t in audit['jobs'] if t['id']==h['job'])
                assert f['unchanged'] and f['listed']==a['number'] and f['parent']==r['id']
                archive.append(dict(**h,member='|'.join(n for n,d in audit['roots'].items() if d==h['digest']),archive=receipt['origin'],zip_sha=receipt['retained'],attempt_start=a['started'],job_start=job['start'],job_end=job['end'],comparison_job=earlier['id'],identical_body=earlier['digest']==job['digest'],same_times=(job['start'],job['end'])==(earlier['start'],earlier['end']),precedes=job['end']<a['started'],gap=next(g['id'] for g in gaps if g['run']==r['id'] and g['attempt']==a['number']and g['id']in attemptIDs)))
    assert len(graph)==4 and len(archive)==8
    emit('caller.csv',graph)
    emit('archives.csv',archive)
    emit('gaps.csv',jobstats)
    emit('replay.csv',trace)
    return dumps

if __name__=='__main__':
    if not __debug__:raise ValueError('assertions required')
    aggregate=dict(regression=changes(),legacy=compare(),holdout=heldout(),live=hosted())
    emit('counts.json',aggregate)
    print('Validated 1000 + 1728 + 1408 records and inventory for all three hosted projections.')

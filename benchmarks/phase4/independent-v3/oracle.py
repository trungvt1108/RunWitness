"""Full supplied-invocation sufficiency. Receives no simulator state."""
import json


def endpoint(use):
    path, ref = use.rsplit('@',1)
    parts=path.split('/')
    return '/'.join(parts[:2]).lower(),parts[2:],ref


def judge(source_bytes,incident_bytes):
    source=json.loads(source_bytes)
    incident=json.loads(incident_bytes)
    component=incident['components'][0]
    target=component['repo'].lower()
    subpath=component.get('path','').split('/') if component.get('path')else []
    open_scope=source['expected_runs']!=len(source['runs'])
    conditional=False
    for run in source['runs']:
        definitions=json.loads(run['yaml'])['jobs']
        if run['attempts']!=len(run['history']):open_scope=True
        if any('uses'in d for d in definitions.values()):open_scope=True
        for attempt in run['history']:
            if attempt['expected_jobs']!=len(attempt['jobs']):open_scope=True
            for job in attempt['jobs']:
                label=job['name'].split(' (')[0]
                defs=[value for key,value in definitions.items()if value.get('name',key)==label]
                if len(defs)!=1 or 'uses'in defs[0]:
                    open_scope=True
                    continue
                rows=sorted(job['steps'],key=lambda s:s['number'])
                if not rows or rows[0]['name']!='Set up job' or rows[0]['conclusion']!='success':
                    open_scope=True
                    continue
                if job['conclusion']=='skipped' and any(r['conclusion']!='skipped'for r in rows):open_scope=True
                if job['conclusion']not in ('success','failure','skipped'):open_scope=True
                if job['log_status']!='ok':open_scope=True
                if [r['number']for r in rows]!=list(range(1,len(rows)+1)):open_scope=True
                if attempt['number']>1 and job.get('end') and attempt.get('started') and job['end']<attempt['started']:
                    open_scope=True
                    continue
                uses=[item for item in defs[0].get('steps',[])if 'uses'in item]
                shell_labels={item.get('name','Run '+item.get('run',''))for item in defs[0].get('steps',[])if 'run'in item}
                labels=[u.get('name','Run '+u['uses'])for u in uses]
                for use,label in zip(uses,labels):
                    owner,path,ref=endpoint(use['uses'])
                    if owner!=target:continue
                    if path!=subpath:
                        open_scope=True
                        continue
                    main=[r for r in rows if r['name']==label]
                    if labels.count(label)!=1 or len(main)!=1 or label in shell_labels:
                        open_scope=True
                        continue
                    main=main[0]
                    hooks=[r for r in rows if r['name']in ('Pre '+label,'Post '+label)]
                    conflicting_resolution=any('Download action repository' in line and use['uses'] in line and '(SHA:' in line and '(SHA:'+ref+')'not in line for line in job.get('log','').splitlines())
                    pin=len(ref)==40 and all(c in '0123456789abcdef'for c in ref)
                    if pin and ref not in component['shas'] and not conflicting_resolution:continue
                    # Full invocation includes all observable lifecycle rows.
                    # Main skip cannot cancel an independently listed hook.
                    hook_possible=any(r['conclusion']!='skipped'for r in hooks)
                    group_possible=any('##[group]Run '+use['uses']in line for line in job.get('log','').splitlines())
                    if main['conclusion']=='skipped' and not hook_possible and not group_possible:continue
                    open_scope=True
                    if pin and ref in component['shas'] and main['conclusion']in ('success','failure')and not conflicting_resolution:conditional=True
    result='abstain'if open_scope else 'negative'
    return result,('positive'if conditional else result),('full lifecycle remains possible or inventory open'if open_scope else 'closed supplied direct invocation inventory')

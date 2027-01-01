"""Independent source-only adjudication. No schedule, family or detector imports."""
import json,re
from datetime import datetime

RESOLVE=re.compile(r"^(\S+) Download action repository '([^']+)' \(SHA:([a-fA-F0-9]{40})\)$")
GROUP=re.compile(r"^(\S+) ##\[group\]Run ([^ ]+)$")
HEX=re.compile(r"^[a-f0-9]{40}$")
TERMINAL={'success','failure','cancelled','timed_out','neutral','skipped'}

def tick(text):
    try:return datetime.fromisoformat(text.replace('Z','+00:00'))
    except (ValueError,AttributeError):return None

def identity(action):
    path,ref=action.rsplit('@',1)
    parts=path.split('/')
    return '/'.join(parts[:2]).lower(),'/'.join(parts[2:]),ref

def inside(step,when):
    a,b,t=tick(step.get('start')),tick(step.get('end')),tick(when)
    return bool(a and b and t and a<=t<=b)

def label(use):
    return use.get('name')or 'Run '+use['uses']

def evaluate(source_bytes,incident_bytes):
    src,pack=json.loads(source_bytes),json.loads(incident_bytes)
    component=pack['components'][0]
    target=component['repo'].lower(),component.get('path','')
    bad=set(component['shas']);refs=set(component.get('refs',[]))
    candidates=[];diagnostics=[];gaps=[];reported=[]
    closed=src.get('expected_runs',len(src['runs']))==len(src['runs'])
    for run in src['runs']:
        try:definitions=json.loads(run['yaml'])['jobs']
        except (ValueError,KeyError):definitions={};closed=False
        if run['attempts']!=len(run['history']):
            closed=False
            for number in range(1,run['attempts']+1):
                if number not in {a['number']for a in run['history']}:
                    gaps.append(dict(kind='missing_attempt',run=run['id'],attempt=number,job=0))
        for attempt in run['history']:
            if attempt['expected_jobs']!=len(attempt['jobs']):
                closed=False
                gaps.append(dict(kind='missing_jobs',run=run['id'],attempt=attempt['number'],job=0))
            for job in attempt['jobs']:
                base=dict(run=run['id'],attempt=attempt['number'],job=job['id'])
                if attempt['number']>1 and tick(job.get('end'))and tick(attempt.get('started'))and tick(job['end'])<tick(attempt['started']):
                    closed=False
                    gaps.append(dict(kind='job_precedes_attempt',**base))
                    continue
                options=[d for key,d in definitions.items()if job['name']==d.get('name',key)or job['name'].startswith(d.get('name',key)+' (')]
                decl=options[0]if len(options)==1 else None
                steps=sorted(job['steps'],key=lambda s:s['number'])
                if not steps or [s['number']for s in steps]!=list(range(1,len(steps)+1)):
                    closed=False
                setup=steps[0]if steps and steps[0]['name']=='Set up job'and steps[0]['number']==1 else {}
                if not setup or setup.get('conclusion')!='success' or job['conclusion']not in TERMINAL:
                    closed=False
                if job['log_status']!='ok':
                    closed=False
                    gaps.append(dict(kind=job['log_status']+'_log',**base))
                resolutions={};groups=[]
                for line in job.get('log','').splitlines():
                    m=RESOLVE.fullmatch(line)
                    if m and setup and inside(setup,m[1]):
                        resolutions.setdefault(m[2],set()).add(m[3].lower())
                    m=GROUP.fullmatch(line)
                    if m:groups.append((m[1],m[2]))
                if decl is None or 'steps'not in decl:
                    closed=False
                    diagnostics.append(dict(kind='unbound_declaration',**base))
                    continue
                uses=[s for s in decl['steps']if 'uses'in s]
                for use in uses:
                    repo,path,ref=identity(use['uses'])
                    if repo!=target[0]:continue
                    root=repo+'@'+ref
                    versions=set(resolutions.get(use['uses'],set()))|set(resolutions.get(root,set()))
                    if HEX.fullmatch(ref):versions.add(ref)
                    rows=[s for s in steps if s['name']==label(use)]
                    phase_rows=[s for s in steps if s['name']in {label(use),'Pre '+label(use),'Post '+label(use)}]
                    key=dict(**base,action=use['uses'])
                    if path!=target[1]:
                        closed=False
                        diagnostics.append(dict(kind='component_path_unresolved',**key))
                        continue
                    if len(versions)>1:
                        closed=False;diagnostics.append(dict(kind='conflicting_identity',**key));continue
                    resolved=next(iter(versions))if versions else ''
                    if resolved and resolved not in bad:
                        if not HEX.fullmatch(ref):closed=False
                        continue
                    relevant=resolved in bad or ref in refs or ref in bad
                    if relevant:
                        candidates.append(dict(**key,sha=resolved,workflow=run['workflow']))
                    else:
                        diagnostics.append(dict(kind='unresolved_reference',**key))
                    same_labels=sum(label(u)==label(use)for u in uses)
                    for row in phase_rows:
                        phase='pre'if row['name'].startswith('Pre ')else 'post'if row['name'].startswith('Post ')else 'main'
                        matching=[g for g in groups if g[1]==use['uses']and inside(row,g[0])]
                        competitors=[s for s in steps if matching and inside(s,matching[0][0])]
                        if len(matching)==1 and len(competitors)==1 and same_labels==1 and row['conclusion']!='skipped':
                            reported.append(dict(**key,step=row['number'],stage=phase))
                    skipped=len(rows)==1 and rows[0]['conclusion']=='skipped'and all(s['conclusion']=='skipped'for s in phase_rows)and not any(a==use['uses']for _,a in groups)
                    if not skipped:closed=False
    # Collapse only the candidate question, retaining separate attributed stages.
    unique={tuple(x[k]for k in ('run','attempt','job','action')):x for x in candidates}
    return dict(candidates=list(unique.values()),diagnostics=diagnostics,gaps=gaps,reported=reported,
                forensic='negative'if closed else 'abstain',authenticated='NOT DEMONSTRATED')


"""Fresh schedule first, evidence collection second, evidence-only oracle third."""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import hashlib
import json
import random
import secrets
import sys
from oracle import judge

ROOT = Path(__file__).resolve().parent
FAMILIES = ['pinned_main', 'mutable_main', 'pre_only', 'post_only', 'cleanup_failure',
            'spoofed_group', 'duplicate_label', 'equal_clock', 'fractional_clock',
            'different_revision', 'carried_retry', 'missing_attempt', 'missing_job',
            'missing_log', 'conflicting_skip', 'nested_call', 'composite_root',
            'foreign_owner', 'sibling_path', 'clean_pin', 'skipped_main',
            'outside_window', 'repeated_reference', 'multiple_jobs']


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'))+'\n').encode()


def sha(value):
    return hashlib.sha256(value).hexdigest()


def scenario(rng, family, ordinal):
    bad, clean, head = [rng.randbytes(20).hex() for _ in range(3)]
    owner = rng.choice(['maple', 'juniper', 'quartz', 'willow'])
    repo = owner+'/'+rng.choice(['format', 'archive', 'report', 'lint'])
    path = rng.choice(['engine', 'tooling/check', 'entry'])
    target = repo+'/'+path
    action = target+'@'+bad
    base = datetime(2026, 8, 14, 10, tzinfo=timezone.utc)+timedelta(minutes=rng.randrange(600))
    def ts(seconds):
        value = base+timedelta(seconds=seconds)
        return value.isoformat(timespec='milliseconds').replace('+00:00', 'Z')
    label = rng.choice(['Check project', 'Prepare files', 'Build package', 'Inspect sources'])
    key = rng.choice(['build', 'test', 'verify', 'package'])
    entered = family not in ('pre_only', 'post_only', 'spoofed_group', 'clean_pin', 'skipped_main', 'foreign_owner', 'sibling_path', 'conflicting_skip')
    actual = dict(main=entered, pre=family=='pre_only', post=family in ('post_only', 'cleanup_failure'), component=target, sha=bad)
    uses = [dict(name=label, uses=action)]
    steps = [dict(number=1, name='Set up job', conclusion='success', start=ts(0), end=ts(2)),
             dict(number=2, name=label, conclusion='success', start=ts(3), end=ts(7)),
             dict(number=3, name='Complete job', conclusion='success', start=ts(8), end=ts(9))]
    body = [ts(1)+" Download action repository '"+target+'@'+bad+"' (SHA:"+bad+')',
            ts(3)+' ##[group]Run '+action, ts(3)+' ##[endgroup]']
    if family=='mutable_main':
        action=target+'@stable'
        uses[0]['uses']=action
        body=[ts(1)+" Download action repository '"+target+"@stable' (SHA:"+bad+')',ts(3)+' ##[group]Run '+action]
    if family in ('pre_only', 'post_only'):
        steps[1]['conclusion']='skipped'
        hook=('Pre ' if family=='pre_only' else 'Post ')+label
        steps.insert(2,dict(number=3,name=hook,conclusion='success',start=ts(8),end=ts(9)))
        steps[-1]['number']=4
        body=[body[0],ts(8)+' ##[group]Run '+action]
    if family=='cleanup_failure':
        steps.insert(2,dict(number=3,name='Post '+label,conclusion='failure',start=ts(8),end=ts(9)))
        steps[-1]['number']=4
    if family=='spoofed_group':
        steps[1]['conclusion']='failure'
        body.insert(1,ts(2)+' Ordinary command will print a familiar workflow command')
    if family in ('duplicate_label','repeated_reference'):
        uses.append(dict(name=label,uses=target+'@'+clean))
        steps.insert(2,dict(number=3,name=label,conclusion='skipped',start=ts(7),end=ts(7)))
        steps[-1]['number']=4
    if family=='equal_clock':
        for step in steps:step['start']=step['end']=ts(0)
        body=[line.replace(ts(1),ts(0)).replace(ts(3),ts(0))for line in body]
    if family=='fractional_clock':
        steps[1]['start']=ts(3).replace('.000Z','.001234Z')
        body[1]=steps[1]['start']+' ##[group]Run '+action
    if family=='different_revision':
        body[0]=body[0].replace(bad,clean)
    if family=='missing_log':body=[]
    if family=='conflicting_skip':steps[1]['conclusion']='skipped'
    if family=='foreign_owner':
        uses[0]['uses']='another-'+action
        body=[line.replace(target,'another-'+target)for line in body]
        actual['main']=False
    if family=='sibling_path':
        uses[0]['uses']=repo+'/sibling@'+bad
        body=[line.replace(target,repo+'/sibling')for line in body]
    if family=='clean_pin':
        uses[0]['uses']=target+'@'+clean
        body=[line.replace(bad,clean)for line in body]
    if family=='skipped_main':
        steps[1]['conclusion']='skipped'
        body=body[:1]
    if family=='outside_window':
        for step in steps:
            for field in ('start','end'):step[field]=step[field].replace('T10:','T23:')
        # Incident interval is made disjoint below regardless of chosen hour.
    job=dict(id=rng.randrange(10**7,10**9),name=key,conclusion='success',status='completed',start=ts(0),end=ts(10),log_status='ok'if body else 'missing',steps=steps,log='\n'.join(body)+'\n'if body else '')
    workflow=dict(jobs={key:dict(name=key,**{'runs-on':'ubuntu-latest'},steps=uses)})
    if family=='nested_call':workflow['jobs'][key]=dict(uses='./.github/workflows/child.yml')
    if family=='composite_root':
        workflow['jobs'][key]['steps']=[dict(name=label,uses=repo+'/composite@'+head)]
        # Without its historical body the direct inventory is not closed.
        steps[1]['name']='Run '+repo+'/composite@'+head
        job['conclusion']='cancelled'
    attempt=dict(number=1,expected_jobs=1,jobs=[job],started=ts(0))
    run=dict(id=rng.randrange(10**7,10**9),attempts=1,workflow='.github/workflows/review.yml',created=ts(0),event='workflow_dispatch',head=head,yaml=json.dumps(workflow),history=[attempt])
    if family=='missing_attempt':run['attempts']=2
    if family=='missing_job':attempt['expected_jobs']=2
    if family=='carried_retry':
        run['attempts']=2
        attempt['number']=2
        attempt['started']=ts(90)
    if family=='multiple_jobs':
        second=json.loads(json.dumps(job))
        second['id']+=1
        second['name']='publish'
        second['log_status']='missing'
        second['log']=''
        attempt['expected_jobs']=2
        attempt['jobs'].append(second)
        workflow['jobs']['publish']=dict(name='publish',**{'runs-on':'ubuntu-latest'},steps=[dict(name=label,uses=target+'@stable')])
        run['yaml']=json.dumps(workflow)
    source=dict(repo=owner+'/project',runs=[run],expected_runs=1)
    incident=dict(version='1',id='review-'+bad[:12],title='Synthetic dependency investigation',description='Investigate the supplied direct declaration inventory',components=[dict(repo=repo,path=path,refs=['stable'],shas=[bad])],start=ts(-5),end=ts(60),advisories=[],sources=['https://example.org/phase4/synthetic'],verified='2027-01-01',confidence='verified',limitations='Supplied direct scope only. Imported text cannot authenticate code entry.')
    if family=='outside_window':
        incident['start']='2026-08-13T00:00:00Z'
        incident['end']='2026-08-13T23:59:59Z'
    return source,incident,dict(actual=actual,step_schedule=steps,definition=workflow,collection=dict(log_present=bool(body)))


def generate():
    for split,size in [('validation',4),('final',20)]:
        folder=ROOT/split
        folder.mkdir(exist_ok=False)
        private=ROOT/'private'
        private.mkdir(exist_ok=True)
        rng=random.Random(secrets.randbits(256))
        records=[]
        for family in FAMILIES:
            for i in range(size):
                source,incident,schedule=scenario(rng,family,i)
                source_bytes,incident_bytes=encoded(source),encoded(incident)
                primary,projection,reason=judge(source_bytes,incident_bytes)
                key=secrets.token_hex(12)
                records.append((key,family,source_bytes,incident_bytes,primary,projection,reason,schedule))
        rng.shuffle(records)
        indexes=[]
        oracle=[]
        schedules=[]
        for key,family,source,incident,primary,projection,reason,schedule in records:
            sp,ip=key+'.source.json',key+'.incident.json'
            (folder/sp).write_bytes(source)
            (folder/ip).write_bytes(incident)
            indexes.append(dict(id=key,source=sp,incident=ip,source_sha256=sha(source),incident_sha256=sha(incident)))
            oracle.append(dict(id=key,default=primary,conditional_main=projection,reason=reason))
            schedules.append(dict(id=key,family=family,**schedule))
        (folder/'index.jsonl').write_bytes(b''.join(map(encoded,indexes)))
        (private/(split+'.oracle.jsonl')).write_bytes(b''.join(map(encoded,oracle)))
        (private/(split+'.schedule.jsonl')).write_bytes(b''.join(map(encoded,schedules)))
    files={p.relative_to(ROOT).as_posix():sha(p.read_bytes())for p in sorted(ROOT.rglob('*'))if p.is_file()and '__pycache__'not in p.parts and p.name not in ('manifest.json','SEAL.sha256')}
    manifest=encoded(dict(version=1,counts=dict(validation=96,final=480),files=files))
    (ROOT/'manifest.json').write_bytes(manifest)
    (ROOT/'SEAL.sha256').write_bytes((sha(manifest)+'  manifest.json\n').encode())
    print('Sealed',sha(manifest),'96 validation and 480 final cases')


if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    generate()

"""Second population: schedule interleaved declarations and lifecycle callbacks."""
from datetime import datetime,timedelta,timezone
from pathlib import Path
import hashlib,json,random,secrets
from oracle import judge

ROOT=Path(__file__).resolve().parent
FAMILIES=['pinned_main','mutable_main','pre_main_skip','post_main_skip','both_hooks_main_skip',
          'failed_pre_main_skip','cancelled_post_main_skip','neutral_pre_main_skip','all_phases_skipped',
          'pre_group_lost','post_group_lost','reverse_cleanup','multiple_same_ref','refs_shared_label',
          'shell_shared_label','matrix_lane','missing_hook_row','missing_setup','overlap_clock',
          'timezone_clock','carried_partial','missing_attempt','missing_job','skipped_job_conflict',
          'log_loss','foreign_owner','immutable_clean','sibling_path','conflicting_pin','nested_local',
          'composite_dependency','ordinary_spoof']


def encoded(value):return(json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(value):return hashlib.sha256(value).hexdigest()


def build(rng,family):
    commit,clean,head=[rng.randbytes(20).hex()for _ in range(3)]
    repo=rng.choice(['coral','silver','moss','clover'])+'/'+rng.choice(['build','check','inspect'])
    path=rng.choice(['src/main','engine','actions/lint'])
    target=repo+'/'+path
    ref='release'if family=='mutable_main'else commit
    action=target+'@'+ref
    if family=='foreign_owner':action='other-'+action
    if family=='immutable_clean':action=target+'@'+clean
    if family=='sibling_path':action=repo+'/other@'+commit
    if family=='composite_dependency':action=repo+'/wrapper@'+head
    epoch=datetime(2026,10,3,8,tzinfo=timezone.utc)+timedelta(minutes=rng.randrange(500))
    def timestamp(n):return(epoch+timedelta(milliseconds=n)).isoformat(timespec='milliseconds').replace('+00:00','Z')
    label=rng.choice(['Inspect inputs','Compile sources','Prepare package','Check output'])
    jobkey=rng.choice(['assemble','review','validate','build'])
    target_use=dict(name=label,uses=action)
    definition=[]
    if rng.choice([True,False]):definition.append(dict(name='Emit environment',run='echo harmless'))
    if rng.choice([True,False]):definition.append(dict(name='Utility pass',uses='helper/safe@'+clean))
    definition.append(target_use)
    if family in ('multiple_same_ref','refs_shared_label','reverse_cleanup'):
        second=dict(name=label if family=='refs_shared_label'else label+' again',uses=action if family!='refs_shared_label'else target+'@'+clean)
        definition.append(second)
    if family=='shell_shared_label':definition.insert(0,dict(name=label,run='echo ordinary'))
    if rng.choice([True,False]):definition.append(dict(name='List files',run='echo files'))
    workflow=dict(jobs={jobkey:dict(name=jobkey,**{'runs-on':'ubuntu-latest'},steps=definition)})
    steps=[]
    log=[]
    actual=[]
    millis=0
    def step(name,result,duration=7):
        nonlocal millis
        row=dict(number=len(steps)+1,name=name,conclusion=result,start=timestamp(millis),end=timestamp(millis+duration))
        steps.append(row)
        millis+=duration
        return row
    step('Set up job','success',10)
    for declaration in definition:
        if 'uses'in declaration:
            uses=declaration['uses']
            resolution=uses.split('@')[1]
            if resolution=='release':resolution=commit
            if family=='conflicting_pin'and uses==action:resolution=clean
            log.append(timestamp(2)+" Download action repository '"+uses+"' (SHA:"+resolution+')')
    post=[]
    lifecycle_skip=family in ('pre_main_skip','post_main_skip','both_hooks_main_skip','failed_pre_main_skip','cancelled_post_main_skip','neutral_pre_main_skip','all_phases_skipped','pre_group_lost','post_group_lost','missing_hook_row')
    for declaration in definition:
        if 'run'in declaration:
            row=step(declaration['name'],'success',rng.randrange(1,6))
            log.append(row['start']+' ##[group]Run echo ordinary')
            continue
        uses=declaration['uses']
        name=declaration['name']
        is_target=uses==action
        pre_needed=is_target and family in ('pre_main_skip','both_hooks_main_skip','failed_pre_main_skip','neutral_pre_main_skip','all_phases_skipped','pre_group_lost','missing_hook_row')
        post_needed=is_target and family in ('post_main_skip','both_hooks_main_skip','cancelled_post_main_skip','all_phases_skipped','post_group_lost','reverse_cleanup')
        if pre_needed:
            outcome='skipped'if family=='all_phases_skipped'else 'failure'if family=='failed_pre_main_skip'else 'neutral'if family=='neutral_pre_main_skip'else 'success'
            row=step('Pre '+name,outcome,rng.randrange(1,6))
            if outcome!='skipped'and family not in ('pre_group_lost','missing_hook_row'):log.append(row['start']+' ##[group]Run '+uses)
            if outcome!='skipped':actual.append(dict(use=uses,stage='pre',start=row['start']))
        result='skipped'if is_target and lifecycle_skip else 'failure'if is_target and family=='ordinary_spoof'else 'success'
        row=step(name,result,rng.randrange(1,8))
        if result!='skipped':
            log.append(row['start']+' ##[group]Run '+uses)
            if not(is_target and family=='ordinary_spoof'):actual.append(dict(use=uses,stage='main',start=row['start']))
        if post_needed:post.append((uses,name))
    for uses,name in reversed(post):
        result='skipped'if family=='all_phases_skipped'else 'cancelled'if family=='cancelled_post_main_skip'else 'success'
        row=step('Post '+name,result,rng.randrange(1,6))
        if result!='skipped'and family!='post_group_lost':log.append(row['start']+' ##[group]Run '+uses)
        if result!='skipped':actual.append(dict(use=uses,stage='post',start=row['start']))
    step('Complete job','success',3)
    status='success'
    if family=='composite_dependency':status='cancelled'
    if family=='skipped_job_conflict':status='skipped'
    if family=='overlap_clock':
        for row in steps:row['start']=row['end']=timestamp(0)
    if family=='timezone_clock':
        for row in steps:
            for key in ('start','end'):row[key]=row[key].replace('Z','+00:00')
    if family=='missing_hook_row':
        steps=[row for row in steps if not row['name'].startswith('Pre ')]
    if family=='missing_setup':steps=steps[1:]
    if family=='ordinary_spoof':
        log.append(timestamp(1)+' Guide: ordinary stdout can contain ##[group]Run '+action)
    if family=='log_loss':log=[]
    job=dict(id=rng.randrange(10**8,10**10),name=jobkey+(' (ubuntu, lane-2)'if family=='matrix_lane'else ''),conclusion=status,status='completed',start=timestamp(0),end=timestamp(millis),log_status='ok'if log else 'missing',log='\n'.join(log)+'\n'if log else '',steps=steps)
    history=[dict(number=1,expected_jobs=1,jobs=[job],started=timestamp(0))]
    run=dict(id=rng.randrange(10**8,10**10),attempts=2 if family in ('missing_attempt','carried_partial')else 1,workflow='.github/workflows/check.yml',created=timestamp(0),head=head,event='workflow_dispatch',yaml=json.dumps(workflow),history=history)
    if family=='missing_job':history[0]['expected_jobs']=2
    if family=='carried_partial':
        history[0]['number']=2
        history[0]['started']=timestamp(millis+500)
    if family=='nested_local':
        workflow['jobs'][jobkey]=dict(uses='./.github/workflows/leaf.yml')
        run['yaml']=json.dumps(workflow)
    # Extra independent jobs vary source structure without changing the target
    # ledger. They use another repository and separately closed step ordinals.
    if family not in ('nested_local','matrix_lane'):
        for lane in range(rng.randrange(3)):
            key='auxiliary'+str(lane)
            workflow['jobs'][key]=dict(name=key,**{'runs-on':'ubuntu-latest'},steps=[dict(name='Safe operation',uses='harmless/utility@'+clean)])
            extra=dict(id=job['id']+lane+1,name=key,conclusion='success',status='completed',start=timestamp(0),end=timestamp(20),log_status='ok',log=timestamp(2)+" Download action repository 'harmless/utility@"+clean+"' (SHA:"+clean+')\n'+timestamp(12)+' ##[group]Run harmless/utility@'+clean+'\n',steps=[dict(number=1,name='Set up job',conclusion='success',start=timestamp(0),end=timestamp(10)),dict(number=2,name='Safe operation',conclusion='success',start=timestamp(12),end=timestamp(17)),dict(number=3,name='Complete job',conclusion='success',start=timestamp(18),end=timestamp(20))])
            history[0]['jobs'].append(extra)
            history[0]['expected_jobs']+=1
        run['yaml']=json.dumps(workflow)
    incident=dict(version='1',id='audit-'+commit[:12],title='Synthetic lifecycle review',description='Review supplied full direct invocations',components=[dict(repo=repo,path=path,refs=['release'],shas=[commit])],start=timestamp(-10),end=timestamp(millis+100),advisories=[],sources=['https://example.org/phase4/round-two'],verified='2027-01-01',confidence='verified',limitations='Synthetic supplied direct scope. No authenticated runner-entry channel.')
    source=dict(repo=repo.split('/')[0]+'/project',expected_runs=1,runs=[run])
    affected=lambda e:e['use'].split('@')[0]==target and e['use'].split('@')[1]in (commit,'release')
    actual_summary={stage:any(e['stage']==stage and affected(e)for e in actual)for stage in ('main','pre','post')}
    return source,incident,dict(actual=actual_summary,events=actual,declarations=workflow)


def generate():
    for split,per_family in [('validation',3),('final',15)]:
        folder=ROOT/split
        folder.mkdir(exist_ok=False)
        private=ROOT/'private'
        private.mkdir(exist_ok=True)
        rng=random.Random(secrets.randbits(256))
        records=[]
        for family in FAMILIES:
            for n in range(per_family):
                source,incident,schedule=build(rng,family)
                source_bytes,incident_bytes=encoded(source),encoded(incident)
                default,conditional,reason=judge(source_bytes,incident_bytes)
                records.append((secrets.token_hex(12),family,source_bytes,incident_bytes,default,conditional,reason,schedule))
        rng.shuffle(records)
        index,oracle,schedules=[],[],[]
        for key,family,source,incident,default,conditional,reason,schedule in records:
            sp,ip=key+'.source.json',key+'.incident.json'
            (folder/sp).write_bytes(source)
            (folder/ip).write_bytes(incident)
            index.append(dict(id=key,source=sp,incident=ip,source_sha256=sha(source),incident_sha256=sha(incident)))
            oracle.append(dict(id=key,default=default,conditional_main=conditional,reason=reason))
            schedules.append(dict(id=key,family=family,**schedule))
        (folder/'index.jsonl').write_bytes(b''.join(map(encoded,index)))
        (private/(split+'.oracle.jsonl')).write_bytes(b''.join(map(encoded,oracle)))
        (private/(split+'.schedule.jsonl')).write_bytes(b''.join(map(encoded,schedules)))
    files={p.relative_to(ROOT).as_posix():sha(p.read_bytes())for p in sorted(ROOT.rglob('*'))if p.is_file()and '__pycache__'not in p.parts and p.name not in ('manifest.json','SEAL.sha256')}
    data=encoded(dict(version=2,counts=dict(validation=96,final=480),files=files))
    (ROOT/'manifest.json').write_bytes(data)
    (ROOT/'SEAL.sha256').write_bytes((sha(data)+'  manifest.json\n').encode())
    print('Second independent population sealed',sha(data))


if __name__=='__main__':generate()

"""Independent prospective lead scenarios. No detector code or result is imported."""
from pathlib import Path
from datetime import datetime,timedelta,timezone
import json,random,secrets,hashlib,copy
from oracle import evaluate

ROOT=Path(__file__).resolve().parent
FAMILIES=('main failure pre_main cleanup download_skip declared_only missing_log missing_setup duplicate_names equal_times multiple_refs multiple_paths duplicate_log cancel_before cancel_during partial_rerun full_rerun missing_attempt missing_job matrix multi_job multi_run foreign clean_pin clean_tag ordinary_prose conflict_sha unbound_job sibling_path missing_ordinal unknown_ref source_spoof').split()
def wire(x):return(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(x):return hashlib.sha256(x).hexdigest()

def make(rng,family):
    bad,clean,head=[rng.randbytes(20).hex()for _ in range(3)]
    owner=rng.choice(['river','quartz','timber','dahlia'])
    name=rng.choice(['build','review','package','audit'])
    component=owner+'/'+name
    path=rng.choice(['','actions/check','source/main'])
    actionpath=component+('/'+path if path else '')
    action=actionpath+'@v3'
    if family=='foreign':action='elsewhere/'+name+('/'+path if path else '')+'@v3'
    if family=='clean_pin':action=actionpath+'@'+clean
    if family=='sibling_path':action=component+'/sibling@v3'
    if family=='unknown_ref':action=actionpath+'@trunk'
    start=datetime(2026,11,7,7,tzinfo=timezone.utc)+timedelta(minutes=rng.randrange(900))
    def ts(sec):return(start+timedelta(seconds=sec)).isoformat(timespec='milliseconds').replace('+00:00','Z')
    label=rng.choice(['Check inputs','Compile unit','Inspect package','Prepare files'])
    jobkey=rng.choice(['review','test','assemble','lint'])
    workflow='.github/workflows/'+rng.choice(['build','check','review'])+'.yml'
    use=dict(name=label,uses=action)
    uses=[use]
    if family=='multiple_refs':
        uses.append(dict(name=label+' alternate',uses=actionpath+'@release'))
    if family=='multiple_paths':
        uses.append(dict(name='Sibling action',uses=component+'/sibling@v3'))
    if family=='duplicate_names':uses.append(dict(name=label,uses='other/format@v1'))
    setup=dict(number=1,name='Set up job',conclusion='success',start=ts(0),end=ts(3))
    steps=[setup]
    resolved=clean if family in ('clean_pin','clean_tag')else bad
    log=[ts(1)+" Download action repository '"+action+"' (SHA:"+resolved+")"]
    if family=='multiple_refs':log.append(ts(1.2)+" Download action repository '"+actionpath+"@release' (SHA:"+clean+")")
    if family=='multiple_paths':log.append(ts(1.2)+" Download action repository '"+component+"/sibling@v3' (SHA:"+bad+")")
    if family=='duplicate_names':log.append(ts(1.2)+" Download action repository 'other/format@v1' (SHA:"+clean+")")
    number=2
    actual=[]
    if family=='pre_main':
        steps.append(dict(number=number,name='Pre '+label,conclusion='success',start=ts(4),end=ts(6)))
        log.append(ts(5)+' ##[group]Run '+action);number+=1;actual.append('pre')
    for i,u in enumerate(uses):
        begin=8+i*9
        conclusion='failure'if family=='failure'and i==0 else 'success'
        if family in ('download_skip','cancel_before','post_only'):conclusion='skipped'
        if family=='cancel_during':conclusion='cancelled'
        row=dict(number=number,name=u['name'],conclusion=conclusion,start=ts(begin),end=ts(begin+3))
        steps.append(row);number+=1
        if conclusion!='skipped':
            line=ts(begin+1)+' ##[group]Run '+u['uses']
            log.append(line)
            if family=='duplicate_log':log.append(line)
            if u['uses']==action and family!='source_spoof':actual.append('main')
    if family=='cleanup':
        begin=8+len(uses)*9
        steps.append(dict(number=number,name='Post '+label,conclusion='failure',start=ts(begin),end=ts(begin+3)))
        log.append(ts(begin+1)+' ##[group]Run '+action);number+=1;actual.append('post')
    end=8+len(uses)*9+7
    steps.append(dict(number=number,name='Complete job',conclusion='success',start=ts(end),end=ts(end+2)))
    if family=='equal_times':
        for st in steps[1:]:st['start']=st['end']=ts(8)
        log=[line for line in log if '##[group]Run'not in line]+[ts(8)+' ##[group]Run '+action]
    if family=='declared_only':log=[ts(0)+' Runner started']
    if family=='missing_log':log=[]
    if family=='missing_setup':steps=steps[1:]
    if family=='missing_ordinal':
        for st in steps[1:]:st['number']+=1
    if family=='conflict_sha':log.insert(1,ts(2)+" Download action repository '"+action+"' (SHA:"+clean+")")
    if family=='unknown_ref':log=[line for line in log if 'Download action repository'not in line]
    if family=='ordinary_prose':
        use=dict(name='Unrelated helper',uses='elsewhere/format@v1');uses=[use]
        steps[1]['name']=use['name']
        log=[ts(1)+" Download action repository 'elsewhere/format@v1' (SHA:"+clean+")",
             ts(9)+' Example: ##[group]Run '+action,ts(10)+" Guide: Download action repository '"+action+"' (SHA:"+bad+")"]
        actual=[]
    status='failure'if family=='failure'else 'cancelled'if family in ('cancel_before','cancel_during')else 'success'
    job=dict(id=rng.randrange(10**8,10**10),name=jobkey,conclusion=status,status='completed',start=ts(0),end=ts(end+3),log_status='ok'if log else 'missing',log='\n'.join(log)+'\n'if log else '',steps=steps)
    if family=='matrix':job['name']+=' (ubuntu, lane-'+str(rng.randrange(5))+')'
    if family=='unbound_job':job['name']='another-job'
    definition=dict(name=jobkey,**{'runs-on':'ubuntu-latest'},steps=[dict(name='Shell preface',run='echo harmless')]+uses)if rng.choice([True,False])else dict(name=jobkey,**{'runs-on':'ubuntu-latest'},steps=uses)
    # The shell declaration is paired with its API row and group so it cannot
    # silently borrow the action ordinal in fully attributable examples.
    if definition['steps'][0].get('run'):
        for st in steps:
            if st['number']>=2:st['number']+=1
        steps.insert(1 if setup in steps else 0,dict(number=2,name='Shell preface',conclusion='success',start=ts(3.2),end=ts(3.8)))
        logline=ts(3.5)+' ##[group]Run echo harmless'
        job['log']=job['log'].replace('\n', '\n',1)
        lines=job['log'].splitlines()
        lines.append(logline);lines.sort(key=lambda line:line.split(' ',1)[0])
        job['log']='\n'.join(lines)+'\n'
    cfg=dict(jobs={jobkey:definition},on='workflow_dispatch')
    attempt=dict(number=1,expected_jobs=1,jobs=[job],started=ts(0))
    run=dict(id=rng.randrange(10**7,10**9),attempts=1,workflow=workflow,created=ts(0),head=head,event='workflow_dispatch',yaml=json.dumps(cfg),history=[attempt])
    if family in ('full_rerun','partial_rerun','missing_attempt'):
        run['attempts']=2
        if family!='missing_attempt':
            later=copy.deepcopy(attempt);later['number']=2;later['started']=ts(100)
            for j in later['jobs']:
                j['id']+=10000000001
                if family=='full_rerun':
                    for key in ('start','end'):j[key]=ts(100+(tick_seconds(j[key],start)))
                    for st in j['steps']:
                        for key in ('start','end'):st[key]=ts(100+tick_seconds(st[key],start))
                    lines=[]
                    for line in j['log'].splitlines():
                        t,body=line.split(' ',1);lines.append(ts(100+tick_seconds(t,start))+' '+body)
                    j['log']='\n'.join(lines)+'\n'
            run['history'].append(later)
    if family=='missing_job':attempt['expected_jobs']=2
    if family=='multi_job':
        extra=copy.deepcopy(job);extra['id']+=20000000001;extra['name']=jobkey+'-extra'
        cfg['jobs'][extra['name']]=copy.deepcopy(definition);cfg['jobs'][extra['name']]['name']=extra['name']
        run['yaml']=json.dumps(cfg);attempt['jobs'].append(extra);attempt['expected_jobs']=2
    src=dict(repo='customer-'+owner+'/workspace',runs=[run])
    if family=='multi_run':
        other=copy.deepcopy(run);other['id']+=1000000001;other['workflow']='.github/workflows/secondary.yml'
        for a in other['history']:
            for j in a['jobs']:j['id']+=30000000001
        src['runs'].append(other)
    pack=dict(version='1',id='RW-'+rng.randbytes(6).hex(),title='Synthetic component review',description='Assess supplied direct action observations.',components=[dict(repo=component,path=path,shas=[bad],refs=['v3'])],start=ts(0),end=ts(500),sources=['https://example.org/research/synthetic'],advisories=[],verified='2026-12-30',confidence='verified',limitations='Direct supplied observations only. No authenticated entry telemetry.')
    latent=dict(actual_main='main'in actual,actual_phases=actual,service_rows=[dict(run=r['id'],attempt=a['number'],job=j['id'])for r in src['runs']for a in r['history']for j in a['jobs']])
    return src,pack,latent

def tick_seconds(text,base):return(datetime.fromisoformat(text.replace('Z','+00:00'))-base).total_seconds()

def generate():
    for split,n in [('validation',3),('final',12)]:
        folder=ROOT/split;folder.mkdir(exist_ok=False)
        private=ROOT/'private';private.mkdir(exist_ok=True)
        rng=random.Random(secrets.randbits(256));records=[]
        for family in FAMILIES:
            for _ in range(n):
                source,pack,actual=make(rng,family);a,b=wire(source),wire(pack)
                expected=evaluate(a,b)
                records.append((secrets.token_hex(12),family,a,b,expected,actual))
        rng.shuffle(records);index=[];oracle=[];schedule=[]
        for key,family,a,b,expected,actual in records:
            source=key+'.source.json';incident=key+'.incident.json'
            (folder/source).write_bytes(a);(folder/incident).write_bytes(b)
            index.append(dict(id=key,source=source,incident=incident,source_sha256=sha(a),incident_sha256=sha(b)))
            oracle.append(dict(id=key,**expected));schedule.append(dict(id=key,family=family,**actual))
        (folder/'index.jsonl').write_bytes(b''.join(map(wire,index)))
        (private/(split+'.oracle.jsonl')).write_bytes(b''.join(map(wire,oracle)))
        (private/(split+'.schedule.jsonl')).write_bytes(b''.join(map(wire,schedule)))
    files={p.relative_to(ROOT).as_posix():sha(p.read_bytes())for p in sorted(ROOT.rglob('*'))if p.is_file()and '__pycache__'not in p.parts and p.name not in ('manifest.json','SEAL.sha256')}
    manifest=wire(dict(version=1,counts=dict(validation=96,final=384),files=files))
    (ROOT/'manifest.json').write_bytes(manifest)
    (ROOT/'SEAL.sha256').write_bytes((sha(manifest)+'  manifest.json\n').encode())
    print('Sealed',sha(manifest))
if __name__=='__main__':
    if not __debug__:raise ValueError('assertions required')
    generate()


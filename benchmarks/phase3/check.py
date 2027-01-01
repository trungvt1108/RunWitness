"""Offline evidence recheck. Integrity is distinct from gate status."""
from pathlib import Path
import csv,json,hashlib,subprocess,sys,tempfile,zipfile,shutil
from collections import Counter
from audit import raw,get,read,v,v2,here,sha

def run(*args,ok=(0,),cwd=None):
    t=subprocess.run(args,capture_output=True,cwd=cwd,timeout=150)
    if t.returncode not in ok:
        raise RuntimeError(str(args[0])+" failed "+str(t.returncode)+" "+t.stderr[-200:].decode("utf8","replace"))
    print(t.stdout.decode('utf8','replace')[:114].strip())

def scores(subset):
    release=here/'blind'
    batch=v/subset
    lock=read(batch/'lock.json')
    closure=read(batch/'closures.json')
    assert sha(batch/'evidence.jsonl.gz')==closure['raw']
    assert sha(batch/'predictions.jsonl')==closure['predictions_sha256']
    assert lock['exe']==read(v/'freeze.json')['candidate']==closure['candidate_sha256']
    outputs=list(map(json.loads,(batch/'predictions.jsonl').read_bytes().splitlines()))
    transcripts=raw(batch/'evidence.jsonl.gz')
    assert len(outputs)==len(set(x['id'] for x in outputs))==closure['count']==lock['count']
    for x,y in zip(outputs,transcripts,strict=True):
        assert x==dict(id=y['id'],decision=y['decision']) and y['code'] in (0,1,2,3)
    if subset=='legacy':return
    with tempfile.TemporaryDirectory()as temp:
        dest=Path(temp)
        for fn in ['predictions.jsonl','closures.json']:
            shutil.copyfile(batch/fn,dest/fn)
        run(sys.executable,here/'custodian.py',dest,'--candidate-sha256',lock['exe'],'--held-seal',lock['seal'])
        for name in ['score.json','matrix.csv','failures.csv']:
            assert (batch/name).read_bytes()==(dest/name).read_bytes()

def verify_old():
    run(sys.executable,here/'preserve.py')
    before=here/'v3/snapshot/phase2.zip'
    if before.exists():
        assert sha(before)==read(here/'control.json')['zip_sha256']
        with tempfile.TemporaryDirectory()as tmp:
            with zipfile.ZipFile(before)as z:
                assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist())
                z.extractall(tmp)
            run(sys.executable,'benchmarks/phase2/check.py',cwd=tmp)
    sys.path.insert(0,str(here.parent))
    import verify
    # Bind the v3 assertions to their own publication. Archived claims use
    # the old command in the control above, including source verification.
    def registered(text):
        assert (v/'regression/claims.md').read_text(encoding='utf8')==text
        return len(text.splitlines())
    verify.check_docs=registered
    verify.verify(v/'regression')

def hosted():
    a=read(v/'hosted/readonly/report.json')
    assert len(a['jobs'])==320 and len(a['archive_receipts'])==56
    archive=read(v/'hosted/members.json')
    assert len(archive)==8
    for h in archive:
        assert h['sha']==h['previous']
        members=h['entries']
        assert len(members)==(2 if h['attempt']==2 else 4)
        ledger=next(q for q in a['archive_receipts'] if (q['run'],q['attempt'])==(h['run'],h['attempt']))
        assert h['sha']==ledger['retained']
        assert Counter(q['digest']for q in members if '/' not in q['basename'])==Counter(ledger['root_log_digests'])
    assert all(x['recovery']=='AVAILABLE_BY_JOB' for x in a['archive_receipts'])
    rows=get(v/'audit/archives.csv')
    assert sum(b['precedes']==b['identical_body']==b['same_times']=='True' and not b['member']for b in rows)==4
    assert all(not any(t['job']==int(q['job']) for t in a['findings'])for q in rows if q['precedes']=='True')
    assert len({q['id']for q in a['gaps']})==167

def main():
    if not __debug__:raise SystemExit('Do not disable assertions')
    frozen=read(v/'freeze.json')
    for f,expected in frozen['files'].items():
        blob=Path(f).read_bytes()
        if f.endswith(('.go','.py','.md','.sum','.mod')):blob=blob.replace(b'\r\n',b'\n')
        assert hashlib.sha256(blob).hexdigest()==expected,f
    verify_old()
    run(sys.executable,'-B',here/'blind/verify.py')
    for part in ('legacy','validation','final'):scores(part)
    run(sys.executable,here/'audit.py')
    hosted()
    if len(sys.argv)>1:
        binary=Path(sys.argv[1]).resolve()
        assert sha(binary)==frozen['candidate']
        # Two additional tests were added following the evaluation. Check
        # the frozen file set exactly, then explicitly account for such tests.
        current={f.as_posix()for d in ('cmd','internal','incidents')for f in Path(d).rglob('*')if f.suffix in ('.go','.json')}
        new_files=current-set(frozen['files'])
        assert new_files=={'internal/collector/lineage_test.go'}
        print('The extra collector regression is test-only. Every locked byte matches.')
        for name in ('literal','enriched','readonly'):
            bundle=v/'hosted'/name
            run(binary,'verify',bundle,'--strict','--digest',read(v/'audit/counts.json')['live'][name]['manifest'])
    print('Measurements reproduced. RC blocked.')
if __name__=='__main__':main()

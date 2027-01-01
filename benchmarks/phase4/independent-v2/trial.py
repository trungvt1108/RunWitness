"""Run a full split. Read no private record, family or latent schedule."""
from pathlib import Path
import concurrent.futures
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parent


def sha(value):return hashlib.sha256(value).hexdigest()


def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode()


def write(path,value):
    with path.open('xb')as out:out.write(encoded(value))


def trial(binary,split,destination):
    binary=Path(binary).resolve(strict=True)
    destination=Path(destination)
    expected={'validation':96,'final':480}[split]
    held=(ROOT/'SEAL.sha256').read_text().split()[0]
    manifest_bytes=(ROOT/'manifest.json').read_bytes()
    if sha(manifest_bytes)!=held:raise ValueError('manifest changed')
    manifest=json.loads(manifest_bytes)
    index_bytes=(ROOT/split/'index.jsonl').read_bytes()
    if sha(index_bytes)!=manifest['files'][split+'/index.jsonl']:raise ValueError('index changed')
    index=list(map(json.loads,index_bytes.splitlines()))
    if len(index)!=expected or len({a['id']for a in index})!=expected:raise ValueError('index population')
    inputs=[]
    for row in index:
        source=(ROOT/split/row['source']).read_bytes()
        incident=(ROOT/split/row['incident']).read_bytes()
        if sha(source)!=row['source_sha256']or sha(incident)!=row['incident_sha256']:raise ValueError('input changed')
        inputs.append((row['id'],source,incident))
    destination.mkdir(parents=True,exist_ok=False)
    lock=dict(candidate_sha256=sha(binary.read_bytes()),manifest_sha256=held,adapter_sha256=sha(Path(__file__).read_bytes().replace(b'\r\n',b'\n')),split=split)
    write(destination/'lock.json',lock)
    def invoke(record):
        key,source,incident=record
        with tempfile.TemporaryDirectory()as temp:
            work=Path(temp)
            (work/'source.json').write_bytes(source)
            (work/'incident.json').write_bytes(incident)
            start=time.perf_counter_ns()
            try:
                result=subprocess.run([str(binary),'import','source.json','--incident','incident.json','--output','bundle','--json','--step-model'],cwd=work,env={'SystemRoot':os.environ.get('SystemRoot',''),'PATH':'','TMP':temp,'TEMP':temp,'HOME':temp,'USERPROFILE':temp},capture_output=True,timeout=45)
            except subprocess.TimeoutExpired:
                return dict(id=key,error='crash',diagnostic='timeout')
            entry=dict(id=key,code=result.returncode,ns=time.perf_counter_ns()-start,stdout_sha256=sha(result.stdout),stderr_sha256=sha(result.stderr))
            if result.returncode not in (0,1,2,3):return dict(**entry,error='import_failure',diagnostic=result.stderr.decode('utf8','replace'))
            try:
                report=json.loads(result.stdout)
                entry['report']=report
                entry['decision']=report['decision'].lower()
                entry['main_decision']=report['main_decision'].lower()
                conditional=report.get('conditional_main_dispatch')
                entry['conditional_main_dispatch']=conditional.lower()if isinstance(conditional,str)else None
                for value in [entry['decision'],entry['main_decision']]:
                    if value not in ('positive','negative','abstain'):raise ValueError('decision')
            except (ValueError,KeyError,TypeError):return dict(**entry,error='invalid')
            return entry
    errors=[]
    with concurrent.futures.ThreadPoolExecutor(4)as pool,gzip.GzipFile(str(destination/'raw.jsonl.gz'),mode='xb',mtime=0)as raw,(destination/'predictions.jsonl').open('xb')as predictions:
        for result in pool.map(invoke,inputs):
            raw.write(encoded(result))
            if 'error'in result:errors.append(result)
            else:predictions.write(encoded({k:result[k]for k in ('id','decision','conditional_main_dispatch','main_decision')}))
    if sha(binary.read_bytes())!=lock['candidate_sha256']:raise ValueError('binary changed')
    write(destination/'closures.json',dict(valid=not errors,count=expected,crashes=sum(e['error']=='crash'for e in errors),import_failures=sum(e['error']=='import_failure'for e in errors),missing=len(errors),duplicates=0,invalid=sum(e['error']=='invalid'for e in errors),predictions_sha256=sha((destination/'predictions.jsonl').read_bytes()),raw_sha256=sha((destination/'raw.jsonl.gz').read_bytes())))
    print(split,expected,'cases',len(errors),'errors')
    if errors:raise SystemExit(2)


if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    trial(*sys.argv[1:])

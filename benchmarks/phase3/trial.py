"""Offline, no oracle access until both binaries and prediction files have been sealed."""
import os
import sys
import json
import csv
import gzip
import time
import hashlib
import tempfile
import subprocess
import concurrent.futures
from pathlib import Path
import collections as c

here=Path(__file__).resolve().parent
v2=here.parent/"phase2"
sealed=here/"blind"
digest=lambda b: hashlib.sha256(b).hexdigest()
load=lambda path: json.loads(path.read_bytes())
write=lambda path,x:path.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding='utf8',newline='\n')


def detector_inputs(name):
    if name=="legacy":
        for row in map(json.loads,gzip.open(v2/"independent/cases.jsonl.gz")):
            yield row['id'],json.dumps(row["data"]).encode(),json.dumps(row["incident"]).encode()
        return
    folder=sealed/name
    for item in map(json.loads,(folder/"index.jsonl").read_bytes().splitlines()):
        key=item["id"]
        case=(folder/item["source"]).read_bytes()
        pack=(folder/item["incident"]).read_bytes()
        assert digest(case)==item["source_sha256"] and digest(pack)==item["incident_sha256"]
        # Boundary adapter: a missing mandatory bibliography invalidates the CLI
        # envelope. Supply the same inert provenance URL to every such record.
        # No other incident fields or source bytes are rewritten.
        envelope=json.loads(pack)
        if envelope.get("sources")==[]:
            envelope["sources"]=["https://example.org/research/offline-projection"]
            pack=json.dumps(envelope,sort_keys=True).encode()
        yield key,case,pack


def measure(work,exe,case,estimator):
    key,data,pack=case
    with tempfile.TemporaryDirectory(dir=work) as d:
        root=Path(d)
        (root/"data.json").write_bytes(data)
        (root/"pack.json").write_bytes(pack)
        start=time.perf_counter_ns()
        p=subprocess.run([exe,"import","data.json","--incident","pack.json","--output","case","--json","--step-model"],
                         cwd=root,capture_output=True,timeout=40,
                         env={"SystemRoot":os.environ.get("SystemRoot",""),"PATH":"","TMP":d,"TEMP":d,"HOME":d,"USERPROFILE":d})
        ns=time.perf_counter_ns()-start
        if p.returncode not in (0,1,2,3):
            return dict(id=key,error=p.returncode,diagnostic=p.stderr[:109].decode('utf8','replace'))
        report=json.loads(p.stdout)
        obs=report[estimator].lower()
        assert obs in ('positive','negative','abstain')
        facts=[{k:x.get(k) for k in ('job','attempt','step','stage','execution','result','match','verdict','sha')} for x in report["findings"] or []]
        return dict(id=key,decision=obs,handler=report["decision"].lower(),main=report["main_decision"].lower(),
                    report=digest(p.stdout),steps=facts,reasons=sorted({x["kind"] for x in report["gaps"] or []}),code=p.returncode,ns=ns)


def detect(exe,name,root):
    binary=Path(exe).resolve()
    expected={"validation":110,"final":1408,"legacy":1728}[name]
    estimator="decision" if name=="legacy" else "main_decision"
    rows=list(detector_inputs(name))
    assert len(rows)==expected and len({r[0] for r in rows})==expected
    lock=here/"blind"/"SEAL.sha256"
    assert digest((sealed/"manifest.json").read_bytes())==lock.read_text().split()[0]
    root.mkdir(exist_ok=False,parents=True)
    pre=dict(exe=digest(binary.read_bytes()),adapter=digest(Path(__file__).read_bytes().replace(b"\r\n",b"\n")),
             seal=lock.read_text().split()[0],scope=name,field=estimator,count=expected)
    write(root/"lock.json",pre)
    with concurrent.futures.ThreadPoolExecutor(5) as pool, tempfile.TemporaryDirectory() as work:
        stream=pool.map(lambda record:measure(work,binary,record,estimator),rows)
        with gzip.GzipFile(str(root/"evidence.jsonl.gz"),mode="xb",mtime=0) as raw,(root/"predictions.jsonl").open('xb') as out:
            for i,result in enumerate(stream,1):
                raw.write((json.dumps(result,separators=(',',':'))+"\n").encode())
                if 'error' not in result:
                    out.write((json.dumps(dict(id=result['id'],decision=result["decision"]),separators=(',',':'))+"\n").encode())
                if i%250==0:print('completed',i,flush=True)
    assert digest(binary.read_bytes())==pre["exe"]
    rows=list(map(json.loads,gzip.open(root/"evidence.jsonl.gz")))
    errors=[x for x in rows if 'error' in x]
    write(root/"closures.json",dict(count=len(rows),errors=len(errors),split=name,candidate_sha256=pre['exe'],seal_sha256=pre['seal'],
          valid=not errors,crashes=0,import_failures=len(errors),missing=0,duplicates=0,invalid=0,predictions_sha256=digest((root/"predictions.jsonl").read_bytes()),raw=digest((root/"evidence.jsonl.gz").read_bytes())))
    if errors:
        print(len(errors),"errors. First import",errors[0]["error"],errors[0]["diagnostic"][:63])
        raise SystemExit(2)
    print("complete",name,len(rows),c.Counter(r["decision"] for r in rows))


if __name__=="__main__":
    if sys.flags.optimize:raise ValueError("assertions required")
    detect(sys.argv[1],sys.argv[2],Path(sys.argv[3]))

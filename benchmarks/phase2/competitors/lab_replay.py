"""Benchmark B3 on current lab archives. No credentials go into the scanner."""
import hashlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import zipfile

sys.path.insert(0,str(Path(__file__).parent))
import fixture
import run

LAB = "trungvt1108/runwitness-lab"
API = "repos/"+LAB+"/actions/runs"
A = "e8278af14e1e200cff784caff1dca7ca69a9520d"

def fetch(path):
    return subprocess.check_output(["gh","api",path],stderr=subprocess.DEVNULL,timeout=55)


def main(folder):
    records = [json.loads(row) for row in (folder/"dispatch.jsonl").read_bytes().splitlines()]
    assert len(records)==48 and all(row["repo"]==LAB for row in records)
    ids = {r["run"] for r in records}
    remote = json.loads(fetch(API+"?per_page=100"))["workflow_runs"]
    assert {r["id"] for r in remote}==ids
    evidence = {}
    archives = {}
    cache = run.DIST/"lab-zip"
    cache.mkdir(exist_ok=True)
    for case in remote:
        key = case["id"]
        assert case["status"]=="completed"
        path = cache/str(key)
        if not path.exists():
            path.write_bytes(fetch(API+f"/{key}/logs"))
        data = path.read_bytes()
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            assert z.testzip() is None
        archives[key] = ("lab",data)
        evidence[key] = dict(digest=hashlib.sha256(data).hexdigest(),size=len(data),
                             attempt=case["run_attempt"],created=case["created_at"])
    class Replay(fixture.Mock):
        def metadata(self,key):
            row=super().metadata(key)
            row.update(run_attempt=evidence[key]["attempt"],created_at=evidence[key]["created"])
            return row
    run.Mock=Replay
    fixture.START=run.START=min(r["created_at"] for r in remote)
    fixture.END=run.END=max(r["created_at"] for r in remote)
    fixture.REPO=run.REPO=LAB
    fixture.RUNS=run.RUNS="/"+API
    fixture.WORKFLOW=run.WORKFLOW="/repos/"+LAB+"/actions/workflows/7"
    with tempfile.TemporaryDirectory(dir=run.DIST) as tmp:
        work=Path(tmp)
        (work/"targets.json").write_text(json.dumps({LAB:[A]}))
        result=run.invoke("B3",archives,work,None)
        requests=[x[0] for x in result["trace"]]
        assert all(requests.count(f"/{API}/{i}/logs")==1 for i in ids)
        assert all(requests.count(f"/zip/{i}")==1 for i in ids)
        print(len(archives),len(result["ids"]),len(set(result["ids"])),result["ms"])
        (folder/"b3.json").write_text(json.dumps(dict(pin=run.PINS["B3"],input=evidence,
            scope="current run-level archives only",target={LAB:[A]},sample=result),indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main(Path(sys.argv[1]))

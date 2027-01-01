import collections as co
import json
from pathlib import Path
import hashlib
import sys
import gzip
import csv

base=Path(__file__).resolve().parent
data=base/"v2"
observed=data/"live"
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def read(file):
    return json.loads(file.read_bytes().decode("utf-8-sig"))


def common():
    statement=read(observed/"collection.json")
    checks=read(data/"checks/hosted-verification.json")
    names={p.parent.name for p in observed.glob("*/manifest.json")}
    assert names=={x["trial"] for x in checks}
    for row in checks:
        folder=observed/row["trial"]
        assert row["exitcode"]==0
        manifest=folder/"manifest.json"
        assert sha(manifest)==row["digest"]
        assert all(sha(folder/key)==digest for key,digest in read(manifest)["files"].items())
        r=read(folder/"report.json")
        assert len(r["gaps"] or [])==row["gaps"] and row["requests"]==r["requests"]
    if len(sys.argv)==2:
        assert sha(Path(sys.argv[1]))==statement["binary"]
    print("Verified all five lab projections, including the retained budget stop")
    with (data/"independent"/"scores.csv").open(encoding="utf8") as f:
        scores=list(csv.DictReader(f))
    labels=co.Counter((score['label'], score['predicted']) for score in scores)
    assert len(scores)==1728 and len({score["family"] for score in scores})==36
    assert labels[("abstain","negative")]==48 and labels[("abstain","positive")]==48
    assert all(score['verified']=='1' and score['identical']=='1' for score in scores)
    print("Independent unsupported calls",sum(c for (truth,answer),c in labels.items() if truth=="abstain" and answer!=truth))
    def cases(directory):
        with gzip.open(directory/"raw.jsonl.gz") as fp:
            return {x["id"]:x["methods"]["B5"] for x in map(json.loads,fp)}
    prior=cases(base.parent/"release")
    current=cases(data/"regression")
    assert prior.keys()==current.keys()
    transitions=co.Counter((a["answer"],current[k]["answer"]) for k,a in prior.items())
    assert sum(n for (x,y),n in transitions.items() if x!=y)==transitions["abstain","negative"]==198
    closed=[k for k in prior if prior[k]["report"]["completeness"]!=current[k]["report"]["completeness"]]
    with gzip.open(data/"regression"/"raw.jsonl.gz") as scope_file:
        integrity={row["id"] for row in map(json.loads,scope_file) if row["stratum"]=="integrity"}
    assert len(integrity)==100
    assert len(set(closed)&integrity)==73
    assert len(set(closed)-integrity)==311
    print("Changed scope: 311 execution cases and 73 pre-mutation imports")

    assert sum('unfinished_job' in {gap['kind'] for gap in prior[k]['report']['gaps']} and
               current[k]['report']['completeness']=="COMPLETE_WITHIN_SCOPE" and
               prior[k]["report"]["completeness"]!="COMPLETE_WITHIN_SCOPE" for k in closed if k not in integrity)==311
    print("All import transitions",dict(transitions))
    print("Frozen identity",statement["binary"])
    print("Trusted manifest",statement["manifest"])


if __name__=="__main__":
    if sys.flags.optimize:
        raise SystemExit("enable assertions")
    common()

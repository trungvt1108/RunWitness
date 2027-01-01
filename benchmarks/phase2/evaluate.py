"""Locked CLI evaluation. Oracle data is consumed only after inference."""
import collections
import csv
import gzip
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import tempfile

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from run import measure_cli, canonical, sources
from independent.freeze import read

folder = here / "v2" / "independent"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run_one(binary, row):
    case = dict(data=row["data"], incident=row["incident"], mutation=None)
    with tempfile.TemporaryDirectory() as work:
        result = measure_cli(binary, Path(work), case)
        path = Path(work)/"bundle"/"report.json"
        if path.is_file():
            report = json.loads(path.read_bytes())
            result["scoped"] = report.get("decision", "ABSTAIN").lower()
            result["stages"] = [f["stage"] for f in report["findings"] or []]
    return dict(id=row["id"], result=result)


def score(row, item):
    assert item["id"] == row["id"]
    obs = item["result"]
    valid = not obs["unsupported"] and obs["identical"] and obs["verify"]["code"] == 0
    predicted = obs.get("scoped", "abstain") if valid else "abstain"
    return dict(id=row["id"], family=row["family"], label=row["decision"],
                truth=int(row["execution"]), predicted=predicted,
                baseline_rule=obs["answer"], verified=int(valid),
                identical=int(obs.get("identical", False)), ns=obs["ns"],
                explanation=row["explanation"])


def evaluate(binary):
    rows = list(read())
    assert len(rows) >= 1000 and len(rows) == len(set(r["id"] for r in rows))
    folder.mkdir(exist_ok=False)
    lock = dict(binary=sha(binary.read_bytes()), sources=sources(),
                evaluator=sha(Path(__file__).read_bytes().replace(b"\r\n", b"\n")),
                cases=sha((here/"independent"/"cases.jsonl.gz").read_bytes()),
                workers=4, executable=binary.name, count=len(rows))
    (folder/"candidate.json").write_bytes(canonical(lock))
    with ThreadPoolExecutor(max_workers=4) as pool, (folder/"raw.jsonl.gz").open("xb") as f, \
            gzip.GzipFile(filename="", fileobj=f, mode="wb", mtime=0) as log:
        for i, result in enumerate(pool.map(lambda row: run_one(binary,row), rows),1):
            log.write(canonical(result))
            if i%200 == 0:
                print(i,flush=True)
    assert sha(binary.read_bytes()) == lock["binary"] and sources() == lock["sources"]


def verify(write):
    oracle = list(read())
    lock = json.loads((folder/"candidate.json").read_bytes())
    assert lock["sources"] == sources()
    assert lock["evaluator"] == sha(Path(__file__).read_bytes().replace(b"\r\n", b"\n"))
    assert lock["cases"] == sha((here/"independent"/"cases.jsonl.gz").read_bytes())
    with gzip.open(folder/"raw.jsonl.gz") as fp:
        rows = [score(r,x) for r,x in zip(oracle,map(json.loads,fp),strict=True)]
    path = folder/"scores.csv"
    if write:
        with path.open("x",encoding="utf8",newline="") as fp:
            w = csv.DictWriter(fp, list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    with path.open(encoding="utf8") as fp:
        assert list(csv.DictReader(fp)) == [{k:str(v) for k,v in r.items()} for r in rows]
    print("Cases",len(rows),"Verified",sum(r["verified"] for r in rows))
    for field in ("truth","label"):
        print(field, dict(collections.Counter((r[field], r["predicted"]) for r in rows)))


if __name__ == "__main__":
    if len(sys.argv)==2:
        evaluate(Path(sys.argv[1]).resolve())
    verify(len(sys.argv)==2)

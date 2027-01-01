"""Audit the complete lab census offline, without reading server logs or credentials."""
from pathlib import Path
import collections as co
import csv
import hashlib
import json
import sys
from datetime import datetime

base=Path(__file__).resolve().parent/"v2"/"live"


def load(name):
    return json.loads((base/name).read_bytes())


def ms(start,end):
    if not start or not end:
        return ""
    return int((datetime.fromisoformat(end)-datetime.fromisoformat(start)).total_seconds()*1000)


def save(name,rows):
    path=base/name
    if "--write" in sys.argv:
        with path.open("x",encoding="utf8",newline="") as f:
            w=csv.DictWriter(f,rows[0].keys(),lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    with path.open(encoding="utf8") as f:
        assert list(csv.DictReader(f))==[{k:str(v) for k,v in row.items()} for row in rows]


def main():
    data=load("case/source.json")
    report=load("case/report.json")
    bench=load("collection.json")
    manifest=load("case/manifest.json")
    assert bench["manifest"]==hashlib.sha256((base/"case/manifest.json").read_bytes()).hexdigest()
    for path,ref in manifest["files"].items():
        assert hashlib.sha256((base/"case"/path).read_bytes()).hexdigest()==ref
    assert bench["binary"]==load("../independent/candidate.json")["binary"]
    schedule={r["run"]:r for r in map(json.loads,(base/"dispatch.jsonl").read_bytes().splitlines())}
    assert len(schedule)==48 and len(data["runs"])==data["expected_runs"]==len(schedule)
    with (base/"attempt-jobs.csv").open(encoding="utf-8-sig") as fp:
        observations={int(r["job"]):r for r in csv.DictReader(fp)}
    cmp=load("b3.json")["sample"]
    matched=set(cmp["ids"])
    assigned=2  # repository lookup + one page of 48 parents
    activity=[]
    per_job=[]
    known=set()
    for run in data["runs"]:
        key=run["id"]
        schedule_row=schedule[key]
        assert run["head"]==schedule_row["head"] and run["attempts"]==len(run["history"])
        for a in run["history"]:
            n=a["number"]
            expected=entered=pre=seconds=active=0
            names=[]
            findings=[]
            for job in a["jobs"]:
                jid=job["id"]
                assert jid not in known
                known.add(jid)
                it=observations[jid]
                assert (int(it["run"]),int(it["attempt"]))==(key,n)
                assert it["markers"]==it["expected"] and it["markers"]!="?"
                assert it["log_sha256"]==job.get("digest","")
                fired=it["markers"].count("A")
                observed=sum(f["stage"]=="main" and f["verdict"]=="KNOWN_BAD_EXECUTION"
                             for f in report["findings"] if f["job"]==jid)
                assert observed==int(it["observed_main_A"])
                expected+=fired
                entered+=observed
                pre+=int(it["observed_pre_A"])
                scheduled=job["conclusion"]!="skipped"
                active+=scheduled
                if scheduled:
                    names.append(it["markers"])
                    findings.append(str(jid))
                # The early instrument formatted a Go Duration quotient as a time
                # string. Recompute integer ms directly from the retained API values.
                elapsed=ms(job.get("start"),job.get("end"))
                if scheduled and elapsed!="":
                    seconds+=elapsed
                per_job.append(dict(**{k:v for k,v in it.items() if k!="wall_ms"},
                                    api_start=job.get("start",""),api_end=job.get("end",""),
                                    duration_ms=elapsed,job_log_requests=int(scheduled)))
            assert a["expected_jobs"]==len(a["jobs"])
            cost=2+int(active>0)+active+int(n==1)
            assigned+=cost
            gaps=[g["kind"] for g in report["gaps"] if g["run"]==key and g["attempt"] in (0,n)]
            activity.append(dict(run=key,attempt=n,mode=schedule_row["mode"],created=run["created"],
                                 started=a["started"],workflow_head=run["head"],
                                 jobs=len(a["jobs"]),scheduled=active,ids="|".join(findings),
                                 markers="|".join(names),expected_main_a=expected,observed_main_a=entered,
                                 observed_pre_a=pre,api_gets=cost,job_ms_sum=seconds,
                                 archive=bool(a.get("archive")),missing="|".join(sorted(set(gaps))),
                                 current_b3=(int(key in matched) if n==run["attempts"] else "UNSUPPORTED_HISTORY"),
                                 result="UNRESOLVED" if expected>entered else "EXCESS" if entered>expected else "COUNTS_AGREE"))
    assert assigned==report["requests"]==data["requests"] and not data["scope"]["exhausted"]
    assert known==set(observations) and len(activity)==56
    save("attempts.csv",activity)
    save("jobs.csv",per_job)
    print("Ledger",len(schedule),len(activity),len(per_job),sum(r["scheduled"] for r in activity),assigned)
    print("Per-attempt",co.Counter((r["expected_main_a"]>0,r["observed_main_a"]>0) for r in activity))
    print("Current archives",co.Counter((r["expected_main_a"]>0,r["current_b3"]) for r in activity if r["current_b3"]!="UNSUPPORTED_HISTORY"))
    print("Main entry count",sum(r["expected_main_a"] for r in activity),sum(r["observed_main_a"] for r in activity))
    print("Incomplete archives",sum(not r["archive"] for r in activity))
    print("Project scope",report["decision"],report["completeness"],len(report["gaps"]))


if __name__=="__main__":
    main()

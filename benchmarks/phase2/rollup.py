"""Produce metrics from raw observations. No dataset changes or network calls."""
import csv
import collections as co
import json
from statistics import median
import gzip
from pathlib import Path

here=Path(__file__).resolve().parent
v=here/"v2"


def aggregate(rows):
    n=len(rows)
    total=lambda f:sum(bool(f(x)) for x in rows)
    p=total(lambda x:x["pred"]=="positive")
    positive=total(lambda x:x["truth"])
    negative=total(lambda x:x["pred"]=="negative")
    tp=total(lambda x:x["pred"]=="positive" and x["truth"])
    tn=total(lambda x:x["pred"]=="negative" and not x["truth"])
    fp=p-tp
    fn=negative-tn
    return dict(n=n,tp=tp,fp=fp,tn=tn,fn=fn,abstain_pos=positive-tp-fn,abstain_neg=n-positive-tn-fp,
                precision=tp/p if p else None,recall=tp/positive if positive else None,
                f1=2*tp/(positive+p) if positive+p else None,decisions=p+negative,
                coverage=(p+negative)/n,correct_per_case=(tp+tn)/n)


def regression(folder):
    rows=[r for r in map(json.loads,gzip.open(folder/"raw.jsonl.gz"))]
    methods=[r["methods"]["B5"] for r in rows]
    cases=[dict(**r,pred=r["methods"]["B5"]["answer"]) for r in rows if r["stratum"]!="integrity"]
    full=[r for r in cases if r["visibility"]=="full"]
    missing=[r for r in cases if r["visibility"] in ("partial","unobservable")]
    assert len(rows)==1000 and len(cases)==900 and len(full)==500 and len(missing)==300
    assert len({x["id"] for x in cases})==900
    assert all(r["verify"]["code"]==0 and r["identical"] for r in methods)
    tamper=[r["changed"]["code"] for r in methods if "changed" in r]
    assert tamper==[4]*100
    gaps=co.Counter(g["kind"] for row in cases for g in row["methods"]["B5"]["report"]["gaps"])
    return dict(execution=aggregate(cases),full=aggregate(full),
                incomplete_negatives=sum(x["pred"]=="negative" for x in missing),
                removed_attempts=sum(bool([g for g in x["methods"]["B5"]["report"]["gaps"] if g["kind"]=="missing_attempt"]) for x in cases),
                tamper=len(tamper),identical=len(methods),gaps=gaps,visible={
                    k:aggregate([x for x in cases if x["visibility"]==k]) for k in sorted({x["visibility"] for x in cases})},
                perf=dict(median_ms=median(r["ns"] for r in methods)/1e6,
                          calls_seconds=sum(r["ns"] for r in methods)/1e9,
                          peak_bytes=max(r["peak_bytes"] for r in methods if r["peak_bytes"]),
                          storage_bytes=sum(r["bundle_bytes"] for r in methods)))


def independent():
    with (v/"independent"/"scores.csv").open(encoding="utf8") as f:
        rows=[dict(family=r["family"],truth=bool(int(r["truth"])),pred=r["predicted"],
                   label=r["label"],legacy=r["baseline_rule"]) for r in csv.DictReader(f)]
    observable=[r for r in rows if r["label"]!="abstain"]
    withheld=[r for r in rows if r["label"]=="abstain"]
    return dict(latent=aggregate(rows),decidable=aggregate(observable),withheld=aggregate(withheld),
                correct_three_way=sum(r["label"]==r["pred"] for r in rows),
                legacy_rule_differences=sum(r["pred"]!=r["legacy"] for r in rows),
                per_family={k:dict(**aggregate([x for x in rows if x["family"]==k]),
                    unlicensed_negative=sum(x["family"]==k and x["label"]=="abstain" and x["pred"]=="negative" for x in rows),
                    unlicensed_positive=sum(x["family"]==k and x["label"]=="abstain" and x["pred"]=="positive" for x in rows))
                    for k in sorted(set(x["family"] for x in rows))})


def main(write=False):
    results=dict(original=regression(here.parent/"release"),regression=regression(v/"regression"),
                 independent=independent())
    target=v/"metrics.json"
    if write:
        with target.open("x",encoding="utf8",newline="\n") as dst:
            json.dump(results,dst,indent=2)
            dst.write("\n")
    assert results==json.loads(target.read_bytes())
    print("Original / regression decisions",*(results[k]["execution"]["decisions"] for k in ("original","regression")))
    print("Independent agreement",results["independent"]["correct_three_way"])


if __name__=="__main__":
    import sys
    main("--write" in sys.argv)

"""Check corpus, experiment ledger, metrics, Markdown tables and marked claims."""
from __future__ import annotations

import argparse
import gzip
import json
import re
import statistics

from pathlib import Path

from baselines import METHODS, proxy
from dataset import ROOT, SEED, VERSION, canonical, read_cases, sha
from metrics import aggregate, claims, issues, summary


def require(test, reason):
    if not test:
        raise ValueError(reason)


def check_case(case, row):
    for field in ("id", "split", "stratum", "truth", "visibility"):
        require(case[field] == row[field], f"case metadata mismatch {field}")
    require(case["truth"] == bool(case["executed"]), "latent truth mismatch")
    methods = row["methods"]
    expected = {"B5"} if case["stratum"] == "integrity" else set(METHODS)
    require(set(methods) == expected, "missing or unexpected method")
    for method, observation in methods.items():
        if method == "B5":
            continue
        require(observation["answer"] == proxy(method, case["current"], case["data"],
                                                case["incident"]), "baseline cannot be reproduced")
        require(observation["ns"] == statistics.median(observation["samples"]),
                "timing summary mismatch")
    cli = methods["B5"]
    first, valid = cli["import"], cli.get("verify", {})
    require(first["ns"] + valid.get("ns", 0) == cli["ns"], "CLI runtime mismatch")
    accepted = valid.get("code") == 0 and first["code"] in (0, 1, 2, 3)
    require(accepted != cli["unsupported"], "admission mismatch")
    decision = "abstain"
    if accepted:
        replay = cli["replay"]
        identical = (first["stdout_sha256"] == replay.get("stdout_sha256")
                     and first["code"] == replay["code"]
                     and cli["trusted"] == cli["replay_digest"])
        require(identical == cli["identical"], "incorrect replay verdict")
        report = cli["report"]
        require(report["requests"] == 0, "offline request recorded")
        verdicts = {item["verdict"] for item in report["findings"]}
        if "KNOWN_BAD_EXECUTION" in verdicts:
            decision = "positive"
        elif (report["completeness"] == "COMPLETE_WITHIN_SCOPE" and not report["gaps"]
              and verdicts <= {"SKIPPED_ACTION", "NO_MATCH_OBSERVED"}):
            decision = "negative"
    require(decision == cli["answer"], "decision inconsistent with observations")


def independent_counts(records, stats):
    """Compute key decisions a second way, without the metrics module."""
    selected = [(case, result["methods"]) for case, result in records
                if case["stratum"] != "integrity"]
    positives = {c["id"] for c, _ in selected if c["truth"]}
    negatives = {c["id"] for c, _ in selected if not c["truth"]}
    missing = {c["id"] for c, _ in selected if c["unavailable_jobs"] or c["omitted_attempts"]}
    for name, data in stats["methods"].items():
        yes = {c["id"] for c, m in selected if m[name]["answer"] == "positive"}
        no = {c["id"] for c, m in selected if m[name]["answer"] == "negative"}
        tp, fp = len(yes & positives), len(yes & negatives)
        require((tp, fp, len(no & negatives), len(no & positives),
                 len(positives-yes-no), len(negatives-yes-no)) ==
                tuple(data[k] for k in ("tp", "fp", "tn", "fn", "abstain_positive",
                                        "abstain_negative")), "confusion matrix drift")
        for metric, num, den in (("precision", tp, len(yes)), ("recall", tp, len(positives)),
                                 ("decisions", len(no | yes), len(selected)),
                                 ("false_reassurance", len(no & missing), len(missing))):
            require((data[metric]["n"], data[metric]["d"]) == (num, den), "rate drift")
            require(data[metric]["value"] == (num / den if den else None), "ratio drift")
    trusted = stats["verification"]["trusted_changes"]
    tamper = [r["methods"]["B5"] for c, r in records if c["stratum"] == "integrity"]
    require(trusted["d"] == len(tamper) and trusted["n"] == sum(
        r.get("changed", {}).get("code") == 4 and r.get("verify", {}).get("code") == 0
        for r in tamper), "trusted verification count drift")


def check_docs(claim_text):
    lines = set(claim_text.strip().splitlines()) - {""}
    docs = [ROOT.parent / "README.md", *(ROOT.parent / "docs").rglob("*.md")]
    count = 0
    for doc in docs:
        if not doc.exists():
            continue
        content = doc.read_text(encoding="utf-8")
        for match in re.finditer(r"<!-- runwitness-benchmark -->\n([^\n]*)", content):
            require(match[1].strip() in lines, f"claim drift in {doc.name}")
            count += 1
    return count


def verify(folder):
    def read(name):
        return (folder / name).read_bytes().replace(b"\r\n", b"\n")
    env = json.loads(read("environment.json"))
    require((env["seed"], env["dataset"]) == (SEED, VERSION), "wrong seed or version")
    require(env["corpus"] == json.loads((ROOT / "corpus/lock.json").read_bytes()),
            "wrong dataset lock")
    protocol = ROOT.parent / "docs/research/experimental-protocol.md"
    require(env["protocol"] == sha(protocol.read_bytes().replace(b"\r\n", b"\n")),
            "registered protocol changed")
    for file in ("dataset.py", "baselines.py", "run.py", "metrics.py"):
        require(env["scripts"][file] == sha((ROOT / file).read_bytes().replace(b"\r\n", b"\n")),
                f"experiment script changed: {file}")
    data = gzip.decompress((folder / "raw.jsonl.gz").read_bytes())
    require(sha(data) == env["raw_sha256"], "changed raw results")
    rows = list(map(json.loads, data.splitlines()))
    require(len({r["id"] for r in rows}) == len(rows), "duplicate case")
    cases = [c for c in read_cases() if c["split"] in env["splits"]][:env["limit"]]
    pairs = list(zip(cases, rows, strict=True))
    for case, row in pairs:
        check_case(case, row)
    stats = {}
    for split in ("pooled", *env["splits"]):
        selected = [(c, r) for c, r in pairs if split == "pooled" or c["split"] == split]
        if selected:
            stats[split] = aggregate(selected)
            independent_counts(selected, stats[split])
    require(read("metrics.json") == canonical(stats), "aggregate drift")
    failures = {c["id"]: f for c, row in pairs if (f := issues(c, row))}
    require(read("failures.json") == canonical(failures), "failure list drift")
    require(read("summary.md") == summary(stats, len(failures)).encode(), "table drift")
    require(read("claims.md") == claims(stats).encode(), "claim drift")
    count = check_docs(claims(stats)) if len(rows) == 1000 else 0
    print(f"Verified {len(rows)} rows, summaries and {count} marked documentation claims. "
          f"Unexpected CLI outcomes: {len(failures)}.")
    return {row["id"]: row["methods"]["B5"] for row in rows}


def compare(earlier, later):
    require(earlier.keys() == later.keys(), "different case selection")
    def codes(observation):
        return [observation.get(k, {}).get("code") for k in
                ("import", "replay", "verify", "changed", "self_check")]
    fields = ("answer", "report", "trusted", "identical")
    for key in (*fields, "exit_codes"):
        changed = []
        for uid, old in earlier.items():
            new = later[uid]
            if key == "exit_codes":
                different = codes(old) != codes(new)
            else:
                different = old.get(key) != new.get(key)
            if different:
                changed.append(uid)
        print(f"{key} changed in {len(changed)}/{len(earlier)} cases", *changed[:10])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, default=ROOT / "results", nargs="?")
    parser.add_argument("--compare", type=Path, help="also verify an earlier run and compare")
    args = parser.parse_args()
    current = verify(args.folder)
    if args.compare:
        compare(verify(args.compare), current)

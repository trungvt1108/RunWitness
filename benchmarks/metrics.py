"""Aggregate per-scenario outcomes without conflating abstentions and negatives."""
from __future__ import annotations

import math
import statistics
from collections import Counter

from baselines import METHODS
from dataset import SPLITS, STRATA, canonical

VISIBILITY = ("full", "partial", "unobservable", "conflicting")
LABELS = dict(B0="B0", B1="B1 / A0", B2="B2 / A1", Download="Download",
              A2="A2", A3="A3", A4="A4", B5="B5 / A5")


def ratio(n, d):
    """Observed fraction with a two-sided 95% Wilson score interval."""
    if d == 0:
        return dict(n=n, d=d, value=None, interval=None)
    z = 1.959963984540054
    p = n / d
    c = (p + z*z / (2*d)) / (1 + z*z/d)
    delta = z * math.sqrt(p * (1-p) / d + z*z / (4*d*d)) / (1 + z*z/d)
    return dict(n=n, d=d, value=p, interval=[max(0, c-delta), min(1, c+delta)])


def score(records, method):
    size = len(records)
    m = Counter((c["truth"], r["methods"][method]["answer"]) for c, r in records)
    tp, tn = m[True, "positive"], m[False, "negative"]
    fp, fn = m[False, "positive"], m[True, "negative"]
    pa, na = m[True, "abstain"], m[False, "abstain"]
    missing = [r for c, r in records if c["expected_gap"]]
    reassurance = sum(r["methods"][method]["answer"] == "negative" for r in missing)
    raw = [r["methods"][method] for _, r in records]
    runtime = [i["ns"] for i in raw]
    peaks = [i["peak_bytes"] for i in raw if i["peak_bytes"] is not None]
    return dict(n=size, tp=tp, tn=tn, fp=fp, fn=fn, abstain_positive=pa, abstain_negative=na,
                precision=ratio(tp, tp+fp), recall=ratio(tp, tp+fn+pa),
                f1=(2*tp / (2*tp+fp+fn+pa)) if tp+fp and tp+fn+pa else None,
                conditional_recall=ratio(tp, tp+fn),
                fpr=ratio(fp, fp+tn), fnr=ratio(fn, fn+tp), specificity=ratio(tn, tn+fp),
                decisions=ratio(tp+tn+fp+fn, size), abstentions=ratio(pa+na, size),
                false_reassurance=ratio(reassurance, len(missing)),
                unsupported=ratio(sum(bool(i.get("unsupported")) for i in raw), size)
                            if method == "B5" else None,
                total_ns=sum(runtime), median_ns=statistics.median(runtime),
                throughput_per_second=(1e9 * size / sum(runtime)) if sum(runtime) else None,
                peak_bytes=max(peaks, default=None))


def linksets(case, info):
    """Truth projected to *observable* positive invocations and actual finding links."""
    expected = {(attempt, job, step) for attempt, job, step in case["executed"]
                if attempt not in case["omitted_attempts"] and job not in case["unavailable_jobs"]}
    if case["visibility"] == "conflicting":
        expected = set()
    report = info.get("report", {})
    actual = {(f["attempt"], f["job"], f["step"]) for f in report.get("findings", [])
              if f["verdict"] == "KNOWN_BAD_EXECUTION"
              and f["run"] == case["data"]["runs"][0]["id"]
              and f["sha"] in case["incident"]["components"][0]["shas"]}
    return expected, actual


def has_gap(case, report):
    gaps = report.get("gaps", [])
    if case["omitted_attempts"]:
        return set(case["omitted_attempts"]).issubset(
            g["attempt"] for g in gaps if g["kind"] == "missing_attempt")
    return set(case["unavailable_jobs"]).issubset(
        g["job"] for g in gaps if g["kind"] == case["expected_gap"])


def evidence(records):
    complete = unresolved = associated = potentials = extra = total_files = input_bytes = 0
    missing = found = attempts = marked = conflicts = flagged = 0
    requests = cancellation_only = 0
    for case, row in records:
        info = row["methods"]["B5"]
        report = info.get("report", {})
        requests += report.get("requests", 0)
        cancellation_only += (case["visibility"] == "full" and
                              {g["kind"] for g in report.get("gaps", [])} == {"unfinished_job"})
        complete += report.get("completeness") == "COMPLETE_WITHIN_SCOPE"
        unresolved += info["answer"] == "abstain" and not info["unsupported"] and (
            report.get("completeness") != "CONFLICTING")
        expected, actual = linksets(case, info)
        associated += len(expected & actual)
        potentials += len(expected)
        extra += len(actual - expected)
        if case["expected_gap"]:
            missing += 1
            found += has_gap(case, report)
        if case["omitted_attempts"]:
            attempts += 1
            marked += has_gap(case, report)
        if case["visibility"] == "conflicting":
            conflicts += 1
            flagged += report.get("completeness") == "CONFLICTING"
        total_files += info.get("bundle_bytes", 0)
        input_bytes += info.get("input_bytes", 0)
    return dict(investigation_complete=ratio(complete, len(records)),
                inconclusive=ratio(unresolved, len(records)),
                linked_observable_executions=ratio(associated, potentials),
                extra_links=extra, gaps_identified=ratio(found, missing),
                missing_attempts_identified=ratio(marked, attempts),
                conflicts_identified=ratio(flagged, conflicts),
                offline_requests=requests, cancellation_only=cancellation_only,
                bundle_bytes=total_files, input_bytes=input_bytes,
                expansion=total_files/input_bytes if input_bytes else None)


def verification(records):
    trials = [r["methods"]["B5"] for _, r in records]
    pairs = [r["methods"]["B5"] for c, r in records if c["mutation"] is not None]
    valid = sum(i.get("verify", {}).get("code") == 0 for i in trials)
    controls = sum(i.get("verify", {}).get("code") == 0 for i in pairs)
    detected = sum(i.get("verify", {}).get("code") == 0 and
                   i.get("changed", {}).get("code") == 4 for i in pairs)
    rehashed = [i for i in pairs if i.get("mutation") == "rehash_modified_report"]
    return dict(intact=ratio(valid, len(trials)),
                identical=ratio(sum(i.get("identical", False) for i in trials), len(trials)),
                trusted_changes=ratio(detected, len(pairs)),
                paired_accuracy=ratio(controls+detected, 2*len(pairs)),
                self_check_rehashed=ratio(sum(i["self_check"]["code"] == 4 for i in rehashed),
                                          len(rehashed)))


def aggregate(records):
    execution = [(c, r) for c, r in records if c["stratum"] != "integrity"]
    result = dict(verification=verification(records), evidence=evidence(execution),
                  methods={m: score(execution, m) for m in METHODS})
    for group, values in (("visibility", VISIBILITY), ("stratum", STRATA[:-1])):
        result[group] = {}
        for value in values:
            subset = [(c, r) for c, r in execution if c[group] == value]
            if subset:
                result[group][value] = {m: score(subset, m) for m in METHODS}
    return result


def issues(case, row):
    info = row["methods"]["B5"]
    report = info.get("report", {})
    errors = []
    if info["unsupported"]:
        errors.append("unsupported_or_verification_error")
    if not info.get("identical"):
        errors.append("replay_mismatch")
    if case["mutation"] is not None:
        if info.get("changed", {}).get("code") != 4:
            errors.append("alteration_accepted_or_unchecked")
        if info.get("self_check", {}).get("code", 4) != 4:
            errors.append("rehashed_report_accepted")
        return errors
    if case["expected_gap"]:
        if not has_gap(case, report):
            errors.append("missing_evidence_not_linked")
        if info["answer"] == "negative":
            errors.append("false_reassurance")
    if case["visibility"] == "conflicting":
        if report.get("completeness") != "CONFLICTING":
            errors.append("conflict_missed")
    if case["visibility"] == "full" and report.get("completeness") != "COMPLETE_WITHIN_SCOPE":
        errors.append("complete_case_unresolved")
    if case["stratum"] == "skipped" and not any(f["execution"] == "SKIPPED"
                                                for f in report.get("findings", [])):
        errors.append("skip_missed")
    expected, actual = linksets(case, info)
    if expected != actual:
        errors.append("execution_link_mismatch")
    decision = ("positive" if expected else
                "negative" if case["visibility"] == "full" else "abstain")
    if decision != info["answer"]:
        errors.append("unexpected_decision")
    return errors


def fraction(metric):
    return f"{metric['n']}/{metric['d']}"


def pct(num):
    return "—" if num is None else f"{100*num:.2f}%"


def interval(metric):
    if metric["interval"] is None:
        return "—"
    low, high = metric["interval"]
    return f"{pct(metric['value'])} [{pct(low)}, {pct(high)}]"


def table(rows, keys):
    lines = ["| Group | N | TP | TN | FP | FN | Abstained + / − | Precision | Recall | F1 | Decisions | False reassurance |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key in keys:
        if key not in rows:
            continue
        r = rows[key]
        lines.append(f"| {LABELS.get(key, key)} | {r['n']} | {r['tp']} | {r['tn']} | {r['fp']} | {r['fn']} | "
                     f"{r['abstain_positive']} / {r['abstain_negative']} | "
                     f"{pct(r['precision']['value'])} | {pct(r['recall']['value'])} | {pct(r['f1'])} | "
                     f"{pct(r['decisions']['value'])} | {fraction(r['false_reassurance'])} |")
    return lines


def claims(metrics):
    if "holdout" not in metrics or "full" not in metrics["holdout"]["visibility"]:
        return ""
    r = metrics["holdout"]["visibility"]["full"]["B5"]
    pool = metrics["pooled"]
    fr = fraction(pool["methods"]["B5"]["false_reassurance"])
    changed = fraction(pool["verification"]["trusted_changes"])
    pr = pct(r["precision"]["value"])
    recall = pct(r["recall"]["value"])
    f1 = pct(r["f1"])
    return (f"On {r['n']} fully observable synthetic holdout cases, execution precision was {pr}, "
            f"recall {recall} and F1 {f1}, with {r['abstentions']['n']} abstentions. "
            f"Across all splits, false reassurance was {fr} "
            f"and trusted-reference changes detected were {changed}.\n\n"
            f"Trên {r['n']} tình huống tổng hợp đủ bằng chứng trong tập giữ lại, "
            f"precision đạt {pr}, recall {recall} và F1 {f1}, "
            f"với {r['abstentions']['n']} trường hợp không kết luận. "
            f"Trên cả ba tập, tỷ lệ kết luận âm tính khi thiếu bằng chứng là {fr} "
            f"và số thay đổi phát hiện được so với mốc tin cậy là {changed}.\n")


def summary(metrics, nfail):
    lines = ["# Synthetic execution study", "",
             "Each investigation gets one decision. Recall includes abstained positives in the denominator. "
             "Abstained cases are separate from TN and FN. A dash or 0/0 indicates no eligible cases. "
             "Earlier methods are execution proxies. Results do not estimate real-world prevalence.",
             "", f"Cases with unexpected CLI behavior across all tasks and splits — **{nfail}**. "
             "See [failures](failures.json), [per-case measurements](raw.jsonl.gz), "
             "[environment](environment.json), [metrics](metrics.json) and "
             "[protocol](../../docs/research/experimental-protocol.md).", ""]
    for split in ("holdout", "pooled", "validation", "development"):
        if split not in metrics:
            continue
        group = metrics[split]
        v, ev = group["verification"], group["evidence"]
        lines.extend([f"## {split.capitalize()}", ""])
        lines += table(group["methods"], METHODS)
        lines += ["", "### B5 by visibility", ""]
        lines += table({k: g["B5"] for k, g in group["visibility"].items()}, VISIBILITY)
        lines += ["", "### Evidence and verification", "",
                  "| Measure | Count | Proportion and 95% Wilson interval |",
                  "|---|---:|---:|"]
        for key, value in {**ev, **v}.items():
            if isinstance(value, dict):
                lines.append(f"| {key.replace('_', ' ')} | {fraction(value)} | {interval(value)} |")
        lines.extend(["", f"Projected bundles occupied {ev['bundle_bytes']:,} bytes for "
                      f"{ev['input_bytes']:,} input bytes in the execution task. "
                      f"There were {ev['extra_links']} unexpected execution links and "
                      f"{ev['offline_requests']} API requests recorded by the CLI.", "",
                      f"In {ev['cancellation_only']} fully supplied cases, cancelled jobs were the only "
                      "reason for a scope gap. The generator knows the terminal schedule. "
                      "The CLI conservatively flags unfinished jobs, even with timestamps. "
                      "These deviations remain in the failure list.", ""])
        if "full" in group["visibility"]:
            full = group["visibility"]["full"]["B5"]
            lines += [f"Fully observable B5 precision was {interval(full['precision'])} "
                      f"and recall was {interval(full['recall'])}.", ""]
        if split == "pooled":
            lines += ["### B5 by scenario", ""]
            lines += table({k: g["B5"] for k, g in group["stratum"].items()}, STRATA[:-1])
            lines += ["", "### Wall time and memory by method", "",
                      "| Method | Total ms | Median µs per case | Cases/s | Peak bytes |",
                      "|---|---:|---:|---:|---:|"]
            for name, m in group["methods"].items():
                lines.append(f"| {LABELS[name]} | {m['total_ns']/1e6:.2f} | {m['median_ns']/1e3:.2f} | "
                             f"{m['throughput_per_second']:.2f} | {m['peak_bytes'] or '—'} |")
            lines += ["", "Python methods use the median of three in-memory runs and peak traced allocations. "
                      "B5 includes two subprocesses, import and trusted verification, and reports the higher "
                      "peak Windows working set. Memory and runtime across languages are not directly comparable. "
                      "The separate replay is excluded from this timing.", ""]
            strata = group["stratum"]
            if "partial_rerun" in strata and "skipped" in strata:
                latest, all_logs = (strata["partial_rerun"][key] for key in ("B1", "B2"))
                down = strata["skipped"]["Download"]
                lines += [f"Latest-only search missed {latest['fn']}/{latest['n']} positive partial reruns. "
                          f"All-log search missed {all_logs['fn']}/{all_logs['n']}. "
                          f"The download proxy flagged {down['fp']}/{down['n']} skipped cases. "
                          "These challenge strata deliberately create those conditions.", ""]
    return "\n".join(lines)


def publish(out, cases, rows):
    paired = list(zip(cases, rows, strict=True))
    metrics = {"pooled": aggregate(paired)}
    for split in SPLITS:
        selected = [(c, r) for c, r in paired if c["split"] == split]
        if selected:
            metrics[split] = aggregate(selected)
    failures = {c["id"]: problems for c, r in paired if (problems := issues(c, r))}
    (out / "metrics.json").write_bytes(canonical(metrics))
    (out / "failures.json").write_bytes(canonical(failures))
    (out / "summary.md").write_bytes(summary(metrics, len(failures)).encode())
    (out / "claims.md").write_bytes(claims(metrics).encode())
    print(f"{len(paired)} cases, {len(failures)} unexpected CLI outcomes.")

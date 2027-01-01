"""Recompute cited scorecard and scaling rows, including unmarked cells."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
metrics = json.loads((root/"benchmarks/release/metrics.json").read_bytes())
report = (root/"docs/FINAL-ACCEPTANCE-REPORT.vi.md").read_text(encoding="utf8")
checks = 0


def check(ok, name):
    if not ok:
        raise ValueError(f"report drift in {name}")


def row(doc, label):
    matches = [r for r in doc.splitlines() if r.startswith("| " + label)]
    check(len(matches) == 1, label)
    return [i.strip() for i in matches[0].strip("|").split("|")][1:]


pooled = metrics["pooled"]
for method in ("B0", "B1", "B2", "A2", "A3", "A4", "B5"):
    m = pooled["methods"][method]
    x = m["false_reassurance"]
    expected = [str(m[k]) for k in ("tp", "fp", "fn")]
    expected.extend([str(m["abstain_positive"] + m["abstain_negative"]), f"{x['n']}/{x['d']}"])
    check(row(report, method) == expected, method)
    checks += 1
m = pooled["methods"]["B5"]
for idx, fields in enumerate([("tp","fn","abstain_positive"),("fp","tn","abstain_negative")]):
    label = ("Có thực thi", "Không thực thi")[idx]
    check([int(v.split()[0]) for v in row(report, label)] == [m[k] for k in fields], label)
    checks += 1

times = (root/"docs/performance.md").read_text(encoding="utf8")
raw = (root/"benchmarks/perf/windows.txt").read_bytes()
if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
    raw = raw.decode("utf-16")
else:
    raw = raw.decode("utf-8-sig")
for jobs in (100, 1000, 10000, 100000):
    entries = [line for line in raw.splitlines() if f"jobs={jobs} " in line]
    check(len(entries)==1, jobs)
    data = dict(re.findall(r"(\w+)=([\d.]+)",entries[0]))
    observed = [v.replace(",","") for v in row(times,f"{jobs:,} |")]
    check(observed == [data[k] for k in ("parse_ms","analyze_ms","save_ms","verify_ms","storage_bytes")],jobs)
    checks += 1
claims = (root/"docs/research/final-report.md").read_text(encoding="utf-8")
for path, value in [
    ("precision", f"{m['tp']}/{m['tp'] + m['fp']}"),
    ("recall", f"{m['tp']}/{m['tp'] + m['fn'] + m['abstain_positive']}"),
    ("abstentions", f"{m['abstentions']['n']}/{m['n']}"),
    ("complete", f"{pooled['evidence']['investigation_complete']['n']}/{m['n']}"),
    ("F1", f"{100*m['f1']:.2f}%"),
    ("time", f"{m['total_ns']/1e9:.4f}"),
    ("peak", f"{m['peak_bytes']:,}"),
]:
    check(value in claims, path)
    checks += 1
for field in ("linked_observable_executions","gaps_identified","missing_attempts_identified","conflicts_identified"):
    entry = pooled["evidence"][field]
    check(f"{entry['n']}/{entry['d']}" in report.replace(".",""),field)
    checks += 1
print(f"Reconciled {checks} execution, ablation, scaling and research claims")

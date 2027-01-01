# Reading the published tables

Use the [packaged build ledger](../../benchmarks/release/metrics.json) and [per-investigation rows](../../benchmarks/release/raw.jsonl.gz). The earlier primary study remains in [results](../../benchmarks/results/summary.md). Each published trial has its own timing, source digests and machine metadata. See the [audit note](benchmark-audit.md).

The [English study](final-report.md) and [Vietnamese study](final-report.vi.md) use the following paths into metrics.json. Wilson intervals apply to proportions with observations. F1 is a derived summary. Abstained cases stay in the disclosure even when a method makes zero negative errors among decisions.

| Claim or comparison | JSON path |
| --- | --- |
| TP, TN, FP, FN and withheld decisions | pooled.methods.B5 |
| Precision, recall, F1, method timings and memory | pooled.methods.B5 and holdout.visibility.full.B5 |
| Ambiguous cancellation handling, missing attempts, linked actions, storage | pooled.evidence |
| All versus latest reruns | pooled.stratum.partial_rerun.B1 and B2 |
| Preparation only | pooled.stratum.skipped.Download |
| Trusted alterations and reproducibility | pooled.verification |
| Explanatory proxies and ablation | pooled.methods, across the same execution rows |
| Coverage by telemetry | pooled.visibility and holdout.visibility |

The claimed positive event is a recorded synthetic action handler invocation. Indicator correctness outside the frozen corpus and field prevalence remain open. Claim lines under the machine-readable benchmark comment are checked mechanically. Free-form explanations, acceptance interpretation and general project descriptions require review.

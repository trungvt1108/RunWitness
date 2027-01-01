# Baseline audit before changes

The workspace began phase 2 on local main without commits or a remote. No historical Git ID exists for the original run. The immutable [file ledger](../../benchmarks/phase2/v2/baseline.json) records digests for the original detector, corpus, reports, timing rows, binaries, coverage and handoff archives before production changes. All 153 members of the source archive matched the initial workspace byte-for-byte. The original binary in dist/v0.1.0-dev matched release/environment.json. Preserve the original unsigned [packaging instructions](../../RELEASE.md) and independently retain the original SHA256SUMS.

Before modifying code we ran the original dataset check, checked 19 production file digests and the packaged binary, verified the release ledger and compared it with the results ledger. The same 311 deviations were present. Reports, classifications, verification outcomes, replay status and exit codes changed in zero of 1,000 trials. Review the [original ledger](../../benchmarks/release/summary.md) and [original test transcript](../development/checks/coverage.txt).

A second calculation read the gzipped JSONL, reconstructed latent execution from scheduled step IDs, and joined each ID to the original CLI report. The binary rule remains the published B5 decision rule. The dataset includes 100 integrity trials outside the execution denominator.

| Visibility | TP | TN | FP | decided FN | withheld true | withheld false |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fully observed | 266 | 59 | 0 | 0 | 0 | 175 |
| Partially observed | 72 | 0 | 0 | 0 | 33 | 94 |
| Unobservable | 0 | 0 | 0 | 0 | 93 | 8 |
| Conflicting | 0 | 0 | 0 | 0 | 66 | 34 |
| Pooled | 338 | 59 | 0 | 0 | 192 | 311 |

Precision 338/338. Operational recall 338/530. F1 77.88%. Decision coverage 397/900. No false reassurance among 300 telemetry omissions. Attempt detection was 25/25, successful replay 1,000/1,000, trusted-change rejection 100/100. Coverage from the original profile and its transcript was 84.3% overall and 100% in the decision module. All reported baseline values checked agree. The original 311 withheld negatives and 311 scope deviations share a count only. Their overlap is 175. The other 136 scope errors still had positive evidence. Original Linux/Windows results and lab status are in the [archived acceptance report](../development/closure.md).

Verify from the preserved source tree using the original check_release.py against the exact binary in the tools ZIP. After development, compare unmodified old files against the recorded digests with the new checker. The original source binary pairing stays accessible via the original ZIP. Treat all previous splits as regression data.

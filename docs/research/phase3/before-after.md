# Paired measurements

| Fixed question | dev.2 | dev.3 | Interpretation |
|---|---:|---:|---|
| Unsupported positive / negative on 984 v2 withholds | 48 / 48 | 0 / 0 | ordinary handler question |
| Evidence precision | 351/351 | 375/375 | decidable evidence only |
| Evidence recall | 351/375 | 375/375 | includes withheld positives |
| Evidence F1 | 96.69% | 100% | no unsupported calls in decidable cell |
| Evidence decisions | 648/744 | 720/744 | 87.10% → 96.77% |
| Actual lifecycle positive recall | 351/807 | 375/807 | actual execution is less observable |
| Actual lifecycle negatives judged negative incorrectly | 48 | 0 | positive truth plus negative call |
| Actual lifecycle positive precision | 351/399 | 375/375 | same 1,728 rows |
| Observed main in frozen lab census | 48/52 | 44/52 literal, 48/52 enriched | four different remaining rows |
| Collector API requests | 294 | 298 | same 320-job inventory |
| Historical collection, seconds | 67.809 | 68.049 | single observations |
| Retained bundle, bytes | 4067141 | 4974419 | six-file bundles |
| B5 total, s | 94.039 | 124.916 | Windows, 900 imports and trusted checks |
| Median B5, ms | 90.31 | 92.51 | 900 cases, serial protocol |
| B5 cases/s | 9.57 | 7.20 | includes process startup |
| Highest B5 process working set, bytes | 17477632 | 16486400 | observed peak of subprocesses |
| B5 retained bytes | 69,201,623 | 78,570,541 | across 1,000 rows |

[Raw regression](../../../benchmarks/phase3/v3/regression/raw.jsonl.gz) · [legacy families](../../../benchmarks/phase3/v3/audit/legacy-families.csv) · [paired aggregates](../../../benchmarks/phase3/v3/audit/counts.json). Frozen B5 outputs include 1,253/1,253 observable execution links, all 100 mutants rejected and all 1,000 replay hashes equal. Concurrent legacy and holdout jobs shared the machine during part of B5. The latency difference does not isolate implementation cost.

The sequential scale run processes 100,000 jobs in 1,000-job chunks. Stored bytes grew to 1,116,886,709 from 1,004,107,234. Sampled heap moved from 56,548,952 to 63,039,328 bytes. Analysis took 1,231.423 ms versus 878.408. Verification took 30,463.128 ms versus 26,624.335. The measured parse rate was 22,194 versus 29,038 jobs/s. Timing is a single sample. The increase in receipts, explanations and scope links costs storage and verification work. [Run record](../../../benchmarks/phase3/v3/checks/scale.txt) · [prior control](../../../benchmarks/phase2/v2/checks/scale-phase2.txt)

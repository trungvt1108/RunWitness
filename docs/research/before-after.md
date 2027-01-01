# Paired measurements

The [source ledger](../../benchmarks/phase2/v2/baseline.json), [raw v1 outcomes](../../benchmarks/release/raw.jsonl.gz), [raw v2 outcomes](../../benchmarks/phase2/v2/regression/raw.jsonl.gz), [case-by-case transitions](../../benchmarks/phase2/v2/crosswalk.csv) and [computed denominators](../../benchmarks/phase2/v2/metrics.json) retain the earlier protocol. Case IDs and their labels were paired before interpretation. The percentages below use all 900 execution cases or the indicated subset. Integrity uses its own 100 rows.

| Metric | Original | Improved | Delta | Evidence |
| --- | ---: | ---: | ---: | --- |
| Precision, latent truth | 338/338 | 338/338 | 0 pp | positive decisions |
| Operational recall | 338/530 | 338/530 | 0 pp | includes 192 missing positives |
| F1 | 77.88% | 77.88% | 0 pp | 2TP/(2TP+FP+530−TP) |
| Supported negatives | 59 | 234 | +175 | 175 verified decisions |
| Useful decisions | 397/900 | 572/900 | +19.44 pp | 44.11% → 63.56% |
| Abstentions with latent execution | 192 | 192 | 0 | no new positives |
| Abstentions without latent execution | 311 | 136 | −175 | none converted to a positive |
| Avoidable abstentions over 900 | 175/900 | 0/900 | −19.44 pp | class A |
| Unresolved with projected sources | 328/900 | 328/900 | 0 pp | B–E |
| Full visibility | 325/500 | 500/500 | +35 pp | execution precision and recall 266/266 |
| Partial visibility | 72/199 | 72/199 | 0 | 33 positive and 94 negative abstentions |
| Unobservable | 0/101 | 0/101 | 0 | 93 positive and eight negative abstentions |
| Contradiction | 0/100 decided | 0/100 decided | 0 | 100/100 conflicts flagged |
| Unexpected completeness | 311 | 0 | −311 | original and candidate failure maps |
| Reassuring negative with missing evidence | 0/300 | 0/300 | 0 | old missingness task only |
| Detectable omitted attempts | 25/25 | 25/25 | 0 | replayed inventory checks |
| Trusted change rejection | 100/100 | 100/100 | 0 | original integrity task |
| Identical offline replay | 1,000/1,000 | 1,000/1,000 | 0 | same CLI output and manifest |
| API calls on local corpus | 0 | 0 | 0 | offline input |
| API calls in rerun mock | 39 | 39 | 0 | four visible parents, two attempts each, including retry |
| Original real API study | NOT RUN | 294 GETs | N/A | [live ledger](live-lab-results.md) |

## Cost on Windows amd64

The frozen 1,000-case CLI measurements include import and strict verification timing. Wall-clock conditions differ. No claim of a tested speedup follows from one pair.

| Metric | Original | Improved | Delta | Evidence |
| --- | ---: | ---: | ---: | --- |
| Median | 61.46 ms | 88.37 ms | +26.91 ms | pooled B5 rows |
| Sum | 70.64 s | 102.90 s | +32.26 s | import and verify |
| Process peak | 15,269,888 B | 17,477,632 B | +2,207,744 B | available working-set samples |
| Bundles | 57,660,500 B | 75,635,773 B | +17,975,273 B | all 1,000 projections |

The [v1 control](../../benchmarks/phase2/v2/checks/scale-control.txt) is a new run from the preserved tree on the same Windows host as the [candidate](../../benchmarks/phase2/v2/checks/scale-phase2.txt). This separate one-pass sequential experiment uses the existing chunked performance driver. Jobs/s measures parsing only. Sampled heap is distinct from process peak and cumulative allocations. Each pair gives original → candidate.

| Jobs | Jobs/s | Analyze ms | Save ms | Verify ms | Sampled heap bytes | Stored bytes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 30791 → 13117 | 0.553 → 2.306 | 15.458 → 41.658 | 80.075 → 99.114 | 4639088 → 6622032 | 717601 → 998340 |
| 1,000 | 27957 → 16010 | 7.615 → 19.087 | 110.864 → 263.915 | 200.761 → 239.633 | 23197408 → 34325768 | 7106760 → 9880517 |
| 10,000 | 30046 → 31533 | 70.555 → 83.438 | 1008.695 → 1788.685 | 2174.351 → 2726.450 | 38698976 → 47352808 | 71928960 → 99814386 |
| 100,000 | 23993 → 29038 | 827.634 → 878.408 | 12976.150 → 15483.369 | 24360.004 → 26624.335 | 38906400 → 56548952 | 724385154 → 1004107234 |

Larger projections carry job-scoped decisions, uncertainty, alternative explanations and inventory boundaries. The additional storage and slower verification remain costs for responders. The initial [run under concurrent validation](../../benchmarks/phase2/v2/checks/scale.txt) is retained separately. The 100,000-job measurement uses shards, outside the per-investigation complexity limit.

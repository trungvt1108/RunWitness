# Phase 2 evidence audit

**Development only, release candidate blocked.** The [Vietnamese engineering report](phase2-results.vi.md) records all gates. [Case-level metrics](../../benchmarks/phase2/v2/metrics.json), [paired regression](before-after.md), [independent labels and measurements](../../benchmarks/phase2/v2/independent/scores.csv) and [hosted lab observations](live-lab-results.md) describe different populations.

[Acceptance ledger](phase2-gates.md) · [Failure classification](failure-classification.md) · [Independent review](phase2-review.md)

## Fixed regression

<!-- phase2-regression -->
On 300 fully observable synthetic holdout cases, execution precision was 100.00%, recall 100.00% and F1 100.00%, with 0 abstentions. Across all splits, false reassurance was 0/300 and trusted-reference changes detected were 100/100.

The holdout in that sentence is the **reused v1 regression split**, including both observable and incomplete schedules. The first noun phrase selects just its 300 observable rows. It is not a new blinded trial. The original 900 execution cases yield 338 positive, 234 negative and 328 abstained decisions. Precision 100%, operational recall 63.77%, F1 77.88%, decision coverage 63.56%. The move is confined to 175 newly supported negatives. Every old positive stayed positive. The [original holdout](../../benchmarks/release/summary.md) remains frozen.

## Independent test

A separate evaluation agent constructed a schedule-based oracle. The [protocol](../../benchmarks/phase2/independent/PROTOCOL.md) and [case lock](../../benchmarks/phase2/independent/seal.json) preceded detector edits. The [candidate fingerprint](../../benchmarks/phase2/v2/independent/candidate.json) locks the executable before the first measurement. Each example passed through import, trusted verification and repeat import. No engine rule was selected from the result. All errors and 36 families remain in the denominator. The observer read fixture data and the incident only.

| Oracle | Positive | Negative | Withheld | Count |
| --- | ---: | ---: | ---: | ---: |
| Decidable positive | 351 | 0 | 24 | 375 |
| Decidable negative | 0 | 297 | 72 | 369 |
| Must withhold | 48 | 48 | 888 | 984 |
| Total | 399 | 345 | 984 | 1,728 |

For agreement with the scheduled truth, precision was 399/399 and recall was 399/807. F1 was 66.17%. Decision coverage was 744/1,728. Among the 744 decidable observations, 648 received a decision. Latent correctness and evidentiary sufficiency disagree. Of 984 mandatory abstentions, **96 were overconfident**. Twenty-four positives and 24 negatives each came from a shared time boundary and from repeated names. Strictly supported precision is 351/399 and evidence-qualified recall is 351/375. The engine did not misclassify a latent negative as an execution in this sample. Those 48 unsupported negative conclusions still fail the safety gate.

[Case-level CSV](../../benchmarks/phase2/v2/independent/scores.csv) includes a second decision from the previous classification rule. It differs on 48 entries. The scoped decision abstains without an identified invocation, where a universal all-findings test can succeed vacuously. Keep the frozen regression method for the paired comparison.

## Reproduction

`python benchmarks/phase2/check.py` checks the two original report ledgers, regenerates the candidate tables, reconciles the phase-specific claims, pairs the cases, validates the independent seal and recomputes the scores. `python benchmarks/phase2/live.py` verifies the hosted census. Use Python in the benchmark directory only. The forensic commands are implemented in Go.

An isolated Windows replay with the measured CLI is possible using `python benchmarks/phase2/evaluate.py PATH_TO_EXE` in a new copy without the candidate output folder. Always use a fresh work area. The script refuses to overwrite measurements. Generic regression replay uses `python benchmarks/run.py --binary PATH_TO_EXE --out dist/replay`. Compare with the phase-specific verifier. The v1 verifier alone checks v1-only publication text and reports claim drift if pointed directly at v2. Source and binary digests bind the observations, not an external certification or an attested runner.

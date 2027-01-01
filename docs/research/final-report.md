# RunWitness evaluation

## Phase 2 update

[New analysis](phase2-results.md) · [Live trial](live-lab-results.md) · [CLI comparators](competitor-e2e.md) · [Independent errors](remaining-limitations.md). These measured results supersede the validation and release status below. The following is the historical v1 publication with its original tables.

**Research question.** When a responder has one repository's surviving GitHub Actions history, what evidence warrants attributing handler entry to an affected action revision? The [pilot](hypothesis-validation.md) established counterexamples. The [protocol](experimental-protocol.md) defined the measurements. [Incident scope](incident-analysis.md) covers five real events. Only harmless generated data entered the evaluation.

## Findings

<!-- runwitness-benchmark -->
On 300 fully observable synthetic holdout cases, execution precision was 100.00%, recall 100.00% and F1 100.00%, with 115 abstentions. Across all splits, false reassurance was 0/300 and trusted-reference changes detected were 100/100.

The holdout subset includes 160 executions, 25 decided negatives and 115 unanswered negatives. Its precision and recall Wilson intervals both run from 97.66% to 100%. The point estimates meet the preregistered threshold in this experiment. The lower bounds fall below it. Decision coverage there was 61.67%. [Split results](../../benchmarks/release/summary.md)

The pooled confusion matrix explicitly includes non-decisions. A latent positive means that at least one simulated incident revision entered an action handler during the investigation. The denominator includes trials with that fact hidden from the investigator.

| Latent schedule | Attributed execution | Negative decision | Abstained |
| --- | ---: | ---: | ---: |
| Execution | 338 | 0 | 192 |
| No execution | 0 | 59 | 311 |

For the 900 execution trials precision was 338/338 (95% Wilson interval 98.88–100%), recall 338/530 (59.60–67.75%), and F1 77.88%. Conditional FPR was 0/59, specificity 59/59 and FNR 0/338 among decisions. Counting abstained positives in operational recall lowers it to 63.77%. The abstention rate was 503/900 and the investigation-complete rate 189/900. In 311 fully supplied schedules a cancellation alone opened a scope gap. In the simulator the terminal state is known, whereas a collector may lack evidence about teardown. Of those 311 cases, 136 retained positive observations and 175 abstained on negatives. These are conservative completeness errors. [Ledger and intervals](../../benchmarks/release/metrics.json) · [Unexpected results](../../benchmarks/release/failures.json)

## Six research answers

1. B1 missed all 100 deliberately constructed positive partial reruns. B2 recovered all 100. The experiment measures a failure mode, with no estimate of its frequency in production.
2. The setup-only proxy flagged all 100 downloaded and skipped cases. RunWitness linked the outcome to the step. Here the skipped stratum has 31 negative decisions and 69 abstentions.
3. With missing evidence, latest-only and all-log proxies each returned 228 negatives among 300 cases. A4 and the CLI returned zero. B5 identified all 25 explicit attempt holes. Invisible parent runs remain outside this test.
4. A2 recorded 94 false positives, A3 recorded 34 and B5 recorded zero. A3 found 404 positives and B5 found 338. B5 withheld decisions on all 100 conflict cases, including 66 latent positives. The other positive abstentions had unavailable evidence. The ablations A0–A4 are independent proxies. Differences between A4 and the full product cannot be assigned uniquely to any one internal feature. [Baselines](../../benchmarks/baselines.py)
5. The CLI accepted 1,000 originals, reproduced 1,000 imports, rejected 100 edits with an external reference and rejected 20 report edits after local rehashing even without that reference. A fully regenerated alternate case needs external anchoring. [Verification](../security/evidence-integrity.md)
6. The release Windows CLI median for import plus verification was 61.7412 ms per execution case. The pooled sum was 64.6531 seconds with roughly 13.92 cases/s. The largest recorded per-child working set was 15,269,888 bytes. The 900 cases expanded from 10,267,423 to 52,750,625 bytes. In-memory proxy timings exclude process launch, storage and rendering. [Machine and binary](../../benchmarks/release/environment.json) · [Scaling](../performance.md)

The [measured comparator functions](competitor-analysis.md) provide useful evidence for preparation. Their separate matcher trials have different tasks and inputs. No full B3 or B4 incident scan was performed. The [survey](novelty-assessment.md) supports a limited integration contribution.

## Limits of inference

The [seeded corpus](../../benchmarks/corpus/lock.json) varies visibility, SHA, invocation counts, timestamps and matrix structure. The generator and engine share assumptions about log syntax and timing. Repeated structural families weaken independence. The protocol was recorded locally before scoring. This repository began without a commit, so its timestamp alone cannot prove registration order. The validation pass and patched reruns reuse the same labels. Absolute case counts and the failure list remain available. Hidden attempts and tamper cases have small denominators. The schedule is the execution oracle and does not model a successful compromise.

**At the Phase 1 snapshot, live lab NOT RUN.** The current evidence supports offline training and reproducible triage. Live REST compatibility, authentic runner attribution, expiry causes and operational error rates need an authorized deployment. [Reproduce](../benchmark-reproduction.md) · [Validation review](independent-review.md) · [Vietnamese report](final-report.vi.md)

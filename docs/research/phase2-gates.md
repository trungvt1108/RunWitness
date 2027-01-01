# Candidate gates and evidence index

The candidate remains **0.1.0-dev.2**. The [measured candidate](../../benchmarks/phase2/v2/independent/candidate.json) and [collection record](../../benchmarks/phase2/v2/live/collection.json) have matching executable hashes. [Archived source](phase2-baseline.md), [paired results](before-after.md), [schedule oracle](../../benchmarks/phase2/v2/independent/scores.csv), [CI checks](../../benchmarks/phase2/v2/checks), [review](phase2-review.md), [lab job ledger](../../benchmarks/phase2/v2/live/jobs.csv) and [competitor transcripts](competitor-e2e.md) answer different questions. The new schedule oracle required withholding in 984 cases. Preserve these cases in every report.

| Metric | Original | Improved | Delta | Evidence | Status |
| --- | ---: | ---: | ---: | --- | --- |
| Positive precision, 900 schedules | 338/338 | 338/338 | 0 pp | [Raw regression](../../benchmarks/phase2/v2/regression/raw.jsonl.gz) | PASS |
| Recall including withheld positives | 338/530 | 338/530 | 0 pp | Latent schedule | PARTIAL |
| F1 | 77.88% | 77.88% | 0 pp | Execution only | PARTIAL |
| Fully observable decision coverage | 325/500 | 500/500 | +35 pp | Original observable subset | PASS |
| Negative abstentions | 311 | 136 | −175 | [Crosswalk](../../benchmarks/phase2/v2/crosswalk.csv) | PASS |
| All legacy abstentions | 503 | 328 | −175 | All 192 withheld positives retained | PARTIAL |
| Recovery using existing evidence | 0/175 | 175/175 | +175 | [Classes A–E](failure-classification.md) | PASS |
| Conditional recovery by extra API metadata | NOT RUN | 99 potential | Unmeasured | No independent retention oracle for denied and missing sources | NOT RUN |
| Decision coverage | 397/900 | 572/900 | +19.44 pp | [Aggregate](../../benchmarks/phase2/v2/metrics.json) | PASS |
| Three-way independent agreement | NOT RUN | 1,536/1,728 | N/A | [Raw](../../benchmarks/phase2/v2/independent/raw.jsonl.gz) | PARTIAL |
| Observable precision ≥99% | NOT RUN | 351/351 | N/A | Decidable rows only | PASS |
| Observable recall ≥99% | NOT RUN | 351/375 | N/A | 24 cleanup positives withheld | FAIL |
| Observable coverage ≥95% | NOT RUN | 648/744 | N/A | Withheld 48 unrelated-repo and 48 cleanup cases | FAIL |
| Missing evidence regression, expected 0 negative | 0/300 | 0/300 | 0 | [Frozen measurements](../../benchmarks/phase2/v2/metrics.json) | PASS |
| Independent unsupported negatives, expected 0 | NOT RUN | 48/984 | N/A | 24 duplicate labels and 24 timestamps | FAIL |
| Conflict identification, legacy schedules | 100/100 flagged on regression | 100/100 flagged on regression | 0 | No automatic choice from contradictory observations | PARTIAL |
| Omitted attempt detection | 25/25 | 25/25 | 0 | Fixed projections | PASS |
| Trusted changes | 100/100 | 100/100 | 0 | Integrity task | PASS |
| Replay | 1,000/1,000 | 1,000/1,000 and 1,728/1,728 | Independent sample added | [Replay ledger](../../benchmarks/phase2/v2/independent/scores.csv) | PASS |
| Original scope defects | 311 | 0 | −311 | [Reason maps](cancellation-analysis.md) | PASS |
| Unexplained original cancellations | 311 | 0 | −311 | All terminal observations paired | PASS |
| Earlier decisions regressed | N/A | 0/397 | 0 | No old asserted result reversed | PASS |
| Collector visibility | Local controls | 48 runs, 56 attempts, 320 jobs, 76 logs | First hosted study | [Inventory](live-lab-results.md). Omitted private records cannot be counted | PARTIAL |
| Hosted experiment 50–100 | 0 | 56 | +56 | [Attempts](../../benchmarks/phase2/v2/live/attempts.csv) | PASS |
| Main target A recall | NOT RUN | 48/52 | N/A | [Jobs](../../benchmarks/phase2/v2/live/jobs.csv), four child misses | PARTIAL |
| Supported competitor runs | Matcher probes | 2 isolated CLIs, one live archive replay | New | [End-to-end](competitor-e2e.md) | PASS |
| Incident-specific B4 on private test IOC | NOT RUN | Unsupported custom SHA | N/A | Outside B4 detector contract | NOT RUN |
| Statement coverage | 84.3% | 80.7% | −3.6 pp | [Go cover](../../benchmarks/phase2/v2/checks/statements.txt) | PARTIAL |
| Analysis package | 100% | 93.2% | −6.8 pp | [Windows run](../../benchmarks/phase2/v2/checks/windowscoverage.txt) | PARTIAL |
| Windows amd64 | PASS | PASS | Retained | [tests](../../benchmarks/phase2/v2/checks/final-tests.txt), [race](../../benchmarks/phase2/v2/checks/race.txt), [clean install](../../benchmarks/phase2/v2/checks/clean-windows.txt) | PASS |
| Linux amd64 | PASS | PASS | Retained | [runtime and race](../../benchmarks/phase2/v2/checks/linux.txt), [clean build](../../benchmarks/phase2/v2/checks/linux-clean.txt), [offline binary](../../benchmarks/phase2/v2/checks/dockercheck.txt) | PASS |
| Linux arm64 and Darwin amd64/arm64 runtime | NOT RUN | NOT RUN | N/A | Cross compilation only | NOT RUN |
| Static checks | Prior checks | [vet](../../benchmarks/phase2/v2/checks/vetfinal.txt), [lint](../../benchmarks/phase2/v2/checks/final-lint.txt), [vulnerability audit](../../benchmarks/phase2/v2/checks/govulncheck.txt), [generated workflows](../../benchmarks/phase2/v2/checks/workflows.txt) | Retained | [Integrated suite](../../benchmarks/phase2/v2/checks/test-evidence.txt) | PASS |
| Performance | v1 control | v2 study | Higher storage | [Time, throughput and bytes](before-after.md) | PARTIAL |
| Offline demo within 60 s | PASS | 57.365 ms on local trial | N/A | [Transcript](../media/phase2.cast) · [animation](../media/phase2.gif) | PASS |
| Release readiness | Development | Development | RC withheld | [Open safety defects](remaining-limitations.md) | BLOCKED |

The [frozen legacy case comparison](../../benchmarks/phase2/v2/crosswalk.csv) accounts for 175 changed decisions on the 900 investigation rows. Another 23 changed import results belong to the 100 integrity exercises. Across all 1,000 imports the status moved in 198 rows. That is compatible with the 311 changes to completeness, which is a separate report field. Counting the 100 additional imports before integrity edits gives another 73 changes to completeness. Total 384/1,000. The [offline transition check](../../benchmarks/phase2/preflight.py) keeps both denominators.

The two deployed Linux checks use a container on amd64. [Log fuzzing](../../benchmarks/phase2/v2/checks/fuzz-parser.txt), [projection fuzzing](../../benchmarks/phase2/v2/checks/fuzz-model.txt) and [ZIP fuzzing](../../benchmarks/phase2/v2/checks/fuzz-collector.txt) are short independent trials. The first workflow linter call passed a literal wildcard through Windows PowerShell. The next used the parent workspace for resolving a relative call. The final invocation resolved all three inside the disposable checkout. An initial staticcheck finding on the post-run structural inspection was resolved with a named predicate. The frozen execution binary did not import the harness.

One negative with insufficient support is enough to fail forensic clearance. There were 48. Unknown timing, identity or invocation boundaries need independent runner evidence. A new rule requires a new sealed trial. The known issues remain documented in [the gate backlog](remaining-limitations.md). No field performance estimate or release recommendation follows from a synthetic precision subset.

Re-run the protected public projection offline with the measured Windows binary. The SHA-256 reference retained outside the bundle is `ccc7f7c76d8589e340b4bfead93e5b09c359fde88980fbd992d152747d7a9ebe`. Strict verification also replays every report from the source projection. Its trust stops at the projection. The independent hosted oracle is separately checked by `python benchmarks/phase2/live.py`. An invalid archive remains an unresolved collection issue even when job log retrieval succeeds.


[Final verification ledger](../../benchmarks/phase2/v2/checks/preflight.txt) and [trusted manifest verification of all five scopes](../../benchmarks/phase2/v2/checks/hosted-verification.json) supersede intermediate command logs. The execution runner suppresses text for successful quiet probes. Refer to each stored scope and digest for a verified record. The archived host billing observation concerns the configured class of runner and the published plan, without an account-level cost audit.

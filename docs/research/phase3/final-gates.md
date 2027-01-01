# Phase 3 disposition

Release candidate refused. The [gate reader](../../../benchmarks/phase3/gates.py) prints observations. The additional option `--require-rc` makes a non-passing gate fatal. Successful evidence verification does not grant a release.

| Gate | Status | Evidence and criterion |
|---|---|---|
| G01 | PASS | Default v2 rule, zero unsupported negatives among 984 required withholds. |
| G02 | PASS | Same gate, zero unsupported positives. [Mandatory cases](../../../benchmarks/phase3/v3/audit/restraint-96.csv) |
| G03 | PARTIAL | Sealed primary 0/403. Secondary handler issued four positives on required main withholds. The default lacks independent clearance. |
| G04 | PASS | Preregistered scoped precision 471/471, minimum 99%. |
| G05 | PASS | Scoped recall 471/472 = 99.79%, minimum 99%. |
| G06 | PASS | Scoped decisions 996/1,005 = 99.10%, minimum 95%. [Scorer](../../../benchmarks/phase3/v3/final/score.json) |
| G07 | PASS | 311 prior repairs preserved, no answer regression in 1,000 rows. |
| G08 | PARTIAL | Default v2 zero forced exclusions across mandatory cases. Step estimator transfers poorly, including 53 unsafe negatives under the v2 standard. |
| G09 | PASS | Four local calls traced to a pinned caller, revision, child digest, declaration and main. |
| G10 | PASS | Four archive owners, 24 inherited references, zero references outside their attempts. Three repeated job cause pairs share IDs. |
| G11 | PASS | Four inherited active rows excluded on all three hosted projections. Other historical attempts remain separately represented. |
| G12 | PASS | 100/100 re-anchored and original-hash edits rejected in the new hosted test, 100/100 original synthetic integrity trials, unchanged historical control. |
| G13 | PASS | Retry, pagination, rate budget, interruption and HTTP failure tests surface errors. Historical read reached 48 parents and returned a partial result with four open archive issues. |
| G14 | PASS | Windows and Linux amd64 unit, integration, race, CLI and offline replay. |
| G15 | PASS | Clean installs on both hosts verified the demo. [Command and output ledger](../../../benchmarks/phase3/v3/checks/quality.json) |
| G16 | BLOCKED | 0 additional hosted dispatches authorized. Old attempts were read and replayed. |

Only the step question is scored for G04–06. The default would miss the thresholds if treated as a main-step predictor. Quality targets outside the 16 gates also remain open. The measured in-repository suite covered 80.0% across packages and 88.0% of the analysis package including historic integration replays. Uninstrumented packages remain in the aggregate. The two requested development targets are 85% and 95%. A changed detector needs new independent cases.

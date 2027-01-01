# Shared sufficiency and conditional dispatch

The retired cross-model set contains 53 exclusions and 27 positives made by the old main-step projection on 80 cases requiring abstention under the Phase 2 contract. The new forensic decision and main_decision both abstain on all eighty. These consist of 48 partial-log cases, 24 uncertain-cancellation cases and eight shared-boundary cases. Labels and denominators are retained. [Eighty case records](../../../benchmarks/phase4/review/results/cross_model_80.csv)

| Group | Earlier unverified assumption | Shared policy |
|---|---|---|
| Partial log | Success/failure API row implies code entry even if log or identity channel is missing | A service outcome is reported metadata. Missing channels leave the actual handler unverified |
| Uncertain cancellation | An incomplete transition or completed row closes every target use | Require complete attempt/job scope and a provable declaration assignment before exclusion |
| Shared time boundary | API result plus a group order uniquely identifies the target invocation | A plaintext ordinal and coarse clock cannot authenticate the writer or eliminate all alternatives |

The original step model also treated absent rows and clean resolution candidates as complete exclusions under a closed synthetic inventory. That dialect's complete-declaration assumption was not met by the older lifecycle evidence. Replacing a latent execution question with a service-dispatch question cannot grant stronger forensic confidence.

A subsequent correctness review found a separate full-lifecycle exclusion defect in the first Phase 4 candidate. A skipped main did not rule out a successful, failed or interrupted pre/post service row when that row lacked a group. The first independent population is now development feedback. The corrected policy requires all related listed pre/post rows to be skipped before a main skip can close the full source scope. Missing outcomes also block exclusion. A clean immutable direct pin must agree with every root or subpath resolution record for the same reference. The targeted lifecycle test covers both pre and post with success, failure, cancellation and absent outcomes. A newly sealed independent population is needed for the final score.

ProjectMain now delegates to the same Analyze policy. It can return a supported direct-scope exclusion or ABSTAIN. No model input carries a trusted handler-entry attestation, so there is no independently authenticated positive path. ConditionalMain retains the old hypothetical API-dispatch calculation behind --step-model. Its JSON field is conditional_main_dispatch, and step_model states its stronger unverified assumptions. It cannot supply a verdict, alter a saved forensic bundle or change the report's exit code. [Implementation](../../../internal/analysis/verdict.go) and [CLI](../../../internal/cli/cli.go)

The default decision describes all supplied lifecycle evidence, while main asks about a particular stage. Distinct questions can still withhold for different reasons. The crucial invariant is that a conditional dispatch observation cannot silently become an affirmative forensic execution assertion. Main entry cannot establish post entry, and post scheduling cannot authenticate cleanup code.

Reproduce the retired discrepancy evidence using the preserved dev.3 executable and the measured dev.4 executable. Run python benchmarks/phase4/review/crosswalk.py BINARY NEW_OUTPUT_DIRECTORY to keep every candidate separate. The script writes exclusively and validates both populations before publishing. The results include the binary digest and complete source projection, enabling a reader to check each inference independently. The original review/results directory records the first measured Phase 4 candidate. Compare its binary pin before using those files for a later candidate.


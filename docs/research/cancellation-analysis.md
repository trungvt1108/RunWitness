# Cancellation and missing evidence

A scheduler conclusion belongs to a job. A lifecycle observation belongs to an invocation. The original gap rule used job cancellation to mark the entire investigation unfinished. The retained [Phase 1 sources](../../benchmarks/phase2/v2/original-source.zip) and [639-row crosswalk](../../benchmarks/phase2/v2/crosswalk.csv) make each decision reviewable.

The revised [job assessment](../../internal/analysis/scope.go) tests terminal state, metadata status when available, chronology, explicit terminal outcomes and the interrupted step. A cancelled job requires a successful setup, an ordered, contiguous step projection, a usable log and a recorded interruption to close the scheduled scope. Step count still lacks an independent census. Invocation support, job evidence, target scope and case gaps have separate fields. A direct positive survives a missing sibling. A negative needs explicit evidence and a closed scope.

| Observation | Permitted reading | Still open |
| --- | --- | --- |
| Cancelled before setup or before scheduling | No handler established. Preserve the inventory gap | Runner assignment and unseen work |
| Cancellation of setup | Retain downloaded identity if observed | Successful setup and invocation |
| A preceding step is cancelled, target explicitly skipped | Record the skip for that invocation | Any unreported pre or cleanup stage |
| Cancellation during pre or main | Require a timed boundary, declaration and outcome. Record entry and interruption | Completion and payload effects |
| Cancellation after target entry | Preserve the witnessed stage | Later calls and cleanup |
| Another step or job is cancelled | Evaluate the other timeline separately | Any missing direct invocation |
| Post cleanup interruption | Keep the main verdict and cleanup uncertainty | Post handler identity or success |
| Complete terminal cancellation inventory | Close visible scheduled calls only | External omissions and log authenticity |
| Missing or truncated log | Preserve availability, parser and boundary gaps | Whether an unobserved action ran |
| Job timeout | Record timeout and inspect the interrupted step | Outcome after the last evidence |
| Matrix fail-fast, concurrency or workflow cancellation | Record causal provenance only when supplied. API conclusion alone leaves cause unknown | Policy initiator and unscheduled matrix cells |

A marker-like string is untrusted. Engine joins declared component and ref, repository resolution during setup, stage, API outcome, group count and timestamps. It rejects ambiguous jobs, unknown historical projection, inconsistent pins, extra matching groups and skipped/executed contradictions. A duplicated label can still defeat the current join. Whole-second collisions may use ordinal corroboration with a complete ordered group sequence. Neither metadata nor logging channels authenticate a potentially hostile runner. A pre-stage positive can coexist with a skipped main and an unknown post. A timestamp outside the selected incident interval annotates a finding and does not erase a verified identity.

The original 311 discrepancies, the [live cancellations](live-lab-results.md) and the independent scenarios have different truth sources. See [the per-case classification](failure-classification.md) for the exact populations. Tests include setup, missing steps, later interruptions, main cancellation, explicit skipped targets, timeout, cleanup and independent sibling loss in [analysis tests](../../internal/analysis/analysis_test.go).

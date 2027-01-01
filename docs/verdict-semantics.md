# Read leads, facts and forensic decisions separately

The current beta.1 model keeps source observation, reported execution, potential exposure, authenticated execution, scoped exclusion and completeness distinct. See [product scope](product-scope.md) and the [registered release contract](research/release-contract.md).

| Field | Meaning |
|---|---|
| leads | Prioritized investigation candidates and explicit diagnostics, with evidence and counterevidence |
| match | Historical revision/reference comparison with one incident definition |
| execution=REPORTED | Source-shaped entry observation correlated with metadata; writer and actual entry remain unauthenticated |
| reported_execution=OBSERVED | Retained earlier source-level observation, never an authenticated assertion |
| execution=SKIPPED | Service reports a skipped lifecycle step/job; inspect other stages and contradictions |
| execution=UNKNOWN / NOT_OBSERVED | Entry is unresolved; absence of a usable boundary does not exclude execution |
| decision=ABSTAIN | Evidence does not close the forensic question |
| decision=NEGATIVE | Closed supplied direct source scope under stated assumptions; not universal safety |
| affected | Authenticated known-bad execution indicator; current source adapters supply no independent authenticated entry channel |
| completeness | Inventory and interpretation status; independent of lead existence and alert bits |

Rule RW01 retains conflicting evidence; RW02 retains service skips; RW04 reports matching preparation; RW05 marks potential exposure; RW06 reports an observed nonmatching revision; RW07 withholds. The historical RW03 known-bad execution rule is not emitted by current plaintext/service adapters. The enum remains for schema/history compatibility and future properly authenticated evidence work.

HIGH_PRIORITY_REVIEW needs exact reported incident SHA and a uniquely timed declared stage. POTENTIAL_EXPOSURE retains affected preparation without supported lead-stage attribution. CONFIGURATION_REFERENCE retains a listed declaration or skipped prepared use. INSUFFICIENT_EVIDENCE exposes conflicting identity, unknown component or binding. Shared-clock candidates lose invented step identity; stage becomes unknown. None of these priorities establishes payload success, impact or data access.

The counts in triage_counts have definitions in triage_definitions. Stage counts describe source records, not independent authenticated entry. SHA matches deduplicate job/component/revision; leads retain distinct supported stages and merge unresolved preparation at job/component scope. A configuration candidate and scoped exclusion can coexist. Read gaps before closing a case.

[Previous verdict documentation](research/verdict-before-product.txt) is archived; Phase 1–4 evaluation reports retain their original semantics and gate outcomes.

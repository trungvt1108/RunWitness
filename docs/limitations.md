# Limits of interpretation

## Current Phase 4 scope

Use the [Phase 4 limits](research/phase4/remaining-limitations.md). Default outputs preserve source-reported activity and scoped exclusions. Authenticated positive entry is currently unproven. The conditional channel cannot upgrade the default.

## Phase 3 assessment

The latest [limits](research/phase3/remaining-limitations.md) and [evaluation](research/phase3/independent-evaluation.md) apply to dev.3. Independent default attribution still fails correctness. Earlier measurements below retain their dated scope.

**Current evidence.** [Phase 2 limits](research/remaining-limitations.md) supersede the earlier validation status below. The hosted case contains 56 attempts, including eight real retries. Duplicate names and boundary times caused 96 overconfident decisions on the independent trial. The lab exposed four missed A handlers and four attempt archives that failed validation. A scoped observation establishes no direct statement about credential use or downstream harm.

* **Historical inventory.** RunWitness can inspect records available to its credential and within its chosen scope. Deletion, retention and inaccessible records can erase evidence before collection. A complete visible inventory cannot account for truly invisible runs. The creation date filter can exclude reruns of older workflows.
* **Source revision.** A historical workflow projection is only as reliable as the available revision and event context. Reusable workflows, dynamically resolved references, local actions, conditional expansion and composite internals are incompletely modeled. A current workflow or tag cannot repair the missing link.
* **Attribution.** Runner text and status metadata are observations. A workflow can print misleading strings. Repeated names, short steps, rounded timestamps, changed runner formats, post cleanup and partial logs can prevent a unique attribution. An observed handler entry does not guarantee successful action code, credential access, exfiltration or compromise.
* **Matching.** The selected local definition bounds the search. The CLI cannot discover an unlisted malicious revision independently. A verified classification in a local pack is supplied by its author. Review primary sources, time uncertainty and component scope.
* **Exposure.** Workflow permissions are declared values. Effective permissions depend on additional platform and organization policy. Secret name extraction can miss dynamic references or identify strings that never executed. Environment, publication and deployment indicators are triage aids.
* **Retention and privacy.** The projection drops raw logs and workflow bodies. It cannot reproduce parsing from original bytes without a separately retained source. Sensitive labels and metadata can remain after filtering.
* **Resources.** Input and output limits bound supported cases. Analysis and report rendering materialize data in memory. Oversized cases require narrower scopes. File splitting can complicate comparisons, particularly across overlapping periods.
* **Trust.** Offline consistency checks reuse analysis code. A matching trusted digest establishes agreement with an earlier snapshot. Neither method authenticates upstream observations. Keep the trusted reference independent of case storage.
* **Evaluation.** The [synthetic protocol](research/experimental-protocol.md) evaluates controlled observations and missingness. [Live GitHub lab](../lab/README.md) execution remains unverified. Synthetic metrics cannot establish operational error rates.

See the [investigation guide](investigation-guide.md) for how to preserve uncertainty in an incident record.

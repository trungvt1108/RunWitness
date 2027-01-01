# Triage release contract

This release evaluates investigation assistance under the [product scope](../product-scope.md). It preserves every Phase1–4 acceptance report and the previous locked populations. The distinction between reported activity and authenticated entry remains mandatory.

Before final evaluation, eligible populations and identity obligations are fixed by the independent protocol. Broad candidate discovery includes HIGH_PRIORITY_REVIEW, POTENTIAL_EXPOSURE and CONFIGURATION_REFERENCE. The narrower actionable queue includes HIGH and POTENTIAL only and is reported separately. Diagnostics and scoped exclusion decisions are separate populations; SCOPED_EXCLUSION is not an emitted lead enum. Precision uses all predicted broad candidates. Recall uses all oracle broad candidates, including misses. Eligibility requires an identifiable job/component; unbound jobs, conflicting revisions and unresolved component paths remain explicit diagnostic obligations. These rules cannot change after final labels open. Exact step identity is scored only for a uniquely identifiable timed binding; other supported candidates retain job/component scope and alternatives.

| Gate | Requirement |
|---|---|
| Lead precision and recall | At least99% each on registered eligible observations |
| Run/attempt attribution | At least99% on registered identifiable scope |
| Evidence references | 100% valid within the same retained source scope |
| Missing attempts | 100% detectable population |
| Forensic positives and exclusions | Zero unsupported assertions |
| False reassurance and critical cross-attempt transfer | Zero |
| Historical96/16/80 unsupported calls | Zero recurrence |
| Cancellation accounting | No structural unfinished-job recurrence |
| Tampering and offline replay | 100% registered mutations and deterministic results |
| Collector errors | No silent failure in tested branches |
| Runtime | Windows amd64 and Linux amd64 |
| Test coverage | At least85% overall and95% core analysis |
| Publication | Separate explicit authorization for source push or hosted release |

Zero actionable leads fails recall when the oracle contains supported leads. Lead accuracy never becomes an authenticated execution metric. The latter stays NOT DEMONSTRATED until the original authenticated evidence criteria can be tested using an appropriate source.

The beta is prepared locally only after the triage gates have measured support. A stable v0.1.0 also requires no known critical correctness issue, accurate instructions and limitations, clean installation and checked artifacts. Failed targets retain FAIL or NOT RUN. An integrity checker passing cannot promote a failed release gate. If final data causes a repair, retain that trial as development feedback and use a new sealed population.

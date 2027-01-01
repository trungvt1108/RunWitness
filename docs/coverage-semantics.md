# Coverage and missing populations

For beta.1, distinguish inventory coverage below from triage_counts. Triage numerators are counts within the named eligible observation population; ACCOUNTED there means the count is enumerated, not that numerator equals denominator or that execution is authenticated. Definitions accompany every triage count in triage_definitions. The authenticated count is explicitly NOT_DEMONSTRATED for current sources. Source-reported main/pre/post observations and investigation leads remain separate from the older attribution coverage numerator. See the [current verdict contract](verdict-semantics.md).

Coverage answers “which parts of this investigation were accounted for?” Each JSON entry has `observed`, `expected` and `status`. Check status before using a denominator. The measurement logic lives in [analysis.go](../internal/analysis/analysis.go).

| Dimension | Observed | Eligible denominator and exclusions |
| --- | --- | --- |
| `inventory` | Distinct run records | Expected run inventory for the specified repository and creation range. Deleted or inaccessible runs outside the inventory may be invisible. |
| `attempts` | Reconstructed attempt records | Sum of expected attempt numbers across inventoried runs. Missing attempt numbers have explicit gaps. |
| `jobs` | Distinct jobs within each attempt | Sum of the attempts' expected job counts. A missing attempt can make this total unknown. |
| `steps` | Returned step records | An independent expected step count is generally unavailable. Do not use the highest step number. |
| `logs` | Eligible jobs with a log accepted by the parser | Jobs other than skipped jobs. An accepted log may still lack an action boundary. |
| `resolution` | Candidates with a unique historical SHA | Incident-relevant finding candidates reconstructed from the available job, workflow and log observations, including lifecycle stages. |
| `attribution` | Candidates classified as observed or skipped | The same candidates. A skipped step counts as a resolved attribution decision. |
| `incident` | Exact known-bad matches or resolved no-known-match outcomes | The same candidates. A reference-only match is excluded from the numerator. |

The last three populations concern recognized candidates. An undiscovered nested invocation can never appear in that denominator. A job-level candidate without a unique step can appear as a single unresolved record. Do not interpret these counts as a census of every action on the runner.

## Interpreting the status

* `ACCOUNTED` means observed equals a positive expected total for this population.
* `PARTIAL` means some of a bounded population is missing. For a known denominator, subtract observed from expected to get the count still missing.
* `UNKNOWN` means the expected total cannot be supported, even if a partial count survives in the JSON. HTML displays a question mark. Leave the fraction undefined.
* `NOT_APPLICABLE` means no eligible units were counted. An empty inventory still warrants inspecting the investigation gaps.

For example, when one run advertises three attempts and only attempts 1 and 3 are present, attempt coverage is two of three. The missing attempt can hide any number of jobs. Job and log coverage must then be interpreted as unknown. A known-bad finding in attempt 1 still stands if supported by its own evidence.

Read `gaps` alongside every measurement. A failure acquiring an optional archive can coexist with readable job logs. Missing workflow YAML can leave measured log coverage unchanged. A single percentage would obscure both distinctions.

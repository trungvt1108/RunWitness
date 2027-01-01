# Evidence and provenance

Beta.1 additionally retains leads, triage_counts and triage_definitions in report.json. Leads reference findings/evidence/counterevidence/gaps and retain source trust. Verification checks their scope and regenerates all report material. Plaintext entry-shaped observations are REPORTED, not authenticated entry; current authenticated performance is NOT DEMONSTRATED. Read the [current semantics](verdict-semantics.md) before interpreting historical examples below. Use a new derived bundle when changing tool versions.

A case is an immutable v1 snapshot. [Source types](../internal/model/model.go), [analysis records](../internal/analysis/analysis.go) and [bundle checks](../internal/bundle/bundle.go) define its machine-readable contract.

| Relative file | Contents |
| --- | --- |
| `source.json` | Repository and scope, collection time, expected run count, request count, collection issues and the nested observations |
| `incident.json` | The exact local definition used to interpret those observations |
| `report.json` | Derived evidence index, findings, exposure, coverage, gaps and investigation summary |
| `report.md`, `report.html` | Offline renderings of the same analysis |
| `manifest.json` | Version, tool identifier, incident ID and SHA-256 hashes of the five files above |

## Follow a finding

1. Read `findings[].id`, `rule`, `verdict`, `execution`, `match`, `window`, `states`, `missing` and `counter_evidence` in the report. The status of the entire investigation is in `completeness`.
2. Join each finding's `evidence` and counter-evidence IDs to `report.json`'s `evidence[].id`. HTML links jump to the same entries. A locator names a projected source, for example a run, attempt, job, log line and action. A timestamp identifies a source time when available.
3. In `source.json` select `runs[].id`, then `history[].number`, `jobs[].id` and `steps[].number`. Match the log event's line, action and time to that job's `events`. A zero position in a derived record indicates that no such narrower identity was assigned. Use numeric IDs to distinguish jobs with identical display names.
4. Check the run's projected `config.jobs[].uses` and the component's repository, reference and SHA list in `incident.json`. A setup SHA and a group event answer different questions. Consult the [attribution rules](verdict-semantics.md) before drawing conclusions.

The evidence index points back to the projection. IDs locate records inside the case. They are unsuitable as proof that the bytes are unchanged. Use manifest hashes for that purpose. The collection timestamp, origin and tool version apply across the case. A step can lack its own artifact digest. Workflow and log digests, when present, identify the corresponding source bytes.

## What survives collection

Workflow source becomes a configuration summary. The parser retains metadata such as declared permissions, job labels, action references and some secret **names**. Job logs become selected timestamped setup resolution and handler group events. Raw workflow text, log bodies and signed download URLs are excluded. Label filtering reduces exposure but cannot guarantee that metadata is free of sensitive values.

For imported fixtures, the specified inventory is part of the claim. An omitted or zero `expected_runs` means the fixture defines a closed scope consisting of exactly the supplied runs. Set `expected_runs` to `-1` when the real population is unknown. Supply explicit expected job totals for each attempt. Inspect the [import example](../benchmarks/samples/data.json) alongside its [synthetic incident](../benchmarks/samples/incident.json). Treat source inputs separately from the published case and preserve any originals required under your evidence policy.

## Replay boundary

Verification checks the hierarchy, hashes, incident definition, ID uniqueness, evidence links and consistency of reports against reanalysis. Strict mode also rejects unexpected entries in the bundle root. The engine and renderer are shared between production and replay. Separate invariant checks cover selected counts and the supporting evidence types for positive execution findings.

Reanalysis starts at the retained observations. It cannot recover discarded text, independently authenticate GitHub, detect every parser defect or establish that all original records were available. A separately trusted SHA-256 digest of the manifest protects against replacement of the whole snapshot. See [evidence integrity](security/evidence-integrity.md).

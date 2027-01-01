# Evidence origin, integrity and assertion policy

An adversary may control workflow source, action source, action stdout and stderr, group commands and a mutable reference. The collector and investigator can also receive incomplete, expired, replayed or manually edited evidence. The policy assumes the investigator's separately retained manifest digest is trustworthy for post-collection comparison. An attacker who controls both the retained reference and evidence lies outside that guarantee.

| Channel | Supports | Does not establish |
|---|---|---|
| Direct GitHub API response | The service returned these run/attempt/job identifiers, state and displayed step bounds at collection time | Which instruction began inside an action, whether stdout originated in runner code, a complete hidden lifecycle |
| Historical workflow body bound to revision | Declared direct uses and call edges at that revision | Actual conditional execution or actor intent |
| Setup resolution text | The plaintext reports a checkout or download at a claimed SHA | Authenticity of its writer or file contents before collection |
| Group boundary and ordinary output | A parser recognized text and timing in the captured log | An authenticated step-entry event |
| Imported JSON | These supplied assertions are internally parseable and scoped | API provenance, authentic upstream authorship |
| SHA-256 receipt | Equality with the retained bytes, subject to trust in the reference | Authenticity, actor identity, completeness or pre-collection truth |
| Independent authenticated entry receipt | Potentially a stage/run/attempt/job/action-bound entry under a separately specified issuer trust policy | Payload success or exfiltration without further evidence |

No supported input currently supplies the last channel. The engine cannot manufacture it from a supplied origin string, a valid digest, a service success label or a pinned declaration. Current positive matches therefore remain source-reported preparation/exposure, with unverified entry.

The affirmative rule preserves matching source facts but withholds execution. Negative conclusions close only the supplied direct declaration scope. Complete run and attempt populations, terminal job inventory, coherent service rows, unique declaration binding and no contradiction are prerequisites. Safe exclusions can use a different repository, an immutable clean direct pin or an explicit unique skip without a conflicting group. Same-repository subpaths and interval-only exclusions remain unresolved under the retained lifecycle contract. Unsupported nested behavior and missing attempts cannot vanish from completeness.

The API documents separate service job/step fields and a plaintext log download. Action metadata separately declares executable entries and hooks. These describe distinct channels. [Workflow job API](https://docs.github.com/en/rest/actions/workflow-jobs) and [action metadata](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax)

Offline verification replays the same policy, source and report. It can detect changed content against a retained digest and internally inconsistent derived material. It does not supply an upstream signature or repair absent telemetry. The JSON evidence_policy and per-finding source_trust, reported_execution and unresolved_assumptions carry that boundary into the CLI and reports.


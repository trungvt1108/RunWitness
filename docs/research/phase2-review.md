# Independent engineering review and disposition

The team used independent read-only review sessions for the three implementation perspectives and a separate oracle author. The evaluation design is preserved in [the preregistration](../../benchmarks/phase2/independent/PROTOCOL.md) and [seal](../../benchmarks/phase2/independent/seal.json). The separate baseline experiment delivered drivers, fixtures and instrumentation. Its final written synthesis was unavailable. The lead reran the tools and checked outputs. Neither agent reports nor labels substitute for tests.

| Review | Finding | Disposition and check |
| --- | --- | --- |
| Attribution | Parser retained earlier events on scanner failure | A parse failure blocks handler joins. Test partial observations and expired logs |
| Attribution | Pending immutable identity could cross a group | Invalidated at subsequent control boundaries. Nested log ownership remains a risk |
| Attribution | Untimed steps permit a false unique join | Chronology, duplicate ordinals, rounded time and extra groups tested. Independent oracle still rejects 48 boundary decisions |
| Attribution | Cancelled scheduler record suppressed otherwise complete evidence | Paired replay and cancellation stages verified. Truncated cleanup remains uncertain |
| Attribution | Conflict lacked contrary observation | Findings include opposing evidence IDs and alternatives |
| API | Resume could lose an invalid-step issue | No clean checkpoint after unresolved route issues. Regression for prefix isolation and hosted resume |
| API | Attempt identity and workflow projection | Reject incompatible parent, SHA, workflow path or explicit job attempt. Job rows lacking a number depend on the attempt-specific endpoint. Historical child revision remains unresolved |
| API | Budget and pagination | Limit, interruption, partial page and duplicate ledger checks. No proof of invisible parents or automatic partition of capped searches |
| API | Sensitive metadata | Raw text removed from projection. Actor, display name and workflow keys require protected storage and review before sharing |
| Dataset | Earlier evaluation had become a development resource | New scheduler, independent protocol, SHA lock and full measurement before any interpretation |
| CLI | Empty digest lost the trust expectation | Explicit empty argument rejected, trusted bundle replay and rehash controls retained |
| CLI | Vacuous clean decision on absent invocation | Scoped report abstains. Prior scoring rule retained separately |
| CLI | Attempt loss concealed by pooled coverage | Unknown denominator propagation with local pager and missing-attempt tests |
| CLI | Import ignored incompatible projection version | Unknown versions and unexpected collection scope rejected |
| CLI | Exports invalidated strict replay | Block writes inside an evidence directory. Keep exports adjacent |
| CLI | Replay and signed provenance | Replay requires the exact build. No cross-version or authenticated-source guarantee |

[Tests and collector logs](../../benchmarks/phase2/v2/checks/test-evidence.txt) use controlled inputs. [Real marker counts](../../benchmarks/phase2/v2/live/jobs.csv) and the [one-pass independent trial](../../benchmarks/phase2/v2/independent/scores.csv) determine the current safety gate. The reviewers evaluated sources. The release decision and follow-up checks belong to the maintainer of this working copy.

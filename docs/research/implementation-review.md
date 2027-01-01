# Independent implementation review

Reviewed on 2026-12-30 against the local development tree. This review read the Go code, supplied new regression cases, checked a development fixture and exercised the actual in-process CLI. The reviewer did not edit the production code, fixture labels or sealed evaluation data. The implementation owner addressed the findings below. Severity reflects the effect on the investigation or its privacy. All checks used synthetic inputs.

| Severity | Finding | Correction and verification |
| --- | --- | --- |
| High | A string option could consume a following `--offline` as its value. A malformed scan could then contact GitHub. | Reject a missing option argument before dispatch. `TestBadUsageNeverFetches` attaches a collector that fails the test if called. |
| High | A shell step with a display name matching a generated pre-action stage could be attributed to the action. | Mark colliding lifecycle labels ambiguous. `TestWorkflowProjection` covers this case, `TestLifecycleAndRepeatedSteps` checks a legitimate pre stage and a skipped main stage independently. |
| Medium | Traversing workflow jobs in map order could change the retained status when two jobs triggered different diagnostics. | Sort keys before projection. `TestWorkflowStatusDeterministic` compares 32 re-parses. The projection still exposes one workflow-level status, so additional issues may need manual inspection. |
| Medium | Import accepted an API-style ledger and silently discarded its collection errors. | Reject a nonempty ledger on the fixture path. `TestImportNormalization` includes an explicit partial-pagination issue. |
| Medium | A projected job marked denied could still supply resolution or execution events to replay. | Restrict events to readable or partially parsed logs. `TestValidateProjection` covers the contradictory combination. |

Additional tests check the subpath and post-cleanup issues raised in the incident review, API step time precision, overlapping intervals, source order, duplicate markers, attempt holes, repeated invocation references, failed setup, terminal control characters, report escaping, competing bundle writers and record hierarchy. The tampering suite changes reports, coverage, evidence or metadata, updates the corresponding local file digest and tests replay both with and without a separately held digest. Replacing the entire case with another coherent case passes self-verification. The original digest distinguishes the two cases.

## Reproduction

Run from the project root with Go and golangci-lint on PATH.

```sh
go test -count=1 -cover ./internal/analysis ./internal/model ./internal/parser ./internal/cli ./internal/bundle
golangci-lint run ./internal/analysis ./internal/model ./internal/parser ./internal/cli ./internal/bundle
go test -run='^$' -fuzz=FuzzDecode -fuzztime=5s -parallel=2 ./internal/model
go test -run='^$' -fuzz=FuzzLog -fuzztime=5s -parallel=2 ./internal/parser
```

The Windows run reported statement coverage of 100.0% for analysis, 98.0% for model, 99.0% for parser, 96.8% for CLI and 94.4% for bundle. Lint reported zero issues on these five packages. Both short fuzz runs passed. These numbers describe the reviewed checkout and test execution paths. They do not measure real-world detection accuracy or guarantee robustness against all inputs.

## Remaining boundaries

* The CLI imports a closed synthetic inventory. A missing parent population must be supplied as unknown. An export from a private collection needs separate provenance handling.
* Fully coherent fabricated inputs cannot be distinguished from authentic observations by local replay alone. Retain a trusted digest outside the bundle and corroborate critical action execution with independent, authorized telemetry.
* The verifier checks several invariants separately and reuses the analyzer and renderers for byte replay. A repeatable attribution bug can therefore survive verification.
* Correlation depends on precise enough step timestamps and known runner log forms. A missed event may be unobservable. Job labels, group headings and declared permissions cannot establish successful payload execution or effective access.
* This review did not run live repository workflows, inspect credentials or exercise remote GitHub collection. Those results must be assessed separately.

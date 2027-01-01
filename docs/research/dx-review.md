# Independent developer experience review

Reviewed on 2026-12-30 against the development CLI. The review used isolated output paths, synthetic fixtures and a separate Go harness. No GitHub credentials or repository data were used in the exercises. The benchmark labels were untouched.

## Findings and disposition

| Impact | Observation | Change and regression check |
| --- | --- | --- |
| High | A download identifies the repository, while the handler group for an action subdirectory includes its path. Treating both strings as separate invocations can double count or assign a root indicator to another component. | Map the setup resolution by repository and ref, retain the exact action path, then check the pack's component path. [TestComponentScope](../../internal/analysis/analysis_test.go) and the lab's generated probe pack exercise these boundaries. |
| High | Repeated steps shared group references. A reviewer could follow evidence to the wrong invocation. | The engine now attaches the group by step number. See [TestLifecycleAndRepeatedSteps](../../internal/analysis/analysis_test.go). |
| High | The attempt-specific [jobs example](https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run-attempt) omits a job-level attempt number. Rejecting that shape loses all jobs in a valid response. | Use the scoped endpoint and run ID when absent and reject explicit mismatches. Check the [collector](../../internal/collector/collect.go). API documentation checked on the review date. Live behavior remains untested. |
| High | A run head can refer to a revision other than the executed workflow. A warning alone did not prevent attribution through that configuration. | Exclude uncertain revision definitions from attribution. Review the [analysis](../../internal/analysis/analysis.go) and preserve the source gap. |
| Medium | A missing-log demo case also matched a listed mutable reference, making the missing-only example ambiguous. | The case now uses an unlisted reference and yields `INCONCLUSIVE`. The [CLI golden file](../../tests/integration/demo.golden) covers the demonstration. |
| Medium | A fixture with no independent inventory can appear complete within its own supplied list. | Help and the [evidence model](../evidence-model.md) now document the closed fixture scope and how to supply an unknown population. |
| Medium | A temporary demo cannot be inspected after it exits. An extra exported file in a bundle also breaks strict verification. | Both quickstarts specify a fresh directory. Export examples write outside it. The user still needs to choose a new path for each fresh case. |

## Executed checks

* On Windows amd64, built from source and exercised help, version, doctor, incident listing, validation of the generated synthetic pack, the persistent and temporary demos, coverage, gaps, explanation, analysis, comparison, import and all export formats. Verified parseable JSON with diagnostics sent separately.
* A matching digest verified successfully. A wrong digest returned 4. Existing output was refused with 7 for the duplicate demo. Network commands with `--offline` returned 5. Reanalysis of the conflicting demo returned 3. Applying a different incident to that case returned 2. Importing the supplied positive example returned 1.
* Built the CLI on Linux amd64 in a `golang:1.27.4-bookworm` container with vendored dependencies and networking disabled. Ran the [quickstart](../quickstart.md), including the SHA-256 check. Windows and Linux produced byte-identical demo manifests in this exercise. Each binary strictly verified the other platform's demo bundle. These checks predate any later toolchain updates and do not constitute hosted CI.
* Ran `go test ./lab` on Windows and Linux. An intermediate test failed when the source validator began requiring a nonempty projected workflow. Added the declared probe job to the synthetic harness input, then repeated both runs. Windows also passed `go vet ./lab` and `golangci-lint run ./lab`. Actionlint v1.7.12 checked all three generated workflows. Local Node execution printed the fixed markers and returned the expected failure code when requested.
* [TestStandalone](../../tests/integration/) and the [lab tests](../../lab/main_test.go) provide repeatable checks. The scheduled workflow modes were exercised through controlled responses. Their live behavior, hosted runner timing, billing and real incident outcomes were not measured.

**LIVE LAB: NOT RUN.** A dedicated authorized test repository was unavailable. The [lab instructions](../../lab/README.md) describe the explicit scheduling gate, run ledger and comparison procedure.

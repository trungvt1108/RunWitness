# RunWitness

**Phase 4 · 0.1.0-dev.4.** Source-reported execution now stays distinct from authenticated entry. The 16 prior false positives and 80 cross-model claims withhold. All 56 authorized hosted attempts completed. Positive forensic performance remains unproven, so RC stays blocked. Read the [Vietnamese report](docs/research/phase4/final-report.vi.md) and [scope](docs/research/phase4/unified-verdict-model.md).

**Phase 3 - 0.1.0-dev.3.** Legacy restraint recovered all 96 unsupported conclusions. Independent default attribution failures still block RC. Read the [Vietnamese report](docs/research/phase3/final-report.vi.md) and [gates](docs/research/phase3/final-gates.md).

**Phase 2 · development only.** [Engineering results](docs/research/phase2-results.md) and [nghiệm thu tiếng Việt](docs/research/phase2-results.vi.md). The measured build recovered 175 closed-scope negatives. On hosted runners it detected 48 of 52 marker-confirmed target main calls. An independent oracle rejected 96 decisions as unsupported. Keep the incident open when evidence is ambiguous.

[View the updated CLI recording](docs/media/phase2.gif) · [Replay 56 hosted attempts offline](docs/research/live-lab-results.md) · [Collection bounds](docs/research/collection-gap.md) · [Remaining limits](docs/research/remaining-limitations.md)

```powershell
go build -o runwitness.exe ./cmd/runwitness
.\runwitness.exe doctor --offline
.\runwitness.exe demo --offline --output fresh-demo
.\runwitness.exe verify fresh-demo --strict
```

To review the lab with the measured build, use [these offline commands](docs/research/phase2-results.vi.md). The unchanged publication markers below describe the original v1 experiment.

**Know what ran. Know what you can prove.**

RunWitness is a Go command-line tool for investigating GitHub Actions supply-chain incidents. It reconstructs available attempts, checks historical action revisions against a local incident definition and shows which conclusions still lack evidence.

A partial rerun can omit the only job that used an affected revision. A runner can prepare an action whose main step is skipped. Logs can disappear before an incident becomes public. RunWitness keeps these cases distinct and preserves a bundle that another responder can check offline.

[Tiếng Việt](docs/README.vi.md) · [Quickstart](docs/quickstart.md) · [CLI reference](docs/cli-reference.md) · [Investigation guide](docs/investigation-guide.md)

## Installation and 60-second demo

From a local source checkout, build once with the toolchain specified in [go.mod](go.mod). Go may download that toolchain and the pinned YAML dependency. The resulting binary contains the incident definitions and synthetic demo. Running it requires neither Go nor a backend.

**Linux**

```sh
go build -o runwitness ./cmd/runwitness
./runwitness demo --output demo-case
./runwitness verify demo-case --strict
```

**Windows PowerShell**

```powershell
go build -o runwitness.exe ./cmd/runwitness
.\runwitness.exe demo --output demo-case
.\runwitness.exe verify demo-case --strict
```

Choose a fresh directory for each demo. Open `demo-case/report.html` locally. In the synthetic exercise, run 1 contains the relevant job only in attempt 1. Run 2 skips the step. Run 3 has a missing log and run 4 has contradictory resolutions. The CLI also edits a temporary copy to test the digest check.

[Watch the 26-second recorded demo](docs/media/demo.gif) · [Candidate build and checksums](RELEASE.md) · [Acceptance report in Vietnamese](docs/FINAL-ACCEPTANCE-REPORT.vi.md)

## Investigate a repository

Use a repository you are authorized to inspect. Give the binary a repository-scoped read credential through `GH_TOKEN` or `GITHUB_TOKEN`. Allow Actions and Contents read access. Keep credentials out of commands and files. The following examples assume the binary is on your PATH.

```sh
runwitness incidents list
runwitness collect --repo OWNER/REPO --incident tj-actions-2025 --output case-01
runwitness coverage case-01
runwitness gaps case-01
runwitness verify case-01 --strict
```

The historical `tj-actions/changed-files` incident illustrates why today's tag target cannot identify what ran months ago. Older logs may already be unavailable. Read the [incident analysis](docs/research/incident-analysis.md) and the selected definition's limits before interpreting a result.

Record the SHA-256 digest of `manifest.json` separately at collection time. On a second machine use `runwitness verify case-01 --strict --digest HEX` with that trusted digest. Strict mode alone checks internal consistency. A valid bundle can still describe an incomplete investigation.

## Reading the evidence

1. The collector enumerates available runs, attempts, jobs and steps, then requests historical workflow metadata and job logs.
2. The parser retains selected observations and source digests. The engine compares setup resolution, historical declarations, timed log groups and step outcomes.
3. The report separates execution, incident match and investigation completeness. Each finding links to evidence IDs. JSON, Markdown and static HTML are stored together.

| Result | What to investigate |
| --- | --- |
| `KNOWN_BAD_EXECUTION` | A listed revision and an observed handler entry align. Review reachable resources and independent audit records. |
| `KNOWN_BAD_DOWNLOAD` | Setup prepared a listed revision. Look for evidence of handler entry. |
| `SKIPPED_ACTION` | This step or job was skipped. Review other lifecycle stages separately. |
| `POTENTIAL_EXPOSURE` | A reference or unresolved revision warrants follow-up. |
| `CONFLICTING_EVIDENCE` or `INCONCLUSIVE` | Inspect gaps, contradictory observations and missing historical records. |
| `NO_MATCH_OBSERVED` | The available evidence yielded no applicable match. Check the selected incident and scope. |

An observed handler entry cannot establish exfiltration. A positive result can coexist with missing evidence. The [coverage table](docs/coverage-semantics.md) shows inventory, attempts, jobs, steps, logs, resolution, attribution and incident evaluation separately. An unknown denominator stays unknown.

## Research and limits

[GitHub's audit tool](https://github.com/github/audit-actions-workflow-runs) and [StepSecurity's Trivy scanner](https://github.com/step-security/trivy-compromise-scanner) address related retrospective questions. In a [local comparison of their matchers](docs/research/competitor-analysis.md), both matched a download marker with or without a subsequent handler group. RunWitness records preparation and handler entry separately. The comparison covers matcher behavior only.

In the [synthetic study](benchmarks/results/summary.md), checking every available attempt recovered executions missed by the latest-attempt search. A SHA-only search also flagged skipped actions. RunWitness avoided false reassurance in the missing-evidence tests, but often left cases undecided. Cancellations could trigger abstention even when all supplied logs were readable. Review the decision counts alongside precision and recall.

See the [experimental protocol](docs/research/experimental-protocol.md), [research report](docs/research/final-report.md) and [reproduction instructions](docs/benchmark-reproduction.md). The [live lab](lab/README.md) has not run. Real-world precision and recall remain unmeasured.

Review [known limitations](docs/limitations.md) before operational use. Missing logs cannot be recreated. Nested actions, reusable workflows, overlapping timestamps and untrusted log text can leave attribution unresolved.

## Security and contribution

Treat bundles as sensitive. They can contain repository names, historical configuration metadata, secret names and actor identities. The CLI discards raw job logs and workflow text after projection. Offline reports load no external assets. See [privacy](docs/security/privacy.md) and [security reporting](SECURITY.md).

[Architecture](docs/architecture.md) · [Evidence model](docs/evidence-model.md) · [Verdicts](docs/verdict-semantics.md) · [Troubleshooting](docs/troubleshooting.md) · [Contributing](CONTRIBUTING.md) · [License](LICENSE)

[Scorecard for the packaged binary](benchmarks/release/summary.md) · [Security model](docs/security/threat-model.md) · [Reproduction checks](docs/development/quality-gates.md)

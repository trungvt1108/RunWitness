# RunWitness

RunWitness is an evidence-aware Go CLI for GitHub Actions supply-chain incident triage, historical attempt reconstruction, and offline evidence verification.

A partial rerun can omit the only job that used an affected Action. A runner can download an affected revision while its main step is skipped. Logs can expire before an incident is discovered. RunWitness reconstructs the available evidence, prioritizes investigation leads, and keeps missing or conflicting evidence visible.

**Public beta: v0.1.0-beta.1.** Authenticated execution is **NOT DEMONSTRATED**. A useful lead does not prove that Action code executed or that secrets were accessed.

## See the workflow

![30-second recording of the actual offline CLI](docs/media/product.gif)

The demo uses harmless synthetic data: an affected SHA reported in attempt1, a partial rerun containing another job, downloaded-but-skipped, missing logs, a traced lead and offline verification. [Transcript and binary identity](docs/media/product-recording.json). No token, network or music is involved.

## Install

Download the matching executable and SHA256SUMS from [v0.1.0-beta.1](https://github.com/trungvt1108/RunWitness/releases/tag/v0.1.0-beta.1). Assets cover Windows amd64, Linux amd64/arm64 and macOS amd64/arm64. Binaries are unsigned. Check the checksum against a reference you trust before running them.

Linux amd64:

```sh
curl -fLO https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/runwitness-linux-amd64
curl -fLO https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
chmod +x runwitness-linux-amd64
./runwitness-linux-amd64 doctor --offline
```

Windows PowerShell:

```powershell
Invoke-WebRequest https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/runwitness-windows-amd64.exe -OutFile runwitness.exe
Invoke-WebRequest https://github.com/trungvt1108/RunWitness/releases/download/v0.1.0-beta.1/SHA256SUMS -OutFile SHA256SUMS
Get-FileHash ./runwitness.exe -Algorithm SHA256
.\runwitness.exe doctor --offline
```

Compare the Windows hash with the runwitness-windows-amd64.exe line. For a source build, use the toolchain in [go.mod](go.mod): `go build -trimpath -buildvcs=false -o runwitness ./cmd/runwitness` (use runwitness.exe on Windows). Go may fetch its toolchain/module; the compiled CLI needs no backend. [Installation details](docs/installation.md).

## Quickstart

With the executable on PATH, choose a new output directory:

```sh
runwitness demo --offline --output demo-case
runwitness triage demo-case
runwitness explain L-3279794756b2c7193caf --bundle demo-case
runwitness coverage demo-case
runwitness gaps demo-case
```

Open demo-case/report.html locally. The first demo lead is a HIGH_PRIORITY_REVIEW for run1, attempt1, job100, step2, with reported SHA1111111111111111111111111111111111111111. Attempt2 lists job101 instead. These are actual synthetic CLI observations, not production incident results.

## Investigate an authorized repository

Set GH_TOKEN or GITHUB_TOKEN through the environment with repository Actions and Contents read access. Replace the placeholders below with your authorized scope and an appropriate local incident definition.

```sh
runwitness incidents list
runwitness collect --repo OWNER/REPO --incident tj-actions-2025 --output case-01
runwitness triage case-01 --json
runwitness explain LEAD_ID --bundle case-01
runwitness coverage case-01
runwitness gaps case-01
runwitness export case-01 --format markdown --output summary.md
runwitness verify case-01 --strict --digest TRUSTED_MANIFEST_SHA256
```

The collector enumerates visible runs, attempts, jobs and steps, requests historical workflow metadata and logs, then retains normalized observations and source digests. `scan` performs the same collection/analysis; `analyze` reviews a retained bundle. Read [CLI options and exit codes](docs/cli-reference.md): a successfully written investigation with alerts or incompleteness can return1,2 or3.

## Interpret the leads

| Priority | Meaning |
|---|---|
| HIGH_PRIORITY_REVIEW | Source reports an exact incident SHA and a uniquely timed declared stage. Prioritize independent audit and impact review. |
| POTENTIAL_EXPOSURE | Source reports affected preparation, while lead-stage attribution remains unresolved. |
| CONFIGURATION_REFERENCE | An incident reference or skipped prepared use warrants configuration/lifecycle review. |
| INSUFFICIENT_EVIDENCE | Conflicting identity, component path or binding prevents a supported candidate attribution. |

Each lead carries workflow/run/attempt/job, supported step or unknown stage, action, historical SHA, IOC, evidence references, source trust, counterevidence, gaps and next action. A lead never authenticates entry. A configuration lead can coexist with an exclusion of the supplied main step.

## Verify evidence, not assumptions

The bundle keeps source.json, incident.json, JSON/Markdown/HTML reports and a manifest. Counts distinguish leads, reported SHA matches, reported main/pre/post, authenticated records, scoped exclusions and unresolved investigations. Unknown denominators remain explicit. [Evidence model](docs/evidence-model.md) and [semantics](docs/verdict-semantics.md).

Retain the SHA-256 of manifest.json separately at collection time and convey it through a trusted channel. On receipt:

```sh
runwitness verify case-01 --strict --digest TRUSTED_MANIFEST_SHA256
```

Strict verification checks members, references, counts and deterministic report reconstruction. An externally trusted digest anchors the received bytes. It does not authenticate the original log writer, code entry or completeness of GitHub retention.

## Measured results

| Measure | Recorded result |
|---|---|
| Broad synthetic investigation leads |324/324 precision and324/324 recall across384 final cases |
| Resolvable historical SHA identities |288/288 |
| Run-attempt attribution |324/324 |
| Hosted evidence replay |112 previously collected attempts; no new research dispatch |
| Deterministic offline replay |1000/1000 |
| Trusted-reference integrity mutations |100/100 detected |
| Overall / analysis statement coverage |88.6% /97.3% |
| Native validation at acceptance |Windows and Linux amd64 |

These are bounded experimental results, not real-world prevalence or authenticated runtime metrics. [Protocol and independent evaluation](docs/research/final-independent-evaluation.md), [raw score](benchmarks/product/final/score.json), [metrics](benchmarks/product/metrics.json), [final product report](docs/FINAL-PRODUCT-REPORT.vi.md). Publication CI and downloaded-artifact results are recorded separately in the [public release report](docs/PUBLIC-RELEASE-REPORT.vi.md).

## Comparison and research

The [comparison](docs/research/final-competitor-comparison.md) runs pinned real CLIs from github/audit-actions-workflow-runs, step-security/trivy-compromise-scanner and JulietSecurity/abom on explicit tasks. RunWitness contributes a historical investigation queue, visible gaps and reproducible offline evidence. Different task and input contracts prevent a single speed or runtime-accuracy ranking. No world-first claim is made.

[Reproduce the benchmarks](benchmarks/product/README.md) from the supplied synthetic cases, source-only oracle, closed prediction streams and normalized authorized-lab evidence. Phase1ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“4 reports remain historical: old authenticated gates are not relabeled PASS. Public copies redact local host metadata with [explicit original/public digests](docs/release/publication-transformations.json); the [publication audit](docs/release/publication-audit.md) explains that boundary. A sanitized reproduction archive accompanies the release.

## Known limitations

- Authenticated execution remains **NOT DEMONSTRATED**; lead metrics do not establish actual historical code execution.
- Source-stage recall is **240/252**: missing setup can preserve a candidate while losing stage attribution.
- Evaluation organizational independence is **partial**. No external audit or human analyst usability trial is claimed.
- The acceptance build's macOS/ARM64 targets were initially cross-compiled only. [Publication CI](https://github.com/trungvt1108/RunWitness/actions/runs/53144151771) subsequently passed native tests and offline CLI verification on all five targets, with matching release binary digests. This does not validate every OS/hardware configuration.
- Deleted history, expired logs, hostile plaintext, shared timestamps and nested dependencies can leave gaps. Scoped exclusion is not a universal SAFE/CLEAN verdict.
- Secret access, exfiltration, payload success and a trustworthy runner are not established by a report.

## Security, privacy and contribution

The CLI does not execute code from the investigated repository or send investigation data to an AI API or SaaS service. Offline reports load no external assets. Bundles/checkpoints can contain sensitive metadata; inspect them before sharing. [Security reporting](SECURITY.md), [privacy](docs/security/privacy.md), [production review](docs/research/final-security-review.md).

Run `go test ./...`, `go vet ./...` and `go run ./scripts/checkdocs`. Hosted CI uses standard public runners, minimal permissions and pinned Actions. [Contributing](CONTRIBUTING.md), [architecture](docs/architecture.md), [release engineering](RELEASE.md), [MIT license](LICENSE).

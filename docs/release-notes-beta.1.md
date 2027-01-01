# RunWitness v0.1.0-beta.1 — Public Beta

RunWitness is an evidence-aware Go CLI for GitHub Actions supply-chain incident triage, historical attempt reconstruction, and offline evidence verification.

Partial reruns can omit a previously affected job; preparation can coexist with a skipped main; missing logs prevent complete reconstruction. This beta turns available source observations into traceable investigation leads while retaining uncertainty, counterevidence and collection gaps.

## Supported scope

- Historical action identity and run/attempt/job reconstruction.
- HIGH_PRIORITY_REVIEW, POTENTIAL_EXPOSURE, CONFIGURATION_REFERENCE and INSUFFICIENT_EVIDENCE queues.
- Shared terminal/JSON/Markdown/static HTML reports with defined counters and evidence links.
- Offline bundle replay and verification against an independently retained manifest digest.
- Local CLI workflow: doctor, collect/scan, analyze, triage, explain, coverage, gaps, export and verify.

## Install and verify

Download the executable for your OS/architecture, SHA256SUMS and THIRD-PARTY-NOTICES.txt. Linux users can run `sha256sum --check --ignore-missing SHA256SUMS`, then `chmod +x runwitness-linux-amd64`. Windows users can compare `Get-FileHash ./runwitness-windows-amd64.exe -Algorithm SHA256` with its checksum line. Binaries are unsigned; checksums are not signatures or build attestations.

Run `runwitness doctor --offline`, then `runwitness demo --offline --output demo-case` and `runwitness triage demo-case`. Choose a new output directory. Capture the SHA-256 of demo-case/manifest.json separately and verify with `runwitness verify demo-case --strict --digest TRUSTED_SHA256`. A trusted byte reference does not authenticate the original log writer or code entry.

## Recorded evidence

| Measurement | Result |
|---|---|
| Broad synthetic investigation leads |324/324 precision and324/324 recall across384 cases |
| Resolvable historical SHA identities |288/288 |
| Run-attempt attribution |324/324 |
| Previously hosted attempts replayed |112 |
| Deterministic offline replays |1000/1000 |
| Trusted-reference integrity mutations detected |100/100 |
| Overall / analysis code coverage |88.6% /97.3% |

These are bounded experiments, not real-world prevalence estimates. [Hosted release-commit CI](https://github.com/trungvt1108/RunWitness/actions/runs/53144151771) passed native build/tests, appropriate race checks and actual offline CLI verification on Windows amd64, Linux amd64/arm64 and macOS amd64/arm64. All five native binary digests match the accepted artifacts. The Linux amd64 job also passed publication scanning, benchmark consistency, lint and govulncheck.

Source/tag commit: `a8b211186393daed71f2086b09de2adca30f0922`. The published executables reuse accepted Go1.27.5 artifacts, with CGO disabled, trimpath and buildvcs=false. The benchmark executable, native CI builds and release files have separately compared identities in RELEASE-IDENTITY.json. No fabricated signature, provenance or attestation is supplied.

## Known limitations

**Authenticated execution is NOT DEMONSTRATED.** Lead metrics do not establish actual historical code execution. Source-stage recall is240/252. Evaluation organizational independence is partial. Original authenticated-execution gates remain blocked and are not renamed PASS.

Deleted history, expired logs, hostile plaintext, shared timestamps and unsupported nested dependencies can leave gaps. Scoped exclusion is limited to supplied direct source evidence. The tool does not prove secret access, exfiltration, successful payload effects or an uncompromised runner. Native platform validation is specific to the listed hosted jobs; it does not guarantee every OS version or hardware configuration.

## Research, security and source

The sanitized research ZIP contains the published benchmark inputs, labels, closed predictions, normalized authorized-lab evidence, schemas and reports. Extract it at a checkout of this tag. Explicit original/public digest receipts describe host-metadata redactions; original private handoff ZIPs and raw download caches are excluded. Scientific labels, metrics and frozen production source pins remain unchanged. See the [publication audit](https://github.com/trungvt1108/RunWitness/blob/main/docs/release/publication-audit.md), [reproduction guide](https://github.com/trungvt1108/RunWitness/blob/main/benchmarks/product/README.md) and [final publication report](https://github.com/trungvt1108/RunWitness/blob/main/docs/PUBLIC-RELEASE-REPORT.vi.md).

Treat bundles/checkpoints as sensitive. Collection uses authorized read credentials through the environment, never command arguments. The CLI does not execute investigated repository code or send evidence to AI/SaaS. Follow [SECURITY.md](https://github.com/trungvt1108/RunWitness/blob/main/SECURITY.md). Code is MIT; runtime/dependency licenses are included in THIRD-PARTY-NOTICES.txt and the CycloneDX SBOM inventories Go/YAML.

This is a triage prerelease, not stable v0.1.0. No additional research-lab workflow was dispatched. Publication download/checksum/clean-installation results are recorded after publication in the default-branch report and a separate verification asset; the immutable tag necessarily predates those observations.

# Public beta release engineering

v0.1.0-beta.1 is a prerelease for investigation triage. The public repository is [trungvt1108/RunWitness](https://github.com/trungvt1108/RunWitness); the [release](https://github.com/trungvt1108/RunWitness/releases/tag/v0.1.0-beta.1) provides unsigned executables, SHA256SUMS, CycloneDX SBOM and a sanitized reproduction archive. Stable v0.1.0 is not authorized or prepared.

The [triage release contract](docs/research/release-contract.md) is distinct from the original research contract. Authenticated execution remains NOT DEMONSTRATED and the old authenticated gates remain blocked. Review the [publication audit](docs/release/publication-audit.md) and [publication report](docs/PUBLIC-RELEASE-REPORT.vi.md) for actual source commit, CI run and public download results.

The frozen [benchmark candidate](benchmarks/product/candidate.json) pins the original production sources and measured Windows executable. [Binary identity](docs/release/binary-identity.json) lists all acceptance digests. Published assets may reuse those verified unsigned artifacts when they match the frozen production source; commit identity is separate and no build provenance or signature is implied. Any rebuilt binary receives its actual digest and smoke results.

Build locally into a new directory:

```sh
go mod verify
go test ./...
go vet ./...
go run ./scripts/checkdocs
go run ./scripts/release dist/local-candidate
```

The script creates five CGO-disabled executables, a CycloneDX1.5 runtime/module inventory and SHA256SUMS. The SBOM is not an OS dependency inventory, signature or attestation. For repeatable asset comparisons use Go1.27.5, -trimpath and -buildvcs=false as recorded in the binary identity.

[CI](.github/workflows/ci.yml) uses standard public runners, immutable Actions, contents:read, cache:false and no persisted checkout credential or Actions artifact upload. Native build/test/smoke is separate from cross-compilation. The original acceptance validated Windows/Linux amd64 natively and cross-compiled the other targets; subsequent hosted results are stated only when actually observed.

Keep historical bundles with the measured executable or derive a new bundle from pinned normalized evidence. Public metadata redactions have explicit original/public digests; they do not change verdicts, labels, oracle or denominators. The original private handoff ZIPs are not uploaded. [Reproduction](benchmarks/product/README.md) and [installation](docs/installation.md) explain the supported paths.

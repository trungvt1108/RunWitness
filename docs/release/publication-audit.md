# Public beta publication audit

Scope: the reviewed public source tree for trungvt1108/RunWitness v0.1.0-beta.1. The original research workspace and previously accepted handoff are retained unchanged. Only reviewed source and release assets are authorized for public publication; no research-lab dispatch or other repository mutation is part of this task.

## Inventory and privacy decisions

The original source candidate comprised9264 files and154.58MiB before publication documentation/tooling. Recursive inspection included gzip and nested ZIP members, not just filenames. No GitHub token/PAT, AWS key pattern or private-key block was found. Live signed download URLs were absent. The signed-URL detector encounters only the deliberately invalid example.org signature fixture in pack_test.go, including its historical source copies; the audit explicitly classifies that one exact synthetic string.

Twelve metadata/container transformations remove observed private workstation or temporary-directory prefixes. They cover installation command records, lint-tool command paths, the Docker source mount and historical environment notes, including the two affected ZIP containers. Two additional transformation receipts document the publication-only Python integrity adapters. [Original/public SHA-256 pairs](publication-transformations.json) make every redacted metadata byte set explicit. Root scientific observations, normalized hosted evidence, labels, oracles, latent schedules, metrics, final prediction streams and all frozen production source files remain unmodified.

The public preservation checker verifies original hashes for unchanged files and explicitly pinned public-copy hashes for declared metadata derivatives. It does not claim these redacted copies equal the original bytes. Historical strict byte-archive checks may require the original local acceptance tree; current algorithmic benchmark replays use the complete published inputs. Original controls, original digest claims and failed research gates remain visible. No scores or denominators changed during publication.

## Included and excluded material

Source, tests, schemas, incident definitions, benchmark generators/labels/measurement streams, normalized harmless-lab evidence, reports and the actual silent30-second demo are included. The public-lab repository name and run/job IDs are intentional authorized provenance, not credentials. Only inert lab observations and synthetic cases are published; raw GitHub job-log download caches are excluded.

Private environment files, build caches, compiler installations, third-party source checkouts, existing dist handoff ZIPs, historical executable collections and temporary case directories are excluded from Git. The unique historical snapshots needed to understand old audit commands remain as redacted derivative research containers; they are not duplicate copies of the current binaries or release package. No source member exceeds10MiB. Large release executables and the optional one-file sanitized reproduction archive are release assets, not Git blobs.

The repository's original code uses MIT licensing. Third-party B3/B4/ABOM checkouts and binaries are excluded. Comparison adapters document their upstream pins and MIT/MIT/Apache2.0 licenses. The Go runtime/YAML dependency inventory is published in the CycloneDX SBOM; that inventory is not a provenance attestation. No copyrighted recordings or music are included.

## Excluded local artifacts

Historical links to local dist, evidence or tool-cache paths now lead here rather than pretending those private artifacts are current public downloads. [Link migration receipts](link-migrations.json) list original destinations and their explicit disposition. Old executable collections, profiling caches, compiler tools and full unredacted handoff ZIPs stay in the original workspace. They are not uploaded as beta release assets. Current executable downloads and the sanitized reproduction archive are linked from the public README/release. Historical reports retain their metric/gate text; a private original-byte audit can require the retained original workspace.

## Identity and target ownership

GitHub CLI and the connected GitHub profile both identify trungvt1108, account ID199959981. The existing local author email matches the authenticated profile and prior public commits attributed by GitHub to that account. Repository-local author configuration is used; global Git configuration is unchanged. Listing verified-email settings was unavailable under the current OAuth scope, so no claim of that settings check is made. Actual author association is checked again on the pushed commit. Commits and executables are unsigned unless separately stated.

The target repository was not found before publication. Creation is authorized explicitly. Any remote history is inspected before push; no force push or remote history replacement is permitted. Only trungvt1108/RunWitness receives source/configuration/release changes.

## CI and cost boundary

CI is configured for standard public Windows amd64, Linux amd64/arm64 and macOS Intel/ARM64 runners. It runs build, unit/integration tests, vet, appropriate race jobs, documentation checks, actual offline CLI smoke/verification, research consistency and publication scanning. Actions use verified immutable upstream commits, contents:read, no persisted checkout credentials, cache:false and no Actions artifact upload. This avoids additional cache/artifact storage allocation. Hosted results are recorded only after the jobs actually complete.

The labels and free public-runner scope are checked against [GitHub's standard runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) and [billing documentation](https://docs.github.com/en/billing/concepts/product-billing/github-actions). No larger runner, paid service or research-lab workflow is requested. The separate manual release workflow verifies a local build and does not publish or allocate Actions artifact storage.

## Release identity and verification

The frozen benchmark executable, the published executable and the Git commit are separate identities. [Binary identity](binary-identity.json) lists the acceptance artifact digests. The public tree's production-source pins match the candidate. A fresh Windows build of the reviewed public tree already matches the measured Windows SHA-256. Any hosted native build or public downloaded-artifact result is recorded as its own observation; no equality is inferred without comparing digests.

Before publication, source hygiene, local tests and documentation links must pass. After publication, download every public asset, compare SHA-256, run clean installation/demo/evidence verification, and inspect public README/GIF/release metadata. [Public release report](../PUBLIC-RELEASE-REPORT.vi.md) records actual URLs, commits, runs, hashes, results and remaining limits. Unfinished steps must not be labeled PASS.

## Observed publication outcome

Hosted release-commit CI completed successfully on all five configured native targets. The actual public prerelease and11 primary assets were downloaded without authentication, all SHA-256 values matched, and clean Windows/Linux installations with offline demo and verification passed. An additional public verification receipt was uploaded and downloaded with byte equality checked. See the publication report and receipts above. No original private handoff ZIP was uploaded; no research lab dispatch occurred. Third-party runtime/module notices are included in THIRD-PARTY-NOTICES.txt.

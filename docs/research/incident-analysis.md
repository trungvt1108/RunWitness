# Incident evidence and scope

The five [incident definitions](../../incidents/) were checked on 2026-12-30. They contain public commit identifiers and exact textual refs. No incident code, archives or leaked logs were needed. The evidence is about each **action repository**. A SHA for a scanner binary, a container image, a malicious file or the workflow head would have different semantics.

## Scope of verification

| Pack | Window in UTC | Corroborated or reported action SHAs | Refs | Advisory IDs |
| --- | --- | ---: | ---: | --- |
| [tj-actions-2025](../../incidents/tj-actions-2025.json) | Mar 14 16:00 to Mar 15 14:00, 2025, approximate | 1 | 361 | CVE-2025-30066, GHSA-mrrh-fwg8-r2c3, GHSA-mw4p-6x4p-x5m5 |
| [reviewdog-2025](../../incidents/reviewdog-2025.json) | Mar 11 18:42 to 20:31, 2025 | 1 | 1 | CVE-2025-30154, GHSA-qmg3-hpqr-gqvc |
| [trivy-2026](../../incidents/trivy-2026.json) | Mar 19 ~17:43 to Mar 20 ~05:40, 2026, combined | 75 + 7 | 75 + 7 | CVE-2026-33634, GHSA-69fq-xp46-6x23 |
| [kics-2026](../../incidents/kics-2026.json) | Mar 23 12:58 to 16:50, 2026 | 35 | 35 | No specific GHSA or CVE verified |
| [codfish-2026](../../incidents/codfish-2026.json) | Jun 24 15:39:06, 2026 onward, end unknown | 3 | 16 | No specific GHSA or CVE verified |

The `verified` category records a review of public source attribution for the listed hashes. It cannot attest a victim's runner, close gaps in those sources or certify that an IOC set is exhaustive. Refs and hashes are sets, with **no positional mapping**. Times narrow triage. Expand collection beyond these windows, particularly for cached artifacts, reruns of older workflows, direct pins or uncertain timestamps.

### tj-actions/changed-files

The [GitHub database record](https://github.com/advisories/GHSA-mrrh-fwg8-r2c3) and [maintainer advisory](https://github.com/tj-actions/changed-files/security/advisories/GHSA-mw4p-6x4p-x5m5) link the same full commit to exposure of runner data via logs. The [incident timeline](https://www.stepsecurity.io/blog/harden-runner-detection-tj-actions-changed-files-action-is-compromised) supplies an approximate onset and a takedown time. Recovery came later. The [March 14 tag snapshot](https://gist.github.com/stevebeattie/1847841fb3b1bfbf6d8449ae2fb0e8a2/3cc80e77a6267c5d0b3d0db5fc16562ab2067aa8) supplies 361 distinct tag labels paired with the advisory commit. To rebuild the ref set, read the snapshot at that revision, keep rows whose exact hash equals the advisory hash and sort distinct labels. Treat these logs as potentially sensitive even if the workflow succeeded.

### reviewdog/action-setup

The [maintainer report](https://github.com/reviewdog/reviewdog/issues/2079) and [reviewed advisory](https://github.com/advisories/GHSA-qmg3-hpqr-gqvc) identify a short-lived v1 retag. The advisory abbreviates the bad commit in prose. The [structured advisory references](https://api.github.com/advisories/GHSA-qmg3-hpqr-gqvc) give its full SHA and a separate remediation SHA. Only the former was included. A pinned wrapper still could have called a moving dependency. Investigate nested downloads in the same job and retain uncertainty about which stage ran.

### Trivy

[Aqua's advisory](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) reports 76 affected tags of trivy-action, alongside all seven setup-trivy tags. The latter's window ended around **21:44 on March 19**. Applying the combined window to that component can broaden ref-only leads. The unprefixed historical tags differ from later v-prefixed replacements. The binary and image incidents have their own windows and indicators, outside this pack.

For each repository, the distinct full SHA set in [Wiz](https://www.wiz.io/blog/trivy-compromised-teampcp-supply-chain-attack) matched the [StepSecurity scanner data](https://github.com/step-security/trivy-compromise-scanner/blob/506f4e12e2f0a2d5917c1c27adccf78813503b9b/internal/scanner/patterns.go) exactly. Each of the 75 [published short trivy-action hashes](https://phoenix.security/trivy-supply-chain-attack-team-pcp/) mapped to just one member of that component's set. Only those 75 historical tag names were kept. The advisory supplies the seven setup-trivy refs. The discrepancy between 76 reported tags and 75 corroborated rows remains open. One cannot infer an additional distinct commit from the tag count.

### Checkmarx KICS

[Checkmarx](https://checkmarx.com/blog/ongoing-security-updates/) confirms the time window and affected products. The 35 action tag and full SHA pairs came from the KICS table in [Wiz](https://www.wiz.io/blog/teampcp-attack-kics-github-action). This is a single technical enumeration, supported by the vendor on scope and timing. The [public issue](https://github.com/Checkmarx/kics-github-action/issues/152) independently documents detection. A restored ref such as v2.1.20 can describe different content across time. No AST, extension or Jenkins indicator was projected onto this component.

### codfish/semantic-release-action

[StepSecurity](https://www.stepsecurity.io/blog/supply-chain-compromise-codfish-semantic-release-action) describes the initial force-push and explicitly identifies `6b9501e…`. Its narrative and later table give different tag counts. [Aikido](https://www.aikido.dev/blog/compromised-github-action-codfish-steals-secrets) identifies `5792aba…` and `bcb6b1d…` with 16 tags across v2–v5. [Legit Labs](https://github.com/Legit-Labs/supply-chain-playbooks/blob/d01d78baadf230c9f92c4044aaaf0a7d75a1a4a5/codfish_semantic_release_action/detection.md) lists all three full commits. We kept that union of reported hashes and the 16 overlapping refs. We did not infer a chronology for individual mappings or add disputed v1 and v2.0.0 tags. The missing end time means restoration could not be dated here. A wrapper's execution is distinct from execution of each internal step.

### Rechecking

For each file compare the component, lowercase 40-digit commit identities and exact ref sets with the cited evidence, then use the CLI's incident validator. Format validation alone cannot establish that an indicator is correct. Record subsequent revisions separately. The [source register](references.md) also identifies NVD and CISA corroboration for the three CVE assignments. The unsuccessful ID searches for KICS and codfish are bounded by source coverage and date.

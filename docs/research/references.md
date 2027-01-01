# Source register

All access dates are UTC. Scope was defensive review of public information. The links identify the original sources rather than search results. A cited incident report may itself contain unsafe examples. No payload reproduction is needed to use these sources.

## Platform, research and operational context

| Source | Accessed | Use |
| --- | --- | --- |
| [Using workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs) | 2026-12-30 | A partially rerun archive can omit jobs from prior attempts. |
| [REST workflow runs](https://docs.github.com/en/rest/actions/workflow-runs) | 2026-12-30 | Attempt endpoints, redirects and filtered search limits. |
| [REST workflow jobs](https://docs.github.com/en/rest/actions/workflow-jobs) | 2026-12-30 | Latest versus all executions and attempt-specific job metadata. |
| [GitHub incident response](https://docs.github.com/en/code-security/tutorials/secure-your-organization/supply-chain-compromise) | 2026-12-30 | Scope the affected population and distinguish references from evidence of execution. |
| [Runner ActionManager](https://github.com/actions/runner/blob/55f52e57985ab40b2bce0e5747564787525abaae/src/Runner.Worker/ActionManager.cs#L1183-L1315) | 2026-12-30 | Setup message ordering, package formats and local caching. |
| [Runner StepsRunner](https://github.com/actions/runner/blob/55f52e57985ab40b2bce0e5747564787525abaae/src/Runner.Worker/StepsRunner.cs#L200-L256) | 2026-12-30 | Condition evaluation, skip and step invocation follow distinct paths. |
| [OpenSSF maintainer guidance](https://openssf.org/blog/2025/06/11/maintainers-guide-securing-ci-cd-pipelines-after-the-tj-actions-and-reviewdog-supply-chain-attacks/) | 2026-12-30 | Pinning and post-incident hardening. |
| [Benedetti et al., Automatic Security Assessment of GitHub Actions Workflows](https://arxiv.org/abs/2208.03837) | 2026-12-30 | GHAST and security assessment of workflow configuration. |
| [Fares et al., Unpacking Security Scanners for GitHub Actions Workflows](https://arxiv.org/abs/2601.14455) | 2026-12-30 | Scanner scope, evaluation and variation across strategies. |
| [Moriconi et al., GHALogs](https://2025.msrconf.org/details/msr-2025-data-and-tool-showcase-track/1/GHALogs-Large-scale-dataset-of-GitHub-Actions-runs) | 2026-12-30 | Published dataset description covering metadata and logs. |
| [Khatami et al., Beyond the YAML File](https://arxiv.org/abs/2604.17662) | 2026-12-30 | Execution records and responses to workflow failure. |
| [Hacker News discussion](https://news.ycombinator.com/item?id=43367987) | 2026-12-30 | Practitioner discussion of commit authorship and trust. |
| [Reddit r/devops thread](https://www.reddit.com/r/devops/comments/1jbzdsm/) | 2026-12-30 | Practitioner discussion of tag changes and automated SHA updates. |
| [OSV GHSA-mrrh-fwg8-r2c3](https://osv.dev/vulnerability/GHSA-mrrh-fwg8-r2c3) | 2026-12-30 | CVE mapping and mirrored tj-actions evidence. |
| [CISA KEV mirror](https://github.com/cisagov/kev-data/blob/3ae2a2e762fe13de836b27d75c0ad64d41dd0129/known_exploited_vulnerabilities.json) | 2026-12-30 | Entries and dates for CVE-2025-30066, CVE-2025-30154 and CVE-2026-33634. |
| [Aqua discussion #10462](https://github.com/aquasecurity/trivy/discussions/10462) | 2026-12-30 | Maintainer conclusion and context of multiple compromised service accounts. |
| [trivy-action issue #541](https://github.com/aquasecurity/trivy-action/issues/541) | 2026-12-30 | Original report, tag restoration and operator questions. |

## Verified incident material

| Source | Accessed | Use |
| --- | --- | --- |
| [codfish-2026 / Aikido investigation](https://www.aikido.dev/blog/compromised-github-action-codfish-steals-secrets) | 2026-12-30 | Two full compromised commits and sixteen refs. |
| [codfish-2026 / StepSecurity investigation](https://www.stepsecurity.io/blog/supply-chain-compromise-codfish-semantic-release-action) | 2026-12-30 | Onset, tag variants and the additional malicious commit. |
| [codfish-2026 / Legit Labs response guide](https://github.com/Legit-Labs/supply-chain-playbooks/blob/d01d78baadf230c9f92c4044aaaf0a7d75a1a4a5/codfish_semantic_release_action/detection.md) | 2026-12-30 | Cross-check all three full commit IDs. |
| [kics-2026 / Checkmarx vendor update](https://checkmarx.com/blog/ongoing-security-updates/) | 2026-12-30 | March event window and affected products. |
| [kics-2026 / Wiz KICS report](https://www.wiz.io/blog/teampcp-attack-kics-github-action) | 2026-12-30 | Tag and full SHA table. |
| [kics-2026 / KICS issue #152](https://github.com/Checkmarx/kics-github-action/issues/152) | 2026-12-30 | Initial public warning. |
| [reviewdog-2025 / GitHub global advisory](https://github.com/advisories/GHSA-qmg3-hpqr-gqvc) | 2026-12-30 | Tag and period. |
| [reviewdog-2025 / GitHub structured advisory](https://api.github.com/advisories/GHSA-qmg3-hpqr-gqvc) | 2026-12-30 | Full SHA of compromised and remediation commits. |
| [reviewdog-2025 / Maintainer issue #2079](https://github.com/reviewdog/reviewdog/issues/2079) | 2026-12-30 | Transitive scope and response. |
| [tj-actions-2025 / GitHub global advisory](https://github.com/advisories/GHSA-mrrh-fwg8-r2c3) | 2026-12-30 | CVE, reported SHA and date range. |
| [tj-actions-2025 / Maintainer security advisory](https://github.com/tj-actions/changed-files/security/advisories/GHSA-mw4p-6x4p-x5m5) | 2026-12-30 | Project advisory ID and matching commit. |
| [tj-actions-2025 / StepSecurity timeline](https://www.stepsecurity.io/blog/harden-runner-detection-tj-actions-changed-files-action-is-compromised) | 2026-12-30 | Approximate start and repository removal. |
| [tj-actions-2025 / Steve Beattie snapshot](https://gist.github.com/stevebeattie/1847841fb3b1bfbf6d8449ae2fb0e8a2/3cc80e77a6267c5d0b3d0db5fc16562ab2067aa8) | 2026-12-30 | Historical tag labels for that commit. |
| [trivy-2026 / Aqua GHSA](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) | 2026-12-30 | Product-specific UTC windows, counts and restoration. |
| [trivy-2026 / Wiz analysis](https://www.wiz.io/blog/trivy-compromised-teampcp-supply-chain-attack) | 2026-12-30 | Two lists of full action commit hashes. |
| [trivy-2026 / StepSecurity data](https://github.com/step-security/trivy-compromise-scanner/blob/506f4e12e2f0a2d5917c1c27adccf78813503b9b/internal/scanner/patterns.go) | 2026-12-30 | Separate comparison of action commit lists. |
| [trivy-2026 / Phoenix Security table](https://phoenix.security/trivy-supply-chain-attack-team-pcp/) | 2026-12-30 | Tag to abbreviated SHA mappings. |

## Registry checks

| Source | Accessed | Use |
| --- | --- | --- |
| [NVD CVE-2025-30066](https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2025-30066) | 2026-12-30 | CVE description and CISA addition date. |
| [NVD CVE-2025-30154](https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2025-30154) | 2026-12-30 | CVE description and CISA addition date. |
| [NVD CVE-2026-33634](https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2026-33634) | 2026-12-30 | CVE description and CISA addition date. |
| [KICS advisory lookup](https://api.github.com/advisories?ecosystem=actions&affects=checkmarx/kics-github-action) | 2026-12-30 | No relevant incident ID verified in this query. |
| [codfish advisory lookup](https://api.github.com/advisories?ecosystem=actions&affects=codfish/semantic-release-action) | 2026-12-30 | No relevant incident ID verified in this query. |

CISA's direct feed was unavailable during the check. Its official GitHub mirror and the NVD JSON API agreed on the addition dates for the three CVEs, respectively March 18 and 24, 2025 and March 26, 2026. These dates concern catalog publication. Use the [incident table](incident-analysis.md) for exposure windows.

## Source snapshots

| Source | Accessed | Use |
| --- | --- | --- |
| [github/audit-actions-workflow-runs](https://github.com/github/audit-actions-workflow-runs/tree/6b5471d62ed9b3a752d33270ded4c16522ecedb5) | 2026-12-30 | Archive parsing, repository and audit-log scans. |
| [step-security/trivy-compromise-scanner](https://github.com/step-security/trivy-compromise-scanner/tree/506f4e12e2f0a2d5917c1c27adccf78813503b9b) | 2026-12-30 | Historical Trivy matching. |
| [step-security/api-use-cases](https://github.com/step-security/api-use-cases/tree/af498d888f59a1b17e50487b39934f69402edeb1) | 2026-12-30 | External inventory, service-side IOC workflow. |
| [JulietSecurity/abom](https://github.com/JulietSecurity/abom/tree/6dd6c79f0ec7a63165bd92608fd02ba5f31541d6) | 2026-12-30 | Action inventories and advisory matching. |
| [Legit-Labs/supply-chain-playbooks](https://github.com/Legit-Labs/supply-chain-playbooks/tree/d01d78baadf230c9f92c4044aaaf0a7d75a1a4a5) | 2026-12-30 | Incident-specific triage. |
| [actions/runner](https://github.com/actions/runner/tree/55f52e57985ab40b2bce0e5747564787525abaae) | 2026-12-30 | Action preparation and conditional execution. |
| [navikt/actologger](https://github.com/navikt/actologger/tree/822c370c3a5ce5d45879da489b0a33d692ab35a2) | 2026-12-30 | Multiple incident definitions, state, run-log errors. |
| [Script-Nomad/trivy-auditor](https://github.com/Script-Nomad/trivy-auditor/tree/75a50ce130d90b6f659fcce9e240abebf078ed2a) | 2026-12-30 | Workflow and release triage. |
| [zuhairhalawa/pinhole](https://github.com/zuhairhalawa/pinhole/tree/bd543ed93cba02697ffadef2d914139bd32c3f5b) | 2026-12-30 | Snapshot dependency graph. |

See the [comparison](competitor-analysis.md) for path-level citations, licensing, measured inputs and outputs, and the boundary of each inspection.

# Production security review

Review scope: beta.1 Go CLI, collector, parser, normalized model, lead/forensic policy, bundle verifier and terminal/Markdown/HTML rendering. This is an engineering review with regression and fuzz tests, not a third-party penetration-test certificate.

| Surface | Checked behavior and evidence |
|---|---|
| Untrusted logs and forged metadata | Imported plaintext never upgrades to authenticated entry. Timed joins retain attribution gaps, conflicting revisions retain counterevidence, shared-clock leads lose invented step attribution. Analysis Phase4 and product boundary tests cover these contracts. |
| Malformed and oversized data | Strict JSON rejects duplicate keys, unknown fields, invalid UTF-8, trailing data and excess depth. Model validation bounds inventory, events, children, timestamps and identifiers. YAML, line, job-log and API body limits remain enforced. |
| Archives and symlinks | In-memory ZIP inspection rejects traversal, absolute paths, unsafe members, symlinks, excess entries/expansion, malformed contents and CRC corruption. Investigated archives are not extracted or executed. |
| Local file substitution | model.Read checks regular-file identity against the opened handle, then checks size, mtime and bytes read. Nonregular and symlink inputs fail. This narrows ordinary races; it does not provide an atomic snapshot against a privileged writer that can preserve metadata. Use a controlled directory. |
| Output injection | Terminal summaries strip nonprintable characters. HTML uses contextual escaping and a no-network CSP. Markdown embeds attacker-controlled values as indented JSON/data. Rendering does not activate Action code. |
| Redirects and credentials | Fixed GitHub API origin; HTTPS allowlist for log redirect destinations; credentials and Referer do not propagate to storage. Retry, throttling, budget, cancellation and failed collection remain recorded. Synthetic token tests do not use real secrets. |
| Bundle substitution | Strict fixed-member verification, external manifest digest, independent reference consistency and deterministic report regeneration cover evidence, findings, leads, counters and renderings. A coherent replacement without a separately trusted digest remains unverifiable. |
| Collection and privacy | Only collect/scan access GitHub. No investigated code is executed, and no investigation data is sent to an AI API, SaaS backend or third-party scanner. Tool comparisons use inert local fixtures. Bundles and checkpoints still contain sensitive metadata. |

Hardening added opened-file identity and stable-read checks plus malformed inventory/window/child/event, archive CRC and collector cancellation cases. Shared-clock lead attribution was corrected using validation data before final freeze. The first quality pass found one unused test assignment; it was removed, and the complete final quality run passed.

Evidence: [model security tests](../../internal/model/product_security_test.go), [collector security tests](../../internal/collector/product_security_test.go), [analysis boundaries](../../internal/analysis/product_boundaries_test.go), [plaintext policy tests](../../internal/analysis/phase4_review_test.go), [bundle verifier](../../internal/bundle/bundle.go), [rendering](../../internal/reporting/report.go), [Windows quality logs](../../benchmarks/product/quality-windows-final/checks.json), [Linux runtime](../../benchmarks/product/linux.json), and [installation/schema check](../../benchmarks/product/install-windows.json).

go test, race, vet, golangci-lint, govulncheck and four fuzz targets passed. Fuzz campaigns ran five seconds per target with two workers; they are bounded checks, not exhaustive proofs. govulncheck reported no known vulnerabilities at the recorded run. The full report distinguishes authenticity from integrity; trusted hashes authenticate the received bytes relative to an external reference, not the original writer or process execution.

No unresolved critical correctness defect is known within the registered triage scope. Residual risks include hostile source fabrication, resource pressure within permitted bounds, incomplete historic retention, unsupported nested dependencies, local privileged writers and untested native ARM/macOS runtime. A source-reported exposure can justify investigation without proving compromise.

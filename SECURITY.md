# Security reporting and evidence boundaries

The beta.1 candidate supports incident triage. Imported plaintext and GitHub log/step observations remain source reports. They cannot authenticate Action code entry, secret access or compromise. Read the [production review](docs/research/final-security-review.md), [scope](docs/product-scope.md), and [trust model](docs/security/threat-model.md).

Use an existing private maintainer channel or private vulnerability reporting if the repository owner enables it. No public reporting inbox is configured in this workspace. Provide the tool and Go version, OS, expected behavior, a minimal inert fixture and observed exit code. Keep credentials, private logs and full case bundles out of public issues.

Run as an unprivileged user in a controlled private directory. Use read-only repository credentials through the environment. The collector parses evidence without executing code from the investigated repository. Offline commands do not contact GitHub or an AI/SaaS service. Bundles and checkpoints may still contain sensitive metadata.

Retain the SHA-256 of manifest.json independently before a transfer. Strict verification checks fixed members, normalized evidence, findings, leads, references, counts and report renderings. A correct digest establishes consistency with a trusted byte reference; it does not authenticate the original log writer or completeness of historical retention.

Missing attempts, unavailable logs, conflicting revisions, ambiguous labels/timestamps and unsupported nested dependencies keep their explicit gaps. No queue priority means SAFE or CLEAN. Default authenticated execution performance is NOT DEMONSTRATED. Native Windows/Linux amd64 were tested; ARM64 and macOS remain cross-compile-only. See [release preparation](RELEASE.md) for exact scope and [privacy](docs/security/privacy.md) for retention considerations.

The separate harmless lab requires explicit authorization for dispatch. No additional workflow dispatch is part of this productization task. [Earlier security guidance](docs/research/SECURITY-before-product.txt) is retained as history.

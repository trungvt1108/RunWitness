# Acceptance ledger

| Item | Status | Boundary and reference |
| --- | --- | --- |
| Research gap | PASS | [Sampled open-source implementations and scope](../research/research-gap.md) |
| Competitor analysis | PARTIAL | [Pinned matcher tests](../research/competitor-analysis.md), full B3/B4 CLI NOT RUN |
| CLI, developer experience | PASS | [Independent smoke review](../research/dx-review.md) |
| 60-second offline demo | PASS | [Recording](../media/demo.cast) |
| GitHub collection | PARTIAL | [Local HTTP contract and retries](checks/collector.txt), remote behavior unmeasured |
| Attempts | PASS | All 25 explicit holes in [1,000 scenarios](../../benchmarks/release/summary.md) |
| Setup and execution | PASS | [Decision counterexamples](../../internal/analysis/analysis_test.go) and [observable attribution](../../benchmarks/release/metrics.json) |
| Missing evidence | PASS | 300/300 in the measured corpus |
| Coverage population | PARTIAL | [Unknown totals](../coverage-semantics.md), 311 conservative cancellation scope deviations |
| Findings and links | PASS | [Producer and separate link checks](../../internal/bundle/bundle.go) |
| Incident definitions | PARTIAL | [Five packs with documented uncertainties](../research/incident-analysis.md) |
| Replay | PASS | [Reference ledger](checks/ledger.txt), all valid imports deterministic here |
| Tampering | PASS | [Integrity controls](../../internal/bundle/bundle_test.go) |
| Synthetic evaluation | PASS | [Scope and locked inputs](../benchmark-reproduction.md) |
| Live GitHub Actions lab | NOT RUN | [Gated harness](../../lab/README.md). No approved disposable repository or execution budget |
| Proxy comparisons and ablation | PASS | [Experiment tables](../../benchmarks/release/summary.md) |
| Independent validation | PASS | [Four scoped reviews](../research/independent-review.md) |
| Performance | PARTIAL | [Offline batches](../performance.md) through 100k jobs, no real API wait measurements |
| Windows amd64 | PASS | [Tests](checks/windows.txt) |
| Linux amd64 | PASS | [Tests with race detection](checks/linux.txt) |
| Static analysis | PASS | [Local quality checks](validation.md) |
| Documentation | PASS | File links, quickstarts, CLI fixtures and known limitations reviewed locally |
| CLI examples | PARTIAL | [Offline commands](../research/dx-review.md) exercised, remote scan and live lab NOT RUN |
| Release preparation | PASS | Five unsigned builds, SHA-256 catalog and dependency inventory. [Build procedure](../../RELEASE.md) |
| Hosted CI, signing and publication | NOT RUN | Local-only preparation. No hosted CI status or release tag |
| Limitations | PASS | [Explicit scope](../limitations.md) |
| Reported measurements | PASS | [Raw ledger checks](checks/ledger.txt) and [scaling transcript](../../benchmarks/perf/windows.txt) |
| Credentials | PARTIAL | No real credential included in the reviewed synthetic inputs. [Privacy](../security/privacy.md) describes residual labels. Pattern checks cannot prove absence. |
| Security disclosure | PASS | [Review findings](../research/implementation-review.md), [trust boundaries](../security/trust-boundaries.md) and [security policy](../../SECURITY.md) |

The engineering candidate is suitable for an offline evaluation. Operational acceptance remains conditional on live tests, independent corroboration of attribution and review of private data handling.

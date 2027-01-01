# Final comparison on explicit investigation tasks

Actual upstream CLIs were executed against the retained inert loopback fixtures. RunWitness consumed the same literal root-log bytes with an explicit synthetic metadata projection. ABOM scanned local workflow files with both network and advisory fetching disabled. No malicious code ran and no workflow was dispatched.

| Tool and immutable checkout | License | Measured task |
|---|---|---|
| [GitHub audit-actions-workflow-runs](https://github.com/github/audit-actions-workflow-runs/tree/6b5471d62ed9b3a752d33270ded4c16522ecedb5) | MIT | Enumerate run logs and report selected historical download SHAs/immutable package metadata |
| [StepSecurity trivy-compromise-scanner](https://github.com/step-security/trivy-compromise-scanner/tree/506f4e12e2f0a2d5917c1c27adccf78813503b9b) | MIT | Scan run archives for Trivy incident indicators |
| [JulietSecurity ABOM](https://github.com/JulietSecurity/abom/tree/6dd6c79f0ec7a63165bd92608fd02ba5f31541d6) | Apache2.0 | Inventory three local workflow uses: two SHA pins and one mutable ref; --no-network --offline |
| RunWitness beta.1 | MIT | Produce source-relative candidate queue, attribution limits, gaps and verifiable offline report |

Sources, adapter and traces are in the [comparison record](../../benchmarks/product/comparison.json), [memory/projection samples](../../benchmarks/product/tool-measurements.json), [reproducer](../../benchmarks/product/compare.py), [measurement script](../../benchmarks/product/measure_tools.py), and original [paired harness](../../benchmarks/phase2/competitors/run.py). The upstream source checkout and dependencies must be provisioned at the exact pins to repeat those tools. The B3 Node transport shim and B4 Go overlay restrict requests to loopback without changing matchers. This is fixture acquisition, not live GitHub API performance.

| Task | Observation |
|---|---|
| Historical SHA retrieval | B3 returned8 records across7 run IDs; B4 returned15 matches across7 run IDs on12 archive cases. Both found the download-only example. B3 handled immutable package metadata; B4 matched review/prose patterns absent from B3's selected output. These are native matches, not runtime findings. |
| Pagination | On101 runs, this B3 pin fetched100 and missed the target on the second page (301 HTTP transactions). B4 fetched101 and reported run201 (206 transactions). Only this pin/fixture behavior is established. |
| Run and attempt coverage | B3/B4 were fed run-level archive endpoints, so those outputs do not supply a separately reconciled full-attempt inventory. RunWitness's registered offline/hosted replay retains attempts, job precedes-attempt gaps and missing attempts. This row is not a live head-to-head collection benchmark. |
| Partial reruns | The paired latest-attempt example supplies no older affected log. RunWitness also cannot invent it; it records missing attempt1. Its separately retained112-attempt evidence demonstrates use of available historical data. |
| Preparation and lead usefulness | RunWitness's12 projected cases retain10 broad candidate records with distinct reported-stage, preparation-only and configuration priorities. The different-SHA case yields no lead; the missing log still has a configuration candidate and gaps. A lead is not a verdict of compromise. |
| Evidence traceability and insufficiency | RunWitness carries source digests, attempt/job/step references, counterevidence, missing channels and an external manifest anchor. B3/B4 retain native run/match output and missing-log warnings; this harness does not infer a complete forensic evidence ledger from those warnings. |
| Dependency inventory | Offline ABOM returns the workflow and all three configured action references, with no run/attempt history. Its transitive online resolution and advisories were deliberately disabled and are not graded as missing features. |
| Offline verification | RunWitness replays normalized evidence, recomputes reports and verifies members against a separately retained digest. Comparable sealed bundle replay was not demonstrated by the measured B3/B4/ABOM commands. |
| Installation and usability | B3 uses Node plus installed dependencies, B4 and ABOM were built with Go, and RunWitness ships a self-contained CLI. Actual CLI help and successful commands were inspected. No comparative human usability trial was performed. |
| Runtime authentication | Not scored: none of these supplied inputs contains independent authenticated process-entry evidence. |

Performance uses Windows process wall time and peak working set, excluding upstream builds. There is no fair single speed ranking across these different tasks.

| Task | Wall time | Peak working set |
|---|---|---|
| B3,12 loopback runs,3 additional samples | median2827.05ms | max62.34MiB |
| B4,12 loopback runs,3 additional samples | median48.06ms | max15.05MiB |
| RunWitness,12 separate offline imports and full report creation | sum387.01ms | max11.48MiB per process |
| RunWitness,101 separate offline projected imports | sum3273.86ms | max11.29MiB per process |
| ABOM,one local three-use workflow,3 samples | median25.41ms | max9.37MiB |

RunWitness numbers exclude acquisition and list verification time separately in raw records. B3/B4 include loopback HTTP and native scan output. The final384-case isolated RunWitness trial had median56.50ms and nearest-rank p95 about73.07ms per import under four concurrent workers; this includes process startup, normalization, analysis and report writing, not GitHub collection. Shared host load and tiny synthetic workloads limit inference.

Incident response also requires action outside a scanner. Public guidance recommends reviewing affected workflow use, preserving/restricting exposed logs, revoking or rotating potentially exposed credentials, and correcting unsafe Action references. RunWitness supports the evidence and prioritization step; it does not rotate credentials, determine all reachable secrets or replace an incident commander. See [NHS England's incident guidance](https://digital.nhs.uk/cyber-alerts/2025/cc-4632), [Semgrep's response guidance](https://semgrep.dev/blog/2025/popular-github-action-tj-actionschanged-files-is-compromised/), and [GitHub's security hardening guidance](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions).

The contribution demonstrated here is the integration of historical attribution, conservative source-report handling, an explicit investigation queue and reproducible offline evidence. It is not a world-first claim or a proof of superior detection on real incidents.

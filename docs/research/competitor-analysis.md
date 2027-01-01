# Comparative review

Reviewed 2026-12-30. These are distinct tasks. A tool that inventories dependency references or finds indicators in logs need not classify execution. We did not score unsupported tasks as detection errors. “Unverified” means the inspected paths did not establish that property. It is not a claim about other versions, integrations or private services.

## Versions and licensing

| Name | Source snapshot | Commit | Author date | Repository license |
| --- | --- | --- | --- | --- |
| B3 | [github/audit-actions-workflow-runs](https://github.com/github/audit-actions-workflow-runs/tree/6b5471d62ed9b3a752d33270ded4c16522ecedb5) | `6b5471d62ed9b3a752d33270ded4c16522ecedb5` | 2026-11-18 | MIT |
| B4 | [step-security/trivy-compromise-scanner](https://github.com/step-security/trivy-compromise-scanner/tree/506f4e12e2f0a2d5917c1c27adccf78813503b9b) | `506f4e12e2f0a2d5917c1c27adccf78813503b9b` | 2026-03-20 | MIT |
| StepSecurity API | [step-security/api-use-cases](https://github.com/step-security/api-use-cases/tree/af498d888f59a1b17e50487b39934f69402edeb1) | `af498d888f59a1b17e50487b39934f69402edeb1` | 2026-12-09 | Apache-2.0 |
| ABOM | [JulietSecurity/abom](https://github.com/JulietSecurity/abom/tree/6dd6c79f0ec7a63165bd92608fd02ba5f31541d6) | `6dd6c79f0ec7a63165bd92608fd02ba5f31541d6` | 2026-04-24 | Apache-2.0 |
| Playbooks | [Legit-Labs/supply-chain-playbooks](https://github.com/Legit-Labs/supply-chain-playbooks/tree/d01d78baadf230c9f92c4044aaaf0a7d75a1a4a5) | `d01d78baadf230c9f92c4044aaaf0a7d75a1a4a5` | 2026-12-28 | Undetermined |
| Runner | [actions/runner](https://github.com/actions/runner/tree/55f52e57985ab40b2bce0e5747564787525abaae) | `55f52e57985ab40b2bce0e5747564787525abaae` | 2026-12-16 | MIT |
| Actologger | [navikt/actologger](https://github.com/navikt/actologger/tree/822c370c3a5ce5d45879da489b0a33d692ab35a2) | `822c370c3a5ce5d45879da489b0a33d692ab35a2` | 2026-05-19 | MIT |
| Trivy auditor | [Script-Nomad/trivy-auditor](https://github.com/Script-Nomad/trivy-auditor/tree/75a50ce130d90b6f659fcce9e240abebf078ed2a) | `75a50ce130d90b6f659fcce9e240abebf078ed2a` | 2026-03-20 | MIT |
| Pinhole | [zuhairhalawa/pinhole](https://github.com/zuhairhalawa/pinhole/tree/bd543ed93cba02697ffadef2d914139bd32c3f5b) | `bd543ed93cba02697ffadef2d914139bd32c3f5b` | 2026-12-20 | MIT |

Licenses are the repository metadata at inspection. No license was confirmed for the sampled playbooks. The runner is a primary evidence source. We did not install the runner or republish any scanner code.

## Measured comparison

**Scope.** We executed the actual B3 and B4 matcher functions on five local strings on Windows amd64, Node v26.13.0 and Go 1.27.4. These strings contain public text indicators and synthetic timestamps. The immutable example deliberately uses a fictitious package digest and tests parser format only. No action code or service credentials were involved.

B3 used [searchForActionsLines and matchActionsToAuditTargets](https://github.com/github/audit-actions-workflow-runs/blob/6b5471d62ed9b3a752d33270ded4c16522ecedb5/audit_workflow_runs_utils.js) with an exact repository and SHA filter. B4 used [MatchPatterns](https://github.com/step-security/trivy-compromise-scanner/blob/506f4e12e2f0a2d5917c1c27adccf78813503b9b/internal/scanner/scanner.go#L147-L166) with its original [CompiledPatterns](https://github.com/step-security/trivy-compromise-scanner/blob/506f4e12e2f0a2d5917c1c27adccf78813503b9b/internal/scanner/patterns.go) data. Counts are per input. We did not send the general-purpose synthetic lab SHA to an incident-specific scanner.

| Input | B3 rows | B3 after filter | B4 pattern hits |
| --- | ---: | ---: | ---: |
| Download marker plus matching Run group | 1 | 1 | 1 |
| Same marker without a group | 1 | 1 | 1 |
| Ordinary text mentioning owner/action@SHA | 0 | 0 | 1 |
| Same tag with a different synthetic SHA | 1 | 0 | 0 |
| Immutable package group and source SHA | 1 | 1 | 0 |

The first two probes demonstrate identical matcher responses even though the second contains less information. The third demonstrates a broader text-matching scope in B4. The fifth tests an additional log format understood by B3. No execution labels can be assigned from these snippets. The B3 archive selector and B4 retrieval layer were bypassed, so no end-to-end performance or accuracy ranking is supported.

**Full B3 and B4 live CLI runs — NOT RUN.** Neither inspected command exposes equivalent local text input. No authorized incident history or credential was supplied to the comparison. A local function probe exercises actual upstream code, with a deliberately narrower scope. No run attempts, time filters, authenticated requests or network failures were simulated in the measurement.

## Source-code inspection

The following observations refer to the commits above. They distinguish run history from attempt enumeration and reproducible parsing from independent integrity verification.

| Path | Data and architecture | Reruns and attribution | Coverage, failures and expiration | Offline use and reproducibility |
| --- | --- | --- | --- | --- |
| B3, [Node collector](https://github.com/github/audit-actions-workflow-runs/blob/6b5471d62ed9b3a752d33270ded4c16522ecedb5/audit_workflow_runs.js#L159-L233) | Repository workflow lists or organization/enterprise audit entries lead to run archive URLs. [Helpers](https://github.com/github/audit-actions-workflow-runs/blob/6b5471d62ed9b3a752d33270ded4c16522ecedb5/audit_workflow_runs_utils.js#L61-L175) parse setup files, with a top-level alternative. | Inspected loop uses run log URLs. No loop over attempt numbers there. Captures download identity, including immutable package data. The matcher does not require a step outcome. | [404 diagnostic](https://github.com/github/audit-actions-workflow-runs/blob/6b5471d62ed9b3a752d33270ded4c16522ecedb5/audit_workflow_runs.js#L42-L85) mentions multiple causes. No expired-versus-missing decision verified. | The helper replayed below. Exported CSV and JSON lines need source archives for an independent new extraction. Full offline verifier unverified. |
| B4, [Go collector](https://github.com/step-security/trivy-compromise-scanner/blob/506f4e12e2f0a2d5917c1c27adccf78813503b9b/internal/github/runs.go) | Windowed repository runs feed [worker goroutines](https://github.com/step-security/trivy-compromise-scanner/blob/506f4e12e2f0a2d5917c1c27adccf78813503b9b/internal/scanner/scanner.go#L247-L409) and fixed Trivy patterns. | Run archive request keyed by run ID. A line hit suffices. Per-attempt traversal and step attribution were not observed on this path. | [Log client](https://github.com/step-security/trivy-compromise-scanner/blob/506f4e12e2f0a2d5917c1c27adccf78813503b9b/internal/github/logs.go#L25-L75) warns and returns no files on 404. Listing and run errors can be warned separately. Expiry is not established by a 404. | Local matching reproduced below. A future scan depends on server retention. Independent report verification unverified. |
| StepSecurity [IOC matcher](https://github.com/step-security/api-use-cases/blob/af498d888f59a1b17e50487b39934f69402edeb1/scripts/match_action_iocs.sh#L179-L236) | Shell and jq join a CSV to service-side run, job and action information. | Exports run attempt and an action timestamp. The script alone cannot establish the service's historical enumeration or execution criteria. | The inspected detail helper exits on non-200. A [separate script](https://github.com/step-security/api-use-cases/blob/af498d888f59a1b17e50487b39934f69402edeb1/scripts/detect_deleted_workflow_runs.sh#L294-L455) checks access before comparing external inventory to GitHub and distinguishes some errors. This addresses disappeared runs. Exact log expiry handling unverified. | CSV and JSON exports persist. Service queries require external access. Independent offline verification unverified. |
| ABOM [resolver](https://github.com/JulietSecurity/abom/blob/6dd6c79f0ec7a63165bd92608fd02ba5f31541d6/pkg/resolver/resolver.go) and [advisories](https://github.com/JulietSecurity/abom/blob/6dd6c79f0ec7a63165bd92608fd02ba5f31541d6/pkg/advisory/advisory.go) | Go dependency inventory and advisory comparison, including nested references and advisory windows. | [Optional current ref resolution](https://github.com/JulietSecurity/abom/blob/6dd6c79f0ec7a63165bd92608fd02ba5f31541d6/pkg/resolver/resolve_refs.go#L87-L150) and historical revision inputs answer configuration questions. These inputs alone cannot identify run attempts or actual steps. | Unresolved refs can produce warnings. A missing job archive is outside this input model. | Local definitions and retained configuration support reanalysis. Freeze remote dependencies, advisory data and time-sensitive resolution. Historical report verifier unverified. |
| Legit Labs [codfish playbook](https://github.com/Legit-Labs/supply-chain-playbooks/blob/d01d78baadf230c9f92c4044aaaf0a7d75a1a4a5/codfish_semantic_release_action/detection.md#L93-L165) | Analyst-operated YAML, commit and run-log searches plus additional evidence sources. | Uses historical indicators in downloaded logs. Differentiates reference and execution during triage. Exhaustive attempt traversal and automatic step joins unverified. | Manual review is required to distinguish inaccessible evidence from no matches. Automated expiry inventory unverified. | Retained logs permit a second search. The scope, command versions and analyst judgment must be recorded separately. Independent bundle verifier unverified. |
| Actologger [Go scanner](https://github.com/navikt/actologger/blob/822c370c3a5ce5d45879da489b0a33d692ab35a2/internal/scanner/scanner.go#L480-L603) | Repository and run state, concurrent collection and [incident detectors](https://github.com/navikt/actologger/blob/822c370c3a5ce5d45879da489b0a33d692ab35a2/internal/detector/detector.go#L130-L177) with suppression rules. | [Run-level request](https://github.com/navikt/actologger/blob/822c370c3a5ce5d45879da489b0a33d692ab35a2/internal/github/client.go#L226-L247) retrieves by run ID. Line matches are evaluated against a detector rule. Attempt loops and step joins unverified. | Failed requests can be persisted in state. A log URL 404 returns nil files and nil error, so this path cannot distinguish an expired archive. | Logs can be saved and the matcher takes extracted files. A fresh query may differ. Independent evidence or report verifier unverified. |
| [Trivy auditor](https://github.com/Script-Nomad/trivy-auditor/blob/75a50ce130d90b6f659fcce9e240abebf078ed2a/trivy-audit-scan.sh#L81-L239) | Bash and GitHub CLI search current workflow content, then inspect commit search results, releases and selected recent runs. | Useful for potential downstream release exposure. Current matches gate deeper checks. The recent run list is bounded and filtered by name. No historical execution claim from YAML. | Repository and run-list limits are explicit in code. Detailed log availability and expiration unverified. | Results depend on current repository state. No reproducible replay from exports or separate evidence verification established. |
| Pinhole [collector](https://github.com/zuhairhalawa/pinhole/blob/bd543ed93cba02697ffadef2d914139bd32c3f5b/pinhole/collect.py) and [queries](https://github.com/zuhairhalawa/pinhole/blob/bd543ed93cba02697ffadef2d914139bd32c3f5b/pinhole/queries.py) | Workflow/action parsing and graph queries over snapshots, following moving dependencies. | A snapshot commit provides historical configuration context. Reruns and step outcomes fall outside the inspected graph query. | Incompleteness of a dependency path differs from a missing job log. Expired job log handling is inapplicable to static inputs. | The repository includes dated snapshots for offline analysis. Integrity and replay of victim run evidence unverified. |

## Documentation-only comparison

| Source | What this establishes | Unmeasured boundary |
| --- | --- | --- |
| [B3 README](https://github.com/github/audit-actions-workflow-runs/blob/6b5471d62ed9b3a752d33270ded4c16522ecedb5/README.md) | Documents an unofficial tool and CSV and line-delimited output. | No assertion of GitHub support or validation of enterprise audit history. |
| [Actologger README](https://github.com/navikt/actologger/blob/822c370c3a5ce5d45879da489b0a33d692ab35a2/README.md) | Documents Trivy and Mini Shai-Hulud detectors and selectable repository or organization scope. | Live retention, restart correctness and event semantics were not tested. |
| [Pinhole README](https://github.com/zuhairhalawa/pinhole/blob/bd543ed93cba02697ffadef2d914139bd32c3f5b/README.md) | Describes transitive paths through actions and job images. | No independent measurement of its indexed population or completeness. |

## Reproduce the measured probes

In two separate, disposable checkouts at the exact B3 and B4 commits above, save the following **same** UTF-8 file as `inputs.json` at each root. Review the pinned upstream code before running it. No credentials or repository access are needed during matching. Fetching source or uncached build dependencies requires network access.

```json
[
  "2026-03-19T19:00:00.0000000Z Download action repository 'aquasecurity/trivy-action@0.34.2' (SHA:ddb9da4475c1cef7d5389062bdfdfbdbd1394648)\n2026-03-19T19:00:00.0000000Z ##[group]Run aquasecurity/trivy-action@0.34.2",
  "2026-03-19T19:00:00.0000000Z Download action repository 'aquasecurity/trivy-action@0.34.2' (SHA:ddb9da4475c1cef7d5389062bdfdfbdbd1394648)",
  "2026-03-19T19:00:00.0000000Z Review aquasecurity/trivy-action@ddb9da4475c1cef7d5389062bdfdfbdbd1394648",
  "2026-03-19T19:00:00.0000000Z Download action repository 'aquasecurity/trivy-action@0.34.2' (SHA:1111111111111111111111111111111111111111)",
  "2026-03-19T19:00:00.0000000Z ##[group]Download immutable action package 'aquasecurity/trivy-action@0.34.2'\n2026-03-19T19:00:00.0000000Z Version: 0.34.2\n2026-03-19T19:00:00.0000000Z Digest: sha256:1111111111111111111111111111111111111111111111111111111111111111\n2026-03-19T19:00:00.0000000Z Source commit SHA: ddb9da4475c1cef7d5389062bdfdfbdbd1394648\n2026-03-19T19:00:00.0000000Z ##[endgroup]"
]
```

At the B3 root save `probe.mjs`. Run `node probe.mjs` with the original package metadata and helper. The two output columns are extracted and filtered counts.

```js
import { readFileSync } from "node:fs";
import { searchForActionsLines, matchActionsToAuditTargets } from "./audit_workflow_runs_utils.js";
const target = {aquasecurity: {"trivy-action": {"": ["ddb9da4475c1cef7d5389062bdfdfbdbd1394648"]}}};
for (const log of JSON.parse(readFileSync("inputs.json", "utf8"))) {
  const rows = searchForActionsLines(log);
  console.log(rows.length, rows.filter(([name,,sha]) => matchActionsToAuditTargets({name, sha}, target)).length);
}
```

At the B4 root save `probe.go`. Run `go build -mod=readonly -o probe.exe probe.go` then `.\probe.exe` on Windows. The single number per input is the native matcher hit count. Building just this file imports the pinned internal packages without starting the scanner CLI.

```go
package main
import (
    "encoding/json"
    "fmt"
    "os"
    g "github.com/step-security/trivy-compromise-scanner/internal/github"
    s "github.com/step-security/trivy-compromise-scanner/internal/scanner"
)
func main() {
    data, err := os.ReadFile("inputs.json")
    if err != nil { panic(err) }
    var cases []string
    if err = json.Unmarshal(data, &cases); err != nil { panic(err) }
    patterns := s.CompiledPatterns()
    for _, line := range cases {
        fmt.Println(len(s.MatchPatterns(patterns, []g.LogFile{{Name:"1_Set up job.txt", Content:line}})))
    }
}
```

Raw stdout from the local rerun, B3 first and B4 second, follows.

```text
1 1
1 1
0 0
1 0
1 1
1
1
1
0
0
```

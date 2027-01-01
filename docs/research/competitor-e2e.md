# Comparing incident response CLIs

[Raw transcript](../../benchmarks/phase2/competitors/transcript.json) · [paired CLI replay](../../benchmarks/phase2/competitors/projection.json) · [hosted archives](../../benchmarks/phase2/v2/live/b3.json).

B3 is the MIT-licensed [GitHub workflow auditor](https://github.com/github/audit-actions-workflow-runs/tree/6b5471d62ed9b3a752d33270ded4c16522ecedb5) pinned to `6b5471d62ed9b3a752d33270ded4c16522ecedb5`. B4 is the MIT-licensed [Trivy compromise scanner](https://github.com/step-security/trivy-compromise-scanner/tree/506f4e12e2f0a2d5917c1c27adccf78813503b9b) pinned to `506f4e12e2f0a2d5917c1c27adccf78813503b9b`. The [earlier inventory](competitor-analysis.md) records documentation and attribution. Both checkouts' LICENSE files were inspected locally. The B3 instrument measures prepared actions. B4 matches incident-specific log patterns. Neither has a general handler-entry verdict.

## Isolation and installation

B3 used npm ci with `--ignore-scripts --omit=dev --no-audit --no-fund`. B4 used Go modules and a transport overlay. The [driver](../../benchmarks/phase2/competitors/run.py) checks pinned inputs, launches the actual argument parsers and report writers, counts loopback requests, captures warnings, checks traces and validates stability. Upstream selection, ZIP handling and detectors execute in those processes. The Node [destination guard](../../benchmarks/phase2/competitors/loopback.cjs) and Go [transport overlay](../../benchmarks/phase2/competitors/client.go.txt) isolate the experiment. Child processes use temporary homes and dummy authentication. B4 stays within its own incident window. Text containing public indicators in inert ZIP members is its only input. No third-party action was run.

After provisioning the two commits as dist/phase2/B3 and B4 with their lockfile dependencies in Windows, use these commands. Reproduction writes a fresh projection in the working copy. Preserve prior output separately. The optional live replay needs gh read access while logs are retained.

```text
python -I -B benchmarks/phase2/competitors/run.py
python -I -B benchmarks/phase2/competitors/project.py PATH_TO_MEASURED_EXE
python -I -B benchmarks/phase2/competitors/lab_replay.py benchmarks/phase2/v2/live
```

The two software stacks receive the [same twelve archives](../../benchmarks/phase2/competitors/fixture.py), including a missing ZIP, a literal download line in step output, a historical second attempt and two pinned targets. A first trace assertion expected one workflow lookup per ZIP. The trace and source showed one per candidate resolution, including two on the two-target case. The harness assertion was corrected before the timed series. All three repetitions kept the same matched IDs and routes.

| Measure | B3 | B4 | RunWitness |
| --- | --- | --- | --- |
| Interface | Node CLI, REST, ZIP | Go CLI, REST, ZIP | Go import, strict replay |
| Matched case IDs | 1, 2, 5, 6, 7, 10, 12 | 1, 2, 3, 6, 7, 11, 12 | 1, 5, 6, 7 main entries |
| Output | 8 hits across 7 IDs | 15 hits across 7 IDs | 4 positives, 1 negative, 7 abstentions |
| Inventory | 12 listed, 11 ZIPs | 12 listed, 11 ZIPs | 12 projections, 11 logs |
| Missing ZIP 9 | Warning | Warning | Explicit gap |
| Requests on paired cases | 34 | 26 | 0 offline |
| Times | 2753–2825 ms, three trials | 51–115 ms, three trials | 793 ms over 12 individual import and verify pairs |
| Pagination, 101 parents | 301 requests, first 100 | 206 requests, all 101 | 101 individual imports, 6809 ms |
| Match on page 2 | Absent | ID 201 | ID 201 on projected log |
| Historical attempt support in trial | Latest run archive | Latest run archive | Attempt-specific job metadata |
| Evidence retained | Action revision report | Pattern report | Before/after gaps, job, locator, digest and replay |
| Local installation | Node, lockfile, npm | Go modules plus lab overlay | One executable |
| Custom filter | Supported | Outside scope | Supported |

[RunWitness projection](../../benchmarks/phase2/competitors/project.py) reuses literal top-level ZIP text. It adds fixture workflow and step intervals constructed from the synthetic timestamps. Its pagination result tests attribution only. Its REST pagination is tested separately in Go. Process startup, input projection, endpoint scope and replay costs differ. A current-state inventory, a public advisory string, an exact historical resolution and handler entry cannot share one false-negative denominator.

## Hosted archives

The [read-only replay](../../benchmarks/phase2/competitors/lab_replay.py) obtained 48 latest ZIPs using gh, matched the approved ledger, validated ZIP CRCs and recorded SHA-256. The unprivileged scanner saw these ZIPs through loopback with substituted workflow metadata and a custom A target. Its result contains fixture names and routes. Use original ledger IDs for provenance. Only the downloader used gh credentials. B3 requested 157 routes in 12,837.46 ms, excluding the prior acquisition, and reported 40 hits across 36 parent IDs. That set contains four skipped invocations. It omits four partial parents for which the latest archive lacked the A job. Matrix runs contributed two hits each.

The CLI's main A observations cover 32 of the 36 marker-positive parents. They include the four partial parents and miss four reusable workflow parents. B3 matched 32 of the same 36, missing the partial retries instead. A skipped target can still be downloaded. This comparison neither turns a correct download hit into a false execution claim nor establishes a tool ranking. B4 does not support A, so lab attribution for B4 is **NOT RUN**. No live credential was given to a third-party scanner.

The [GitHub agentic workflow audit interface](https://github.github.com/gh-aw/reference/audit/) provides run diagnostics for its workflow system. [zizmor](https://github.com/zizmorcore/zizmor) and [Octoscan](https://github.com/synacktiv/octoscan) work on definitions. These are additional scope comparisons only, with no runtime claim.

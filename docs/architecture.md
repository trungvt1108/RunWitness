# Architecture

The binary is a local, read-only investigator. It has one network path for GitHub collection. All other product commands operate on local data. The separate [lab harness](../lab/README.md) has its own entry point and requires explicit authorization to schedule workflows.

```text
GitHub REST ─── collector ──┐
Offline JSON ── import ─────┼─ parser ── normalized source ──┐
Synthetic demo ─────────────┘                               │
Local incident definition ───────────────────────────────────┤
                                                             ▼
                                                 analysis and coverage
                                                             │
                                                   reports + manifest
                                                             │
                                    offline checks ◄── bundle ──► replay
```

## Responsibilities

| Boundary | Implementation | Responsibility |
| --- | --- | --- |
| Entry | [main](../cmd/runwitness/main.go), [CLI](../internal/cli/cli.go) | Interrupt handling, command validation, stdout, stderr and exit status |
| Remote input | [Collector](../internal/collector/collect.go), [transport](../internal/collector/http.go) | Read-only requests, pagination, retries, bounded run workers, checkpoints and optional archive validation |
| Projection | [Parser](../internal/parser/parser.go), [model](../internal/model/model.go) | Extract selected workflow and log observations, filter labels and validate identities and dimensions |
| Incident | [Pack loader](../incidents/pack.go) | Load embedded or explicit local JSON and validate repository and SHA fields |
| Interpretation | [Analysis](../internal/analysis/analysis.go) | Map definitions to jobs, correlate invocation evidence, compute independent verdict axes and account for missing populations |
| Presentation | [Reporting](../internal/reporting/report.go) | Terminal, JSON, Markdown and self-contained HTML renderings |
| Persistence | [Bundle](../internal/bundle/bundle.go) | Stage files, publish a new directory, validate evidence links and compare a deterministic replay |

## Collection sequence

The collector checks repository identity and pages through the run inventory, retaining the service's expected counts. It enumerates attempts from 1 to the advertised run attempt. A partial rerun can contain different jobs. The per-attempt endpoint prevents a latest-only view from becoming the source of history. An attempt-specific mismatch is recorded for review.

Workers process different runs concurrently. Each worker fetches a candidate workflow at the run head, attempt metadata, job and step metadata and individual job logs. For event types where the workflow revision is uncertain, inspect the resulting gap. The optional ZIP check reads archive members under bounds without extracting files. The archive digest does not establish a one-to-one mapping between files and job IDs.

The collector records transient errors, including recovered attempts, in the source issues. Workers project data before checkpointing eligible completed runs. The collector sorts records before analysis. Only a successfully published case directory should be passed to the verifier. Preserve and protect checkpoint data separately.

## Design tradeoffs

The case uses bounded JSON files. A reader can inspect them with standard tools. The tradeoff is that large cases require in-memory analysis and rendering. The parser streams log lines from a bounded input. The report contains no raw job log or script body. No database, background task, external analytics service or incident-feed updater is required.

See the [evidence model](evidence-model.md), [trust boundaries](security/trust-boundaries.md), [decision table](verdict-semantics.md) and [coverage definitions](coverage-semantics.md).

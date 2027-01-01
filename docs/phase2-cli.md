# Incident casebook

Run from the project root. Place the measured executable on PATH. Replace `runwitness` with its full name on Windows if needed. The measured CLI identity and exact hash of the original manifest are [retained separately](../benchmarks/phase2/v2/live/collection.json). The GitHub records below come from a public controlled training project. The schedule designates a benign commit.

```powershell
$case = 'benchmarks/phase2/v2/live/case'
runwitness doctor --offline
runwitness verify $case --strict --digest ccc7f7c76d8589e340b4bfead93e5b09c359fde88980fbd992d152747d7a9ebe
runwitness coverage $case --json
runwitness gaps $case --json
runwitness explain F-424ac49f8906a68a --bundle $case --json
runwitness report $case --format text
runwitness analyze $case --json
runwitness compare $case 'benchmarks/phase2/v2/live/cache-read' --json
```

Verify checks content and, with a separately preserved digest, compares it to a trusted reference. Analyze exits 3 on this training case. Read `decision`, `completeness`, `target_completeness`, `scope_notes` and `jobs` separately. Export HTML or JSON to a fresh sibling path. Store the original signed-off or independently retained digest away from mutable evidence.

| Field question | Concrete record | Interpretation |
| --- | --- | --- |
| Was only attempt 1 relevant? | [Dispatch activity](../benchmarks/phase2/v2/live/attempts.csv), filter partial and group by run ID | Retry archive and job-list views disagree. Open both attempts and both job IDs |
| Was it prepared but skipped? | [Job facts](../benchmarks/phase2/v2/live/jobs.csv), filter skip and probe | Scheduling skipped main despite preparation. Do not infer skip from an absent group |
| Did execution precede cancellation? | Filter cancel and compare to interrupt | A completed stage before a later wait differs from cancelled main after entry |
| What is missing? | [Rerun case](../benchmarks/phase2/v2/live/rerun-window/report.md) and [budget probe](../benchmarks/phase2/v2/live/limit2/report.md) | Look at the missing locator, stage status and log retention before retrying |
| What if logs expired? | [Offline transcript](media/phase2.cast) | The demo exercises missing evidence. No absence claim from missing bodies |
| What if identities disagree? | `demo --output fresh` then `gaps fresh` | Inspect counter-evidence and retain both revisions. Do not pick the current tag |
| How do I verify the reference? | [Mutation ledger](../benchmarks/phase2/v2/trusted-changes.json) | Compare the original trusted digest, even after attackers recompute an internal manifest |

## Read-only collection

```powershell
runwitness collect --repo trungvt1108/runwitness-lab --incident benchmarks/phase2/v2/live/synthetic.json --attempt-since 2026-12-31T05:20:32Z --attempt-until 2026-12-31T05:20:37Z --archive --request-budget 300 --output rerun-evidence
runwitness collect --repo trungvt1108/runwitness-lab --incident benchmarks/phase2/v2/live/synthetic.json --attempt-since 2026-12-31T05:20:32Z --lookback 720h --request-budget 300 --output bounded-evidence
```

Supply a scoped read-only credential through the supported environment. The second example has a deliberate inventory bound. `--resume` needs the matching checkpoint and an unused output path. Prefer a fresh collection to investigate changes in retention. [Saved command timings](../benchmarks/phase2/v2/checks/commands.json) and [a timed CLI replay](media/phase2.cast) need no token.

### Command names

```text
  version | doctor | demo [--output DIR]
  incidents list | incidents validate FILE
  scan | collect --repo OWNER/REPO [--incident ID|FILE] [--output DIR]
     [--since RFC3339] [--until RFC3339] [--timeout 10m] [--concurrency 4]
     [--attempt-since RFC3339] [--attempt-until RFC3339] [--lookback 720h]
     [--request-budget 5000] [--archive] [--resume] [--max-runs 100]
  import INPUT.json --incident FILE --output DIR  (closed fixture inventory)
  analyze DIR [--incident ID|FILE] [--output NEWDIR]
  report DIR | export DIR --format json|html|markdown|text [--output FILE]
  explain FINDING_ID --bundle DIR
  coverage DIR | gaps DIR | verify DIR [--strict] [--digest SHA256]
  compare BASE_DIR CANDIDATE_DIR

```

The JSON finding includes job, attempt, stage, observed boundary, revision, factors, counter-evidence, remaining gaps and next action. The stored digest covers the log bytes at ingestion. Strict replay can recompute the projected report but cannot recover removed raw text. Findings from imported data remain assertions about that supplied data.

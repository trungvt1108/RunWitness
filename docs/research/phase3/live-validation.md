# Historical observations, replay and live authorization

| Measurement | Marker A in frozen rows | Detected A main | Calls outside A rows | Provenance |
|---|---:|---:|---:|---|
| Phase 2 lab | 52 | 48 | 0 | Signed-in read plus synthetic marker ledger |
| Dev.3 unchanged projection | 52 | 44 | 0 | Same content, no child declarations |
| Dev.3 historical enrichment | 52 | 48 | 0 | Child supplied only after historical verification |
| Dev.3 online re-read | 52 | 48 | 0 | 298 API requests, 48 parent runs, 56 attempts |
| New Phase 3 invocations | NA | NA | NA | No additional runs authorized |

The two unresolved sets differ. The historical callee supplies all four missing reusable main witnesses. The attempt-time check removes four observations that predate the retry. The original denominator remains 52. A separate descriptive view restricted to contemporaneous entries gives 48/48, with 24 B entries resolved outside scope and four composite roots still open. Four repeat jobs each carry A, B, A. A root with a different action may contain an unprojected inner handler. Row-level counts have a single lab and one collection identity. Replay and recollection share the dispatch schedule. [320 × 3 join](../../../benchmarks/phase3/v3/audit/replay.csv) · [historical job oracle](../../../benchmarks/phase2/v2/live/jobs.csv)

The authorized historical population came from trungvt1108/runwitness-lab. It consists of 48 original dispatches plus eight retries. The read-only comparison used the original creation range 2026-12-31T05:18:42Z through 2026-12-31T05:37:00Z. The CLI returned exit 3, preserving both the known marker and incomplete coverage. All 320 inventory positions and retained digest fields compared equal, including absence for skipped records. 76 non-skipped jobs had individual log projections. The collector used 298 requests and 68049 ms, including four more content reads than the prior collection. The separate ZIP census made eight additional archive reads. Historical reconciliation has separate costs. The 298 figure measures the collector alone. [Receipt](../../../benchmarks/phase3/v3/hosted/receipts.json) · [report](../../../benchmarks/phase3/v3/hosted/readonly/report.md)

`scripts/phase3replay` processes a checksum-pinned input and separately acquired reference projections. It never opens the jobs CSV or the oracle schedule. The hosted collector deserializes structural metadata, setup revisions and group boundaries. The marker inventory is joined after predictions by the audit script. Hosted replay can still see declared component names and action log boundaries. These are detector inputs, not independent proof of what the handler did. Raw logs and redirect capabilities are excluded. The [lab metadata reader](../../../benchmarks/phase3/reconcile.py) and [member census](../../../benchmarks/phase3/members.py) are opt-in and rely on continued retention. Offline reproduction uses the retained projections instead.

### Next hosted sample

The one pending request covers 56 extra standard Ubuntu executions on the same lab at a zero-spend ceiling. Record a separately checked authorization before dispatch. Allocate 48 parent trials in six randomized blocks of eight spanning caller identity, cleanup failure, repeated labels, equal clocks, conditions, distinct refs, cancellation and matrix completion. Use eight selected partial reruns. Count a retry separately. Bind marker body digests to job and handler in a separate observer. Use only inert local actions. Compare per-run and per-stage predictions with the signed-off independent ledger only after closing each stream. There were zero new dispatches here. No paid runner, repository write, hosted release or visibility change was made.

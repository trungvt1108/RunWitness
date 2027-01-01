# Reproducing the offline experiment

Use Python 3.12 and an already built RunWitness binary. The benchmark uses
only the Python standard library. It launches local imports and verification
with synthetic inputs in temporary directories. It makes no GitHub requests
and does not require credentials. The Go build step may need network access
to fetch dependencies if they are not already cached.

From the repository root, verify the locked generator and the published
experiment without executing the CLI.

```sh
python benchmarks/dataset.py --check
python benchmarks/verify.py
python benchmarks/verify.py --compare benchmarks/initial
python benchmarks/test_verifier.py
python benchmarks/verify.py benchmarks/release --compare benchmarks/results
python benchmarks/check_release.py
python benchmarks/check_tables.py
```

To repeat the evaluation on Windows, build a dedicated binary, then use a
fresh output path. Keep the binary unchanged until the run finishes.

```powershell
$env:CGO_ENABLED = "0"
go build -trimpath -o dist/bench.exe ./cmd/runwitness
python benchmarks/run.py --binary dist/bench.exe --out dist/repeat --seed 42
python benchmarks/verify.py dist/repeat
```

On Linux or macOS use `python3` and a native executable.

```sh
CGO_ENABLED=0 go build -trimpath -o dist/bench ./cmd/runwitness
python3 benchmarks/run.py --binary dist/bench --out dist/repeat --seed 42
python3 benchmarks/verify.py dist/repeat
```

Use `--split development` for a short development run, or add `--limit 10`
for a smoke test. The full experiment runs thousands of child processes.
Each CLI call has a 30-second timeout. Failures remain in the ledger. To
inspect one readable input, see [fixture](../benchmarks/samples/data.json)
and [lab incident](../benchmarks/samples/incident.json). Never publish
private logs as research artifacts.

## Frozen corpus

The [protocol](research/experimental-protocol.md) predates the first CLI
evaluation. [dataset.py](../benchmarks/dataset.py) uses seed 42 and a
separate deterministic random stream for each case. It schedules real or
skipped synthetic handler entries and records the attempt, job and step
coordinates of simulated bad executions. Only then does it render logs,
suppress observations, remove an older attempt or insert conflicting
resolution lines. Step durations, log timestamp precision, line endings,
historical workflow layouts, commit identifiers, mutable references,
failure outcomes and run times vary.

The [lock](../benchmarks/corpus/lock.json) hashes uncompressed UTF-8 JSONL
with LF terminators. Each of the three gzip files contains the case
description, generation seed, observation inputs, current configuration,
incident, hidden execution coordinates, expected scope and status,
known gaps and provenance. Only the observation input and incident file
are passed to the CLI. Execution labels never enter a bundle.

* Development uses independent non-matrix jobs.
* Validation expands one OS axis.
* Holdout expands OS and Node axes with multiple action steps per job.

The last command checks corpus balance and label separation, then edits
disposable copies of the published results to exercise drift detection.
The lock prevents accidental label changes. It cannot authenticate a copy
obtained from an untrusted source. The generator is synthetic and its
splits share a grammar and log vocabulary. Timed handler entry is the
positive event even if a job fails or is later cancelled. Shared scenario
families limit statistical independence. Inputs with expired logs represent
explicitly known expiry. An ambiguous HTTP error alone would not establish
expiry. The integrity stratum is separate from the execution task.

## Reading the methods

<!-- runwitness-benchmark -->
On 300 fully observable synthetic holdout cases, execution precision was 100.00%, recall 100.00% and F1 100.00%, with 115 abstentions. Across all splits, false reassurance was 0/300 and trusted-reference changes detected were 100/100.

Every abstention in this fully supplied subset was a negative case with a
cancelled job. Read the [pooled results](../benchmarks/results/summary.md#pooled)
for the separate impact of missing and conflicting evidence on recall.
The observed proportions are specific to the simulation.

| Method | Observation and rule |
|---|---|
| B0 | Search current synthetic YAML for an affected component and reference. |
| B1 / A0 | Literal indicator SHA in the latest attempt's available job logs. |
| B2 / A1 | Same literal search over every available attempt. |
| Download | Search all available runner-shaped action download lines for a listed SHA and target reference. |
| A2 | Same-job SHA text plus matching non-skipped step metadata. |
| A3 | Also require the historical declaration, a setup-bound download and a timed matching handler group. |
| A4 | Preserve positives but abstain on negatives when logs or attempts are absent. |
| B5 / A5 | Real CLI import, attribution, conflict handling, evidence coverage and strict verification with an externally captured digest. |

The Python rules in [baselines.py](../benchmarks/baselines.py) implement
controlled approximations. B0–B2 and Download measure the consequence of
using narrow observations to infer execution. They are not third-party
tools. For B3 and B4 see the [independent study](research/competitor-analysis.md).
These measurements do not isolate the runtime cost of individual Go features.

A B5 positive requires a known-bad execution finding in a verified bundle.
Negative calls require complete scope, no gaps and only no-match or skipped
findings. All other results abstain, including conflicts and invalid inputs.
The confusion matrix counts decisions only. Recall and F1 retain abstained
positives in the denominator. For example, a missing log with a hidden bad
execution contributes one positive abstention, never a true negative. Use
`conditional_recall` only to examine decisions in isolation.

Investigation coverage measures the fraction of execution cases where
the CLI reported complete scope. Linked attribution measures the number
of visible positive invocation coordinates with a corresponding correctly
identified known-bad finding, divided by all visible positive coordinates.
Conflicting and suppressed invocations are excluded only from this latter
denominator. Missing-evidence detection requires finding the actual missing
attempt number or **every** affected job and reason in the case. The
inconclusive rate counts supported abstentions outside conflicts.

The synthetic schedule supplies all recorded steps for the full-visibility
cases, including terminal cancellations. The investigator may reasonably
believe there could have been additional execution after the last observed
step. We count a disagreement about complete scope in the failure list
even if attribution is correct. Scope discrepancies and incorrect positive
attribution are separate issues. The generator never treats a hidden action
as a confirmed compromise.

Before the all-splits run, development and validation imports exercised
the offline CLI while the network collector was still being integrated.
The first development run and validation run were checked separately.
Additional development smoke tests used the collector-enabled binary.
These exploratory runs are excluded from the published tables. The final
experiments remeasure both splits and score the held-out split separately. The
data lock and pre-registered detection thresholds did not change. Before
the final run we refined report alteration to flip only the affected
boolean in the original bytes, preserving the JSON layout. The rehash case
also replaces just the corresponding manifest entry. We checked this
change on development controls before running the held-out cases.

The [first complete evaluation](../benchmarks/initial/summary.md) used Go
1.27.4. The [primary tables](../benchmarks/results/summary.md) use the
Go 1.27.5 rebuild after additional CLI and attribution checks. Both runs
use the same frozen cases, scoring code and protocol. The second pass
checks for regressions on the same cases. It is not a new blind sample.
Do not add their denominators together. The comparison command validates
both ledgers and counts per-case changes in decisions, compact reports,
manifest hashes, replay outcomes and exit codes. Wall times are excluded.

## Audit trail

* [Raw rows](../benchmarks/results/raw.jsonl.gz) contain method decisions,
  compact findings, gaps, coverage, CLI exit codes, SHA-256 references,
  timing samples and memory. Match their IDs to the frozen corpus. Synthetic
  reports and bundles can be regenerated from the inputs.
* [Metadata](../benchmarks/results/environment.json) records the binary,
  source fingerprints, corpus lock, scripts and protocol digests,
  OS, Go and Python versions and Git HEAD when available. A null Git value
  means the workspace had no committed revision at measurement time.
* [Metrics](../benchmarks/results/metrics.json) include the pooled and
  separate split analyses by stratum and observability, Wilson intervals,
  throughput and resource summaries. [Tables](../benchmarks/results/summary.md)
  and [unexpected outcomes](../benchmarks/results/failures.json) are
  regenerated from the ledger. An empty failures list does not imply all
  latent executions were observable.
* Each intact bundle is verified against a separately captured manifest
  digest. A second import must produce identical stdout bytes, exit code
  and manifest digest. Integrity trials then delete a source, alter incident
  bytes, edit manifest bytes, modify the report or modify the report and
  update its file digest. Only exit code 4 for an altered case with a
  passing original control counts as detection. For rehashed reports a
  second check omits the external reference to exercise internal consistency.
* In-memory method timings use three samples and a separate peak Python
  allocation measurement. B5 sums import and verification wall time,
  including process launch, file I/O and report rendering. Its peak is the
  larger per-process Windows peak working set, or null on other platforms.
  The repeat import and alteration checks are timed separately in the raw
  file. Peak working set and traced Python allocations are different units of
  analysis. The bundle expansion ratio divides total projected bundle bytes
  by bytes in the synthetic JSON and incident inputs, before compression.
* [verify.py](../benchmarks/verify.py) runs independently of the CLI,
  checks the protocol and input locks, regenerates baseline decisions,
  reconstructs B5 decisions from compact observations and independently
  recomputes core counts and rates with set arithmetic. It also re-renders
  published tables and checks marked claims against
  [claims.md](../benchmarks/results/claims.md). To include one in another
  document, put the HTML comment `<!-- runwitness-benchmark -->` alone on
  the preceding line. Other free-form prose is outside this check.
  The verifier checks consistency, not authorship. A new run is required
  to validate claims against another binary. Timing and memory vary by run.

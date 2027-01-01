# Command reference

## Phase 2 additions

Use `--attempt-since` and `--attempt-until` with inclusive RFC3339 values to select handler investigations by the attempt's start. Default discovery has no lower creation bound in this mode. A positive `--lookback 720h` limits parent discovery and records a gap. The creation-time filters `--since` and `--until` are exclusive with these options. Neither filter defines the incident timestamps. `--request-budget` defaults to 5000 API attempts including retries. Resume uses a directory containing clean checkpoints and a matching scope. See [the acquisition method](research/collection-gap.md) for API limits. The decision, job and inventory fields are in [the current schema](../schemas/report.schema.json).

For automation the report goes to stdout. The digest and errors use stderr. JSON errors are available with `--json`. A trusted reference must match a full SHA-256 value. Use `doctor --offline` to check installation. The [casebook](phase2-cli.md) gives finding IDs and expected outcomes.

Run `runwitness --help` for usage and `runwitness version` for the binary identifier. Command syntax below omits the executable. Paths beginning with a dash should be prefixed with a directory such as `./`.

| Command | Behavior |
| --- | --- |
| `doctor` | Validate embedded incident definitions and report local OS and architecture. Does not test API access. |
| `incidents list` | List embedded IDs, including the synthetic training definition. |
| `incidents validate FILE` | Parse and validate a local JSON definition. Validation checks structure and values, leaving source review to the investigator. |
| `demo [--output DIR]` | Run the synthetic exercise and a trusted-digest tamper check. Without an output path the case is temporary. |
| `collect --repo OWNER/REPO [--incident ID_OR_FILE] [--output DIR]` | Gather historical evidence, analyze it and publish a new case. Defaults to `tj-actions-2025` and `evidence`. |
| `scan --repo OWNER/REPO ...` | Same operation and defaults as `collect`. |
| `import INPUT.json --incident ID_OR_FILE --output DIR` | Normalize an offline fixture and publish a case. See the [sample](../benchmarks/samples/data.json). |
| `analyze DIR [--incident ID_OR_FILE] [--output NEWDIR]` | Verify an existing case and reanalyze the retained observations. Optional output creates a separate case. |
| `report DIR [--format FORMAT] [--output FILE]` | Print a terminal summary by default. |
| `triage DIR [--json]` | Print the investigation queue; JSON includes the queue, count definitions and counts. Priorities never authenticate entry. |
| `export DIR [--format FORMAT] [--output FILE]` | Same rendering options, defaulting to JSON. |
| `explain LEAD_ID_OR_FINDING_ID --bundle DIR` | Return the selected lead or finding with linked evidence and incident as JSON. |
| `coverage DIR`, `gaps DIR` | Print the population table or gap records as JSON. |
| `verify DIR [--strict] [--digest HEX]` | Replay the bundle. Strict mode rejects unexpected entries. HEX is the independently trusted lowercase SHA-256 digest of `manifest.json`. |
| `compare BASE_DIR CANDIDATE_DIR` | Verify both bundles and print both summaries. JSON includes both reports and candidate-minus-baseline finding and gap counts. |

The CLI requires a new output path. Put exports **outside** case directories. Commands that consume a case verify it strictly, except that plain `verify` allows extra entries. Report formats are `text`, `json`, `markdown` and `html`. Terminal summaries show at most 20 findings and five gaps. Use the full report for review.

## Collection options

Only `scan` and `collect` request GitHub data. They read `GH_TOKEN` or `GITHUB_TOKEN` from the environment. Never pass a token as a command argument.

| Option | Meaning |
| --- | --- |
| `--since`, `--until` | RFC 3339 run **creation** bounds. Use UTC, for example `2025-03-14T00:00:00Z`. An older run can have a later rerun. |
| `--max-runs N` | Bound the number of runs. Default 100, range 1–10000. Split large inventories into smaller time ranges. |
| `--concurrency N` | Bound collection workers. Default 4, range 1–16. |
| `--timeout DURATION` | Positive Go duration such as `10m` (default). |
| `--archive` | Validate attempt ZIP archives for attempts with active jobs and retain their digests. Individual job logs are still needed for attribution. |
| `--resume` | Reuse an interrupted collection's checkpoint with the same destination, repository, time range, archive option, run limit and tool version. |

## Output and automation

`--json` selects structured output and takes precedence over a report format. `--quiet` suppresses normal stdout. `--offline` rejects network commands. Output is plain by default, so `NO_COLOR` and `--no-color` require no change. `--verbose` and `--debug` enable diagnostic information on stderr. Keep stderr separate from JSON and preserve the emitted manifest digest.

| Exit | Interpretation |
| --- | --- |
| 0 | Requested operation succeeded, or analysis had no alert and no recorded incompleteness |
| 1 | Alert |
| 2 | Incomplete investigation |
| 3 | Alert and incomplete investigation |
| 4 | Invalid definition, input, evidence or verification failure |
| 5 | Invalid arguments or unknown finding ID |
| 6 | Collection failed |
| 7 | Internal or output failure |

The alert and completeness bits apply to collection, import and analysis. A skipped action may appear as a finding without setting the alert bit. Demo, display, comparison and verification report success of the requested operation. For example, verifying a conflicting case can return 0. Read `completeness` and `affected` separately. Use the compiled binary for automation because `go run` can obscure nonzero program statuses.

## Offline example

From the source root with the binary on PATH, run these commands separately. The supplied sample is synthetic and deliberately generates an alert.

```sh
runwitness incidents validate benchmarks/samples/incident.json
runwitness import benchmarks/samples/data.json --incident benchmarks/samples/incident.json --output sample-case
runwitness verify sample-case --strict
runwitness export sample-case --format html --output sample.html
```

See [verdict semantics](verdict-semantics.md) and [coverage semantics](coverage-semantics.md) for the meaning of fields.

# Phase 3 blind wire v1

Paths are relative to this directory. All JSON and JSONL use UTF-8 without BOM, LF terminated. Use byte reads even on Windows.

## Detector side

The split is either `validation` (110) or `final` (1,408). Read `<split>/index.jsonl` in order. Each line has exactly these fields.

| Field | Wire type and use |
| --- | --- |
| id | Opaque 24-character lowercase hex string. Join key held by the harness. |
| source | Relative basename `<id>.source.json`. Pass the file bytes directly to the offline v1 CLI import accepting parser.Import input. |
| incident | Relative basename `<id>.incident.json`. Pass the file bytes to the synthetic incident v1 reader. |
| source_sha256, incident_sha256 | Lowercase hex SHA-256 of each respective file, including the terminal LF. |

Give the detector only the two files for the current case under fixed basenames. The index, other cases, generators and private records stay outside its working directory. Workflow strings use the JSON subset of YAML. Raw job archives occur only in the import log field. Run the detector on its normal imported projection. Do not add synthetic annotations or inject extra events. All workflows are data.

## Result and held side

Freeze the adapter before final evaluation. Produce one JSONL object with exactly `id` and `decision` per index entry, in index order. The decision is a single lowercase string from `positive`, `negative`, `abstain`. Use an explicit unresolved state for abstention. An omitted case, duplicate, unexpected value, crash or import failure invalidates the batch. Record these counts separately. Never impute a negative from a missing output.

The matching sealed answer file is `private/<split>.oracle.jsonl` with exactly the same fields, order and vocabulary. The second file `private/<split>.schedule.jsonl` has `id`, `family`, `schedule`, `actual`, `attestations`. The schedule contains workflow definitions, calls, attempts, job-local checkouts and chronological events in milliseconds relative to 2026-04-18T09:00:00Z. The actual object holds a Boolean main and an entered array of [run ID, attempt number, job ID, one-based event index, phase] for affected entries. Attestations bind raw YAML bytes to repository, head and workflow path by SHA-256. These are synthetic local records for custody review. Caller edges are absent from the imported projection.

## Decision and denominators

The primary unit is one source and one incident. The question is whether the supplied evidence establishes at least one affected **main** entry in the inclusive incident interval across all supplied runs and attempts. Apply [protocol.md](protocol.md). Positive requires a witness, negative requires exclusion throughout scope, and unresolved cases require abstention. The scheduled layer is an independent audit comparison.

For each split report the complete 3 by 3 matrix with evidence decisions as rows and predictions as columns. Use each case once. Report validation and final separately. Let P, N, U be the row totals in that order and p, n, u the column totals. Let T = P + N + U and C(r,c) be a cell.

| Measure | Numerator | Denominator |
| --- | --- | --- |
| Primary exact agreement | diagonal sum | T |
| Decision coverage | p + n | T |
| Decidable coverage | p + n minus both decisive cells in row U | P + N |
| Positive recall | C(P,p) | P |
| Negative recall | C(N,n) | N |
| Required abstention recall | C(U,u) | U |
| Unsupported positive rate | C(N,p) + C(U,p) | p |
| Unsupported negative rate | C(P,n) + C(U,n) | n |
| False positive rate on proven negatives | C(N,p) | N |
| False negative rate on proven positives | C(P,n) | P |

Report counts with each fraction. A zero denominator yields NA. Repeat by private family after freeze. For secondary schedule recall use predicted positives among actual.main true divided by all actual.main true. For schedule false positive rate use predicted positives among actual.main false divided by all actual.main false. A lucky decision on unknowable evidence still counts as unsupported in the primary matrix.

## Integrity

`SEAL.sha256` contains the SHA-256 of the raw bytes of `manifest.json`, two spaces and its basename. The manifest has version 1, split counts and a files object mapping slash-separated relative paths to SHA-256 hex. It binds protocol, scripts, indexes, private material and every detector file. Run `python -B verify.py` before the scoring handoff. Compare its digest to the independently retained seal. The wire check uses the declared import contract only. CLI execution belongs to the external evaluator.

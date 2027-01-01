# Troubleshooting

| Symptom | Check and response |
| --- | --- |
| Demo prints findings and verification succeeds | This is expected. Integrity and completeness are separate. Review the synthetic case's conflicting resolutions and missing log. |
| The shell treats an alert as an error | Check the compiled binary's exit code. Codes 1–3 carry investigation state. See the [CLI reference](cli-reference.md). |
| Output already exists | Choose a new case directory or export filename. Keep files outside the bundle root. Never edit evidence in place. |
| API authentication or permission error | Check token expiry, selected repository, permitted organization access, Actions read and Contents read. Avoid printing credentials. |
| Log request returns 404 | The cause is unresolved. Check access, retention, run IDs and external records. An HTTP status alone cannot establish expiry. |
| Request limits or truncated inventory | Preserve partial results. Reduce concurrency, wait for the service's retry window and narrow run creation ranges. Include relevant earlier runs when investigating reruns. |
| Interrupted collection | Retain the sibling `DIR.checkpoint` directory. Retry with the same collection arguments and `--resume` if a checkpoint was created. Reusing the checkpoint requires the destination case path to remain absent. Use a separate path for a fresh collection. |
| Missing attempt, steps or log | Compare the expected inventory with independent records. Report the omission even if every visible job succeeded. |
| Unknown coverage or ambiguous attribution | Review job and step names, overlapping timestamp intervals, nested actions and parser gaps. See [coverage semantics](coverage-semantics.md). |
| Strict verification rejects a transfer | Preserve the received copy, check the version, file set, original digest and transfer settings. Text-mode line-ending conversion changes bytes. Retrieve an intact copy through a trusted channel. |
| JSON parsing fails | Keep stderr separate and request `--json`. Use `--output FILE` when exporting JSON to avoid shell encoding conversions. |
| Unexpectedly large case | Narrow the collection range. A single oversized input or generated file can exceed the bundle limits. |

To report a bug, include the tool version, OS, sanitized command, exit code and a minimal synthetic reproducer. See [security reporting](../SECURITY.md) before disclosing sensitive details.

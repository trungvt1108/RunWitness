# Threat model for the investigator

An investigator opens a local case, requests remote metadata, or imports an isolated synthetic fixture. A repository contributor can control workflow text, job output and labels. A compromised runner can falsify timestamps and log lines. A case distributor might substitute inputs, alter a report or supply an oversized directory. Another local process can race a writer.

| Threat | Boundary and mitigation | Remaining risk |
| --- | --- | --- |
| False action attribution | Correlate setup step 1, declaration, timed runner groups, historical path and step outcome. Ambiguous joins add gaps. | Crafted messages and a compromised host can agree on false facts. Seek separate runner or audit telemetry. |
| Redirect leak | Fixed GitHub.com API origin, GET requests, restricted HTTPS log redirects, strip Authorization and Referer. URLs stay out of the case. | A newly introduced storage host can fail retrieval. The authorized GitHub service remains trusted to select the correct artifact. |
| Malformed inputs | Bound raw API bodies, workflow YAML at 1 MiB, job logs at 16 MiB and scanned lines at 256 KiB. Validate ZIPs in memory with path checks, up to 5,000 entries and 64 MiB expanded. No extraction to disk. | Large pages, many jobs or nested structures can still exhaust process resources. Split scope and apply OS quotas. |
| Edited reports | Fixed member names, file digests, hierarchy validation, evidence link checks and deterministic replay. Reject unexpected entries with strict mode. | A fully substituted, coherent case requires a previously trusted digest for detection. |
| Output injection | HTML contextual escaping, restrictive CSP, local assets only, printable summaries and encoded JSON. Use fresh report paths. | Plain labels can mislead and some Markdown viewers activate links. Inspect unfamiliar cases as data with the CLI first. |
| Local concurrency | Exclusive writes, private staging tree, rename at publication, checkpoint scope validation. | Use a controlled parent directory with no other writers. Local privileged attackers can substitute files between path checks. |

See [independent tests](../research/implementation-review.md) and [collector tests](../../internal/collector/collector_test.go). The parser never executes workflow commands. Logs and YAML from cases must never be run to fill a gap.

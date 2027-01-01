# Retrospective investigation with incomplete telemetry

A responder investigating a retagged action needs to identify **which attempt, job and step can be tied to the historical revision**. The same workflow at the same head commit may produce different observations when rerun. A later tag lookup cannot recover the prior mapping.

Consider a release workflow with two jobs. Packaging finishes while a deployment fails. An operator reruns only deployment. GitHub's [log guide](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs) explains why the new archive can omit packaging. An investigator examining only the new archive could overlook the relevant job. If the old archive has disappeared, job metadata may remain useful but a missing SHA might be irrecoverable.

The unit of analysis is an invocation under repository, run, attempt and job, augmented by step identity and lifecycle stage where supported. The question about that invocation separates into four checks.

1. What definition, resolved identity or setup activity is actually recorded?
2. Which evidence links the invocation to a start, skip, outcome or unresolved state?
3. Does the observed historical identity match a public indicator for this component?
4. Which expected records were unavailable and which populations cannot be bounded?

A positive observation can coexist with gaps. A negative observation is limited to the evaluated evidence and incident set. Conclusions about compromise, access to particular secrets or successful exfiltration require additional evidence. See [incidents](incident-analysis.md), [research gap](research-gap.md) and [experimental protocol](experimental-protocol.md). Sources were consulted on 2026-12-30.

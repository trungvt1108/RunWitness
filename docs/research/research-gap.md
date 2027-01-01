# What remains to test

## Prior work changes the question

The [comparison](competitor-analysis.md) shows that historical SHA extraction, organization-wide searches and matching more than one incident are established capabilities. The StepSecurity examples also use an independent inventory to investigate disappeared runs. A retrospective tool restricted to GitHub's remaining evidence cannot recover that same historical population. ABOM and Pinhole address dependency paths that may never be explicit in the top-level YAML.

A more specific question is whether a local responder can **inspect an attempt-by-attempt attribution, see the bounds of missing telemetry and replay the resulting judgment offline**. Within the reviewed paths we did not verify that complete combination. That observation is conditional on the sampled versions, available interfaces and supplied inputs.

| Failure mode | Existing evidence | Testable design response |
| --- | --- | --- |
| Partial rerun loses a job from the newest archive | [GitHub log semantics](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs) | Enumerate expected attempt numbers independently of retrieved archives and compare latest with all attempts. |
| Setup occurs before a conditional step | [Runner preparation](https://github.com/actions/runner/blob/55f52e57985ab40b2bce0e5747564787525abaae/src/Runner.Worker/ActionManager.cs#L1183-L1315) and [condition evaluation](https://github.com/actions/runner/blob/55f52e57985ab40b2bce0e5747564787525abaae/src/Runner.Worker/StepsRunner.cs#L200-L256) | Require a separate link to a step or stage and test setup-only evidence. |
| Missing log yields an empty match list | [Actologger's run-log path](https://github.com/navikt/actologger/blob/822c370c3a5ce5d45879da489b0a33d692ab35a2/internal/github/client.go#L226-L247) | Preserve retrieval status and distinguish unknown, denied and positively documented expiry. |
| An edited conclusion still looks plausible | Exported results depend on the source retained | Recompute from preserved observations. Compare against a reference obtained independently of the bundle. |

These observations motivate H1–H4 in the [PoC](hypothesis-validation.md). They say nothing about how often failures occur in operational environments. Source review date was 2026-12-30.

# Literature and operational evidence

Scope was a targeted review of public documentation, source code, postmortems and scholarly abstracts on 2026-12-30. We did not reproduce the papers' experiments. The [source register](references.md) identifies the exact materials consulted.

## Separate detection tasks

[Benedetti, Verderame and Merlo](https://arxiv.org/abs/2208.03837) present GHAST, a way to assess workflow security. [Fares, Gamage and Baudry](https://arxiv.org/abs/2601.14455) compare nine scanners over curated workflows and report substantial differences in which weaknesses each analysis surfaces. This matters for our baselines. A scanner can identify a risky configuration correctly even when the hard question for incident response is whether a particular job invoked the affected revision.

The [GHALogs data paper](https://2025.msrconf.org/details/msr-2025-data-and-tool-showcase-track/1/GHALogs-Large-scale-dataset-of-GitHub-Actions-runs) describes both run metadata and logs, useful complementary inputs for behavioral research. [Khatami, Brandt and Zaidman](https://arxiv.org/abs/2604.17662) study how workflows are actually used and how projects respond to failures. These sources support recording execution histories. Neither abstract supplies independent ground truth for whether malicious code executed on a specific victim runner. No third-party logs were imported for this review.

## What the platform can tell us

GitHub documents two easily confused defaults. The [job listing](https://docs.github.com/en/rest/actions/workflow-jobs) can default to the latest execution. A [partially rerun archive](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs) can contain only the rerun subset. A collector should use explicit attempt identities and reflect incomplete enumeration. The [run listing](https://docs.github.com/en/rest/actions/workflow-runs) can also cap filtered searches at 1,000 results. Counting downloaded pages without considering that cap can conceal truncation.

The inspected runner first [announces repository resolution or an immutable package](https://github.com/actions/runner/blob/55f52e57985ab40b2bce0e5747564787525abaae/src/Runner.Worker/ActionManager.cs#L1183-L1315) and can subsequently take a cache path. The marker alone proves neither completion of a network transfer nor execution. A [separate branch evaluates the condition](https://github.com/actions/runner/blob/55f52e57985ab40b2bce0e5747564787525abaae/src/Runner.Worker/StepsRunner.cs#L200-L256) and can skip the step. A pasted line in untrusted output is weaker evidence still. Treat inferred activity as conditional on source, boundary, identity and timing. A reported stage start cannot establish the success of a specific instruction inside the action.

## Lessons for response

[GitHub incident guidance](https://docs.github.com/en/code-security/tutorials/secure-your-organization/supply-chain-compromise) explicitly calls for separating component references from evidence of execution. [OpenSSF](https://openssf.org/blog/2025/06/11/maintainers-guide-securing-ci-cd-pipelines-after-the-tj-actions-and-reviewdog-supply-chain-attacks/) discusses preventive pinning after the March 2025 compromises. The [reviewdog and Trivy cases](incident-analysis.md) also show why indirect dependencies deserve separate investigation. A historical top-level pin can coexist with an unpinned nested dependency.

Discussions on [Hacker News](https://news.ycombinator.com/item?id=43367987) and [Reddit](https://www.reddit.com/r/devops/comments/1jbzdsm/) raised concerns about confusing apparent authorship with trustworthy code and accepting automated updates without review. These are qualitative signals of operator needs. They do not establish event dates, IOC values or incident prevalence.

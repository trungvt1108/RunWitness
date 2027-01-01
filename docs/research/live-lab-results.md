# Observations on GitHub-hosted Ubuntu

**PARTIAL** · [Dedicated public project](https://github.com/trungvt1108/runwitness-lab/actions) · [dispatch ledger](../../benchmarks/phase2/v2/live/dispatch.jsonl) · [attempt census](../../benchmarks/phase2/v2/live/attempts.csv) · [job comparisons](../../benchmarks/phase2/v2/live/jobs.csv) · [collection record](../../benchmarks/phase2/v2/live/collection.json).

The public project contains eight harmless files. Revision [A](https://github.com/trungvt1108/runwitness-lab/commit/e8278af14e1e200cff784caff1dca7ca69a9520d) prints marker A. [B](https://github.com/trungvt1108/runwitness-lab/commit/531aa0bad7cf4da04b74e687be54c34087d31651) prints B. The [dispatch head](https://github.com/trungvt1108/runwitness-lab/tree/d49c51722a0ff92af6ef37ef09d9b51ee6eeea0e) pins both by full commit. A is an artificial incident indicator. A positive in the [CLI report](../../benchmarks/phase2/v2/live/case/report.md) refers only to that indicator. The composite marker C denotes the nested shell step at B. Each workflow uses ubuntu-latest, bounded execution, manual triggers and empty requested permissions. There was no upload action, cache, real incident action, application secret or custom runner. Standard public compute is [free under the published plan](https://docs.github.com/en/billing/concepts/product-billing/github-actions). No paid feature was selected. An invoice was outside the measurement.

## Hosted setup

Use [the exact dispatch ledger](../../benchmarks/phase2/v2/live/dispatch.jsonl) for all 48 parent IDs. The independent [observations reader](../../lab/observations/main.go) was built after the candidate. The marker strings were fixed before dispatch. Both revisions print their own fixed line. The runner has no responsibility for labeling or predicting the detector verdict. Captured workflow and job timestamps come from the hosted API. API clocks and local host clocks need not match.

The [raw observation file](../../benchmarks/phase2/v2/live/attempt-jobs.csv) retains the initial incorrectly formatted time field for forensic reproducibility. The [current census](../../benchmarks/phase2/v2/live/jobs.csv) recomputes milliseconds from original timestamps. The marker log comparison issued one retrieval per active job on its final pass. An earlier independent retrieval rejected terminal-control content instead of exposing it. Its incomplete counts are excluded. Cleanup evidence is not scored as another main entry.

## Census and measurements

The scheduler completed 48 dispatches, four copies of each of twelve modes, with four failed-job retries and four entire retries. All 56 attempts were inside the authorized cap of 60. Reruns use the same run ID and a different attempt number. Inventory accounted for 48/48 parents, 56/56 attempts, 320/320 job records, 320 distinct job IDs and logs for 76/76 active jobs. Another 244 jobs were skipped by workflow conditions. The creation filter was open, with a 100-parent local limit.

The measured Windows CLI performed 294 API attempts in 67.809 seconds including collection, analysis and writing. Its JSON exit 3 retained both the positive signal and gaps. Two calls cover the repository and inventory. Each run accounts for one workflow read. Each attempt used one metadata, one job page and one archive request, plus an individual log request for each active job. These counts exclude storage redirects, dispatch, monitoring, marker cross-checks and competitors. The per-attempt allocation is reconstructed from the deterministic routes and a ledger with zero retries. It sums to the recorded total. The [job file](../../benchmarks/phase2/v2/live/jobs.csv) gives API timestamps, wall time, direct log and separate oracle requests. Cross-job durations can overlap. The collector reports aggregate wall time only.

The marker reader opened each of the 76 active logs separately after strict verification, checked its original SHA-256 and counted exact inert output lines. Group headers, step labels, status, action references and setup downloads are excluded from the oracle. The detector operates on the projected setup and group events. The markers never enter that representation. Two readers share a hosted log, so this confirms the lab schedule under a cooperating runner. It is not independent attestation of a compromised runner. The initial gh pipe refused 36 logs with terminal control codes. The final reader pipes raw bytes to a bounded-purpose matcher and never echoes those lines. A recorder displayed a time quotient as a Go duration string. [The normalized job ledger](../../benchmarks/phase2/v2/live/jobs.csv) recomputes integer milliseconds from the original API timestamps. The [initial field](../../benchmarks/phase2/v2/live/attempt-jobs.csv) is retained for audit, with its wall_ms column superseded.

## Ground truth for the main stage

| Mode | Attempts | Expected A main entries | Observed A main entries | Additional evidence |
| --- | ---: | ---: | ---: | --- |
| success | 4 | 4 | 4 | Resolution, pre and main agreed |
| skip | 4 | 0 | 0 | Declared, downloaded and skipped |
| failure | 4 | 4 | 4 | Deliberate nonzero exit after marker |
| cancel | 4 | 4 | 4 | Cancelled during a later wait |
| interrupt | 4 | 4 | 4 | Cancelled after main entry during the handler |
| partial | 8 | 8 | 8 | Successful A job appears again. Four incomplete archives |
| full | 8 | 8 | 8 | Both jobs ran twice |
| matrix | 4 | 8 | 8 | Two separate lanes in each attempt |
| reuse | 4 | 4 | 0 | Local child ran. Historical declaration unresolved |
| composite | 4 | 0 | 0 | Nested marker C at B, outer attribution unresolved |
| repeat | 4 | 8 | 8 | A, B, named A in the same job |
| revision | 4 | 0 | 0 | Only B entered the target handler |
| **Total** | **56** | **52** | **48** | **Four unresolved entries** |

At the **individual main entry** level, 48/48 positive A calls agreed with the marker and the expected historical pin. Recall was 48/52 (92.31%), F1 96.00%. The detector also recognized 24/24 main B entries on the same component. Of 76 main A/B calls, 72 had corresponding job/step/identity witnesses. The four composite shell markers lie outside that denominator. Pre-stage observations are separate. The group convention does not provide a unique post-stage execution witness. Cancellation during the handler shows entry and interruption. It cannot establish successful completion.

At the **attempt** level 40/44 A-bearing attempts have a main A witness. Twelve attempts did not enter main A. No extra main A was reported in these twelve. Every attempt had at least one gap, including missing lifecycle observations, unsupported components or skipped sibling declarations. The 12 absent alerts are **not twelve established negatives**. The count-only result field in the CSV is independent of forensic completeness. Binary main-witness coverage with gap-free negatives is 40/56. At the **run** level the union over attempts has 32/36 expected detections. The raw report contains 178 gaps, including repeated observations of the same underlying limitation.

## Partial rerun and time boundaries

Run [52907736214](https://github.com/trungvt1108/runwitness-lab/actions/runs/52907736214) was created at 05:20:05 UTC. Attempt 2 started at 05:20:33. A created-only search for 05:20:32 through 05:20:37 on 31 December 2026 returned zero parents in [two calls](../../benchmarks/phase2/v2/live/created-only/source.json). [Attempt-time collection](../../benchmarks/phase2/v2/live/rerun-window/source.json) inspected five parents, recorded five earlier attempts and one in-scope retry, and fetched its six job rows in 17 calls. The [budget-2 probe](../../benchmarks/phase2/v2/live/limit2/report.md) recorded exhaustion and abstention. A [resume](../../benchmarks/phase2/v2/live/cache-read/source.json) reused 40 runs, made 66 calls and preserved the four archive gaps.

The prior harness assumed that rerunning failed jobs would remove the successful sibling from the second attempt. [The actual job rows](../../benchmarks/phase2/v2/live/jobs.csv) include a new probe ID, marker and digest in every one of these retries. The latest run ZIP contains one top-level log while two jobs show activity. This could reflect GitHub rerunning additional jobs or projecting earlier results into the new attempt. Preserve the API observations and avoid inferring distinct physical work solely from that listing. The structural check now accepts either population and still returns failure on the four missing archives. This is a hosted-data limitation for the frozen build. The [first job check](../../benchmarks/phase2/v2/checks/lab-strict-inspection.txt) records the unresolved cases. Reusable workflow identity and nested composite provenance remain development work.

Verify the [projected collection](../../benchmarks/phase2/v2/live/case/manifest.json) against a separately retained digest and run `python benchmarks/phase2/live.py` offline. Live re-fetch is optional, read only, bound to this specific public project and subject to log retention. Original runner logs and access credentials are excluded from the handoff.

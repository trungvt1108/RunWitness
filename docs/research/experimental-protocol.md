# Offline evaluation protocol, version 1

Registered on 2026-12-30 before running the detector on this corpus. The
experiment asks whether evidence supports attributing an **execution**, not
whether a compromise succeeded. No real payload, credential or repository log
is involved. All incident identifiers and indicators are synthetic.

## Units and holdout

Use seed 42 and 100 scenarios in each of ten strata. The execution task uses
normal workflows, known-bad executions, downloaded but skipped actions,
partial reruns, multiple attempts, missing logs, expired logs, restricted
access and conflicting observations. The tenth stratum tests integrity
separately. Each integrity trial pairs an intact bundle with a modified copy
checked against an independently captured reference.

Split each stratum into 20 development, 20 validation and 60 held-out cases
by workflow structure. Test on unseen job layouts and step sequences.
Publish the holdout separately from pooled results. Generate the latent job
schedule first and derive labels from the schedule before rendering, hiding
or contradicting observations. Only the observation projection and incident
definition enter the CLI. Keep current configuration apart for B0. Do not
provide scenario identifiers, split names, expected outcomes or class names
to the detector. Freeze the inputs and labels with a digest per split before
scoring. Record protocol deviations, reruns and data changes. Never adjust
labels to fit detector output.

## Comparisons

1. **RQ1.** Compare latest attempt SHA search B1/A0 with all available
   attempts B2/A1. Report misses among positive partial reruns. B0 searches
   current YAML for affected references. These heuristics answer narrower
   questions. Measuring the error of *using them as execution proxies* does
   not turn those questions into design defects.
2. **RQ2.** Measure false positives in skipped jobs with a download and
   compare against step-aware matching A2. Separately measure how often
   download presence coincides with no actual bad execution.
3. **RQ3.** Count negative calls despite missing evidence. Compare A3
   (attribution) and A4 (also account for missing observations). Report
   missing evidence detection among cases with known omissions. Identify
   missing attempts using a declared attempt inventory.
4. **RQ4.** Compare A2 to A3 and to B5/A5, the actual offline CLI. A0 to A4
   are independent operational approximations in Python, not internal Go
   feature switches. A5 also handles conflicting evidence and bundle
   verification. B3 and B4 refer only to the upstream tools on supported
   tasks. Report these separately in the [competitor study](competitor-analysis.md).
5. **RQ5.** Check intact bundles, replay unchanged evidence, then edit or
   remove evidence, report data or a manifest. Include cases with recalculated
   digests. Require explicit integrity rejection rather than process failure.
   Count intact acceptances and altered rejections separately.
6. **RQ6.** Record per-scenario elapsed wall time and peak memory for each
   variant where measurable. Report measurement method and unit. Separate
   Python algorithm costs from launching the compiled CLI and performing
   file I/O. The Go scaling study measures larger inputs separately.

## Scoring

One historical investigation is one decision. A positive means at least
one simulated bad revision executed in any job or attempt. A negative
means no such stage ran. Use the latent schedule even for censored cases.
Classify an explicit known-bad execution as positive. Count a justified
no-match or skipped action without unresolved scope as a negative decision.
An inconclusive, conflicting, unsupported or otherwise unresolved result
abstains. A positive remains positive when scope is incomplete. Invalid
inputs and unexpected process failures are reported, never silently dropped.

Keep TP, FP, TN, FN and both positive and negative abstentions. Precision
is TP/(TP+FP). Primary recall is TP/all actual positives, **including
positive abstentions in the denominator**. F1 is their harmonic mean.
Also report FP/(FP+TN), TN/(FP+TN) and FN/(FN+TP) on decided cases.
Undefined ratios remain null. Decision coverage is decided/all, abstention
is undecided/all. False reassurance means a negative decision on a case
with missing evidence, even when the hidden execution was benign.
Coverage of investigations, attribution, inconclusive and unsupported input
are separate measures. Stratify by full, partial, unobservable and conflicting
telemetry. Provide 95% Wilson intervals for binomial proportions. These
intervals describe finite synthetic trials under a working independence
assumption. Shared generators and stratification prevent interpreting them
as prevalence estimates or bounds for real repositories.

Acceptance requires at least 99% precision and 99% recall in fully observable
held-out cases, zero false reassurance with missing evidence, and detection
of all identifiable missing attempts and trusted-reference changes. Require
deterministic replay of all tested valid bundles. Report every failure.
Collection faults, operating systems and live Actions behavior require
separate integration evidence. Synthetic trials cannot establish these.

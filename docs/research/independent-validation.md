# Verification instructions for a second analyst

1. Obtain a source and executable digest from a separate channel. Review the [four reviewers' dispositions](independent-review.md) and proposed limitations before reading reported scores.
2. Compare the checked-out detector inputs with the [candidate ledger](benchmark-audit.md). Replay one private synthetic case with networking disabled. Follow the run, attempt, job and step links for one finding. Compare setup and execution time ranges separately.
3. Run [the ledger checks](../benchmark-reproduction.md). Inspect both applied and withheld decisions using independent schedule truth. The [Python verifier](../../benchmarks/verify.py) derives TP, TN, FP and FN again. Inspect all cancellations with unexpected scope flags. Do not redefine the reference schedule from the detector.
4. Rebuild on a clean machine and repeat the trust tests. Store the original manifest reference away from the verifier. Compare cases across platforms. Check performance separately from logical equality.
5. For field acceptance, use the [gated harness](../../lab/README.md) with a fresh approved target. Use the dispatch ledger and workflow schedule as independent expectations. Preserve all disagreements and repeat the same command on a second machine. Mark attribution as provisional until timing and runner event shapes are measured.

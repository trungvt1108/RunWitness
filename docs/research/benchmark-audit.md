# Reconcile the packaged Windows executable

The evaluation used local main before its first commit, so `git` in the environment ledger is empty. Identify the build by source, toolchain, indicator and binary digests. Keep .gitattributes active when moving the study between systems. File names and timing reflect the original runs.

The [first pass](../../benchmarks/initial/summary.md) used Go 1.27.4. [Second pass](../../benchmarks/results/summary.md) used Go 1.27.5. After final input validation, the local unsigned Windows build was evaluated on the same frozen ledger again. [Packaged build](../../benchmarks/release/summary.md) is the source for the acceptance report. The extra runs share one ground truth and one holdout. Only the first scheduled evaluation sees a fresh holdout. Runtime varies between measurements.

```sh
python benchmarks/dataset.py --check
python benchmarks/verify.py --compare benchmarks/initial
python benchmarks/verify.py benchmarks/release --compare benchmarks/results
python benchmarks/test_verifier.py
python benchmarks/check_tables.py
python benchmarks/check_release.py dist/v0.1.0-dev/runwitness-windows-amd64.exe
```

The last command compares the actual local binary and all detector inputs listed in the [environment](../../benchmarks/release/environment.json). A source checkout can omit the binary argument to check just the sources. The [release verification transcript](../development/checks/ledger.txt) records the observed deltas. [Metrics](../../benchmarks/release/metrics.json) contain the original counters, intervals and per-method timing. The nominal detector score can conceal abstention, so preserve [unexpected scope outcomes](../../benchmarks/release/failures.json) with the publication.

An experiment's external reference is captured by the harness before editing the case. The exercise assumes that storage is reliable. It measures tamper detection on the supplied changes. No claim is made for an adversary replacing both the case and the reference.

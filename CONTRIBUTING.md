# Contributing

Begin with the [quickstart](docs/quickstart.md) and the [evidence model](docs/evidence-model.md). Use Go 1.26 or newer. Keep ordinary development and automated tests offline with respect to GitHub investigations.

```sh
go test ./...
go vet ./...
go run ./cmd/runwitness demo
```

Before proposing a change, format the files you touched and describe how to reproduce the issue on synthetic data. Include OS, Go version and the commands actually run. Record any skipped platform or network checks.

* For a parser change, add both the intended example and a near miss. Include missing, repeated or contradictory evidence when applicable.
* For a verdict change, update the [decision table](docs/verdict-semantics.md), provenance and regression tests. Recheck offline verification and the meaning of existing bundles.
* For an incident definition, link primary sources, identify uncertainty and distinguish repository SHAs from release artifacts. Never add malicious code or real workflow logs.
* For experimental changes, follow the [protocol](docs/research/experimental-protocol.md). Version any new corpus, preserve previous labels and report failures and abstentions. Avoid tuning to held-out cases.

Keep credentials, private case bundles and local checkpoints outside commits. Use the [security process](SECURITY.md) for sensitive disclosures. The [live lab](lab/README.md) is opt-in and requires a separately authorized disposable target and budget.

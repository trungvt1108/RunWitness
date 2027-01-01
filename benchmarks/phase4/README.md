# Reproduce Phase 4

Run from the repository root with CPython 3.12, assertions enabled and Go 1.27.5.

```powershell
python benchmarks/phase4/check.py dist/v0.1.0-dev.4/runwitness-windows-amd64.exe
python benchmarks/phase4/metrics.py
python benchmarks/phase4/gates.py
python benchmarks/phase4/gates.py --require-rc
```

The release gate currently exits 1. The other checks reproduce stored measurements. Re-running trials requires a new empty output directory and the recorded binary. Historical Phase1–3 bytes stay pinned in control.json. Original scorer labels and expectations remain unchanged. The full ZIP contains the binary and source. The source ZIP requires a local build before binary-dependent checks.

Read the [Vietnamese report](../../docs/research/phase4/final-report.vi.md), [trust contract](../../docs/research/phase4/unified-verdict-model.md) and [three rounds](../../docs/research/phase4/independent-evaluation.md). The synthetic generator's private material is research data. Credentials and raw live logs are excluded. Fresh hosted mutation budgets are fully consumed. The live harness must not be re-dispatched as a reproduction step. Use its read-only receipt verifier.

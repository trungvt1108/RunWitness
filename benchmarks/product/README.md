# Reproduce the product candidate

Public-copy note: [publication audit](../../docs/release/publication-audit.md) and [original/public digest receipts](../../docs/release/publication-transformations.json) document host-metadata redactions. The public product checker verifies these declared derivatives explicitly. The original private handoff remains unchanged. Use the [public prerelease](https://github.com/trungvt1108/RunWitness/releases/tag/v0.1.0-beta.1) for the measured executable; full current synthetic/normalized inputs are available in this checkout and the sanitized reproduction archive. Strict historical archive-byte audits can require the original acceptance tree; benchmark algorithm replay and final labels are unchanged.

This directory contains a new evaluation contract. Phase 1–4 directories and their gate outcomes are preserved. No command below dispatches hosted workflows.

Run from repository root. Use the measured Windows amd64 executable from the local beta.1 tool package. The frozen [candidate](candidate.json) pins its SHA-256 and production sources. A separately rebuilt binary must match before it is used as that measured candidate.

```powershell
python benchmarks/product/preserve.py
python benchmarks/product/check.py dist/v0.1.0-beta.1/runwitness-windows-amd64.exe
python benchmarks/product/verify-original.py
python benchmarks/phase4/live/verify.py
go test ./...
go vet ./...
go run ./scripts/checkdocs
```

The final stream is already unblinded. To reproduce it into a fresh directory, then score after closure:

```powershell
python benchmarks/product/independent/trial.py dist/v0.1.0-beta.1/runwitness-windows-amd64.exe final dist/product-final-repeat
$candidate = Get-Content -Raw benchmarks/product/candidate.json | ConvertFrom-Json
python benchmarks/product/independent/score.py dist/product-final-repeat --candidate $candidate.binary --seal $candidate.seal
```

This is repeatability, not a fresh independent holdout. Do not rerun generate.py into the sealed directory. Original dataset hashes, protocol, oracle, latent schedule, prediction closure and all raw reports are retained. Validation-round1 was invalid and is not counted as a passing evaluation. The [independence account](../../docs/research/final-independent-evaluation.md) explains root operation after the evaluation agent's execution limit.

Retired populations can be replayed without changing their labels or files:

```powershell
python benchmarks/phase4/regression.py dist/v0.1.0-beta.1/runwitness-windows-amd64.exe phase2 dist/product-phase2-repeat
python benchmarks/phase4/regression.py dist/v0.1.0-beta.1/runwitness-windows-amd64.exe phase3 dist/product-phase3-repeat
python benchmarks/phase4/review/crosswalk.py dist/v0.1.0-beta.1/runwitness-windows-amd64.exe dist/product-original96-repeat
python benchmarks/run.py --binary dist/v0.1.0-beta.1/runwitness-windows-amd64.exe --out dist/product-original1000-repeat
```

The crosswalk requires the historical dev.3 executable under its original dist path. The local archive handoff retains historical tooling separately when needed. The original 1000-case scorer expects old execution semantics and reports507 differences with the new policy. verify-original.py checks the recorded new trial's integrity and metrics while leaving original publication-marker prose tied to its original experiment. Never overwrite old scores to eliminate those differences.

Replay112 hosted attempts entirely from normalized evidence:

```powershell
go run ./scripts/phase4replay benchmarks/phase4/live/case dist/product-new-repeat fb0d8f511c3ac873e9fca559a0eefd12393c66b91b039b205278f080bbfd43f5
go run ./scripts/phase4replay benchmarks/phase4/results/old-live dist/product-old-repeat 80c2090aa49ee677d86f7c6546ef288568925d68e457e0d03d5f270eee0c4ee9
```

These derive new reports from externally pinned historical source/incident files, retaining old bundles untouched. Sources contain96 runs and112 attempts in total,560 listed jobs including carried/skipped records. metrics.json joins the new reports to the preserved source observations and records carried jobs with no new-attempt lead.

quality.py needs the pinned local lint/vulnerability tools and a suitable C compiler for race tests on Windows. linux.py needs local Docker and the provisioned golang:1.27.5-bookworm image. They accept no GitHub credentials and write new measurement files; inspect their command lists before reproducing. Go dependency builds and vulnerability database checks may access their normal public services, without investigation data. Compare.py and measure_tools.py additionally require the pinned B3/B4/ABOM source checkouts described in the [comparison](../../docs/research/final-competitor-comparison.md); upstream code is not redistributed in the RunWitness source package.

All rates, denominators and links are summarized in [metrics.json](metrics.json), [final score](final/score.json), [quality checks](quality-windows-final/checks.json), [Windows installation](install-windows.json), [Linux runtime](linux.json), and [final report](../../docs/FINAL-PRODUCT-REPORT.vi.md). Synthetic lead accuracy does not establish authenticated execution precision/recall.

# Measured development snapshot

All measurements under [v2](v2) are separate from the phase 1 datasets. The [English report](../../docs/research/phase2-results.md) and [Vietnamese decision](../../docs/research/phase2-results.vi.md) define denominators. The standalone research scripts use Python 3.12 with the standard library. The application, projection, integrity verification and runner marker verifier use Go. Upstream competitor entry points are unmodified except for the disclosed local API transport.

## Offline validation

```text
python benchmarks/verify.py benchmarks/release --compare benchmarks/results
python benchmarks/phase2/check.py
python benchmarks/phase2/live.py
python benchmarks/phase2/preflight.py
python benchmarks/phase2/independent/freeze.py
python benchmarks/phase2/integrity.py PATH_TO_FROZEN_WINDOWS_EXE
```

Run these from the project root. The first check expects the historical 311 discrepancies. The Phase 2 verifier checks both dated ledgers. An assertions-disabled interpreter is inappropriate for the raw verification scripts. The regression environment and independent candidate include the production file hashes. Validation never modifies the fixture definitions. The v1-specific publication verifier still requires the old tree for a production input check. The [v1 archive](v2/original-source.zip) preserves that closure. The [old documents](v2/original-reports.zip) retain the reviewed claims.

## Repeat measurements

Use a separate extracted copy. Move the candidate outputs in this copy to an unoccupied archive folder before a new run. Keep the sealed dataset in place. Measure the release binary from the approved checksums. Run the following commands in that fresh copy.

```text
python benchmarks/run.py --binary EXE --out benchmarks/phase2/v2/regression
python benchmarks/phase2/audit.py --write
python benchmarks/phase2/evaluate.py EXE
python benchmarks/phase2/rollup.py --write
python benchmarks/phase2/check.py
```

Fresh regression, independent, crosswalk and metrics locations must be empty before their producers run. Emptying an archive copy also requires separately retaining the result lock and summaries. Keep frozen measurements in the original working tree. These tools intentionally write once. Record the exact Go version, tool environment and independent trial lock. Preserve each new outcome directory. Python on Linux can check the frozen scores. The timed executable used Windows-specific subprocess working-set measurements.

The official [CLI comparator trials](../../docs/research/competitor-e2e.md) require their own external pinned checkouts. Their test scripts can only target the dedicated project for live log retrieval. B3 and B4 never receive the account credential. The live directory contains projected public data. It excludes signed URLs, tokens and raw archives. The offline marker ledger is a separate observation and can be recomputed from GitHub only until retention expires.

The aggregate table in [the regenerated regression summary](v2/regression/summary.md) uses the fixed Phase 1 protocol. Its historical term “holdout” is a split name only. The [independent schedule](independent/PROTOCOL.md) is the sole new evaluation. All scores remain available, including unexpected confidence on the boundary and repeated-name cases.

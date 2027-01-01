# Offline release verification

Candidate **0.1.0-dev.2** · RC **BLOCKED** · [Engineering report](docs/research/phase2-results.vi.md) · [Acceptance ledger](docs/research/phase2-gates.md).

The full archive contains the working source, separate measurement archive, disposable workflow templates, measured binaries and supporting SHA-256 records. Extract in a new directory. The source package already includes the research archive contents. Leave the benchmark files byte-exact. Older executables and their corresponding evidence use a different build identity.

On Windows amd64 use these commands from the extracted root. The build recorded during measurement has SHA-256 `1ca34590a9824f9d2eafd1b05fc20935802cf4d72425549bc3e0002dec4cfe94`. If an attacker can replace the archive and the reference, this comparison cannot authenticate the evidence. Use an independently retained copy of both root hashes.

```powershell
$rw = '.\dist\v0.1.0-dev.2\runwitness-windows-amd64.exe'
$case = 'benchmarks/phase2/v2/live/case'
(Get-FileHash $rw -Algorithm SHA256).Hash
& $rw doctor --offline
& $rw verify $case --strict --digest ccc7f7c76d8589e340b4bfead93e5b09c359fde88980fbd992d152747d7a9ebe
& $rw analyze $case --json
python benchmarks/phase2/check.py
python benchmarks/phase2/live.py
python benchmarks/phase2/preflight.py $rw
python benchmarks/phase2/integrity.py $rw
```

On Linux amd64 the offline equivalent is `chmod +x dist/v0.1.0-dev.2/runwitness-linux-amd64` followed by the same strict verification with that executable. The Windows-specific timings and independent candidate identity are pinned to the original Windows file. The archive has checksums and an SBOM. It has no external code-signing identity.

The expected verify exit code is 0. Analyze exits 3 because observed entry and missing evidence coexist. The exact Windows build is required by the integrity trial. Python 3.12 runs the benchmark verifiers. Linux can verify the projection with the corresponding Linux CLI. Use [the attempt report](docs/research/live-lab-results.md) for the separately collected marker oracle. Avoid dispatching more runs or checking out untrusted actions just to inspect the measurements. The ledger and independent sealed scores are sufficient for offline review.

The lab trial used the public repository [trungvt1108/runwitness-lab](https://github.com/trungvt1108/runwitness-lab). It completed with 56 observed attempts and no pending dispatches. The binary remains an unsigned development build. The primary repository has no release tag or publication associated with these files.

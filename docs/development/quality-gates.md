# How to reproduce the local acceptance checks

Run from the workspace root. The production binary uses pure Go. The developer race instrumentation needs a supported C compiler and cgo. Windows used an isolated LLVM MinGW toolchain after an initial run with cgo disabled. The second run passed. [Tools and checks](validation.md)

```powershell
go version
go mod verify
go build -trimpath -o runwitness.exe ./cmd/runwitness
go test -count=1 ./...
go test -coverprofile=coverage.out ./...
go tool cover -func=coverage.out
go vet ./...
golangci-lint run
govulncheck ./...
actionlint .github/workflows/ci.yml .github/workflows/release.yml
go run ./scripts/checkdocs
go run ./lab
python benchmarks/check_tables.py
python benchmarks/check_release.py
python benchmarks/verify.py benchmarks/release --compare benchmarks/results
```

Repeat with the packaged candidate in a fresh private directory. The [offline command results](checks/smoke.txt) include exercise cases for alerts, incomplete analysis, invalid references and refusal to access GitHub in offline mode. The [integration suite](../../tests/integration/cli_test.go) also checks refusal to overwrite an export.

The local Windows test command with MinGW clang on PATH is `go test -race -count=1 ./...` with CC set to clang and CGO_ENABLED set to 1 in that shell. Race detection operates on exercised code paths. Run [short fuzz campaigns](../research/implementation-review.md) separately. See the [performance procedure](../performance.md) for the opt-in scale run.

The Linux test environment can be reproduced from PowerShell. The Go image may download the pinned library for this build. Only the offline smoke container in the validation guide requires no network. The application tests use loopback fixtures.

```powershell
docker run --rm -v "${PWD}:/src:ro" -w /src golang:1.27.5-bookworm sh -ec 'go test ./... && go test -race ./...'
```

Two platform transcripts, release sums, candidate build metadata and the de-identified ledger are available in the local acceptance [record](validation.md). Platform CI, live investigations and the gated lab have their own [acceptance status](closure.md).

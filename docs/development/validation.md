# Local quality record

Final local verification took place on 2026-12-31 (Asia/Saigon). Windows amd64 used Go 1.27.5. Linux amd64 ran in a Docker Desktop Linux container with the official Go 1.27.5 bookworm image. The workspace was mounted read-only. Collector tests use loopback traffic. Lab scheduling tests use controlled responses.

| Check | Command and local evidence |
| --- | --- |
| Windows build and process smoke | `go test -count=1 ./...` including [standalone CLI](../../tests/integration/cli_test.go). [Output](checks/windows.txt) |
| Linux tests and races | `go test ./...` then `go test -race ./...` inside the container. [Output](checks/linux.txt) |
| Windows coverage | `go test -coverprofile=coverage.out ./...` and `go tool cover -func=coverage.out`. [Package and total statements](checks/coverage.txt) |
| Collector faults | `go test -count=1 -v ./internal/collector`. [Transcript](checks/collector.txt) |
| Vulnerabilities | `govulncheck ./...` v1.11.0. [Scan after Go update](checks/govuln.txt) |
| Vet and lint | `go vet ./...`, `golangci-lint run` v2.16.0, `actionlint .github/workflows/ci.yml .github/workflows/release.yml`. [Command results](checks/quality.txt) |
| Corpus consistency | `python benchmarks/verify.py benchmarks/release --compare benchmarks/results`. [Output](checks/ledger.txt) |
| Local links | `go run ./scripts/checkdocs` checks repository file destinations. Fragments and external reachability are out of scope. |
| CLI transcript | [Recorded commands and actual synthetic output](../media/demo.cast) captured on Windows and rendered with agg 1.9.0. Prompt and pauses were supplied by the recorder. |

## Fault accounting

Twelve HTTP outcomes exercise authorization, unavailability, validation errors, quota, upstream failures, redirects, partial status and empty bodies. Eight page tests exercise interruption on page two, duplicates, malformed or missing counts, null inventory, size bounds, transport truncation, invalid JSON and inventory truncation. The fixture asserts a nonempty ledger in each. The redirect test, archive corruption and cancellation checks are separate. One successful end-to-end test covers recovered 429, scoped jobs, concurrent collection, resume and offline verification. Evidence is bounded by [these test assertions](../../internal/collector/collector_test.go).

Windows cross-checks use the actual packaged executable. Docker can repeat the Linux smoke test using the local release directory, without network or repository credentials.

```powershell
docker run --rm --network none -v "${PWD}/dist/v0.1.0-dev:/b:ro" -w /b golang:1.27.5-bookworm sh -ec 'sha256sum -c SHA256SUMS && ./runwitness-linux-amd64 demo'
```

Tool downloads and build caches are excluded from the source distribution. Windows file mode metadata and Unix ownership bits can differ. Use `chmod +x` after moving Unix executables through a Windows filesystem.

# Install the unsigned local candidate

Obtain RunWitness0.1.0-beta.1 executables and SHA256SUMS from the [public prerelease](https://github.com/trungvt1108/RunWitness/releases/tag/v0.1.0-beta.1). Binaries are unsigned. Compare the checksum file itself with an independently conveyed digest before trusting its contents. The [publication report](PUBLIC-RELEASE-REPORT.vi.md) records actual release/CI/download validation separately from the earlier local acceptance.

Windows/Linux amd64 have actual public downloaded-artifact installation checks. Hosted publication CI also passed native Linux arm64 and macOS amd64/arm64 tests and offline CLI verification, with byte-identical release binary digests. The original local acceptance only cross-compiled those three targets; both observations are preserved in the publication report.

On Linux, from the binary directory:

```sh
sha256sum -c SHA256SUMS
chmod +x runwitness-linux-amd64
./runwitness-linux-amd64 version
./runwitness-linux-amd64 doctor --offline
./runwitness-linux-amd64 demo --offline --output demo-case
```

On Windows PowerShell, compare the hash with the corresponding trusted SHA256SUMS line:

```powershell
Get-FileHash ./runwitness-windows-amd64.exe -Algorithm SHA256
.\runwitness-windows-amd64.exe version
.\runwitness-windows-amd64.exe doctor --offline
.\runwitness-windows-amd64.exe demo --offline --output demo-case
```

Choose an output directory that does not exist. Runtime commands need no Go installation. Source installation requires the Go toolchain and pinned module in go.mod; the first build can access Go module/toolchain servers:

```sh
go mod verify
go install -mod=readonly -trimpath -buildvcs=false ./cmd/runwitness
```

The executable is installed to GOBIN, or the Go default bin directory. Add that directory to PATH if needed. Collection additionally needs GH_TOKEN or GITHUB_TOKEN, supplied through the environment with repository Actions and Contents read permissions. Offline commands do not use credentials or contact GitHub. Keep the manifest digest outside the bundle for a meaningful handoff integrity check.

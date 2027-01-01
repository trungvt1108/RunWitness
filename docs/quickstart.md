# First investigation

Build the CLI once and use the embedded offline demo. A source build needs Go 1.26 or newer and may fetch the preferred [toolchain](../go.mod) and pinned YAML module. The finished binary runs independently. Use only a binary you built or verified against a trusted release source.

## Windows PowerShell

Run from the source directory. Keep this directory private, or choose another location for the case.

```powershell
go build -o runwitness.exe ./cmd/runwitness
.\runwitness.exe version
.\runwitness.exe demo --output first-case
.\runwitness.exe coverage first-case
.\runwitness.exe gaps first-case
.\runwitness.exe verify first-case --strict
```

## Linux

```sh
go build -o runwitness ./cmd/runwitness
./runwitness version
./runwitness demo --output first-case
./runwitness coverage first-case
./runwitness gaps first-case
./runwitness verify first-case --strict
```

The demo requires a new directory. A second run should use a different name. Open `first-case/report.html` offline. Run triage to inspect the queue, follow evidence links and compare run/attempt numbers. Compare the skipped step with reported preparation. Leads and gaps can coexist; plaintext entry reports remain unauthenticated. Read the [current scope](product-scope.md).

## Verify after a transfer

Capture the SHA-256 digest of the original manifest before moving the bundle. A second verified channel, such as a protected case record, is essential. This example computes it locally in PowerShell.

```powershell
$digest = (Get-FileHash -Algorithm SHA256 first-case/manifest.json).Hash.ToLowerInvariant()
.\runwitness.exe verify first-case --strict --digest $digest
```

In Linux use the first field from `sha256sum`.

```sh
digest=$(sha256sum first-case/manifest.json | cut -d ' ' -f 1)
./runwitness verify first-case --strict --digest "$digest"
```

These commands rehearse the check in one directory. For a received bundle, obtain the original digest independently. Computing the expected value from the received copy would let a replacement manifest establish its own trust.

See the [investigation guide](investigation-guide.md) for GitHub collection, [CLI reference](cli-reference.md) for automation and [limits](limitations.md) for what can remain unobservable.

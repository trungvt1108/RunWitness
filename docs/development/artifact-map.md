# Local candidate files

The checked-out workspace includes the source and offline research ledgers. The ignored `dist/v0.1.0-dev` directory contains five unsigned executable candidates, SHA256SUMS and sbom.cdx.json. A clean source distribution can recreate that directory with [the build instructions](../../RELEASE.md).

The final local handoff under `dist/handoff` contains a ZIP of tracked-eligible sources and a separate ZIP of the binary directory, plus a digest list covering both ZIPs. The source archive omits cases, checkpoints, tool caches, Git metadata, private environment files and the distribution directory. Release executables remain platform-specific. On Unix, apply execute permissions after extracting a ZIP made on Windows.

[The assessment](../FINAL-ACCEPTANCE-REPORT.vi.md) links directly to the raw trial data, guides and scope limitations. [Offline smoke results](checks/smoke.txt) and the [build ledger](../research/benchmark-audit.md) identify the exercised version. When redistributing, keep source URLs and the uncertainty notes with the indicator packs. A local catalog is unsigned. For verification against a trusted candidate, keep a separate copy before distribution.

The [binary checks](checks/binaries.txt) record the candidate hashes, clean extraction and Windows to Linux strict replay. The [verification log](checks/final.txt) records the corpus and source comparisons. [Live target status](../../lab/README.md) remains a separate gate.

# Product evaluation wire

Run from repository root. The public split index has id, source, incident, source_sha256 and incident_sha256. Every record binds two UTF-8 JSON files. Source uses the existing offline v1 fixture import. The incident bibliography is populated, so no adapter mutation is required.

```powershell
python benchmarks/product/independent/trial.py BINARY validation NEW_OUTPUT
python benchmarks/product/independent/score.py NEW_OUTPUT --candidate BINARY_SHA256 --seal MANIFEST_SHA256
```

The same commands support final only after candidate freeze. Trial writes lock.json, raw.jsonl.gz, predictions.jsonl and closures.json. Predictions retain full CLI reports with exactly id, code, ns, stdout_sha256 and report. Closure binds both streams, all errors, count and valid status. The scorer refuses an existing score, changed source, wrong ordering, bad pins or invalid batch. Before reading any private labels it checks the completed prediction population and hashes. It then checks the public and private manifest and joins only exact opaque IDs.

The private oracle contains candidates, diagnostics, gaps, source-reported eligible stages, expected default forensic decision and authenticated metric status. A separate latent schedule records what actually happened. Source-reported lead metrics never become authenticated runtime metrics. A workflow can print a convincing group without actual target entry. Such an observation can be a valid untrusted triage lead while authenticated verdict remains inconclusive.


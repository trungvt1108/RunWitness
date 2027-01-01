# How to check a case

Capture the manifest SHA-256 from the collecting process on a separate trusted medium. Record repo, date, options, investigator, binary digest and pack sources. Move the bundle as an opaque directory. Use a trusted build to check it before opening HTML. The following commands use a fresh local training case and demonstrate digest transfer syntax. A digest calculated from a received case alone cannot validate its origin.

```powershell
.\runwitness.exe demo --output demo-proof
$reference = (Get-FileHash demo-proof/manifest.json -Algorithm SHA256).Hash.ToLowerInvariant()
.\runwitness.exe verify demo-proof --strict --digest $reference
```

1. Check v1 manifest, expected tool and file set. Strict mode rejects extras. Check fixed relative files against SHA-256 commitments.
2. Decode the retained projection and pinned definition with structure, duplicate and hierarchy checks. Confirm observation links and positive witnesses. Repeat analysis and regenerate all retained reports byte for byte.
3. Compare the supplied external digest, when present, against the actual manifest. Check exit 4 for invalid evidence. Review completeness even after successful verification.

Replay uses the original projection. The matching binary supplies the attribution engine and renderers. A transformation error can survive that shared code path. The [independent ledger verifier](../../benchmarks/verify.py) checks experiment observations separately. Verification has no built-in signature or upstream timestamp authority. An attacker controlling both projections and the manifest can replace an unanchored case. See [tampering tests](../../internal/bundle/bundle_test.go).

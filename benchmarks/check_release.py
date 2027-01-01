"""Check production inputs and optional candidate against recorded release hashes."""
import hashlib
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
env = json.loads((root / "benchmarks/release/environment.json").read_bytes())
inputs = {p.relative_to(root).as_posix()
          for folder in ("cmd/runwitness", "internal", "incidents")
          for p in (root / folder).rglob("*")
          if p.suffix in {".json", ".go"} and not p.name.endswith("_test.go")}
inputs.update({"go.mod", "go.sum"})

if inputs != set(env["sources"]):
    raise SystemExit("Production file list changed")
for name in sorted(inputs):
    data = (root / name).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != env["sources"][name]:
        raise SystemExit("Production source drift in " + name)
print(f"Verified {len(inputs)} production file digests")
if len(sys.argv) > 2:
    raise SystemExit("expected an optional binary path")
if len(sys.argv) == 2:
    if hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != env["binary_sha256"]:
        raise SystemExit("Different executable from the measured Windows build")
    print("Measured candidate SHA-256 matched")

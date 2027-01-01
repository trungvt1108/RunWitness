"""Integrity only. Never score or print case content."""
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        sys.exit(message)


def verify():
    raw = (ROOT / "manifest.json").read_bytes()
    anchor = sha256(raw).hexdigest()
    require((ROOT / "SEAL.sha256").read_bytes() == (anchor + "  manifest.json\n").encode(),
            "Seal mismatch")
    manifest = json.loads(raw)
    require(manifest["version"] == 1 and manifest["counts"] == {"final": 1408, "validation": 110},
            "Bad manifest")
    files = manifest["files"]
    for name, digest in files.items():
        path = ROOT / name
        require(path.resolve().is_relative_to(ROOT) and not path.is_symlink() and path.is_file(),
                "Invalid release path")
        require(sha256(path.read_bytes()).hexdigest() == digest, "Release file mismatch")
    ids = set()
    pairs = set()
    for split, count in manifest["counts"].items():
        folder = ROOT / split
        names = {"index.jsonl"}
        rows = (folder / "index.jsonl").read_bytes().splitlines()
        require(len(rows) == count, "Bad population")
        for line in rows:
            record = json.loads(line)
            uid = record["id"]
            pair = record["source_sha256"], record["incident_sha256"]
            require(uid not in ids and pair not in pairs, "Repeated input")
            ids.add(uid)
            pairs.add(pair)
            for kind in ("source", "incident"):
                name = uid + "." + kind + ".json"
                require(record[kind] == name and files[split + "/" + name] == record[kind + "_sha256"],
                        "Index mismatch")
                names.add(name)
        require({p.name for p in folder.iterdir()} == names, "Unexpected detector inventory")
        for kind in ("schedule", "oracle"):
            private = (ROOT / "private" / (split + "." + kind + ".jsonl")).read_bytes()
            require(private.count(b"\n") == count, "Bad private population")
    print("Verified", anchor)


if __name__ == "__main__":
    verify()

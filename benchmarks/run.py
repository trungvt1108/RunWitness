"""Run real offline CLI imports and integrity trials on the locked corpus."""
from __future__ import annotations

import argparse
import ctypes
import gzip
import json
import os
import platform
import shutil
import statistics
import subprocess
import tempfile
import time
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path

from baselines import METHODS, proxy
from dataset import ROOT, SEED, SPLITS, VERSION, canonical, read_cases, sha, stamp
from metrics import publish

DEFAULT = ROOT.parent / "dist" / ("runwitness.exe" if os.name == "nt" else "runwitness")


def working_set(process):
    if os.name != "nt":
        return None

    class Counters(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_ulong), ("faults", ctypes.c_ulong),
                    ("peak", ctypes.c_size_t), ("other", ctypes.c_size_t * 7)]
    stats = Counters()
    stats.cb = ctypes.sizeof(stats)
    if ctypes.windll.psapi.GetProcessMemoryInfo(
            ctypes.c_void_p(int(process._handle)), ctypes.byref(stats), stats.cb):
        return stats.peak
    return None


def invoke(binary, *args):
    start = time.perf_counter_ns()
    with subprocess.Popen([binary, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          stdin=subprocess.DEVNULL) as process:
        try:
            stdout, stderr = process.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            return {"code": -1, "ns": time.perf_counter_ns() - start,
                    "peak_bytes": None, "error": "timeout"}, b""
        info = {"code": process.returncode, "ns": time.perf_counter_ns() - start,
                "peak_bytes": working_set(process), "stdout_sha256": sha(stdout)}
        if stderr:
            # No ambient paths or other potentially private text in results.
            info["stderr_sha256"] = sha(stderr)
        return info, stdout


def measure_proxies(row):
    results = {}
    for method in METHODS[:-1]:
        args = (method, row["current"] if method == "B0" else None,
                row["data"] if method != "B0" else None, row["incident"])
        samples = []
        for _ in range(3):
            start = time.perf_counter_ns()
            answer = proxy(*args)
            samples.append(time.perf_counter_ns() - start)
        tracemalloc.start()
        try:
            repeated = proxy(*args)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        if repeated != answer:
            raise ValueError("non-deterministic proxy")
        results[method] = dict(answer=answer, ns=statistics.median(samples),
                               samples=samples, peak_bytes=peak)
    return results


def mutate(bundle, mode):
    manifest, report = bundle / "manifest.json", bundle / "report.json"
    if mode == 0:
        (bundle / "source.json").unlink()
        return "remove_source"
    if mode == 1:
        incident = bundle / "incident.json"
        incident.write_bytes(incident.read_bytes() + b"\n")
        return "change_incident"
    if mode == 2:
        manifest.write_bytes(manifest.read_bytes() + b" ")
        return "change_manifest"
    if mode in (3, 4):
        # Keep byte layout identical except for one semantic boolean change.
        before = report.read_bytes()
        value = json.loads(before)["affected"]
        old = b'"affected":' + (b"true" if value else b"false")
        new = b'"affected":' + (b"false" if value else b"true")
        if before.count(old) != 1:
            raise ValueError("unexpected report serialization")
        report.write_bytes(before.replace(old, new))
        if mode == 4:
            content = manifest.read_bytes()
            if content.count(sha(before).encode()) != 1:
                raise ValueError("report digest missing from manifest")
            manifest.write_bytes(content.replace(sha(before).encode(),
                                                 sha(report.read_bytes()).encode()))
            return "rehash_modified_report"
        return "change_report"
    raise ValueError("unknown mutation")


def classify(report):
    findings = report.get("findings") or []
    if any(f["verdict"] == "KNOWN_BAD_EXECUTION" for f in findings):
        return "positive"
    if report["completeness"] == "COMPLETE_WITHIN_SCOPE" and not report.get("gaps"):
        if all(f["verdict"] in ("NO_MATCH_OBSERVED", "SKIPPED_ACTION")
               for f in findings):
            return "negative"
    return "abstain"


def compact(report):
    fields = ("run", "attempt", "job", "step", "action", "sha", "verdict",
              "execution", "match", "id")
    return dict(affected=report["affected"], completeness=report["completeness"],
                verdict=report["verdict"], requests=report["requests"],
                gaps=[{k: g.get(k) for k in ("kind", "attempt", "job")}
                      for g in (report.get("gaps") or [])],
                findings=[{k: f.get(k) for k in fields} for f in (report.get("findings") or [])],
                coverage=report.get("coverage"))


def measure_cli(binary, directory, row):
    fixture, incident = directory / "input.json", directory / "incident.json"
    fixture.write_bytes(canonical(row["data"]))
    incident.write_bytes(canonical(row["incident"]))
    bundle, repeat = directory / "bundle", directory / "repeat"
    args = ("import", fixture, "--json", "--incident", incident, "--output")
    first, stdout = invoke(binary, *args, bundle)
    info = {"import": first, "answer": "abstain", "peak_bytes": first["peak_bytes"],
            "ns": first["ns"], "unsupported": True}
    if first["code"] not in (0, 1, 2, 3):
        return info
    try:
        report = json.loads(stdout)
        info["report"] = compact(report)
    except (ValueError, KeyError, TypeError):
        info["error"] = "unexpected JSON report"
        return info
    manifest = bundle / "manifest.json"
    if not manifest.is_file():
        info["error"] = "no manifest"
        return info
    trusted = sha(manifest.read_bytes())
    info["trusted"] = trusted
    info["input_bytes"] = fixture.stat().st_size + incident.stat().st_size
    info["bundle_bytes"] = sum(p.stat().st_size for p in bundle.rglob("*") if p.is_file())
    verify = ("verify", bundle, "--strict", "--digest", trusted)
    validation, _ = invoke(binary, *verify)
    info["verify"] = validation
    info["ns"] += validation["ns"]
    peaks = [v["peak_bytes"] for v in (first, validation) if v["peak_bytes"] is not None]
    info["peak_bytes"] = max(peaks, default=None)
    replay, new = invoke(binary, *args, repeat)
    info["replay"] = replay
    info["identical"] = (stdout == new and first["code"] == replay["code"]
                         and (repeat / "manifest.json").is_file()
                         and sha((repeat / "manifest.json").read_bytes()) == trusted)
    info["replay_digest"] = (sha((repeat / "manifest.json").read_bytes())
                             if (repeat / "manifest.json").is_file() else None)
    if validation["code"] == 0:
        info["unsupported"] = False
        info["answer"] = classify(report)
    if row["mutation"] is not None:
        info["mutation"] = mutate(bundle, row["mutation"])
        info["changed"], _ = invoke(binary, *verify)
        if info["mutation"] == "rehash_modified_report":
            info["self_check"], _ = invoke(binary, "verify", bundle, "--strict")
    return info


def trial(binary, row):
    methods = measure_proxies(row) if row["stratum"] != "integrity" else {}
    with tempfile.TemporaryDirectory(prefix="rw-") as folder:
        methods["B5"] = measure_cli(binary, Path(folder), row)
    return dict(id=row["id"], split=row["split"], stratum=row["stratum"],
                truth=row["truth"], visibility=row["visibility"], methods=methods)


def command(*args):
    if not shutil.which(str(args[0])):
        return None
    p = subprocess.run(args, cwd=ROOT.parent, capture_output=True, timeout=30)
    return p.stdout.decode().strip() if p.returncode == 0 else None


def sources():
    repo = ROOT.parent
    files = [repo / "go.mod", repo / "go.sum"]
    for name in ("internal", "cmd/runwitness", "incidents"):
        files.extend(f for f in (repo / name).rglob("*") if f.suffix in (".go", ".json")
                     and not f.name.endswith("_test.go"))
    return {p.relative_to(repo).as_posix(): sha(p.read_bytes().replace(b"\r\n", b"\n"))
            for p in sorted(files) if p.is_file()}


def run(binary, out, selected, limit):
    if not binary.is_file():
        raise FileNotFoundError("build the CLI first, see docs/benchmark-reproduction.md")
    out.mkdir(parents=True, exist_ok=True)
    metadata = dict(
        seed=SEED, dataset=VERSION, baselines="1.0", splits=selected, limit=limit,
        started=stamp(datetime.now(timezone.utc)), os=platform.platform(),
        machine=platform.machine(), processors=os.cpu_count(), cpu=platform.processor(),
        python=platform.python_version(), go=command("go", "version"),
        git=command("git", "rev-parse", "--verify", "HEAD"),
        tool=command(binary, "version"), binary_sha256=sha(binary.read_bytes()),
        sources=sources(), corpus=json.loads((ROOT / "corpus/lock.json").read_text()),
        scripts={p.name: sha(p.read_bytes().replace(b"\r\n", b"\n")) for p in
                 (ROOT / "run.py", ROOT / "metrics.py", ROOT / "baselines.py", ROOT / "dataset.py")},
        protocol=sha((ROOT.parent / "docs/research/experimental-protocol.md")
                     .read_bytes().replace(b"\r\n", b"\n")))
    rows = []
    cases = [r for r in read_cases() if r["split"] in selected][:limit]
    with (out / "raw.jsonl.gz").open("xb") as file, gzip.GzipFile(
            filename="", mode="wb", fileobj=file, mtime=0) as raw:
        for index, case in enumerate(cases, 1):
            result = trial(binary, case)
            rows.append(result)
            raw.write(canonical(result))
            if index % 50 == 0 or index == len(cases):
                print(f'{case["split"]} {index}/{len(cases)}', flush=True)
    if sha(binary.read_bytes()) != metadata["binary_sha256"]:
        raise RuntimeError("binary changed during evaluation")
    metadata["ended"] = stamp(datetime.now(timezone.utc))
    metadata["raw_sha256"] = sha(gzip.decompress((out / "raw.jsonl.gz").read_bytes()))
    (out / "environment.json").write_bytes(canonical(metadata))
    publish(out, cases, rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary", type=Path, default=DEFAULT)
    p.add_argument("--out", type=Path, required=True, help="fresh output directory")
    p.add_argument("--split", choices=SPLITS, action="append")
    p.add_argument("--seed", type=int, choices=[SEED], default=SEED)
    p.add_argument("--limit", type=int)
    opts = p.parse_args()
    if opts.limit is not None and opts.limit < 1:
        p.error("limit must be positive")
    run(opts.binary.resolve(), opts.out, opts.split or list(SPLITS), opts.limit)

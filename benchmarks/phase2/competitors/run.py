"""Offline CLI comparison. Run from a provisioned checkout with python -I -B."""
import hashlib
import json
import sys
from threading import Thread
from pathlib import Path
import shutil
import subprocess
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fixture import END, FILTER, Mock, REPO, RUNS, START, TOKEN, WORKFLOW, cases, paged
DIST = HERE.parents[2] / "dist/phase2"
B3 = DIST / "B3"
B4 = DIST / "B4"
PINS = {"B3": "6b5471d62ed9b3a752d33270ded4c16522ecedb5",
        "B4": "506f4e12e2f0a2d5917c1c27adccf78813503b9b"}


def environment(work):
    return dict(SystemRoot=r"C:\Windows", TEMP=str(work), TMP=str(work),
                HOME=str(work), USERPROFILE=str(work), APPDATA=str(work),
                LOCALAPPDATA=str(work), PATH="", GIT_CONFIG_NOSYSTEM="1")


def build(work):
    env = environment(work)
    for repo in (B3, B4):
        git = [shutil.which("git"), "-C", repo]
        head = subprocess.check_output(git + ["rev-parse", "HEAD"], env=env)
        if head.decode().strip() != PINS[repo.name]:
            raise ValueError("unreviewed checkout")
        tracked = subprocess.check_output(git + ["ls-tree", "-r", "HEAD", "--"], env=env)
        for line in tracked.decode().splitlines():
            meta, path = line.split("\t", 1)
            if path in ("go.mod", "go.sum", "package.json", "package-lock.json",
                        "audit_workflow_runs.js", "audit_workflow_runs_utils.js") or path.endswith(".go"):
                data = (repo / path).read_bytes().replace(b"\r\n", b"\n")
                blob = b"blob %d\0" % len(data) + data
                if hashlib.sha1(blob).hexdigest() != meta.split()[-1]:
                    raise ValueError("modified input " + path)

    source = B4 / "internal/github/client.go"
    original = source.read_text(encoding="utf8")
    start = original.index("\ttc := oauth2.NewClient(")
    end = original.index("\n}", start)
    adapted = original[:start] + (HERE / "client.go.txt").read_text() + original[end:]
    adapted = adapted.replace('import (', 'import (\n\t"net"\n\t"net/url"\n\t"os"', 1)
    overlay = work / "overlay.json"
    client = work / "client.go"
    client.write_text(adapted, encoding="utf8")
    overlay.write_text(json.dumps({"Replace": {str(source): str(client)}}))
    # Only public module sources in the pre-populated default Go module cache.
    env.update(GOENV="off", GOWORK="off", GOTOOLCHAIN="local", GOPROXY="off",
               GOSUMDB="off", GOVCS="*:off", CGO_ENABLED="0", GOFLAGS="",
               GOMODCACHE=str(Path.home() / "go/pkg/mod"), GOCACHE=str(work / "cache"),
               GOTMPDIR=str(work), GOTELEMETRY="off")
    exe = work / "local.exe"
    go = shutil.which("go")
    subprocess.run([go, "build", "-mod=readonly", "-buildvcs=false", "-overlay", overlay,
                    "-o", exe, "."], cwd=B4, env=env, check=True)
    return exe


def invoke(tool, fixtures, work, binary):
    output = work / "report.json"
    output.write_bytes(b"")  # B3 appends.
    with Mock(fixtures) as api:
        env = environment(work)
        env.update(GITHUB_TOKEN=TOKEN, GITHUB_BASE_URL=api.origin + "/")
        if tool in ("B3", "inventory"):
            cmd = [shutil.which("node"), "--require", HERE / "loopback.cjs",
                   B3 / "audit_workflow_runs.js", REPO, "repo", START, END, output]
            if tool == "B3":
                cmd.append(work / "targets.json")
        else:
            cmd = [binary, "--repo", REPO, "--since", START, "--until", END,
                   "--workers", "1", "--format", "json", "--output", output]
        thread = Thread(target=api.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        try:
            start = time.perf_counter_ns()
            proc = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL,
                                  capture_output=True, timeout=90)
            ms = round((time.perf_counter_ns() - start) / 1e6, 2)
        finally:
            api.shutdown()
            thread.join()
    if proc.returncode or not api.trace:
        raise RuntimeError((tool, proc.returncode, [status for _, status in api.trace][:6]))
    if any(status not in (200, 302, 404) for _, status in api.trace):
        raise RuntimeError("unexpected API request")
    rows = output.read_text(encoding="utf8").replace(api.origin, "{origin}")
    if tool != "B4":
        report = [json.loads(row) for row in rows.splitlines()]
        ids = [row["run_id"] for row in report]
        hits = len(ids)
    else:
        report = json.loads(rows)
        ids = [row["run_id"] for row in report["findings"] or []]
        hits = sum(len(row["matches"]) for row in report["findings"] or [])
    print(tool, len(fixtures), ms, len(api.trace), ids, hits, flush=True)
    warnings = [line.replace(api.origin, "{origin}") for line in proc.stderr.decode().splitlines()
                if "404" in line or "logs not found" in line or "purged" in line]
    return dict(ms=ms, exit=proc.returncode, requests=len(api.trace), ids=ids, hits=hits,
                warnings=warnings, report=report, trace=api.trace)


def verify(tool, fixtures, sample):
    """Check actual acquisition independently of findings and process exit."""
    trace = sample["trace"]
    paths = [path.split("?")[0] for path, status in trace]
    if tool == "B4":
        if paths[:2] != ["/user", "/rate_limit"]:
            raise ValueError("missing permission checks")
        if sample["report"]["total_runs_scanned"] != len(fixtures):
            raise ValueError("unexpected B4 coverage")
    elif paths.count(WORKFLOW) != (10 if fixtures is cases else 100):
        # Per matched download, including the two records in run 7.
        raise ValueError("unexpected workflow requests")
    requested = list(fixtures) if tool == "B4" else list(fixtures)[:100]
    if paths.count(RUNS) != (len(requested) + 99) // 100:
        raise ValueError("unexpected pagination")
    for key in requested:
        archive = fixtures[key][1]
        if trace.count([f"{RUNS}/{key}/logs", 302 if archive else 404]) != 1:
            raise ValueError("unexpected logs response")
        if trace.count([f"/zip/{key}", 200]) != int(bool(archive)):
            raise ValueError("unexpected archive transfer")
    if 9 in requested and not sample["warnings"]:
        raise ValueError("lost missing-log warning")


def measure(work, binary):
    (work / "targets.json").write_text(json.dumps(FILTER))
    results = {"pins": PINS, "filter": FILTER}
    for name, fixtures, repeats in [("paired", cases, 3), ("pagination", paged, 1)]:
        runs = {"B3": [], "B4": []}
        if name == "paired":
            runs["inventory"] = [invoke("inventory", fixtures, work, binary)]
        for i in range(repeats):
            for tool in (["B3", "B4"] if i % 2 == 0 else ["B4", "B3"]):
                runs[tool].append(invoke(tool, fixtures, work, binary))
        summary = {}
        for tool, samples in runs.items():
            first = samples[0]
            for sample in samples:
                verify(tool, fixtures, sample)
                if any(sample[k] != first[k] for k in ("ids", "hits", "trace")):
                    raise ValueError("unstable measurement")
            summary[tool] = dict(times_ms=[s["ms"] for s in samples], **first)
            del summary[tool]["ms"]
        results[name] = summary
    return results


if __name__ == "__main__":
    scratch = DIST / "competitor-temp"
    scratch.mkdir(exist_ok=True)
    binary = build(scratch)
    results = measure(scratch, binary)
    (scratch / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf8")

"""Custodian only. Python 3.12. Use once in a fresh, private directory."""
import copy
import json
from pathlib import Path
import re
import secrets
import sys

from collect import body, checksum, render
from oracle import decide, YES, NO, GAP
from schedule import FAMILIES, scenario, truth, digest

ROOT = Path(__file__).resolve().parent
SIZES = {"validation": 5, "final": 64}
SOURCES = [".gitattributes", "interface.md", "protocol.md", "generate.py",
           "schedule.py", "collect.py", "oracle.py", "verify.py"]


def check_wire(source, incident):
    """Bound the restricted dialect more tightly than the importer."""
    def fields(obj, required, optional=""):
        assert set(required.split()) <= obj.keys() <= set((required + " " + optional).split())

    fields(incident, "version id title description components start end advisories sources verified confidence limitations")
    fields(incident["components"][0], "repo path shas refs")
    assert re.fullmatch("[0-9a-f]{40}", incident["components"][0]["shas"][0])
    fields(source, "version repo collected expected_runs runs")
    assert source["version"] == incident["version"] == "1"
    assert re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+", source["repo"])
    assert 1 <= len(source["runs"]) == len({r["id"] for r in source["runs"]}) <= 3
    assert len(body(source)) < 1 << 20
    for run in source["runs"]:
        fields(run, "id workflow head created attempts history event", "yaml")
        assert 0 < run["attempts"] <= 3
        for spec in json.loads(run.get("yaml", "{}")).get("jobs", {}).values():
            for step in spec.get("steps", []):
                if "uses" in step:
                    assert re.fullmatch(r"[a-z0-9-]+/[a-z0-9_.-]+(/[a-z0-9_.-]+)*@[a-z0-9./+_~-]+", step["uses"])
        numbers = {a["number"] for a in run["history"]}
        assert len(numbers) == len(run["history"]) and numbers <= set(range(1, run["attempts"] + 1))
        for attempt in run["history"]:
            fields(attempt, "number expected_jobs jobs")
            assert len(attempt["jobs"]) == len({j["id"] for j in attempt["jobs"]})
            for job in attempt["jobs"]:
                fields(job, "id name start end status conclusion steps log_status", "log cancellation_cause")
                assert job["log_status"] in ("ok", "unknown", "missing", "expired", "denied")
                assert bool(job.get("log")) == (job["log_status"] == "ok")
                assert len({s["number"] for s in job["steps"]}) == len(job["steps"]) < 1000
                for step in job["steps"]:
                    fields(step, "number name conclusion", "start end")
                    assert step["number"] > 0


def counterfactual(plan, incident, family, variant, seed, wire):
    """Unobserved resolution can vary while every submitted byte stays fixed."""
    twin = copy.deepcopy(plan)
    component = incident["components"][0]
    for run in twin["runs"]:
        for attempt in run["history"]:
            for job in attempt["jobs"]:
                for key in job["checkout"]:
                    if key.startswith(component["repo"] + "@"):
                        job["checkout"][key] = digest(str(job["id"])) if truth(plan, incident)["main"] else component["shas"][0]
    assert body(render(twin, incident, family, variant, seed)[0]) == wire
    assert truth(plan, incident)["main"] != truth(twin, incident)["main"]
    # Change entry itself with resolution held fixed on the affected version.
    active = plan if truth(plan, incident)["main"] else twin
    skipped = copy.deepcopy(active)
    for run in skipped["runs"]:
        for attempt in run["history"]:
            for job in attempt["jobs"]:
                for e in job["events"]:
                    if e["phase"] == "main" and e["action"].split("@")[0] == "/".join(
                            filter(None, [component["repo"], component["path"]])):
                        e["result"] = "skipped"
                        e["begin"] = e["finish"]
    assert not truth(skipped, incident)["main"]
    assert body(render(skipped, incident, family, variant, seed)[0]) == wire


def cases(split, count, key):
    tickets = []
    for family in FAMILIES:
        for variant in ([0, 2, 3, 6, 7] if split == "validation" else range(count)):
            seed = split[0] + checksum(f"{key}/{split}/{family}/{variant}".encode())
            case_id = checksum(("id/" + seed).encode())[:24]
            tickets.append((case_id, seed, family, variant))
    for case_id, seed, family, variant in sorted(tickets):
        incident, plan = scenario(seed, family, variant)
        actual = truth(plan, incident)
        source, attestations = render(plan, incident, family, variant, seed)
        check_wire(source, incident)
        wire, advisory = body(source), body(incident)
        decision = decide(wire, advisory)
        assert decision in (YES, NO, GAP)
        assert decision == GAP or (decision == YES) == actual["main"], (family, variant)
        if family == "opaque" and all(
                incident["start"] <= j["start"] and j["end"] <= incident["end"]
                for r in source["runs"] for a in r["history"] for j in a["jobs"]):
            counterfactual(plan, incident, family, variant, seed, wire)
            assert decision == GAP
        yield case_id, wire, advisory, dict(id=case_id, family=family, schedule=plan,
                                            actual=actual, attestations=attestations), dict(
            id=case_id, decision=decision)


def structure(wire):
    """Remove identifiers, timestamps, commits, paths and label text."""
    fingerprints = []
    for run in json.loads(wire)["runs"]:
        for attempt in run["history"]:
            jobs = []
            for job in attempt["jobs"]:
                rows = sorted(job["steps"], key=lambda s: s["number"])
                labels = {}
                shape = [(row["number"], labels.setdefault(row["name"], len(labels)),
                          row["name"].startswith(("Pre ", "Post ")), row["conclusion"])
                         for row in rows]
                jobs.append((job["log_status"], tuple(shape), job.get("log", "").count("##[group]Run ")))
            fingerprints.append((run["attempts"], attempt["number"], attempt["expected_jobs"],
                                 tuple(sorted(jobs))))
    return tuple(sorted(fingerprints))


def create(destination, key):
    vault = destination / "private"
    vault.mkdir()
    (vault / "key.txt").write_bytes((key + "\n").encode())
    seen = set()
    for split, count in SIZES.items():
        shapes = set()
        public = destination / split
        public.mkdir()
        with ((public / "index.jsonl").open("xb") as index,
              (vault / (split + ".schedule.jsonl")).open("xb") as scheduled,
              (vault / (split + ".oracle.jsonl")).open("xb") as held):
            for uid, source, incident, timeline, proof in cases(split, count, key):
                pair = (checksum(source), checksum(incident))
                assert pair not in seen
                seen.add(pair)
                shapes.add(structure(source))
                paths = [uid + ".source.json", uid + ".incident.json"]
                (public / paths[0]).write_bytes(source)
                (public / paths[1]).write_bytes(incident)
                index.write(body(dict(id=uid, source=paths[0], incident=paths[1],
                                      source_sha256=pair[0], incident_sha256=pair[1])))
                scheduled.write(body(timeline))
                held.write(body(proof))
        assert len(shapes) >= (1200 if split == "final" else 90)
    records = {name: checksum((ROOT / name).read_bytes()) for name in SOURCES}
    for folder in ("validation", "final", "private"):
        for path in (destination / folder).iterdir():
            records[path.relative_to(destination).as_posix()] = checksum(path.read_bytes())
    manifest = body(dict(version=1, files=records,
                         counts={k: v * len(FAMILIES) for k, v in SIZES.items()}))
    (destination / "manifest.json").write_bytes(manifest)
    (destination / "SEAL.sha256").write_bytes((checksum(manifest) + "  manifest.json\n").encode())


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Use Python without -O")
    if sys.argv[1:] == ["seal"]:
        destination = ROOT
        if any((ROOT / entry).exists() for entry in (*SIZES, "private", "manifest.json", "SEAL.sha256")):
            sys.exit("Existing release. Use verify.py.")
        key = secrets.token_hex(32)
    elif sys.argv[1:] == ["replay"]:
        import tempfile
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            destination = Path(tmp)
            create(destination, (ROOT / "private/key.txt").read_text().strip())
            assert (destination / "manifest.json").read_bytes() == (ROOT / "manifest.json").read_bytes()
        print("Replay matched.")
        sys.exit()
    else:
        sys.exit("Use seal or replay")
    create(destination, key)

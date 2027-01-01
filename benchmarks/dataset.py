"""Seeded synthetic workflows. Ground truth is the schedule before observability."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERSION = "1.0"
SEED = 42
STRATA = ("normal", "execution", "skipped", "partial_rerun", "multiple_attempts",
          "missing", "expired", "denied", "conflict", "integrity")
SPLITS = {"development": 20, "validation": 20, "holdout": 60}
HIDDEN = ("missing", "expired", "denied")


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def stamp(t):
    return t.isoformat().replace("+00:00", "Z")


def workflow_layout(rng, split, action, secondary, tag):
    """Produce the YAML tasks and their independently addressable job instances."""
    systems = rng.sample(["ubuntu-latest", "windows-latest", "macos-latest"],
                         rng.randint(2, 3))
    matrix = split != "development"
    axes = rng.sample([18, 20, 22], 2) if split == "holdout" else [None]
    jobs = ["on: workflow_dispatch", "jobs:"]
    instances = []
    names = rng.sample(["unit", "lint", "compile", "package", "smoke", "audit"],
                       rng.randint(2, 4) if not matrix else rng.randint(2, 3))
    for index, name in enumerate(names):
        jobs.append(f"  {name}:")
        actions = [action if index == 0 else secondary]
        if split == "holdout":
            actions += [f"example/{rng.choice(['prepare', 'test', 'store'])}@{tag}"]
            if rng.random() < 0.5:
                actions += [f"example/finish@v{rng.randint(1, 4)}"]
        actions += [None] * rng.randint(1, 3)
        rng.shuffle(actions)
        if index == 0 and matrix:
            jobs.extend(("    strategy:", "      fail-fast: false",
                         "      matrix:", f"        os: {json.dumps(systems)}"))
            if axes[0]:
                jobs.append(f"        node: {json.dumps(axes)}")
            jobs.append("    runs-on: $" + "{{ matrix.os }}")
            for os in systems:
                for node in axes:
                    label = f"{os}, {node}" if node else os
                    instances.append((f"{name} ({label})", actions))
        else:
            jobs.append(f"    runs-on: {rng.choice(systems)}")
            instances.append((name, actions))
        jobs.append("    steps:")
        for step in actions:
            if step:
                jobs.append(f"      - uses: {step}")
                if step == action:
                    jobs.append("        if: $" + "{{ vars.RUN_TASK != 'no' }}")
            else:
                jobs.append("      - run: echo ready")
    return "\n".join(jobs) + "\n", instances


def design(rng, stratum, split, index):
    """Schedule attempts, revisions and step outcomes. Visibility is separate."""
    run_id = rng.randrange(1_000_000, 99_000_000)
    created = datetime(2025, 1, 1, tzinfo=timezone.utc) + timedelta(
        seconds=rng.randrange(31_536_000))
    component = rng.choice(["demo/tool", "example/prepare-build", "trial/check"])
    tag = rng.choice([f"v{rng.randint(1, 8)}", f"v2.{rng.randint(1, 18)}.1",
                      "stable", "main"])
    action = f"{component}@{tag}"
    secondary = rng.choice([f"{component}@support", "example/build@v1",
                            "lab/check@main"])
    bad = [f"{rng.getrandbits(160):040x}" for _ in range(rng.randint(1, 3))]
    yaml, instances = workflow_layout(rng, split, action, secondary, tag)
    targets = [i for i, (_, steps) in enumerate(instances) if action in steps]
    support = [i for i in range(len(instances)) if i not in targets]
    count = 1
    if stratum in ("partial_rerun", "multiple_attempts"):
        count = rng.randint(2, 4)
    missing_attempt = stratum == "missing" and index % 4 == 0
    if missing_attempt:
        count = rng.randint(2, 4)
    focus = rng.randrange(1, count + 1)
    if stratum == "partial_rerun":
        focus = 1
    if missing_attempt:
        focus = rng.randrange(1, count)
    scheduled_bad = stratum != "normal"
    if stratum in (*HIDDEN, "multiple_attempts", "conflict", "integrity"):
        scheduled_bad = index % 3 != 0
    focus_job = rng.choice(targets)
    trials = []
    for attempt in range(1, count + 1):
        active = list(range(len(instances)))
        if stratum == "partial_rerun" and attempt > 1:
            active = rng.sample(support, rng.randint(1, len(support)))
        rng.shuffle(active)
        revisions = {a: f"{rng.getrandbits(160):040x}"
                     for a in sorted({a for _, tasks in instances for a in tasks if a})}
        if scheduled_bad and attempt == focus:
            revisions[action] = rng.choice(bad)
        base = created + timedelta(hours=(attempt - 1) * 2, seconds=rng.randint(1, 60))
        jobs = []
        for i in active:
            name, tasks = instances[i]
            job_id = rng.randrange(1_000_000_000, 9_999_999_999)
            begin = base + timedelta(seconds=rng.randint(1, 55))
            events = []
            for j, step in enumerate(tasks):
                outcome = "success"
                if step == action and stratum == "skipped":
                    outcome = "skipped"
                elif j == len(tasks)-1 and stratum != "partial_rerun":
                    outcome = rng.choice(["success", "success", "failure", "cancelled"])
                elif j == len(tasks)-1 and i in support and attempt < count:
                    outcome = "failure"
                events.append({"action": step, "sha": revisions.get(step),
                               "number": j + 2, "outcome": outcome})
            jobs.append({"id": job_id, "name": name, "begin": begin,
                         "events": events, "focus": attempt == focus and i == focus_job})
        trials.append({"number": attempt, "jobs": jobs})
    # Latent schedule alone determines ground truth. Do not parse rendered logs here.
    actual = [(a["number"], j["id"], e["number"]) for a in trials for j in a["jobs"]
              for e in j["events"] if e["sha"] in bad and e["outcome"] != "skipped"]
    return dict(id=run_id, created=created, yaml=yaml, trials=trials, action=action,
                bad=bad, focus=focus, missing_attempt=missing_attempt, actual=actual)


def job_input(rng, job, plan, status, conflict, distraction):
    start = job["begin"]
    steps, lines = [], []
    frac = rng.choice(["", ".120", ".4567812", ".123456789"])

    def line(t, body):
        lines.append(f"{stamp(t)[:-1]}{frac}Z {body}")

    def add_step(number, name, outcome, t, duration):
        step = dict(number=number, name=name, conclusion=outcome)
        if outcome != "skipped":
            step.update(start=stamp(t), end=stamp(t + timedelta(seconds=duration)))
        steps.append(step)

    add_step(1, "Set up job", "success", start, 20)
    line(start, "Current runner version: '2.321.0'")
    downloads = [(e["action"], e["sha"]) for e in job["events"] if e["action"]]
    if conflict and any(action == plan["action"] for action, _ in downloads):
        other = (plan["bad"][0] if not plan["actual"] else f"{rng.getrandbits(160):040x}")
        downloads.append((plan["action"], other))
    rng.shuffle(downloads)
    for i, (action, revision) in enumerate(downloads):
        line(start + timedelta(seconds=2 + 2*i),
             f"Download action repository '{action}' (SHA:{revision})")
    t = start + timedelta(seconds=21)
    for event in job["events"]:
        duration = rng.randint(4, 90)
        name = "Run " + (event["action"] or "echo ready")
        add_step(event["number"], name, event["outcome"], t, duration)
        if event["outcome"] != "skipped":
            line(t + timedelta(seconds=1), f"##[group]{name}")
            line(t + timedelta(seconds=2), "##[endgroup]")
            if not event["action"]:
                line(t + timedelta(seconds=3), "text " + (plan["bad"][0] if distraction else "ready"))
            t += timedelta(seconds=duration + rng.randint(1, 9))
    end = rng.choice(["\n", "\r\n"])
    log = end.join(lines) + end if status == "ok" else ""
    conclusion = steps[-1]["conclusion"]
    if conclusion == "skipped":
        conclusion = "success"
    return dict(id=job["id"], name=job["name"], conclusion=conclusion,
                steps=steps, log_status=status, log=log)


def project(rng, plan, stratum, index):
    """Mask telemetry without changing any simulated execution."""
    history, omitted, unavailable = [], [], []
    conflict = stratum == "conflict"
    for trial in plan["trials"]:
        number = trial["number"]
        if plan["missing_attempt"] and number == plan["focus"]:
            omitted.append(number)
            continue
        jobs = []
        for job in trial["jobs"]:
            hidden = (stratum in HIDDEN and not plan["missing_attempt"]
                      and (job["focus"] or index % 3 == 1 or
                           (index % 3 == 0 and rng.random() < .5)))
            if hidden:
                unavailable.append(job["id"])
            jobs.append(job_input(rng, job, plan, stratum if hidden else "ok", conflict,
                                  stratum in ("normal", "multiple_attempts") and rng.random() < .12))
        history.append(dict(number=number, expected_jobs=len(jobs), jobs=jobs))
    received = [j for a in history for j in a["jobs"] if j["log"]]
    visibility = "full"
    if conflict:
        visibility = "conflicting"
    if stratum in HIDDEN:
        visibility = "partial" if received else "unobservable"
    run = dict(id=plan["id"], workflow=".github/workflows/build.yml",
               created=stamp(plan["created"]), yaml=plan["yaml"],
               attempts=len(plan["trials"]), history=history)
    return dict(repo="example/project", runs=[run]), visibility, omitted, unavailable


def generate(stratum, split, index, seed=SEED):
    uid = sha(f"{seed}/{split}/{stratum}/{index}".encode())[:16]
    rng = random.Random(int(uid, 16))
    plan = design(rng, stratum, split, index)
    component, tag = plan["action"].split("@")
    incident = dict(version="1", id="lab-2025", title="Simulated supply chain incident",
                    description="Inert synthetic commit identifiers.",
                    components=[dict(repo=component, refs=[tag], shas=plan["bad"])],
                    start=stamp(plan["created"] - timedelta(hours=rng.randint(1, 128))),
                    end=stamp(plan["created"] + timedelta(hours=rng.randint(9, 196))),
                    advisories=["LAB"], sources=["https://example.org/lab"],
                    verified="2026-12-30", confidence="verified",
                    limitations="Synthetic evidence only.")
    current = plan["yaml"]
    if rng.random() < .35:
        current = current.replace(plan["action"], "example/replacement@v2")
    data, visibility, omitted, unavailable = project(rng, plan, stratum, index)
    positive = bool(plan["actual"])
    visible = any(a not in omitted and j not in unavailable for a, j, _ in plan["actual"])
    # Scope expectations are independent of a specific detector's serialization.
    expected = dict(execution="OBSERVED", match="NO_KNOWN_MATCH",
                    completeness="COMPLETE_WITHIN_SCOPE", verdict="NO_MATCH_OBSERVED")
    if positive:
        expected.update(match="EXACT_KNOWN_BAD_MATCH", verdict="KNOWN_BAD_EXECUTION")
    if stratum == "skipped":
        expected.update(execution="SKIPPED", match="EXACT_KNOWN_BAD_MATCH",
                        verdict="SKIPPED_ACTION")
    if omitted or unavailable:
        expected.update(completeness="INCOMPLETE")
        if not visible:
            expected.update(execution="UNKNOWN", match="UNKNOWN", verdict="INCONCLUSIVE")
    if stratum == "conflict":
        expected.update(execution="CONFLICTING", match="UNKNOWN",
                        completeness="CONFLICTING", verdict="CONFLICTING_EVIDENCE")
    if stratum == "integrity":
        expected.update(trusted_modified="REJECT", trusted_intact="ACCEPT")
    gap = "missing_attempt" if omitted else stratum + "_log" if unavailable else None
    return dict(id=uid, seed=int(uid, 16), split=split, stratum=stratum,
                description=f"{len(plan['trials'])} attempt(s), {stratum.replace('_',' ')}, "
                            f"{visibility} telemetry",
                provenance="dataset.py/design, pre-projection schedule",
                visibility=visibility, truth=positive, executed=plan["actual"],
                expected=expected, omitted_attempts=omitted, unavailable_jobs=unavailable,
                expected_gap=gap, data=data, current=current, incident=incident,
                mutation=index % 5 if stratum == "integrity" else None)


def cases(split):
    for stratum in STRATA:
        for index in range(SPLITS[split]):
            yield generate(stratum, split, index)


def packed(split):
    return b"".join(canonical(row) for row in cases(split))


def read_cases(directory=ROOT / "corpus"):
    lock = json.loads((directory / "lock.json").read_text())
    for split in SPLITS:
        with gzip.open(directory / f"{split}.jsonl.gz") as f:
            data = f.read()
        if sha(data) != lock["sha256"][split]:
            raise ValueError("corpus changed: " + split)
        yield from map(json.loads, data.splitlines())


def freeze(directory, check=False):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "lock.json"
    digests = {}
    for split in SPLITS:
        raw = packed(split)
        digests[split] = sha(raw)
        file = directory / f"{split}.jsonl.gz"
        if not path.exists() and not check:
            with file.open("xb") as dst, gzip.GzipFile(filename="", mode="wb",
                                                       fileobj=dst, mtime=0) as out:
                out.write(raw)
        elif gzip.decompress(file.read_bytes()) != raw:
            raise ValueError(f"generation drift for {split}, version new datasets separately")
    lock = canonical(dict(version=VERSION, seed=SEED, sha256=digests))
    if path.exists() or check:
        if path.read_bytes().replace(b"\r\n", b"\n") != lock:
            raise ValueError("lock mismatch, create a new version")
    else:
        with path.open("xb") as f:
            f.write(lock)
    print(lock.decode().strip())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directory", type=Path, default=ROOT / "corpus")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    freeze(args.directory, args.check)

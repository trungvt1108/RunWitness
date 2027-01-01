"""Offline collection and lossy archive recovery. No expected decisions."""
import json
import random
from hashlib import sha256
from schedule import stamp, digest


def body(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()


def checksum(blob):
    return sha256(blob).hexdigest()


def render(plan, incident, family, variant, seed):
    rng = random.Random("collection/" + str(seed))
    component = incident["components"][0]
    root = "/".join(filter(None, [component["repo"], component["path"]]))
    hint = root + "@" + component["refs"][0]
    sha = component["shas"][0]
    missing = ["missing", "expired", "denied", "unknown"]
    source = dict(version="1", repo=plan["repo"], collected=stamp(1800000),
                  expected_runs=len(plan["runs"]), runs=[])
    attestations = []
    # Losses apply to channels, not to the simulated execution.
    def capture(job):
        events = job["events"]
        status = "ok"
        drop = set()
        loss = rng.randrange(16)
        if job["primary"]:
            if family == "opaque":
                status, drop = rng.choice(missing), {"steps"}
            elif family == "compound":
                drop.update(rng.sample(["setup", "headers", "clock", "slice"], 3))
                if variant % 2:
                    status = rng.choice(missing)
            elif family == "post_fragment":
                drop.update(["body", "headers"])
                if variant % 2:
                    drop.add("setup")
            elif family == "duplicate_names" and variant % 3:
                drop.add("slice")
                if variant % 2:
                    drop.add("headers")
            elif family == "archive":
                if variant % 2:
                    status = rng.choice(missing)
            elif family == "prose" and variant % 3:
                drop.add(rng.choice(["setup", "headers", "steps"]))
            elif family != "disagreement":
                if loss == 0:
                    status = rng.choice(missing)
                elif loss <= 4:
                    drop.add(rng.choice(["headers", "setup", "clock", "slice"]))
        elif family == "archive" and variant % 2 == 0:
            status = rng.choice(missing)
        elif family != "archive" and loss < 2:
            status = rng.choice(missing)

        def clock(t):
            if family == "precision":
                return stamp(t, rng.choice([3, 6, 7, 9] if t % 1000 else [0, 3, 6, 7, 9]))
            return stamp(t, 3)

        wire = dict(id=job["id"], name=job["name"], status="completed",
                    start=clock(events[0]["begin"]), end=clock(events[-1]["finish"]),
                    conclusion=job["conclusion"], log_status=status, steps=[])
        if job["conclusion"] == "cancelled":
            wire["cancellation_cause"] = rng.choice(["user", "concurrency", "unknown"])
        lines = []

        def emit(t, message):
            lines.append(clock(t) + " " + message)

        setup = events[0]["begin"]
        emit(setup, "Current runner version: '2.331.0'")
        for key, commit in job["checkout"].items():
            if "setup" in drop:
                continue
            if rng.random() < .33:
                emit(setup, f"##[group]Download immutable action package '{key}'")
                emit(setup, "Source commit SHA: " + commit.upper())
                emit(setup, "##[endgroup]")
            else:
                emit(setup, f"Download action repository '{key}' (SHA:{commit})")
            if family == "disagreement" and job["primary"] and key.startswith(component["repo"]+"@"):
                conflict = digest(commit) if commit == sha else sha
                emit(setup, f"Download action repository '{key}' (SHA:{conflict})")

        if family == "prose" or rng.random() < .13:
            emit(setup, f"Guide: Download action repository '{hint}' (SHA:{sha})")
            emit(setup, "Example output: ##[group]Run " + hint)
            emit(setup, "Post " + hint + " listed in changelog")
        candidates = [i for i, e in enumerate(events) if e["phase"] == "main" and
                      e["action"].split("@")[0] == root]
        lost = rng.choice(candidates) if candidates else None
        for index, event in enumerate(events):
            phase = event["phase"]
            begin, finish = event["begin"], event["finish"]
            if "steps" not in drop and not ("body" in drop and phase in ("main", "pre", "shell")):
                if "slice" not in drop or index != lost:
                    step = dict(number=index + 1, name=event["name"], conclusion=event["result"])
                    if "clock" not in drop:
                        step.update(start=clock(begin), end=clock(finish))
                    wire["steps"].append(step)
            if event["result"] == "skipped":
                continue
            if phase == "main" and "headers" not in drop:
                emit(begin, "##[group]Run " + event["action"])
                emit(begin, "##[endgroup]")
            if phase == "shell" and "body" not in drop:
                emit(begin, "##[group]Run echo ready")
                emit(begin, "##[endgroup]")
            if phase == "post":
                emit(begin, "Post job cleanup.")
            if phase == "pre" and "body" not in drop:
                emit(begin, "Preparing workspace")
            if phase == "finish":
                emit(finish, "Finishing job")
        if status == "ok":
            wire["log"] = rng.choice(["\r\n", "\n"]).join(lines) + "\n"
        rng.shuffle(wire["steps"])
        return wire

    for run in plan["runs"]:
        workflow = body(run["definition"]).decode()
        wire = dict(id=run["id"], workflow=run["workflow"], head=run["head"],
                    created=stamp(-120000), attempts=len(run["history"]), history=[],
                    event=run["definition"]["on"], yaml=workflow)
        if (family == "compound" and variant % 3 == 0 or
                family in ("nested", "local") and variant % 5 == 1 and wire["event"] == "workflow_call"):
            del wire["yaml"]
        if "yaml" in wire:
            attestations.append(dict(repo=source["repo"], head=wire["head"], path=wire["workflow"],
                                     sha256=checksum(workflow.encode())))
        source["runs"].append(wire)
        for attempt in run["history"]:
            if family == "lost_attempt" and attempt["number"] == 1:
                continue
            jobs = [capture(job) for job in attempt["jobs"]]
            expected = len(jobs)
            if family == "compound" and jobs and variant % 4 == 0:
                jobs.pop(0)
            rng.shuffle(jobs)
            wire["history"].append(dict(number=attempt["number"], expected_jobs=expected, jobs=jobs))
        rng.shuffle(wire["history"])
    rng.shuffle(source["runs"])
    return source, attestations

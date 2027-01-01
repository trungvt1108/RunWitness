import hashlib
import json
import random
from datetime import datetime, timedelta, timezone

SEED = 73190482
FAMILIES = (
    "ordinary", "pinned", "alternate_ref", "other_repository", "subdirectory",
    "cancel_before", "cancel_during", "cancel_after", "cancel_uncertain",
    "post_cleanup", "post_only", "setup_only", "conditional_skip",
    "fail_fast", "matrix", "rerun", "missing_attempt", "missing_job",
    "multiple_calls", "identical_steps", "identical_jobs", "missing_log",
    "missing_steps", "missing_setup", "conflicting_sha", "pin_conflict",
    "timestamp_conflict", "timestamp_boundary", "reusable_workflow",
    "historical_revision", "nested_action", "nested_unresolved",
    "partial_log", "cross_attempt", "cross_job", "outside_window",
)


def stamp(t):
    return t.isoformat().replace("+00:00", "Z")


def token(rng, digits=40):
    return format(rng.getrandbits(4 * digits), "0%dx" % digits)


def schedule(rng, family, index):
    base = datetime(2025, 3, 1, tzinfo=timezone.utc) + timedelta(
        seconds=rng.randrange(180 * 86400)
    )
    repo = rng.choice(("meadow/format", "paper/inspect", "cobalt/report"))
    ref = rng.choice(("stable", "v2", "release/one"))
    bad, second, clean, other = [token(rng) for _ in range(4)]
    incident = {
        "version": "1", "id": "offline-lab", "title": "Synthetic action revision",
        "description": "Inert offline fixture.",
        "components": [{"repo": repo, "refs": [ref], "shas": [bad, second]}],
        "start": stamp(base - timedelta(hours=2)),
        "end": stamp(base + timedelta(hours=5)),
        "advisories": ["LAB"], "sources": ["https://example.org/lab"],
        "verified": "2026-01-01", "confidence": "verified",
        "limitations": "Synthetic evidence only.",
    }
    if family == "outside_window":
        base += timedelta(days=rng.choice((-2, 2)))

    revision = rng.choice((bad, second)) if index % 2 else clean
    action = repo + "@" + ref
    if family in ("pinned", "pin_conflict"):
        action = repo + "@" + revision
    elif family == "alternate_ref":
        action = repo + "@preview"
    elif family == "subdirectory":
        action = repo + "/tools/report@" + ref
    elif family == "other_repository":
        action = "birch/" + repo.split("/")[1] + "@" + ref

    wrapper = "orchard/bundle@v1"
    neighbor = "willow/summary@main"
    reusable = "orchard/flows/.github/workflows/check.yml@main"
    matrix = family in ("matrix", "fail_fast")
    twins = family in ("identical_jobs", "cross_job")
    repeats = family in ("multiple_calls", "identical_steps")
    nested = family in ("nested_action", "nested_unresolved")
    attempts = 2 if family in ("rerun", "missing_attempt", "cross_attempt") else 1
    runner = rng.choice(("ubuntu-latest", "windows-latest", "macos-latest"))
    label = rng.choice(("Inspect", "Build", "Review"))
    lanes = rng.sample(["red", "blue", "green", "gold"], rng.randint(2, 4))
    names = [label + " (" + lane + ")" for lane in lanes] if matrix else [label]
    if twins:
        names.append(label)
    elif family == "missing_job":
        names.append("Summary")

    definitions = []
    for k in range(1 if matrix else len(names)):
        use = neighbor if k and twins else wrapper if nested else action
        calls = [use, use] if repeats else [use]
        definitions.append({
            "key": ("build", "review")[k],
            "name": label if matrix else names[k],
            "calls": calls,
            "titles": ["Inspect files" if family == "identical_steps"
                       else "Run " + u for u in calls],
        })

    history = []
    for number in range(1, attempts + 1):
        origin = base + timedelta(minutes=(number - 1) * 30 + rng.randint(5, 30))
        jobs = []
        for k, name in enumerate(names):
            definition = definitions[0 if matrix else k]
            sha = revision
            if family in ("rerun", "missing_attempt", "cross_attempt") and number == 1:
                sha = clean if revision != clean else bad
            if matrix and family == "matrix" and k:
                sha = rng.choice((clean, bad, second))

            start = origin + timedelta(seconds=rng.randrange(5))
            if family == "fail_fast":
                start = origin
            steps = []
            downloads = []
            calls = []

            def step(title, result, offset, duration, group=None):
                item = dict(name=title, conclusion=result, start=start + timedelta(seconds=offset),
                            end=start + timedelta(seconds=offset + duration), group=group)
                steps.append(item)
                return item

            setup = step("Set up job", "success", 0, 12)
            for use in dict.fromkeys(definition["calls"]):
                downloads.append((use, other if use in (wrapper, neighbor) else sha))
            if nested:
                downloads.append((action, sha))

            before = family == "cancel_before" or (family == "fail_fast" and k > 0)
            during = family in ("cancel_during", "cancel_uncertain")
            after = family == "cancel_after"
            skipped = family in ("conditional_skip", "post_only")
            if family == "setup_only":
                setup["conclusion"] = "cancelled"
                result = "cancelled"
            else:
                step("Run echo ready", "cancelled" if before else "success",
                     14, 12 if before else 5, "echo ready")
                offset = 22 if not before else 27
                result = "cancelled" if before or during or after else "success"
                for pos, (use, title) in enumerate(zip(definition["calls"], definition["titles"])):
                    omit = before or skipped or (repeats and pos == 0 and index % 3 == 0)
                    outcome = "skipped" if omit else "success"
                    if not omit:
                        if during:
                            outcome = "cancelled"
                        elif family == "fail_fast" and k == 0:
                            outcome = "failure"
                        elif family == "ordinary" and index % 3 == 1:
                            outcome = "failure"
                        if outcome == "failure":
                            result = "failure"
                    duration = 0 if omit else 4 if family == "fail_fast" else rng.randint(7, 21)
                    current = step(title, outcome, offset, duration, None if omit else use)
                    if not omit:
                        calls.append((use, other if use in (wrapper, neighbor) else sha, current))
                        if nested:
                            calls.append((action, sha, current))
                    offset += duration + 3
                if after or family == "post_only":
                    step("Run echo done", "cancelled" if after else "success",
                         offset, 6, "echo done")
                    offset += 9
                if family in ("post_cleanup", "post_only"):
                    step("Post Run " + action, "success", offset, 6, action)
                    offset += 9
                if result != "cancelled":
                    step("Complete job", "success", offset, 2)

            loss = family
            if family == "cross_attempt":
                loss = "missing_setup" if number == 2 else "ordinary"
            if family == "cross_job":
                loss = "missing_setup" if k == 0 else "ordinary"
                if k == 1:
                    downloads.append((action, sha))
            jobs.append(dict(
                id=rng.randrange(10**9, 10**12), name=name, start=start,
                end=steps[-1]["end"], result=result, steps=steps, calls=calls,
                downloads=downloads, loss=loss, hidden=family == "missing_job" and k == 1,
                fraction=rng.choice(("", ".042", ".125000000")),
            ))
        rng.shuffle(jobs)
        history.append(dict(number=number, jobs=jobs,
                            hidden=family == "missing_attempt" and number == 1))
    return dict(
        family=family, incident=incident, base=base, action=action, clean=clean,
        bad=bad, history=history, definitions=definitions, runner=runner,
        lanes=lanes if matrix else [], reusable=reusable, nested=nested,
        run_id=rng.randrange(10**7, 10**10), head=token(rng),
        project=rng.choice(("elm/manual", "maple/papers", "oak/notebook")),
        workflow=rng.choice(("checks", "review", "build")),
    )


def oracle(plan):
    component = plan["incident"]["components"][0]

    def in_scope(use, sha):
        path = use.split("@")[0].split("/")
        return len(path)==2 and "/".join(path) == component["repo"] and sha in component["shas"]

    execution = any(
        in_scope(use, sha)
        for attempt in plan["history"] for job in attempt["jobs"]
        for use, sha, _ in job["calls"]
    )
    uncertain = []
    for attempt in plan["history"]:
        if attempt["hidden"]:
            uncertain.append("An entire attempt is unavailable.")
            continue
        for job in attempt["jobs"]:
            if job["hidden"]:
                uncertain.append("An expected job is unavailable.")
                continue
            reason = {
                "missing_log": "The job log is unavailable.",
                "partial_log": "The log ends before the action steps.",
                "missing_steps": "Step records are unavailable.",
                "missing_setup": "The job lacks its setup resolution.",
                "setup_only": "Preparation alone cannot establish invocation.",
                "post_only": "Only a cleanup group names the action.",
                "cancel_uncertain": "Cancellation lacks an invocation marker.",
                "conflicting_sha": "Setup reports incompatible revisions for one use.",
                "pin_conflict": "The downloaded revision contradicts the pinned commit.",
                "timestamp_conflict": "The invocation timestamp contradicts step order.",
                "timestamp_boundary": "The marker falls on a shared step boundary.",
                "identical_steps": "Repeated display names obscure call attribution.",
                "identical_jobs": "Two definitions share the same job name.",
                "reusable_workflow": "The called workflow definition is unavailable.",
                "historical_revision": "The historical workflow revision is unavailable.",
                "nested_unresolved": "The inner action lacks a revision binding.",
                "nested_action": "The inner invocation has no independent step record.",
                "subdirectory": "Root indicator does not establish the affected handler in a different component.",
            }.get(job["loss"])
            if reason:
                uncertain.append(reason)
                continue
            for use, sha, step in job["calls"]:
                if in_scope(use, sha):
                    assert execution
                    return execution, "positive", (
                        "A distinct action step began with a matching repository and "
                        "commit resolved in the same job and attempt."
                    )
    if uncertain:
        return execution, "abstain", uncertain[0]
    assert not execution
    return False, "negative", (
        "Complete job evidence accounts for every call. Each scoped use was "
        "skipped or ran at a different commit."
    )


def workflow_yaml(plan):
    if plan["family"] == "historical_revision":
        return None
    lines = ["on: workflow_dispatch", "jobs:"]
    for definition in plan["definitions"]:
        lines.append("  " + definition["key"] + ":")
        if plan["family"] == "reusable_workflow":
            lines.append("    uses: " + plan["reusable"])
            continue
        if plan["lanes"]:
            lines.extend([
                "    strategy:",
                "      fail-fast: " + ("true" if plan["family"] == "fail_fast" else "false"),
                "      matrix:",
                "        lane: " + json.dumps(plan["lanes"]),
            ])
        lines.extend(["    name: " + definition["name"],
                      "    runs-on: " + plan["runner"], "    steps:",
                      "      - run: echo ready"])
        for use, title in zip(definition["calls"], definition["titles"]):
            lines.append("      - uses: " + use)
            if title != "Run " + use:
                lines.append("        name: " + title)
            lines.append("        if: ${{ success() && vars.ENABLED != 'off' }}")
        if plan["family"] in ("cancel_after", "post_only"):
            lines.append("      - run: echo done")
    return "\n".join(lines) + "\n"


def render_job(plan, job):
    loss = job["loss"]
    steps = []
    lines = []

    def log(t, message):
        lines.append(stamp(t)[:-1] + job["fraction"] + "Z " + message)

    def download(t, use, sha):
        log(t, "Download action repository '%s' (SHA:%s)" % (use, sha))

    for number, item in enumerate(job["steps"], 1):
        steps.append(dict(number=number, name=item["name"], conclusion=item["conclusion"],
                          start=stamp(item["start"]), end=stamp(item["end"])))
    if loss != "missing_setup":
        log(job["start"], "Current runner version: '2.321.0'")
        for i, (use, sha) in enumerate(job["downloads"]):
            if loss == "nested_unresolved" and use == plan["action"]:
                continue
            different = plan["clean"] if sha != plan["clean"] else plan["bad"]
            when = job["start"] + timedelta(seconds=2 + 2 * i)
            download(when, use, different if loss == "pin_conflict" else sha)
            if loss == "conflicting_sha":
                download(when + timedelta(seconds=1), use, different)

    if loss != "partial_log":
        for i, item in enumerate(job["steps"]):
            use = item["group"]
            if not use or (loss == "cancel_uncertain" and use == plan["action"]):
                continue
            t = item["start"] + timedelta(seconds=1)
            if use == plan["action"] and loss == "timestamp_conflict":
                t = job["start"] + timedelta(seconds=6)
            elif use == plan["action"] and loss == "timestamp_boundary":
                t = item["start"]
                steps[i - 1]["end"] = stamp(t)
            log(t, "##[group]Run " + use)
            log(t + timedelta(seconds=1), "##[endgroup]")
            if plan["nested"] and use == "orchard/bundle@v1":
                log(t + timedelta(seconds=2), "##[group]Run " + plan["action"])
                log(t + timedelta(seconds=3), "##[endgroup]")
            elif use.startswith("echo "):
                log(t + timedelta(seconds=2), use[5:])
    output = dict(id=job["id"], name=job["name"], conclusion=job["result"],
                  start=stamp(job["start"]), end=stamp(job["end"]),
                  steps=[] if loss == "missing_steps" else steps,
                  log_status="missing" if loss == "missing_log" else "ok")
    if loss != "missing_log":
        output["log"] = "\r\n".join(lines) + "\r\n"
    return output


def render(plan):
    run = dict(id=plan["run_id"], workflow=".github/workflows/" + plan["workflow"] + ".yml",
               created=stamp(plan["base"]), attempts=len(plan["history"]), history=[],
               head=plan["head"], event="workflow_dispatch", branch="main")
    yaml = workflow_yaml(plan)
    if yaml is not None:
        run["yaml"] = yaml
    for attempt in plan["history"]:
        if not attempt["hidden"]:
            run["history"].append(dict(
                number=attempt["number"], expected_jobs=len(attempt["jobs"]),
                jobs=[render_job(plan, job) for job in attempt["jobs"] if not job["hidden"]],
            ))
    return {"repo": plan["project"], "runs": [run]}


def main():
    rng = random.Random(SEED)
    cases = [(family, i) for family in FAMILIES for i in range(48)]
    rng.shuffle(cases)
    for serial, (family, index) in enumerate(cases):
        plan = schedule(rng, family, index)
        execution, decision, explanation = oracle(plan)
        opaque = hashlib.sha256(("%d/%d" % (SEED, serial)).encode()).hexdigest()[:24]
        record = dict(id=opaque, family=family, data=render(plan), incident=plan["incident"],
                      execution=execution, decision=decision, explanation=explanation)
        print(json.dumps(record, separators=(",", ":")))


if __name__ == "__main__":
    main()

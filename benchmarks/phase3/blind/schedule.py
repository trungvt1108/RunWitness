"""Fictional workflow timeline. No dependence on log syntax or detection rules."""
import hashlib
import random
from datetime import datetime, timedelta, timezone

FAMILIES = (
    "duplicate_names equal_times precision repetition refs paths pre_only main_only "
    "post_fragment cleanup_failure post_cancel local nested matrix subset_retry "
    "lost_attempt archive foreign disagreement opaque prose compound"
).split()
BASE = datetime(2026, 4, 18, 9, tzinfo=timezone.utc)
WORDS = "birch denim dune cedar ember fjord glaze hazel indigo jet kestrel lunar".split()
NAMES = ["Build", "Check package", "Stage files", "Prepare cache", "Bundle", "Inspect", "Index"]
REFS = ["v3", "stable", "release/next", "v3.1.4", "trunk", "beta-2"]
LANES = ["ubuntu-24.04", "windows-2022", "macos-14", "ubuntu-22.04"]


def stamp(ms, digits=3):
    point = BASE + timedelta(milliseconds=ms)
    fraction = "." + f"{point.microsecond:06d}000"[:digits] if digits else ""
    return point.strftime("%Y-%m-%dT%H:%M:%S") + fraction + "Z"


def digest(value):
    return hashlib.sha1(value.encode()).hexdigest()


def scenario(seed, family, variant):
    rng = random.Random(seed)
    owner, project, action, folder = rng.sample(WORDS, 4)
    repo = f"{owner}/{project}-kit" if seed.startswith("f") else f"{owner}/{project}-module"
    path = rng.choice(["", "tools/" + action, action, "src/" + folder + "/package"])
    root = repo + ("/" + path if path else "")
    ref, other = rng.sample(REFS, 2)
    affected = digest(seed + "/" + repo + ":" + ref + ":" + folder)
    duration = rng.choice([300000, 600000, 900000])
    component = dict(repo=repo, path=path, refs=[ref], shas=[affected])
    incident = dict(version="1", id="RW-" + affected[:10], title="Build dependency review",
                    description="Review workflow activity during the specified interval.",
                    components=[component], start=stamp(0, 0), end=stamp(duration, 0),
                    advisories=[], sources=[], verified="2026-04-20", confidence="verified",
                    limitations="Scope is limited to the listed component.")
    foreign = "orbit-" + repo
    alternate = repo + "/" + rng.choice(["lib", "tools", "pack/unix", "tools/cache"])
    actions = [root + "@" + ref, root + "@" + other, alternate + "@" + ref,
               foreign + "@" + ref, "alder/check@v1", "sparrow/archive@v5"]
    mode = variant % 8
    if mode == 6:
        actions[0] = root + "@" + affected
    if mode == 7:
        actions[0] = root + "@" + digest(repo + other)
    if family == "foreign":
        actions[0] = foreign + "@" + ref
    if family == "paths" and mode % 3 == 0:
        actions[0] = alternate + "@" + ref

    # Only final graphs can contain concurrent peers targeting the same dependency.
    peer = seed.startswith("f") and variant % 7 in (1, 4) and family not in (
        "opaque", "foreign", "pre_only", "main_only", "post_fragment", "archive", "compound")
    head = digest(str(seed))
    base_id = rng.randrange(10000000, 99000000)
    start = rng.choice([12000, 43000, 78000, 105000])
    if family in ("precision", "equal_times") or variant % 11 == 4:
        start = rng.choice([-60000, -9000, -6000, duration - 9000, duration + 8000, 0])
    runs, calls = [], []
    customer = rng.choice(WORDS) + "-team/" + rng.choice(WORDS) + "-service"

    def definition(key, primary):
        label = rng.choice(NAMES)
        choices = [0] if primary else [rng.choice([3, 4, 5])]
        repeats = {"duplicate_names": rng.choice([1, 2, 4]), "refs": 1,
                   "paths": 2, "repetition": 0}
        if primary and family in repeats:
            choices.append(repeats[family])
        if primary and family in ("duplicate_names", "refs", "paths", "prose", "opaque", "disagreement"):
            actions[0] = root + "@" + ref
        if primary and rng.random() < .52:
            choices.append(rng.choice([2, 3, 4, 5] if family == "foreign" else range(6)))
        choices.extend(rng.choices([3, 4, 5], k=rng.randrange(3)))
        rng.shuffle(choices)
        steps = []
        for index in choices:
            name = rng.choice([rng.choice(NAMES), "", label])
            if primary and family == "duplicate_names" and index in (0, 1, 2, 4):
                name = label
            step = {"uses": actions[index]}
            if name:
                step["name"] = name
            if index in (0, 1) or rng.random() < .45:
                step["if"] = rng.choice(["success()", "always()", "github.ref_name == 'main'"])
            steps.append(step)
        for _ in range(rng.randrange(3)):
            steps.insert(rng.randrange(len(steps) + 1),
                         dict(name=rng.choice(["Check disk", "List files", "Print version"]),
                              run="echo ready"))
        spec = {"runs-on": rng.choice(LANES), "name": key, "steps": steps}
        if primary and (family == "matrix" or variant % 9 == 3):
            spec["strategy"] = {"matrix": {"os": rng.sample(LANES, rng.randint(2, 4))}}
            spec["runs-on"] = "$" + "{{ matrix.os }}"
        return spec

    def play(name, spec, t, profile, primary):
        job_id = rng.randrange(100000000, 999999999)
        safe = digest(seed + "/checkout/" + str(job_id))
        version = affected if profile in (0, 2, 3, 5, 6) else safe
        events, checkout, cleanup = [], {}, []
        tick = t
        equal = family == "equal_times" or rng.random() < .09
        outcome = "success"

        def enter(phase, label, action="", result="success"):
            nonlocal tick, outcome
            span = rng.choice([1000, 2000, 4000, 7000])
            if equal and phase != "setup" or result == "skipped":
                span = 0
            events.append(dict(phase=phase, name=label, action=action, result=result,
                               begin=tick, finish=tick + span))
            tick += span
            if result in ("failure", "cancelled"):
                outcome = result

        enter("setup", "Set up job")
        for step in spec["steps"]:
            if "uses" not in step:
                continue
            base, tag = step["uses"].split("@")
            package = "/".join(base.split("/")[:2])
            key = package + "@" + tag
            sha = digest(key)
            if package == repo:
                sha = version if tag == ref else safe
                if tag == other and profile == 4:
                    sha = affected
            checkout[key] = tag if len(tag) == 40 else sha

        occurrences = 0
        for step in spec["steps"]:
            if "run" in step:
                enter("shell", step["name"], result="skipped" if outcome != "success" else "success")
                continue
            action = step["uses"]
            label = step.get("name", "Run " + action)
            target = action.split("@")[0] == root
            occurrences += int(target)
            skip = (outcome != "success" and step.get("if") != "always()") or (rng.random() < .16 and "if" in step)
            pre, post = rng.random() < .2, rng.random() < .36
            main, last = "success", "success"
            if target:
                skip = profile == 2 or (occurrences > 1 and rng.random() < .45)
                if family == "repetition":
                    skip = (occurrences + variant) % 3 == 0
                if family == "pre_only":
                    skip, pre, post = occurrences > 1, True, False
                if family == "main_only":
                    pre = post = False
                if family in ("post_fragment", "cleanup_failure", "post_cancel"):
                    skip, post = False, True
                    last = {"cleanup_failure": "failure", "post_cancel": "cancelled"}.get(
                        family, "success")
                if family == "opaque":
                    skip, pre, post = False, False, False
                if profile == 3 and family != "opaque":
                    main = "failure"
            if skip:
                enter("main", label, action, "skipped")
                continue
            if pre:
                enter("pre", "Pre " + label, action,
                      "failure" if target and family == "pre_only" else "success")
            if target and family == "pre_only":
                enter("main", label, action, "skipped")
                continue
            enter("main", label, action, main)
            if post:
                cleanup.append(("post", "Post " + label, action, last))
        for args in reversed(cleanup):
            enter(*args)
        enter("finish", "Complete job")
        return dict(id=job_id, name=name, conclusion=outcome, checkout=checkout,
                    events=events, primary=primary)

    def build(pathname, depth):
        workflow = {"on": "workflow_call" if depth else "workflow_dispatch", "jobs": {}}
        definitions = workflow["jobs"]
        key = rng.choice(["prepare", "verify", "assemble", "test"])
        if depth:
            child = ".github/workflows/" + rng.choice(WORDS) + str(depth) + ".yml"
            definitions["dispatch"] = {"uses": "./" + child}
            calls.append(dict(caller=pathname, callee=child, revision=head))
        else:
            definitions[key] = definition(key, True)
        if family in ("archive", "subset_retry") or rng.random() < .44:
            definitions["lint"] = definition("lint", False)
        if peer and not depth:
            definitions["package"] = definition("package", True)
            if variant % 7 == 4:
                definitions["package"]["needs"] = key
                definitions["package"]["if"] = "always()"
        attempts = rng.choice([2, 3]) if family in ("subset_retry", "lost_attempt") else 1
        if family == "subset_retry" and attempts == 3 and "strategy" not in definitions[key]:
            attempts = 2
        run = dict(id=base_id + len(runs), workflow=pathname, head=head,
                   definition=workflow, history=[])
        runs.append(run)
        for number in range(1, attempts + 1):
            jobs = []
            for name, spec in definitions.items():
                if "steps" not in spec or (number > 1 and name == "lint"):
                    continue
                lanes = spec.get("strategy", {}).get("matrix", {}).get("os", [None])
                if number > 1 and len(lanes) > 1:
                    lanes = rng.sample(lanes, rng.randint(1, len(lanes) - 1))
                for index, lane in enumerate(lanes):
                    label = name if lane is None else f"{name} ({lane})"
                    offset = 90000 * (number - 1) + 1000 * rng.randrange(4)
                    if family == "precision":
                        offset += rng.choice([0, 1, 12, 250, 999])
                    profile = mode if not index and number == 1 and name == key else rng.randrange(8)
                    if "needs" in spec:
                        offset += 60000
                    jobs.append(play(label, spec, start + offset, profile, name != "lint"))
            run["history"].append(dict(number=number, jobs=jobs))
        if depth:
            build(child, depth - 1)

    build(".github/workflows/ci.yml", {"local": 1, "nested": 2}.get(family, 0))
    return incident, dict(repo=customer, runs=runs, calls=calls)


def truth(plan, incident):
    """Evaluate entered actions on the complete timeline, before collection losses."""
    part = incident["components"][0]
    start, end = [(datetime.fromisoformat(incident[k]) - BASE).total_seconds() * 1000
                  for k in ("start", "end")]
    hits = []
    for run in plan["runs"]:
        for attempt in run["history"]:
            for job in attempt["jobs"]:
                for n, event in enumerate(job["events"], 1):
                    if not event["action"] or event["result"] == "skipped":
                        continue
                    path, tag = event["action"].split("@")
                    package = "/".join(path.split("/")[:2])
                    sha = job["checkout"][package + "@" + tag]
                    if (path == "/".join(filter(None, [part["repo"], part["path"]]))
                            and sha in part["shas"] and start <= event["begin"] <= end):
                        hits.append([run["id"], attempt["number"], job["id"], n, event["phase"]])
    return dict(entered=hits, main=any(hit[-1] == "main" for hit in hits))

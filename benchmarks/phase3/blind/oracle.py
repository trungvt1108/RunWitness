"""Independent evidentiary adjudication over the small v1 import dialect only."""
from collections import defaultdict
from datetime import datetime
from itertools import combinations
import json
import re

DOWNLOAD = re.compile(r"Download action repository '([^']+)' \(SHA:([0-9A-Fa-f]{40})\)")
PACKAGE = re.compile(r"##\[group\]Download immutable action package '([^']+)'")
COMMIT = re.compile(r"Source commit SHA: ([0-9A-Fa-f]{40})")
HEADER = re.compile(r"##\[group\]Run ([a-zA-Z0-9./_-]+@[a-zA-Z0-9./+_~-]+)")
YES, NO, GAP = "positive", "negative", "abstain"


def instant(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def observations(job):
    """Read only anchored records retained by the importer for the published dialect."""
    pins = defaultdict(set)
    groups = []
    pending = None
    if job["log_status"] == "ok":
        for line in job["log"].splitlines():
            when, message = line.split(" ", 1)
            ts = instant(when)
            if match := DOWNLOAD.fullmatch(message):
                pins[match[1]].add(match[2].lower())
            elif match := PACKAGE.fullmatch(message):
                pending = match[1]
            elif pending and (match := COMMIT.fullmatch(message)):
                pins[pending].add(match[1].lower())
                pending = None
            elif match := HEADER.fullmatch(message):
                groups.append((match[1], ts))
    return pins, groups


def declarations(run):
    if not run.get("yaml"):
        return None
    # JSON flow YAML is the full generated grammar. Drop non-projected fields.
    definitions = {}
    for key, spec in json.loads(run["yaml"])["jobs"].items():
        if "uses" in spec:
            # A local bridge is represented as an unsupported definition with no uses.
            continue
        definitions[spec.get("name", key)] = [
            (s.get("name", "Run " + s["uses"]), s["uses"])
            for s in spec["steps"] if "uses" in s
        ]
    return definitions


def bindings(uses, job, groups):
    """Intersect ordered subsequences of API rows and surviving main headers.

    Numeric gaps can hide uses. Equal clocks impose no additional ordering.
    Missing headers are allowed, but any retained header must be explainable.
    """
    labels = {name for name, _ in uses}
    steps = sorted(job["steps"], key=lambda st: st["number"])
    rows = [s for s in steps if s["name"] in labels]
    total = steps[-1]["number"] if steps and steps[-1]["name"] == "Complete job" else None
    for positions in combinations(range(len(uses)), len(rows)):
        if any(uses[i][0] != row["name"] for i, row in zip(positions, rows)):
            continue
        if total:
            # Between retained rows there must be room for all missing declarations.
            indices = [-1, *positions, len(uses)]
            numbers = [0, *(s["number"] for s in rows), total + 1]
            if any(b - a > d - c for a, b, c, d in
                   zip(indices, indices[1:], numbers, numbers[1:])):
                continue
        api = dict(zip(positions, rows))
        for locations in combinations(range(len(uses)), len(groups)):
            headers = dict(zip(locations, groups))
            if any(uses[i][1] != act for i, (act, _) in headers.items()):
                continue
            if any(i in headers and (row["conclusion"] == "skipped" or
                   "start" in row and instant(row["start"]) != headers[i][1])
                   for i, row in api.items()):
                continue
            yield api, headers


def assess(job, uses, target, affected, begin, end):
    if instant(job["end"]) < begin or instant(job["start"]) > end:
        return NO
    if uses is None:
        return GAP
    matches = [i for i, (_, a) in enumerate(uses) if a.split("@")[0] == target]
    if not matches:
        return NO
    versions, groups = observations(job)
    outcomes = set()
    for api, headers in bindings(uses, job, groups):
        state = NO
        for i in matches:
            action = uses[i][1]
            path, ref = action.split("@")
            package = "/".join(path.split("/")[:2])
            commits = set(versions[package + "@" + ref])
            if re.fullmatch("[0-9a-f]{40}", ref):
                commits.add(ref)
            row = api.get(i, {})
            if row.get("conclusion") == "skipped" or (commits and commits.isdisjoint(affected)):
                continue
            time = instant(row["start"]) if "start" in row else None
            if i in headers:
                time = headers[i][1]
            if time and not begin <= time <= end:
                continue
            inside = time is not None or (begin <= instant(job["start"]) and instant(job["end"]) <= end)
            entered = row.get("conclusion") in ("success", "failure")
            if entered and inside and commits and commits <= affected:
                state = YES
                break
            state = GAP
        outcomes.add(state)
    return next(iter(outcomes)) if len(outcomes) == 1 else GAP


def decide(source_bytes, incident_bytes):
    """Only these two serialized detector inputs may enter the proof."""
    source = json.loads(source_bytes)
    incident = json.loads(incident_bytes)
    part = incident["components"][0]
    target = part["repo"] + ("/" + part["path"] if part.get("path") else "")
    scope = (target, set(part["shas"]), instant(incident["start"]), instant(incident["end"]))
    decisions = []
    if len(source["runs"]) != source["expected_runs"]:
        decisions.append(GAP)
    for run in source["runs"]:
        definitions = declarations(run)
        if definitions is None or len(run["history"]) != run["attempts"]:
            decisions.append(GAP)
        for attempt in run["history"]:
            if len(attempt["jobs"]) != attempt["expected_jobs"]:
                decisions.append(GAP)
            for job in attempt["jobs"]:
                key = job["name"].split(" (")[0]
                uses = definitions.get(key) if definitions is not None else None
                decisions.append(assess(job, uses, *scope))
    if YES in decisions:
        return YES
    return GAP if GAP in decisions else NO

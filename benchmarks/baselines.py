"""Offline proxy rules, independent of RunWitness. No labels enter these functions."""
from __future__ import annotations

import re
from datetime import datetime

DOWNLOAD = re.compile(r"^(\S+) Download action repository '([^']+)' \(SHA:([a-f0-9]{40})\)$")
GROUP = re.compile(r"^(\S+) ##\[group]Run (\S+)$")
USES = re.compile(r"^\s*-\s*uses:\s*(\S+)\s*$", re.MULTILINE)
METHODS = ("B0", "B1", "B2", "Download", "A2", "A3", "A4", "B5")


def in_interval(step, raw):
    if not step.get("start") or not step.get("end"):
        return False
    return (datetime.fromisoformat(step["start"]) <= datetime.fromisoformat(raw)
            <= datetime.fromisoformat(step["end"]))


def matches(job, targets, bad, method, declarations):
    log = job["log"]
    if not any(sha in log for sha in bad):
        return False
    if method in ("B1", "B2"):
        return True
    if method == "Download":
        return any((m := DOWNLOAD.fullmatch(line)) and m[2] in targets and m[3] in bad
                   for line in log.splitlines())
    relevant = [step for step in job["steps"] if step["conclusion"] != "skipped"
                and step["name"].removeprefix("Run ") in targets]
    if method == "A2":
        return bool(relevant)
    setup = [s for s in job["steps"] if s["name"] == "Set up job"
             and s["conclusion"] == "success"]
    resolved, executed = set(), set()
    for line in log.splitlines():
        match = DOWNLOAD.fullmatch(line)
        if match and match[3] in bad and any(in_interval(s, match[1]) for s in setup):
            resolved.add(match[2])
        group = GROUP.fullmatch(line)
        if group and any(s["name"] == "Run " + group[2] and in_interval(s, group[1])
                         for s in relevant):
            executed.add(group[2])
    return bool(resolved & executed & targets & declarations)


def proxy(method, current, data, incident):
    if method not in METHODS[:-1]:
        raise ValueError("unsupported proxy")
    targets = {c["repo"] + "@" + ref for c in incident["components"] for ref in c["refs"]}
    if method == "B0":
        return "positive" if targets.intersection(USES.findall(current)) else "negative"
    bad = {sha for c in incident["components"] for sha in c["shas"]}
    incomplete = False
    for run in data["runs"]:
        declarations = set(USES.findall(run["yaml"])) if method in ("A3", "A4") else set()
        if method == "A4" and len(run["history"]) != run["attempts"]:
            incomplete = True
        for attempt in run["history"]:
            if method == "B1" and attempt["number"] != run["attempts"]:
                continue
            for job in attempt["jobs"]:
                if method == "A4" and job["log_status"] != "ok":
                    incomplete = True
                if matches(job, targets, bad, method, declarations):
                    return "positive"
    return "abstain" if incomplete else "negative"

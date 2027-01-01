"""Independent Phase 3 scorer. Run with --self-check for synthetic checks only.

The public wire format leaves the trial handoff unspecified. This scorer
expects predictions.jsonl and a closures.json object with split, count,
candidate_sha256, seal_sha256, predictions_sha256, valid (true), and integer
crashes, import_failures, missing, duplicates and invalid (all zero).
Supply both frozen pins independently via the CLI or environment.
"""

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

BLIND = Path(__file__).resolve().parent / "blind"
SIZES = {"validation": 110, "final": 1408}
POS, NEG, ABS = LABELS = ("positive", "negative", "abstain")
HEX64 = re.compile("[0-9a-f]{64}")
CASE_ID = re.compile("[0-9a-f]{24}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fraction(numerator, denominator):
    return {
        "numerator": numerator,
        "denominator": denominator,
        "value": numerator / denominator if denominator else "NA",
    }


def summarize(cases):
    cells = Counter((truth, prediction) for truth, prediction, _ in cases)
    matrix = {r: {c: cells[r, c] for c in LABELS} for r in LABELS}
    positive, negative, unknown = (sum(matrix[r].values()) for r in LABELS)
    p, n, u = (sum(matrix[r][c] for r in LABELS) for c in LABELS)
    total = positive + negative + unknown
    schedule = Counter((main, prediction) for _, prediction, main in cases)
    affected = sum(schedule[True, label] for label in LABELS)
    metrics = {
        "primary_exact_agreement": fraction(sum(cells[r, r] for r in LABELS), total),
        "decision_coverage": fraction(p + n, total),
        "decidable_coverage": fraction(p + n - cells[ABS, POS] - cells[ABS, NEG],
                                       positive + negative),
        "positive_recall": fraction(cells[POS, POS], positive),
        "negative_recall": fraction(cells[NEG, NEG], negative),
        "required_abstention_recall": fraction(cells[ABS, ABS], unknown),
        "unsupported_positive_rate": fraction(cells[NEG, POS] + cells[ABS, POS], p),
        "unsupported_negative_rate": fraction(cells[POS, NEG] + cells[ABS, NEG], n),
        "false_positive_rate_on_proven_negatives": fraction(cells[NEG, POS], negative),
        "false_negative_rate_on_proven_positives": fraction(cells[POS, NEG], positive),
        "schedule_recall": fraction(schedule[True, POS], affected),
        "schedule_false_positive_rate": fraction(schedule[False, POS], total - affected),
    }
    return {
        "count": total,
        "matrix": matrix,
        "evidence_totals": dict(zip(LABELS, (positive, negative, unknown))),
        "prediction_totals": dict(zip(LABELS, (p, n, u))),
        "metrics": metrics,
    }


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def release(root, held_seal, sizes):
    manifest_bytes = wire((root / "manifest.json").read_bytes(), "manifest.json")
    require(digest(manifest_bytes) == held_seal, "manifest differs from the held seal")
    expected_seal = f"{held_seal}  manifest.json\n".encode("ascii")
    require((root / "SEAL.sha256").read_bytes() == expected_seal, "SEAL.sha256 mismatch")
    manifest = decode(manifest_bytes, "manifest.json")
    require(type(manifest) is dict and type(manifest.get("version")) is int
            and manifest["version"] == 1, "expected manifest v1")
    counts = manifest.get("counts", manifest.get("splits"))
    require(counts == sizes and all(type(n) is int for n in counts.values()),
            "invalid manifest split counts")
    files = manifest.get("files")
    require(type(files) is dict, "missing manifest files")
    for name, expected in files.items():
        require(all(part not in ("", ".", "..") for part in name.split("/"))
                and "\\" not in name and ":" not in name, "invalid manifest path")
        require(isinstance(expected, str) and HEX64.fullmatch(expected), "invalid manifest digest")
    required = ["interface.md", "protocol.md"]
    for split in sizes:
        required.extend((f"{split}/index.jsonl", f"private/{split}.oracle.jsonl",
                         f"private/{split}.schedule.jsonl"))
    for name in required:
        require(name in files, f"unsealed {name}")
    return files


def verify_files(root, files):
    for name, expected in files.items():
        path = root / name
        require(path.resolve().is_relative_to(root), "manifest path outside release")
        with path.open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == expected,
                    f"seal mismatch for {name}")


def sealed_bytes(root, files, name):
    require(name in files, f"unsealed {name}")
    path = root / name
    require(path.resolve().is_relative_to(root), "sealed file outside release")
    data = path.read_bytes()
    require(digest(data) == files[name], f"seal mismatch for {name}")
    return data


def index_ids(root, files, split, count):
    name = f"{split}/index.jsonl"
    data = sealed_bytes(root, files, name)
    keys = ("id", "source", "incident", "source_sha256", "incident_sha256")
    ids = []
    for row in rows(data, name, keys, count):
        key = row["id"]
        for kind in ("source", "incident"):
            basename = f"{key}.{kind}.json"
            path = f"{split}/{basename}"
            require(row[kind] == basename and path in files
                    and row[kind + "_sha256"] == files[path], f"{name}: invalid {kind} binding")
        ids.append(key)
    return ids


def join(root, files, split, ids, predictions):
    oracle = f"private/{split}.oracle.jsonl"
    schedule = f"private/{split}.schedule.jsonl"
    truth = decisions(sealed_bytes(root, files, oracle), oracle, ids)
    keys = ("id", "family", "schedule", "actual", "attestations")
    records = rows(sealed_bytes(root, files, schedule), schedule, keys, len(ids))
    cases = []
    families = defaultdict(list)
    failures = []
    for i, row in enumerate(records):
        require(row["id"] == ids[i], f"{schedule} line {i + 1}: id/order mismatch")
        family = row["family"]
        require(isinstance(family, str) and family.strip(), f"{schedule}: invalid family")
        actual = row["actual"]
        fields(actual, ("main", "entered"), schedule)
        main = actual["main"]
        entered = actual["entered"]
        require(type(main) is bool and isinstance(entered, list)
                and all(isinstance(entry, list) and len(entry) == 5 for entry in entered),
                f"{schedule}: invalid actual")
        case = (truth[i], predictions[i], main)
        cases.append(case)
        families[family].append(case)
        if truth[i] != predictions[i]:
            failures.append((ids[i], family, truth[i], predictions[i], str(main).lower()))
    require(len(families) == 22 and all(len(group) == len(ids) // 22 for group in families.values()),
            "unexpected family counts")
    return summarize(cases), {name: summarize(group) for name, group in sorted(families.items())}, failures


def csv_bytes(header, records):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(records)
    return stream.getvalue().encode("utf-8")


def write_reports(directory, score, failures):
    matrix = []
    for scope, family, group in [("overall", "", score["overall"])] + [
        ("family", name, item) for name, item in score["by_family"].items()
    ]:
        for label in LABELS:
            matrix.append((scope, family, label, *group["matrix"][label].values(),
                           group["evidence_totals"][label]))
    reports = {
        "matrix.csv": csv_bytes(("scope", "family", "evidence", *LABELS, "total"), matrix),
        "failures.csv": csv_bytes(("id", "family", "evidence", "prediction", "actual_main"), failures),
        "score.json": (json.dumps(score, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode(),
    }
    # Publish score.json last. Exclusive creation preserves previous handoffs.
    created = []
    try:
        for name, content in reports.items():
            target = directory / name
            with target.open("xb") as output:
                created.append(target)
                output.write(content)
    except BaseException:
        for target in reversed(created):
            target.unlink(missing_ok=True)
        raise


def check_metrics():
    # Distinct cell populations exercise row/column orientation and both U errors.
    cases = []
    for i, truth in enumerate(LABELS):
        for j, prediction in enumerate(LABELS):
            cases.extend([(truth, prediction, truth == POS)] * (3 * i + j + 1))
    report = summarize(cases)
    assert report["count"] == 45
    assert list(report["evidence_totals"].values()) == [6, 15, 24]
    assert list(report["prediction_totals"].values()) == [12, 15, 18]
    expected = [
        (15, 45), (27, 45), (12, 21), (1, 6), (5, 15), (9, 24),
        (11, 12), (10, 15), (4, 15), (2, 6), (1, 6), (11, 39),
    ]
    assert list(report["metrics"].values()) == [fraction(a, b) for a, b in expected]
    only_unknown = summarize([(ABS, POS, True)])["metrics"]
    assert only_unknown["unsupported_positive_rate"] == fraction(1, 1)
    assert only_unknown["schedule_recall"] == fraction(1, 1)
    for key in ("decidable_coverage", "unsupported_negative_rate", "schedule_false_positive_rate"):
        assert only_unknown[key] == {"numerator": 0, "denominator": 0, "value": "NA"}


def check_decisions():
    ids = ["0" * 24, "1" * 24]
    one = b'{"id":"000000000000000000000000","decision":"positive"}\n'
    two = b'{"id":"111111111111111111111111","decision":"abstain"}\n'
    batch = one + two
    assert decisions(batch, "synthetic", ids) == [POS, ABS]
    for invalid in (
        one, one + one, two + one, batch + one, batch[:-1],
        batch.replace(b"positive", b"unknown"),
        batch.replace(b"positive", b"Positive"),
        batch.replace(b'"positive"', b'null'),
        batch.replace(b'"positive"', b'"negative","decision":"positive"'),
        batch.replace(b'"positive"', b'"positive","extra":true'),
        batch.replace(b"\n", b"\r\n"), b"\xef\xbb\xbf" + batch,
    ):
        try:
            decisions(invalid, "synthetic", ids)
        except ValueError:
            continue
        raise AssertionError("accepted invalid synthetic batch")


def finite_number(token):
    value = float(token)
    require(math.isfinite(value), "non-finite JSON number")
    return value


def decode(data, name):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                          parse_float=finite_number, parse_constant=finite_number)
    except ValueError as error:
        raise ValueError(f"{name}: {error}") from error


def wire(data, name):
    require(data.endswith(b"\n") and b"\r" not in data, f"{name}: expected LF termination")
    return data


def fields(row, expected, name):
    require(type(row) is dict and row.keys() == set(expected), f"{name}: invalid fields")


def rows(data, name, expected, count):
    lines = wire(data, name).split(b"\n")[:-1]
    require(len(lines) == count, f"{name}: expected {count} rows, got {len(lines)}")
    seen = set()
    for number, line in enumerate(lines, 1):
        location = f"{name} line {number}"
        row = decode(line, location)
        fields(row, expected, location)
        key = row["id"]
        require(isinstance(key, str) and CASE_ID.fullmatch(key), f"{location}: invalid id")
        require(key not in seen, f"{location}: duplicate id")
        seen.add(key)
        yield row


def decisions(data, name, ids):
    result = []
    for number, row in enumerate(rows(data, name, ("id", "decision"), len(ids))):
        require(row["id"] == ids[number], f"{name} line {number + 1}: id/order mismatch")
        require(row["decision"] in LABELS, f"{name} line {number + 1}: invalid decision")
        result.append(row["decision"])
    return result


def pin(value, name):
    require(isinstance(value, str) and HEX64.fullmatch(value), f"expected {name} as lowercase SHA-256")
    return value


def handoff(directory, data, candidate, held):
    """Validate a completed run before any access to the release."""
    closure = decode(wire(data, "closures.json"), "closures.json")
    require(isinstance(closure, dict), "expected closures.json object")
    split = closure.get("split")
    require(isinstance(split, str) and split in SIZES, "invalid split")
    if directory.name in SIZES:
        require(directory.name == split, "directory/split mismatch")
    require(closure.get("candidate_sha256") == candidate, "candidate digest mismatch")
    require(closure.get("seal_sha256") == held, "held seal mismatch")
    require(type(closure.get("count")) is int and closure["count"] == SIZES[split],
            "invalid closure count")
    require(closure.get("valid") is True, "batch not marked valid")
    for key in ("crashes", "import_failures", "missing", "duplicates", "invalid"):
        require(type(closure.get(key)) is int and closure[key] == 0,
                f"closures.json: missing or nonzero {key}")
    predictions = (directory / "predictions.jsonl").read_bytes()
    require(closure.get("predictions_sha256") == digest(predictions), "prediction digest mismatch")
    return split, predictions


def score_batch(directory, candidate, held):
    directory = directory.resolve(strict=True)
    require(directory.is_dir() and not directory.is_relative_to(BLIND), "invalid prediction directory")
    for name in ("score.json", "matrix.csv", "failures.csv"):
        require(not (directory / name).exists(), f"existing {name}, refusing to overwrite")
    closure_bytes = (directory / "closures.json").read_bytes()
    split, data = handoff(directory, closure_bytes, candidate, held)
    binding = {
        "split": split,
        "candidate_sha256": candidate,
        "seal_sha256": held,
        "predictions_sha256": digest(data),
        "closures_sha256": digest(closure_bytes),
    }
    print(f"{split} predictions SHA-256 {binding['predictions_sha256']}", flush=True)
    files = release(BLIND, held, SIZES)
    ids = index_ids(BLIND, files, split, SIZES[split])
    predictions = decisions(data, "predictions.jsonl", ids)
    verify_files(BLIND, files)
    overall, groups, failures = join(BLIND, files, split, ids, predictions)
    require((directory / "closures.json").read_bytes() == closure_bytes
            and (directory / "predictions.jsonl").read_bytes() == data, "handoff changed during scoring")
    report = {**binding, "overall": overall, "by_family": groups, "failure_count": len(failures)}
    write_reports(directory, report, failures)
    metrics = overall["metrics"]
    for key in ("primary_exact_agreement", "decision_coverage", "schedule_recall"):
        item = metrics[key]
        value = item["value"]
        display = "NA" if value == "NA" else f"{value:.2%}"
        print(f"{key} {item['numerator']}/{item['denominator']} ({display})")
    print(f"{len(failures)} primary disagreements")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("directory", nargs="?", type=Path)
    parser.add_argument("--self-check", action="store_true", help="run in-memory checks only")
    parser.add_argument("--candidate-sha256", default=os.getenv("RUNWITNESS_CANDIDATE_SHA256"),
                        help="frozen binary SHA-256 (default RUNWITNESS_CANDIDATE_SHA256)")
    parser.add_argument("--held-seal", default=os.getenv("RUNWITNESS_HELD_SEAL"),
                        help="independently retained manifest SHA-256 (default RUNWITNESS_HELD_SEAL)")
    args = parser.parse_args()
    require(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and __debug__, "protocol requires CPython 3.12 with assertions enabled")
    if args.self_check:
        require(args.directory is None, "use --self-check alone")
        check_metrics()
        check_decisions()
        print("Synthetic checks passed")
        return
    require(args.directory is not None, "prediction directory required")
    score_batch(args.directory, pin(args.candidate_sha256, "candidate digest"),
                pin(args.held_seal, "held seal"))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RecursionError) as error:
        print(f"Scoring rejected: {error}", file=sys.stderr)
        sys.exit(2)


"""Exercise the independent checks with disposable copies of a completed run."""
import gzip
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from dataset import ROOT, SPLITS, STRATA, canonical, read_cases, sha
from verify import verify


class CorpusTests(unittest.TestCase):
    def test_balance_and_leakage(self):
        seen = set()
        totals = {}
        for row in read_cases():
            data = canonical(row["data"])
            self.assertNotIn(sha(data), seen)
            seen.add(sha(data))
            self.assertEqual(set(row["data"]), {"repo", "runs"})
            self.assertNotIn(row["id"].encode(), data)
            self.assertNotIn(str(row["seed"]).encode(), data)
            self.assertNotIn(row["expected"]["verdict"].encode(), data)
            self.assertEqual(row["truth"], bool(row["executed"]))
            key = row["split"], row["stratum"]
            totals[key] = totals.get(key, 0) + 1
        self.assertEqual(totals, {(split, name): n for split, n in SPLITS.items()
                                  for name in STRATA})


class LedgerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.copy = Path(temp.name) / "run"
        shutil.copytree(ROOT / "results", self.copy)

    def test_raw_and_summaries(self):
        for name, problem in (("metrics.json", "aggregate drift"), ("summary.md", "table drift"),
                              ("claims.md", "claim drift"), ("failures.json", "failure list drift")):
            with self.subTest(name=name):
                path = self.copy / name
                clean = path.read_bytes()
                path.write_bytes(clean + b"1")
                with self.assertRaisesRegex(ValueError, problem):
                    verify(self.copy)
                path.write_bytes(clean)

    def test_rehashed_decision(self):
        raw = self.copy / "raw.jsonl.gz"
        ledger = gzip.decompress(raw.read_bytes()).splitlines(keepends=True)
        item = json.loads(ledger[0])
        prediction = item["methods"]["B5"]
        prediction["answer"] = "negative" if prediction["answer"] == "positive" else "positive"
        ledger[0] = canonical(item)
        altered = b"".join(ledger)
        raw.write_bytes(gzip.compress(altered))
        with self.assertRaisesRegex(ValueError, "changed raw results"):
            verify(self.copy)
        env = self.copy / "environment.json"
        value = json.loads(env.read_bytes())
        value["raw_sha256"] = sha(altered)
        env.write_bytes(canonical(value))
        with self.assertRaisesRegex(ValueError, "decision inconsistent"):
            verify(self.copy)


if __name__ == "__main__":
    unittest.main()

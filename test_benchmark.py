"""Exercise the score sheet workflow using disposable synthetic answers."""

import csv
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import benchmark


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "trial"
        benchmark.generate(self.folder, "fixture")

    def test_blind_sheet(self):
        rows = benchmark.read(self.folder / "review.csv")
        self.assertNotIn("arm", rows[0])
        self.assertEqual(len(rows), 3 * len(list(benchmark.suite())))
        with self.assertRaises(ValueError):
            benchmark.score(self.folder)

    def test_duplicate_assignment(self):
        key = self.folder / "key.csv"
        with key.open("a") as stream:
            stream.write("01AX,raw\\n")
        with self.assertRaisesRegex(ValueError, "Duplicate assignment"):
            benchmark.score(self.folder)

    def test_complete_sheet(self):
        path = self.folder / "review.csv"
        rows = benchmark.read(path)
        with path.open("w", newline="", encoding="utf8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            for row in rows:
                row.update(
                    final="fixture", intent=1, constraints=1, evidence=0, usefulness=1
                )
                writer.writerow(row)
        output = io.StringIO()
        with redirect_stdout(output):
            benchmark.score(self.folder)
        self.assertEqual(output.getvalue().count("mean /4 3.0"), 3)

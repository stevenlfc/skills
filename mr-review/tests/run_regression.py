"""Run with python -X utf8 tests/run_regression.py (requires JDK 11+).

Compiles only isolated fixtures into a temporary directory. Checks actual Java
behavior, including known violations; passing does NOT mean defects are fixed
or the review skill has been behaviorally evaluated. For blind forward review,
give the evaluator SKILL.md and ReviewCases.java, NOT this answer key.
"""

import pathlib
import shutil
import subprocess
import tempfile
import unittest


# case, input, before observation, after observation, contract after change.
CASES = [
    ("01", "B", "NOT_SELECTED", "RETRYING", "DONE"),
    ("01", "A", "DONE", "DONE", "DONE"),
    ("02", "alice", "alice", "bob", "alice"),
    ("02", "bob", "bob", "alice", "bob"),
    ("03", "20", "2000", "20", "2000"),
    ("03", "0", "0", "0", "0"),
    ("04", "<null>", "NullPointerException", "NullPointerException", "valid name"),
    ("04", " Bob ", "Bob", "Bob", "Bob"),
    ("05", "unused", "A", "A", "A"),
    ("06", "<null>", "30", "30", "30"),
    ("06", "-1", "30", "30", "30"),
    ("06", " 45 ", "30", "45", "45"),
    ("06", "bad", "30", "30", "30"),
]


class SemanticRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("javac") or not shutil.which("java"):
            raise RuntimeError("JDK required: regression was NOT run")
        cls.temp = tempfile.TemporaryDirectory(prefix="mr-review-regression-")
        cls.addClassCleanup(cls.temp.cleanup)
        source = pathlib.Path(__file__).with_name("ReviewCases.java")
        subprocess.run(["javac", "-encoding", "UTF-8", "-d", cls.temp.name, str(source)],
                       check=True, capture_output=True, text=True)

    def observe(self, case, revision, value):
        result = subprocess.run(
            ["java", "-cp", self.temp.name, "ReviewCases", case, revision, value],
            check=True, capture_output=True, text=True)
        return result.stdout.strip()

    def test_behavior_and_attribution(self):
        introduced = set()
        historical = set()
        for case, value, before, after, expected in CASES:
            with self.subTest(case=case, value=value):
                old = self.observe(case, "before", value)
                new = self.observe(case, "after", value)
                self.assertEqual(old, before)
                self.assertEqual(new, after)
                if new != expected:
                    if new != old:
                        introduced.add(case)
                    else:
                        historical.add(case)
        self.assertEqual(introduced, {"01", "02", "03"})
        self.assertEqual(historical, {"04"})
        print(f"\nVerified {len(CASES)} input scenarios / {len(CASES) * 2} Java executions")


if __name__ == "__main__":
    unittest.main(verbosity=2)

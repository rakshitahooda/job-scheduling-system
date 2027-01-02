import json
import os
import unittest

from cli import run
from scheduler import Interval
from visualize import ascii_gantt

HERE = os.path.dirname(os.path.abspath(__file__))


class CliTests(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "sample_data.json"), encoding="utf-8") as f:
            self.data = json.load(f)

    def test_all_algorithms(self):
        text = run(self.data)
        self.assertIn("Total profit: 142", text)
        self.assertIn("profit 17", text)
        self.assertIn("J2, J5", text)

    def test_single_algorithm(self):
        text = run(self.data, "sequencing")
        self.assertIn("C -> A -> E", text)
        self.assertNotIn("Weighted", text)

    def test_sequencing_run_ignores_intervals_section(self):
        data = {"jobs": self.data["jobs"],
                "intervals": [{"id": "bad", "start": "soon", "end": 2}]}
        text = run(data, "sequencing")
        self.assertIn("Total profit: 142", text)
        with self.assertRaises(ValueError):
            run(data, "activity")

    def test_empty_input(self):
        self.assertIn("Nothing to run", run({}))

    def test_unknown_algorithm_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown algorithm"):
            run(self.data, "bogus")

    def test_non_object_data_rejected(self):
        for bad in (None, [], "jobs", 42):
            with self.assertRaisesRegex(ValueError, "data must be an object"):
                run(bad)

    def test_non_integer_fields_rejected_without_coercion(self):
        bad_jobs = [
            {"jobs": [{"id": "A", "deadline": 2.9, "profit": 5}]},
            {"jobs": [{"id": "A", "deadline": "2", "profit": 5}]},
            {"jobs": [{"id": "A", "deadline": 2, "profit": True}]},
            {"jobs": [{"deadline": 2, "profit": 5}]},
            {"jobs": [{"id": "A", "profit": 5}]},
            {"jobs": ["not-an-object"]},
            {"intervals": [{"id": "I", "start": 0.5, "end": 2}]},
        ]
        for bad in bad_jobs:
            with self.assertRaises(ValueError):
                run(bad)


class GanttTests(unittest.TestCase):
    def test_marks_selected(self):
        ivs = [Interval("a", 0, 4), Interval("b", 2, 6)]
        text = ascii_gantt(ivs, [ivs[0]])
        self.assertIn("* = selected", text)
        self.assertEqual(sum(1 for l in text.splitlines() if "*|" in l), 1)

    def test_empty(self):
        self.assertEqual(ascii_gantt([]), "(no jobs)")

    def test_gantt_rejects_duplicate_and_foreign_chosen(self):
        ivs = [Interval("a", 0, 4), Interval("b", 2, 6)]
        with self.assertRaisesRegex(ValueError, "duplicate interval id"):
            ascii_gantt([ivs[0], Interval("a", 5, 6)])
        with self.assertRaisesRegex(ValueError, "duplicate chosen interval id"):
            ascii_gantt(ivs, [ivs[0], ivs[0]])
        with self.assertRaisesRegex(ValueError, "not in intervals"):
            ascii_gantt(ivs, [Interval("z", 0, 1)])
        with self.assertRaisesRegex(ValueError, "not in intervals"):
            ascii_gantt([], [ivs[0]])
        text = ascii_gantt(ivs, [ivs[1]])
        self.assertEqual(sum(1 for l in text.splitlines() if "*|" in l), 1)

    def test_gantt_rejects_bad_width_and_wrong_types(self):
        ivs = [Interval("a", 0, 4)]
        for bad_width in (0, -1, 7, True, 1.5, "48", None):
            with self.assertRaisesRegex(ValueError, "width must be"):
                ascii_gantt(ivs, [], width=bad_width)
        for bad in (None, "a", 7, ["not-an-interval"]):
            with self.assertRaisesRegex(ValueError, "intervals must"):
                ascii_gantt(bad)
        for bad in (None, "a", 7, ["not-an-interval"]):
            with self.assertRaisesRegex(ValueError, "chosen must"):
                ascii_gantt(ivs, bad)
        # One-shot iterables still work and materialize once.
        text = ascii_gantt(iter(ivs), iter([ivs[0]]))
        self.assertIn("* = selected", text)


if __name__ == "__main__":
    unittest.main()

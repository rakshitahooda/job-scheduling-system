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

    def test_empty_input(self):
        self.assertIn("Nothing to run", run({}))


class GanttTests(unittest.TestCase):
    def test_marks_selected(self):
        ivs = [Interval("a", 0, 4), Interval("b", 2, 6)]
        text = ascii_gantt(ivs, [ivs[0]])
        self.assertIn("* = selected", text)
        self.assertEqual(sum(1 for l in text.splitlines() if "*|" in l), 1)

    def test_empty(self):
        self.assertEqual(ascii_gantt([]), "(no jobs)")


if __name__ == "__main__":
    unittest.main()

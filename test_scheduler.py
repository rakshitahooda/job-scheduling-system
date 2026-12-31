"""Unit tests, including brute-force cross-checks on random inputs."""

import itertools
import random
import unittest

from scheduler import (
    Interval,
    Job,
    activity_selection,
    job_sequencing,
    weighted_interval_scheduling,
)


def overlaps(a: Interval, b: Interval) -> bool:
    return a.start < b.end and b.start < a.end


def brute_best_profit(ivs):
    best = 0
    for r in range(len(ivs) + 1):
        for combo in itertools.combinations(ivs, r):
            if all(not overlaps(a, b) for a, b in itertools.combinations(combo, 2)):
                best = max(best, sum(i.profit for i in combo))
    return best


def brute_best_count(ivs):
    best = 0
    for r in range(len(ivs) + 1):
        for combo in itertools.combinations(ivs, r):
            if all(not overlaps(a, b) for a, b in itertools.combinations(combo, 2)):
                best = max(best, r)
    return best


def brute_job_sequencing(jobs):
    best = 0
    for r in range(len(jobs) + 1):
        for combo in itertools.combinations(jobs, r):
            ordered = sorted(combo, key=lambda j: j.deadline)
            if all(j.deadline >= pos for pos, j in enumerate(ordered, start=1)):
                best = max(best, sum(j.profit for j in combo))
    return best


class JobSequencingTests(unittest.TestCase):
    def test_textbook_example(self):
        jobs = [Job("A", 2, 100), Job("B", 1, 19), Job("C", 2, 27),
                Job("D", 1, 25), Job("E", 3, 15)]
        schedule, profit = job_sequencing(jobs)
        self.assertEqual(profit, 142)
        self.assertEqual([j.id for j in schedule], ["C", "A", "E"])

    def test_huge_deadline_is_capped_to_job_count(self):
        jobs = [Job("far", 10**9, 5), Job("soon", 1, 3)]
        schedule, profit = job_sequencing(jobs)
        self.assertEqual([j.id for j in schedule], ["soon", "far"])
        self.assertEqual(profit, 8)
    def test_empty(self):
        self.assertEqual(job_sequencing([]), ([], 0))

    def test_nonpositive_profit_jobs_are_never_scheduled(self):
        jobs = [Job("loss", 2, -50), Job("free", 1, 0), Job("good", 1, 10)]
        schedule, profit = job_sequencing(jobs)
        self.assertEqual([j.id for j in schedule], ["good"])
        self.assertEqual(profit, 10)
        self.assertEqual(job_sequencing([Job("loss", 2, -50)]), ([], 0))

    def test_job_rejects_non_integer_or_negative_deadline(self):
        for deadline, profit in ((True, 10), (1.5, 10), ("2", 10), (-1, 10), (2, 10.0)):
            with self.assertRaises(ValueError):
                Job("bad", deadline, profit)

    def test_random_matches_brute_force(self):
        rng = random.Random(1)
        for _ in range(200):
            n = rng.randint(1, 9)
            jobs = [Job(str(i), rng.randint(1, 6), rng.randint(1, 50)) for i in range(n)]
            schedule, profit = job_sequencing(jobs)
            self.assertEqual(profit, brute_job_sequencing(jobs))
            self.assertEqual(profit, sum(j.profit for j in schedule))
            for pos, j in enumerate(schedule, start=1):  # feasibility
                self.assertLessEqual(pos, j.deadline + len(schedule))
            slots = sorted(j.deadline for j in schedule)
            self.assertTrue(all(d >= k for k, d in enumerate(slots, start=1)))


class ActivitySelectionTests(unittest.TestCase):
    def test_example(self):
        ivs = [Interval("a", 1, 4), Interval("b", 3, 5), Interval("c", 0, 6),
               Interval("d", 5, 7), Interval("e", 8, 9)]
        self.assertEqual([i.id for i in activity_selection(ivs)], ["a", "d", "e"])

    def test_touching_intervals_allowed(self):
        ivs = [Interval("a", 0, 2), Interval("b", 2, 4)]
        self.assertEqual(len(activity_selection(ivs)), 2)

    def test_random_matches_brute_force(self):
        rng = random.Random(2)
        for _ in range(200):
            ivs = []
            for i in range(rng.randint(1, 9)):
                s = rng.randint(0, 15)
                ivs.append(Interval(str(i), s, s + rng.randint(1, 6)))
            chosen = activity_selection(ivs)
            self.assertEqual(len(chosen), brute_best_count(ivs))

    def test_invalid_interval(self):
        with self.assertRaises(ValueError):
            Interval("bad", 5, 5)

    def test_interval_rejects_non_integer_fields(self):
        for args in ((0.0, 2, 1), (0, 2, True), (0, "2", 1)):
            with self.assertRaises(ValueError):
                Interval("bad", *args)


class WeightedIntervalTests(unittest.TestCase):
    def test_example(self):
        ivs = [Interval("J1", 1, 3, 5), Interval("J2", 2, 5, 6),
               Interval("J3", 4, 6, 5), Interval("J4", 6, 7, 4),
               Interval("J5", 5, 8, 11), Interval("J6", 7, 9, 2)]
        chosen, profit = weighted_interval_scheduling(ivs)
        self.assertEqual(profit, 17)
        self.assertEqual([i.id for i in chosen], ["J2", "J5"])

    def test_empty(self):
        self.assertEqual(weighted_interval_scheduling([]), ([], 0))

    def test_random_matches_brute_force(self):
        rng = random.Random(3)
        for _ in range(200):
            ivs = []
            for i in range(rng.randint(1, 9)):
                s = rng.randint(0, 15)
                ivs.append(Interval(str(i), s, s + rng.randint(1, 6), rng.randint(1, 30)))
            chosen, profit = weighted_interval_scheduling(ivs)
            self.assertEqual(profit, brute_best_profit(ivs))
            self.assertEqual(profit, sum(i.profit for i in chosen))
            for a, b in itertools.combinations(chosen, 2):
                self.assertFalse(overlaps(a, b))




class IdValidationTests(unittest.TestCase):
    def test_job_rejects_blank_or_non_string_id(self):
        for bad_id in ("", "   ", 7, None, True):
            with self.assertRaises(ValueError):
                Job(bad_id, 1, 10)

    def test_interval_rejects_blank_or_non_string_id(self):
        for bad_id in ("", "  ", 3.5, None):
            with self.assertRaises(ValueError):
                Interval(bad_id, 0, 1)

    def test_ids_reject_surrounding_whitespace(self):
        for bad_id in (" A", "A ", " A "):
            with self.assertRaisesRegex(ValueError, "whitespace"):
                Job(bad_id, 1, 10)
        for bad_id in (" x", "x ", " x "):
            with self.assertRaisesRegex(ValueError, "whitespace"):
                Interval(bad_id, 0, 1)
        # Inner whitespace stays a valid, distinct id.
        self.assertEqual(Job("A B", 1, 5).id, "A B")

    def test_job_sequencing_rejects_duplicate_ids(self):
        jobs = [Job("A", 2, 10), Job("A", 1, 20)]
        with self.assertRaisesRegex(ValueError, "duplicate job id"):
            job_sequencing(jobs)

    def test_activity_selection_rejects_duplicate_ids(self):
        ivs = [Interval("x", 0, 1), Interval("x", 2, 3)]
        with self.assertRaisesRegex(ValueError, "duplicate interval id"):
            activity_selection(ivs)

    def test_weighted_interval_scheduling_rejects_duplicate_ids(self):
        ivs = [Interval("x", 0, 1, 5), Interval("x", 2, 3, 5)]
        with self.assertRaisesRegex(ValueError, "duplicate interval id"):
            weighted_interval_scheduling(ivs)

    def test_schedulers_reject_wrong_typed_inputs(self):
        job = Job("A", 1, 5)
        interval = Interval("A", 0, 1, 5)
        with self.assertRaisesRegex(ValueError, "iterable of Job values"):
            job_sequencing(None)
        with self.assertRaisesRegex(ValueError, "iterable of Job values"):
            job_sequencing("A")
        with self.assertRaisesRegex(ValueError, "must be Job values"):
            job_sequencing([interval])
        with self.assertRaisesRegex(ValueError, "must be Job values"):
            job_sequencing([job, "B"])
        with self.assertRaisesRegex(ValueError, "iterable of Interval values"):
            activity_selection(7)
        with self.assertRaisesRegex(ValueError, "must be Interval values"):
            activity_selection([job])
        with self.assertRaisesRegex(ValueError, "must be Interval values"):
            weighted_interval_scheduling([interval, None])

    def test_same_id_across_job_and_interval_problems_is_fine(self):
        # Uniqueness is per input list, not global across problem types.
        self.assertEqual(job_sequencing([Job("A", 1, 5)])[1], 5)
        self.assertEqual(weighted_interval_scheduling([Interval("A", 0, 1, 5)])[1], 5)


    def test_schedulers_accept_one_shot_iterables(self):
        # A generator is consumed by the uniqueness check, so the
        # schedulers must work from the materialized list, not re-iterate.
        jobs = (job for job in [Job("A", 2, 10), Job("B", 1, 20)])
        scheduled, profit = job_sequencing(jobs)
        self.assertEqual(([job.id for job in scheduled], profit), (["B", "A"], 30))

        intervals = (iv for iv in [Interval("x", 0, 1, 5), Interval("y", 1, 2, 7)])
        self.assertEqual([iv.id for iv in activity_selection(intervals)], ["x", "y"])

        intervals = (iv for iv in [Interval("x", 0, 1, 5), Interval("y", 1, 2, 7)])
        chosen, profit = weighted_interval_scheduling(intervals)
        self.assertEqual((profit, [iv.id for iv in chosen]), (12, ["x", "y"]))

        with self.assertRaisesRegex(ValueError, "must be Job values"):
            job_sequencing(job for job in [Job("A", 1, 5), "B"])


if __name__ == "__main__":
    unittest.main()

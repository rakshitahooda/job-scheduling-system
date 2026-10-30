"""Demo runner for the job scheduling project.

Usage:
    python3 main.py            # run all demos + a scaling benchmark
    python3 main.py --no-bench # demos only
"""

import random
import sys
import time

from scheduler import (
    Interval,
    Job,
    activity_selection,
    job_sequencing,
    weighted_interval_scheduling,
)
from visualize import ascii_gantt


def line(title: str) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def demo_job_sequencing() -> None:
    line("1. Job Sequencing with Deadlines (greedy)")
    jobs = [
        Job("A", 2, 100), Job("B", 1, 19), Job("C", 2, 27),
        Job("D", 1, 25), Job("E", 3, 15),
    ]
    for j in jobs:
        print(f"  job {j.id}: deadline={j.deadline}, profit={j.profit}")
    schedule, profit = job_sequencing(jobs)
    print("Schedule (slot order):", " -> ".join(j.id for j in schedule))
    print("Total profit:", profit)


def demo_activity_selection() -> None:
    line("2. Activity Selection (greedy, earliest finish)")
    ivs = [
        Interval("T1", 1, 4), Interval("T2", 3, 5), Interval("T3", 0, 6),
        Interval("T4", 5, 7), Interval("T5", 3, 9), Interval("T6", 5, 9),
        Interval("T7", 6, 10), Interval("T8", 8, 11), Interval("T9", 8, 12),
        Interval("T10", 2, 14), Interval("T11", 12, 16),
    ]
    chosen = activity_selection(ivs)
    print(ascii_gantt(ivs, chosen))
    print("Selected:", ", ".join(f"{i.id}[{i.start},{i.end})" for i in chosen))
    print("Count:", len(chosen))


def demo_weighted() -> None:
    line("3. Weighted Interval Scheduling (dynamic programming)")
    ivs = [
        Interval("J1", 1, 3, 5), Interval("J2", 2, 5, 6),
        Interval("J3", 4, 6, 5), Interval("J4", 6, 7, 4),
        Interval("J5", 5, 8, 11), Interval("J6", 7, 9, 2),
    ]
    for i in ivs:
        print(f"  {i.id}: [{i.start},{i.end}) profit={i.profit}")
    chosen, profit = weighted_interval_scheduling(ivs)
    print(ascii_gantt(ivs, chosen))
    print("Selected:", ", ".join(i.id for i in chosen))
    print("Total profit:", profit)


def benchmark() -> None:
    line("Scaling benchmark (should grow ~ n log n)")
    rng = random.Random(42)
    print(f"{'n':>9} {'job seq (s)':>12} {'activity (s)':>13} {'weighted (s)':>13}")
    for n in (1_000, 10_000, 100_000):
        jobs = [Job(str(i), rng.randint(1, n), rng.randint(1, 1000)) for i in range(n)]
        ivs = []
        for i in range(n):
            s = rng.randint(0, n * 10)
            ivs.append(Interval(str(i), s, s + rng.randint(1, 50), rng.randint(1, 1000)))
        times = []
        for fn, data in ((job_sequencing, jobs), (activity_selection, ivs),
                         (weighted_interval_scheduling, ivs)):
            t = time.perf_counter()
            fn(data)
            times.append(time.perf_counter() - t)
        print(f"{n:>9} {times[0]:>12.4f} {times[1]:>13.4f} {times[2]:>13.4f}")


if __name__ == "__main__":
    demo_job_sequencing()
    demo_activity_selection()
    demo_weighted()
    if "--no-bench" not in sys.argv:
        benchmark()
    print("\nProject ran successfully.")

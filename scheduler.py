"""Job scheduling algorithms (Design and Analysis of Algorithms project).

Three classic problems:

1. Job Sequencing with Deadlines  - greedy + disjoint-set       O(n log n)
2. Activity (Interval) Selection  - greedy by earliest finish    O(n log n)
3. Weighted Interval Scheduling   - dynamic programming + bisect O(n log n)
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class Job:
    """A unit-time job with a deadline (used for job sequencing)."""
    id: str
    deadline: int
    profit: int

    def __post_init__(self):
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Job id must be a nonempty string")
        if self.id != self.id.strip():
            raise ValueError("Job id must not have leading or trailing whitespace")
        for name in ("deadline", "profit"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"Job {self.id}: {name} must be an integer")
        if self.deadline < 0:
            raise ValueError(f"Job {self.id}: deadline must be at least 0")


@dataclass(frozen=True)
class Interval:
    """A job occupying [start, end) with a profit (used for interval problems)."""
    id: str
    start: int
    end: int
    profit: int = 1

    def __post_init__(self):
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Interval id must be a nonempty string")
        if self.id != self.id.strip():
            raise ValueError("Interval id must not have leading or trailing whitespace")
        for name in ("start", "end", "profit"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"Interval {self.id}: {name} must be an integer")
        if self.end <= self.start:
            raise ValueError(f"Interval {self.id}: end must be greater than start")


def _require_unique_ids(items, kind, expected):
    """Reject wrong-typed elements and duplicate ids.

    Schedules are reported and joined by id, so each input list must hold
    only the dataclass type for its problem and ids must be unique in it.
    Returns the inputs as a list: checking a one-shot iterable such as a
    generator consumes it, so callers must reuse this list rather than
    iterating the original argument again.
    """
    if items is None or isinstance(items, (str, bytes)):
        raise ValueError(f"{kind} inputs must be an iterable of {expected.__name__} values")
    try:
        iterator = iter(items)
    except TypeError:
        raise ValueError(f"{kind} inputs must be an iterable of {expected.__name__} values") from None
    seen = set()
    collected = []
    for item in iterator:
        if not isinstance(item, expected):
            raise ValueError(
                f"{kind} inputs must be {expected.__name__} values, got {type(item).__name__}"
            )
        if item.id in seen:
            raise ValueError(f"duplicate {kind} id: {item.id}")
        seen.add(item.id)
        collected.append(item)
    return collected


# --------------------------------------------------------------------------
# 1. Job Sequencing with Deadlines (greedy)
# --------------------------------------------------------------------------
class _DSU:
    """Disjoint set that always returns the latest free slot <= x (0 = none)."""

    def __init__(self, n: int):
        self.parent = list(range(n + 1))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]  # path halving
            x = self.parent[x]
        return x

    def occupy(self, slot: int) -> None:
        self.parent[slot] = slot - 1


def job_sequencing(jobs: List[Job]) -> Tuple[List[Job], int]:
    """Maximise profit when each job takes 1 unit of time and must finish by
    its deadline.

    Greedy: take jobs in decreasing profit and place each in the latest free
    slot on or before its deadline.  Returns (schedule ordered by slot, profit).
    """
    jobs = _require_unique_ids(jobs, "job", Job)
    if not jobs:
        return [], 0
    # At most len(jobs) jobs can ever be scheduled, so slots past that count
    # are never usable: capping the slot space there keeps a huge deadline
    # from forcing a huge slot array, without changing the schedule or profit.
    max_slot = min(max(j.deadline for j in jobs), len(jobs))
    dsu = _DSU(max_slot)
    slots: List[Job | None] = [None] * (max_slot + 1)
    total = 0
    for job in sorted(jobs, key=lambda j: j.profit, reverse=True):
        # A maximizer never schedules a job that earns nothing: a zero or
        # negative profit job would only waste a slot or lower the total.
        if job.deadline < 1 or job.profit <= 0:
            continue
        slot = dsu.find(min(job.deadline, max_slot))
        if slot > 0:
            slots[slot] = job
            dsu.occupy(slot)
            total += job.profit
    return [j for j in slots if j is not None], total


# --------------------------------------------------------------------------
# 2. Activity Selection (greedy)
# --------------------------------------------------------------------------
def activity_selection(intervals: List[Interval]) -> List[Interval]:
    """Maximum number of mutually non-overlapping intervals (earliest finish)."""
    intervals = _require_unique_ids(intervals, "interval", Interval)
    chosen: List[Interval] = []
    last_end = float("-inf")
    for iv in sorted(intervals, key=lambda i: (i.end, i.start)):
        if iv.start >= last_end:
            chosen.append(iv)
            last_end = iv.end
    return chosen


# --------------------------------------------------------------------------
# 3. Weighted Interval Scheduling (dynamic programming)
# --------------------------------------------------------------------------
def weighted_interval_scheduling(intervals: List[Interval]) -> Tuple[List[Interval], int]:
    """Maximum-profit set of non-overlapping intervals.

    dp[i] = max(dp[i-1], profit_i + dp[p(i)]) where p(i) is the number of
    intervals (in end-time order) that finish no later than interval i starts.
    """
    intervals = _require_unique_ids(intervals, "interval", Interval)
    if not intervals:
        return [], 0
    jobs = sorted(intervals, key=lambda i: (i.end, i.start))
    ends = [j.end for j in jobs]
    n = len(jobs)
    # p[i] (1-indexed count of compatible predecessors) for job i (0-indexed)
    p = [bisect_right(ends, jobs[i].start, 0, i) for i in range(n)]

    dp = [0] * (n + 1)
    for i in range(1, n + 1):
        take = jobs[i - 1].profit + dp[p[i - 1]]
        dp[i] = max(dp[i - 1], take)

    # Backtrack to recover the chosen set.
    chosen: List[Interval] = []
    i = n
    while i > 0:
        if jobs[i - 1].profit + dp[p[i - 1]] > dp[i - 1]:
            chosen.append(jobs[i - 1])
            i = p[i - 1]
        else:
            i -= 1
    chosen.reverse()
    return chosen, dp[n]

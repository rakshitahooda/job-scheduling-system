"""Run the schedulers on your own data from a JSON file.

    python3 cli.py sample_data.json
    python3 cli.py sample_data.json --algo weighted
"""

from __future__ import annotations

import argparse
import json
from typing import Dict

from scheduler import (
    Interval,
    Job,
    activity_selection,
    job_sequencing,
    weighted_interval_scheduling,
)
from visualize import ascii_gantt


ALGORITHMS = ("all", "sequencing", "activity", "weighted")


def _int_field(entry: Dict, field: str) -> int:
    """Return a JSON integer field, refusing silent coercion.

    int() on a float truncates (2.9 becomes 2) and on a string accepts
    text numbers, so a malformed file could schedule different data than
    the one written. Only real JSON integers are accepted here.
    """
    if field not in entry:
        raise ValueError(f"entry is missing required field {field!r}")
    value = entry[field]
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"field {field!r} must be an integer")
    return value


def _entry_id(entry) -> str:
    if not isinstance(entry, dict):
        raise ValueError("jobs and intervals entries must be objects")
    if "id" not in entry:
        raise ValueError("entry is missing required field 'id'")
    return entry["id"]


def run(data: Dict, algo: str = "all") -> str:
    if algo not in ALGORITHMS:
        raise ValueError(f"unknown algorithm {algo!r}: use one of {', '.join(ALGORITHMS)}")
    if not isinstance(data, dict):
        raise ValueError("data must be an object with 'jobs' and/or 'intervals' keys")
    out = []
    if algo in ("all", "sequencing") and data.get("jobs"):
        jobs = [Job(_entry_id(j), _int_field(j, "deadline"), _int_field(j, "profit")) for j in data["jobs"]]
        schedule, profit = job_sequencing(jobs)
        out.append("Job Sequencing with Deadlines")
        out.append("  Schedule: " + " -> ".join(j.id for j in schedule))
        out.append(f"  Total profit: {profit}")
    ivs = []
    if algo in ("all", "activity", "weighted"):
        ivs = [Interval(_entry_id(i), _int_field(i, "start"), _int_field(i, "end"),
                         _int_field(i, "profit") if "profit" in i else 1)
               for i in data.get("intervals", [])]
    if algo in ("all", "activity") and ivs:
        chosen = activity_selection(ivs)
        out.append("\nActivity Selection")
        out.append(ascii_gantt(ivs, chosen))
        out.append(f"  Selected {len(chosen)} jobs")
    if algo in ("all", "weighted") and ivs:
        chosen, profit = weighted_interval_scheduling(ivs)
        out.append("\nWeighted Interval Scheduling")
        out.append(ascii_gantt(ivs, chosen))
        out.append(f"  Selected: {', '.join(i.id for i in chosen)}  (profit {profit})")
    return "\n".join(out) if out else "Nothing to run: check the JSON keys 'jobs' and 'intervals'."


def main() -> None:
    parser = argparse.ArgumentParser(description="Job scheduling on JSON input")
    parser.add_argument("file", help="path to a JSON file")
    parser.add_argument("--algo", choices=["all", "sequencing", "activity", "weighted"], default="all")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8") as f:
        print(run(json.load(f), args.algo))


if __name__ == "__main__":
    main()

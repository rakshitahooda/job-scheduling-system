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


def run(data: Dict, algo: str = "all") -> str:
    out = []
    if algo in ("all", "sequencing") and data.get("jobs"):
        jobs = [Job(j["id"], int(j["deadline"]), int(j["profit"])) for j in data["jobs"]]
        schedule, profit = job_sequencing(jobs)
        out.append("Job Sequencing with Deadlines")
        out.append("  Schedule: " + " -> ".join(j.id for j in schedule))
        out.append(f"  Total profit: {profit}")
    ivs = [Interval(i["id"], int(i["start"]), int(i["end"]), int(i.get("profit", 1)))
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

# Job Scheduling System

[![Checks](https://github.com/rakshitahooda/job-scheduling-system/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/rakshitahooda/job-scheduling-system/actions/workflows/checks.yml)

An interactive implementation of classic job scheduling algorithms using Python and JavaScript.

Explore how greedy algorithms and dynamic programming solve scheduling problems, compare their results, and visualise scheduling decisions through an interactive web interface.

## Features

- Three scheduling algorithms
- Interactive browser-based interface
- Dynamic job input and scheduling
- Visual schedule representation
- Step-by-step algorithm decisions
- Command-line execution
- Automated test suite

## Algorithms

| Algorithm | Approach | Time Complexity |
|---|---|---|
| Job Sequencing with Deadlines | Greedy + Disjoint Set | O(n log n) |
| Activity Selection | Greedy | O(n log n) |
| Weighted Interval Scheduling | Dynamic Programming + Binary Search | O(n log n) |

## Preview

This repository does not include a screenshot file. To see the interface, open [`web/index.html`](web/index.html) in a browser. The CLI demo also prints a text schedule and an ASCII Gantt chart from `visualize.py`, which is the simplest way to preview the result without a browser.

## Project Structure

```text
job_scheduling/
├── web/
│   └── index.html
├── scheduler.py
├── visualize.py
├── main.py
├── cli.py
├── sample_data.json
├── test_scheduler.py
├── test_cli.py
└── README.md
```

## Getting Started

### Requirements

- Python 3.11+
- A modern web browser

### Run the command-line demo

```bash
python main.py
```

### Run custom scheduling data

```bash
python cli.py sample_data.json
```

By default `cli.py` runs all three algorithms. Pass `--algo` to run just one:

```bash
python cli.py sample_data.json --algo sequencing
python cli.py sample_data.json --algo activity
python cli.py sample_data.json --algo weighted
```

Accepted values are `all` (the default), `sequencing`, `activity`, and `weighted`. For the shipped `sample_data.json`, sequencing selects `C -> A -> E` (profit 142), activity selects 4 intervals, and weighted selects `J2, J5` (profit 17).

### Example output

Running `python cli.py sample_data.json` on the shipped sample data prints:

```text
Job Sequencing with Deadlines
  Schedule: C -> A -> E
  Total profit: 142

Activity Selection
  Selected 4 jobs

Weighted Interval Scheduling
  Selected: J2, J5  (profit 17)
```

The full command also prints an ASCII Gantt chart for each interval algorithm. Use `--algo sequencing`, `--algo activity` or `--algo weighted` to print only one algorithm.

### Launch the interactive application

Open `web/index.html` in your browser.

### Run tests

```bash
python -m unittest discover -v
```

If pytest is installed, `python -m pytest -v` also collects the same unittest suites.

## Test Results

- 15 automated tests passed using pytest.
- 15 automated tests passed using unittest.
- Includes example cases, edge cases and randomized comparisons against brute-force solutions.

## Tech Stack

- Python
- JavaScript
- HTML
- CSS
- Pytest
- Git

## Learning Outcomes

- Implementing greedy algorithms
- Understanding dynamic programming
- Applying binary search and disjoint-set techniques
- Analysing algorithmic time complexity
- Building interactive algorithm visualisations
- Writing and testing modular Python code

---

*Built as a Data Structures and Algorithms project.*

## License

This project is released under the MIT License. See [LICENSE](LICENSE) for details. Test results and usage are described above; run `python -m unittest discover -v` from the repository root to run the suite.

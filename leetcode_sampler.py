#!/usr/bin/env python3
"""Pick random free LeetCode problems, filtered by difficulty and acceptance rate.

Examples::

    python leetcode_sampler.py                      # one random free problem, opened in the browser
    python leetcode_sampler.py -d hard -n 3 --no-open
    python leetcode_sampler.py -d medium --max-acceptance 40   # the tricky mediums
    python leetcode_sampler.py --rebuild            # regenerate the CSVs from leetcodeProblems.json

The problem list is a snapshot of LeetCode's public problem index
(``leetcodeProblems.json``), flattened into CSV tables. Uses only the standard library.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import webbrowser
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE / "leetcodeProblems.json"
FREE_TABLE = HERE / "free_leetcodeProblems.csv"
LEVELS = {"easy": 1, "medium": 2, "hard": 3}
URL = "https://leetcode.com/problems/{slug}/"


@dataclass(frozen=True)
class Problem:
    number: int
    title: str
    slug: str
    level: int
    accepted: int
    submitted: int

    @property
    def difficulty(self) -> str:
        return {v: k for k, v in LEVELS.items()}[self.level]

    @property
    def acceptance(self) -> float:
        """Acceptance rate in percent."""
        return 100 * self.accepted / self.submitted if self.submitted else 0.0

    @property
    def url(self) -> str:
        return URL.format(slug=self.slug)


def load_free_problems(path: Path = FREE_TABLE) -> list[Problem]:
    with open(path, newline="") as f:
        return [
            Problem(
                number=int(row["stat.frontend_question_id"]),
                title=row["stat.question__title"],
                slug=row["stat.question__title_slug"],
                level=int(row["difficulty.level"]),
                accepted=int(row["stat.total_acs"]),
                submitted=int(row["stat.total_submitted"]),
            )
            for row in csv.DictReader(f)
        ]


def choose(
    problems: list[Problem],
    difficulty: str = "any",
    min_acceptance: float = 0,
    max_acceptance: float = 100,
    count: int = 1,
    rng: random.Random | None = None,
) -> list[Problem]:
    """Sample ``count`` distinct problems that match the filters."""
    pool = [
        p
        for p in problems
        if (difficulty == "any" or p.level == LEVELS[difficulty])
        and min_acceptance <= p.acceptance <= max_acceptance
    ]
    if not pool:
        raise SystemExit("No problems match those filters.")
    return (rng or random).sample(pool, min(count, len(pool)))


def _flatten(entry: dict, prefix: str = "") -> dict:
    """Flatten nested dicts with dotted keys, like pandas.json_normalize."""
    flat = {}
    for key, value in entry.items():
        name = f"{prefix}{key}"
        if isinstance(value, dict):
            flat.update(_flatten(value, f"{name}."))
        else:
            flat[name] = value
    return flat


def rebuild_tables(snapshot: Path = SNAPSHOT, out_dir: Path = HERE) -> dict[str, int]:
    """Regenerate the CSV tables from the JSON snapshot; returns row counts per file."""
    rows = [_flatten(e) for e in json.loads(snapshot.read_text())["stat_status_pairs"]]
    columns = list(dict.fromkeys(k for row in rows for k in row))
    free = [r for r in rows if not r["paid_only"]]
    keep = [
        "stat.question_id",
        "stat.frontend_question_id",
        "stat.question__title",
        "stat.question__title_slug",
        "stat.total_acs",
        "stat.total_submitted",
    ]
    tables = {
        "leetcodeProblems.csv": (rows, columns),
        "free_leetcodeProblems.csv": (free, columns),
    }
    for name, level in LEVELS.items():
        subset = [r for r in free if r["difficulty.level"] == level]
        tables[f"{name}_free_leetcodeProblems.csv"] = (subset, keep)

    counts = {}
    for filename, (table, cols) in tables.items():
        with open(out_dir / filename, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(table)
        counts[filename] = len(table)
    return counts


def main(argv: list[str] | None = None) -> list[Problem]:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-d", "--difficulty", choices=["any", *LEVELS], default="any")
    parser.add_argument("-n", "--count", type=int, default=1, help="how many problems (default 1)")
    parser.add_argument("--min-acceptance", type=float, default=0, help="minimum acceptance rate, percent")
    parser.add_argument("--max-acceptance", type=float, default=100, help="maximum acceptance rate, percent")
    parser.add_argument("--seed", type=int, help="random seed, for repeatable picks")
    parser.add_argument("--no-open", action="store_true", help="print only; don't open a browser")
    parser.add_argument("--rebuild", action="store_true", help="regenerate the CSV tables from the JSON snapshot")
    args = parser.parse_args(argv)

    if args.rebuild:
        for filename, n in rebuild_tables().items():
            print(f"{filename}: {n} problems")
        return []

    picks = choose(
        load_free_problems(),
        args.difficulty,
        args.min_acceptance,
        args.max_acceptance,
        args.count,
        random.Random(args.seed),
    )
    for p in picks:
        print(f"#{p.number} {p.title} [{p.difficulty}, {p.acceptance:.0f}% accepted]\n    {p.url}")
    if not args.no_open:
        webbrowser.open(picks[0].url)
    return picks


if __name__ == "__main__":
    main()

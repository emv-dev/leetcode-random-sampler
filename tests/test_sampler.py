import csv
import random

from leetcode_sampler import HERE, LEVELS, choose, load_free_problems, main, rebuild_tables


def test_free_table_loads_with_sane_stats():
    problems = load_free_problems()
    assert len(problems) > 2000
    assert all(p.level in LEVELS.values() for p in problems)
    assert all(0 <= p.acceptance <= 100 for p in problems)
    assert problems[0].url.startswith("https://leetcode.com/problems/")


def test_filters_are_respected():
    problems = load_free_problems()
    picks = choose(problems, "hard", 0, 30, count=20, rng=random.Random(0))
    assert len(picks) == 20
    assert len({p.slug for p in picks}) == 20
    assert all(p.difficulty == "hard" and p.acceptance <= 30 for p in picks)


def test_seed_makes_picks_repeatable():
    first = main(["-d", "medium", "-n", "3", "--seed", "7", "--no-open"])
    second = main(["-d", "medium", "-n", "3", "--seed", "7", "--no-open"])
    assert first == second


def test_rebuild_reproduces_the_shipped_tables(tmp_path):
    counts = rebuild_tables(out_dir=tmp_path)
    for filename, n in counts.items():
        with open(HERE / filename, newline="") as f:
            assert sum(1 for _ in csv.DictReader(f)) == n, filename

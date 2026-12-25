# leetcode-random-sampler

[![CI](https://github.com/emv-dev/leetcode-random-sampler/actions/workflows/ci.yml/badge.svg)](https://github.com/emv-dev/leetcode-random-sampler/actions/workflows/ci.yml)

A small command line tool for interview practice: it picks random **free** LeetCode problems,
filtered by difficulty and acceptance rate, and opens one in your browser. Sampling at random
keeps practice honest, and the acceptance-rate filter finds the problems most people get wrong.

```console
$ python leetcode_sampler.py -d medium --max-acceptance 40 -n 2 --no-open
#2875 Minimum Size Subarray in Infinite Array [medium, 31% accepted]
    https://leetcode.com/problems/minimum-size-subarray-in-infinite-array/
#1712 Ways to Split Array Into Three Subarrays [medium, 33% accepted]
    https://leetcode.com/problems/ways-to-split-array-into-three-subarrays/
```

No dependencies beyond Python 3.10+.

## Options

| Flag | Meaning |
| --- | --- |
| `-d easy\|medium\|hard\|any` | difficulty (default any) |
| `-n N` | number of problems |
| `--min-acceptance`, `--max-acceptance` | acceptance-rate window in percent |
| `--seed S` | repeatable picks |
| `--no-open` | print only |
| `--rebuild` | regenerate the CSV tables from the JSON snapshot |

## Data

`leetcodeProblems.json` is a snapshot of LeetCode's public problem index. `--rebuild` flattens it
into `leetcodeProblems.csv`, keeps the free problems in `free_leetcodeProblems.csv`, and splits
those by difficulty. `sample.ipynb` is the original notebook version of the same pipeline, handy
for slicing the data with pandas.

## Tests

```bash
pip install pytest
pytest -q
```

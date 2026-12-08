# 0/1 Knapsack Blitz — Fastest Solver

[![0/1 Knapsack Blitz](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/haidildariell/knapsack-blitz-v1-entry/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/haidildariell/knapsack-blitz-v1-entry/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Bounty: https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313

Solves 0/1 knapsack instances fast. Reads one `<id>.in` file from the input
directory and writes the optimal answers to `<id>.out` in the output
directory.

## Run

```sh
python3 main.py
```

For local testing, set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR`
(defaults: `/input` and `/output`).

## Input / output

- Input: `T` test cases; each case is `N W` followed by `N` lines
  `weight value`.
- Output: one optimal integer per case, in the same order.

## Solver

Per case, after filtering to usable items (`weight <= W`, `value > 0`):

1. **All-fit:** if total weight `<= W`, the answer is the sum of values.
2. **No lossy reduction:** items sharing a weight or a value are
   distinct and may be taken together, so the DP runs over all usable
   items. The per-case bounds keep the chosen DP cheap (at most ~2e6
   C-speed cell operations).
3. **`n <= 30`:** meet-in-the-middle with Pareto pruning and binary search.
4. **Otherwise:** the cheaper of capacity DP (`n * W`) and value DP
   (`n * total value`). Both DPs use C-speed slice operations
   (`map(max/min, ...)` over slices), never a Python loop per cell.
5. A Pareto-frontier DP is kept only as a safety fallback.

Pure Python 3 standard library, no network access.

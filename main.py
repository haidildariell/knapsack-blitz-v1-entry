#!/usr/bin/env python3
"""0/1 Knapsack Blitz — fastest solver.

Reads one <id>.in file from the input directory (default /input, or
MAKEFUN_INPUT_DIR), writes the optimal answers to <id>.out in the output
directory (default /output, or MAKEFUN_OUTPUT_DIR).

Input format: T test cases; each case: "N W" then N lines "weight value".
Output: one optimal integer per case, in order.

Solver design (per case, after filtering to usable items only):
  - all-fit: total weight <= W -> sum of values.
  - DP over all usable items (no grouping reduction — items sharing
    a weight or value are distinct and may be taken together, so any
    reduction that drops copies changes the optimum). The cheaper of
    capacity DP and value DP is chosen; the per-case bounds keep the
    chosen cost at most ~2e6 C-speed cell operations.
  - n <= 30: meet-in-the-middle with Pareto pruning + binary search.
  - otherwise the cheaper of capacity DP (n*W) and value DP (n*V).
  - both DPs use C-speed slice tricks (map/max over slices), never a
    Python loop per cell.
  - a Pareto-frontier DP is kept as a safety fallback only.
"""

import bisect
import os
import sys

INF = 10 ** 30


def solve_capacity(items, W):
    """DP over capacity. items: list of (weight, value)."""
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        rhs = [x + v for x in dp[:W + 1 - w]]
        dp[w:] = list(map(max, dp[w:], rhs))
    return dp[W]


def solve_value(items, W):
    """DP over total value. Returns max value with weight <= W."""
    total_v = sum(v for _, v in items)
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        if w > W:
            continue
        rhs = [x + w for x in dp[:total_v + 1 - v]]
        dp[v:] = list(map(min, dp[v:], rhs))
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _pareto_subsets(half):
    """All subset (weight, value) pairs of half, Pareto-pruned."""
    subs = [(0, 0)]
    for w, v in half:
        subs += [(sw + w, sv + v) for sw, sv in subs]
    subs.sort(key=lambda p: (p[0], -p[1]))
    pruned = []
    best_v = -1
    last_w = -1
    for w, v in subs:
        if w == last_w or v <= best_v:
            continue
        pruned.append((w, v))
        best_v = v
        last_w = w
    return pruned


def solve_mitm(items, W):
    """Meet-in-the-middle for n <= 30."""
    mid = len(items) // 2
    left = _pareto_subsets(items[:mid])
    right = _pareto_subsets(items[mid:])
    right_w = [w for w, _ in right]
    right_v = [v for _, v in right]
    best = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect.bisect_right(right_w, W - w) - 1
        if i >= 0 and v + right_v[i] > best:
            best = v + right_v[i]
    return best


def solve_pareto(items, W):
    """Pareto-frontier DP (fallback; should not be needed)."""
    frontier = [(0, 0)]  # (weight, value), weight ascending, value strictly increasing
    for w, v in items:
        merged = frontier + [(fw + w, fv + v) for fw, fv in frontier if fw + w <= W]
        merged.sort(key=lambda p: (p[0], -p[1]))
        pruned = []
        best_v = -1
        last_w = -1
        for mw, mv in merged:
            if mw == last_w or mv <= best_v:
                continue
            pruned.append((mw, mv))
            best_v = mv
            last_w = mw
        frontier = pruned
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    """items: raw list of (weight, value). Returns the optimal value."""
    if W == 0 or not items:
        return 0
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = sum(w for w, _ in usable)
    total_v = sum(v for _, v in usable)
    if total_w <= W:
        return total_v
    n = len(usable)
    if n <= 30:
        return solve_mitm(usable, W)
    # No grouping reduction: items sharing a weight (or a value) are
    # distinct and may be taken together, so dropping or merging copies
    # changes the optimum (proven by p1-practice). The DP runs over all
    # usable items instead; the per-case bounds guarantee the cheaper
    # direction costs at most ~2e6 C-speed cell operations.
    if n * W <= n * total_v:
        if W + 1 > 20_000_000:
            return solve_pareto(usable, W)
        return solve_capacity(usable, W)
    if total_v + 1 > 20_000_000:
        return solve_pareto(usable, W)
    return solve_value(usable, W)


def solve_all(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        out.append(str(solve_case(items, W)))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    if not names:
        return 0
    name = names[0]
    stem = name[:-3]
    with open(os.path.join(in_dir, name), "r") as fh:
        data = fh.read()
    answers = solve_all(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
        fh.write("\n".join(answers))
        if answers:
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""0/1 Knapsack Blitz: exact solver, Python 3.13 standard library only.

Reads one batch from /input/<id>.in, writes one answer per case to
/output/<id>.out.  No network, no wall clock, no unseeded randomness:
the same input always produces the same bytes.

Per case, with n usable items (weight <= W, value > 0):
  * total weight <= W            -> every usable item fits: sum of values
  * n <= 30                     -> meet in the middle
  * n * W <= 2,000,000          -> DP over capacities (slice-comprehension inner loop)
  * n * total value <= 2,000,000 -> DP over values (min weight per value)
  * otherwise                   -> Pareto-frontier DP (safety net; the rules
                                   guarantee one of the four bounds holds)
Items heavier than W can never be used and value-0 items can never raise
the maximum, so both are dropped up front.
"""

import os
from bisect import bisect_right

CAP_DP_CELLS = 2_000_000


def solve_weight(items, W):
    """DP over capacities. dp[c] = best value with capacity c.

    The inner step is a slice comprehension over copies, so it reads
    the pre-item values (0/1: each item used at most once).  The whole
    range [w, W] is updated every item: dp[c] for c beyond the total
    weight of the items processed so far is a plateau equal to the best
    value so far, not zero, so a capped range would under-report it.
    """
    dp = [0] * (W + 1)
    for w, v in items:
        cand = [x + v for x in dp[:W + 1 - w]]
        tail = dp[w:]
        dp[w:] = [a if a >= b else b for a, b in zip(tail, cand)]
    return dp[W]


def solve_value(items, W, total_v):
    """DP over values. dp[v] = min weight achieving exactly value v."""
    INF = 10 ** 30
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        # After this item, values up to cur + v are reachable; update
        # exactly that range.
        hi = cur + v
        cand = [x + w for x in dp[:hi + 1 - v]]
        tail = dp[v:hi + 1]
        dp[v:hi + 1] = [a if a <= b else b for a, b in zip(tail, cand)]
        cur = hi
    for vv in range(total_v, -1, -1):
        if dp[vv] <= W:
            return vv
    return 0


def solve_mitm(items, W):
    """Meet in the middle for n <= 30."""
    h = len(items) // 2
    left, right = items[:h], items[h:]

    # Right half: all subset (weight, value) pairs, pruned to the
    # Pareto frontier (sorted by weight, strictly increasing value).
    rstates = [(0, 0)]
    for w, v in right:
        rstates += [(rw + w, rv + v) for rw, rv in rstates]
    rstates.sort()
    rw_list = []
    rv_list = []
    best = -1
    for w, v in rstates:
        if v > best:
            best = v
            rw_list.append(w)
            rv_list.append(v)

    # Left half: for each subset, binary-search the best right partner.
    ans = 0
    lstates = [(0, 0)]
    for w, v in left:
        lstates += [(lw + w, lv + v) for lw, lv in lstates]
    for w, v in lstates:
        if w > W:
            continue
        i = bisect_right(rw_list, W - w) - 1
        if i >= 0:
            tot = v + rv_list[i]
            if tot > ans:
                ans = tot
    return ans


def solve_pareto(items, W):
    """Dominance-pruned state list. Safety net only: the competition
    guarantees every case meets one of the four bounds above."""
    states = [(0, 0)]
    for w, v in items:
        new = [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
        merged = sorted(states + new)
        pruned = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                best = sv
                pruned.append((sw, sv))
        states = pruned
    return states[-1][1]


def solve_case(items, W):
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(usable)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    if n <= 30:
        return solve_mitm(usable, W)
    if n * W <= CAP_DP_CELLS:
        return solve_weight(usable, W)
    if n * total_v <= CAP_DP_CELLS:
        return solve_value(usable, W, total_v)
    return solve_pareto(usable, W)


def main():
    # The harness mounts the case at /input and collects /output/<id>.out,
    # and names those mounts through env vars: on a container driver the
    # vars hold the container paths themselves, on the process driver
    # they hold the mounts' host directories.  Fall back to the container
    # paths so a plain local run works too.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if not names:
        return
    in_path = os.path.join(in_dir, names[0])
    stem = names[0][:-3]
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(solve_case(items, W))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write("\n".join(str(a) for a in answers) + "\n")


if __name__ == "__main__":
    main()

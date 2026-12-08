# Knapsack Blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Ezreal23/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Ezreal23/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A make.fun entry for [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313): a single `main.py` (Python 3.13, standard library only, no network) that solves batches of 0/1 knapsack cases exactly and as fast as possible. It reads `/input/<id>.in` and writes one maximum total value per case to `/output/<id>.out`.

## How it works

Every case meets at least one of four bounds, each with a fast exact method, so the solver picks per case:

- **All fit** — total weight of usable items ≤ W: the answer is the sum of values.
- **n ≤ 30** — meet in the middle: enumerate both halves (≤ 2¹⁵ subsets each), prune the right half to its Pareto frontier, binary-search the best partner.
- **n × W ≤ 2,000,000** — DP over capacities, inner step as a slice comprehension over copies (reads pre-item values, so each item is used at most once).
- **n × total value ≤ 2,000,000** — DP over values (minimum weight per value), same vectorised form.
- **Otherwise** — a dominance-pruned Pareto-frontier DP as a safety net (the rules guarantee one of the four bounds holds, so this never triggers on a legal case).

Items heavier than W can never be used and value-0 items can never raise the maximum, so both are dropped up front. The program is fully deterministic: same input, same bytes out.

## Local verification

- All 4 public examples match their references byte for byte (`ex1-brief`, `ex2-brief`, `ex3-edges`, `p1-practice` in 0.14s against a 1.6s cap).
- 400 random small cases checked against brute-force subset enumeration; 60 weight-DP and 60 value-DP cases against independent textbook DPs; edge cases (N = 0, W = 0, all too heavy, exact fit, zero values, W = 10¹⁸) all pass.
- Synthetic hidden-test-shaped batches (N = 20,000 with W = 60 and W = 4,000; N = 500 value-DP cases; N = 26/28/30 meet-in-the-middle; 15,000-item all-fit; 1,500 small cases) run in 0.06–0.15s each locally against 1.5–1.6s caps, with answers cross-checked against independent implementations.
- Two runs of the practice batch produce byte-identical output.

## License

MIT. See [LICENSE](LICENSE).

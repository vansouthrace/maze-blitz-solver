# Maze Blitz Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/vansouthrace/maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/vansouthrace/maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) bounty on [make.fun](https://make.fun).

`main.py` reads a batch of mazes and prints the fewest 4-directional steps
from `S` to `E` per maze, or `-1` when the exit cannot be reached. It runs
once per test: it reads the batch from `/input/<id>.in` (the only file in
`/input`) and writes the answers to `/output/<id>.out`. When `/input` holds
no file it falls back to reading stdin and printing to stdout (this fallback
exists only so the public sample check works; the real grader uses files).

## Algorithm

Bitset bidirectional BFS, in two phases:

- **Phase 1 — per-row bitsets.** Each maze row is one Python big int (bit =
  open cell). One BFS layer expands whole rows at C speed with shifts and
  ORs, so a layer costs O(active rows) small-int ops instead of a Python
  step per cell. This is cheapest while a frontier spans only a few rows
  (corridors, serpentines, braided mazes).
- **Phase 2 — whole-grid bitset.** Once either frontier spans more than 8
  rows, the whole grid becomes a single big int (one guard bit per row,
  always 0 in the open mask, so a horizontal shift can never leak a cell
  into the neighbouring row) and one layer is a handful of big-int ops over
  the entire grid at once, no matter how wide the frontier has grown.

The two searches grow from `S` and `E` in strict alternation (their depths
stay within 1 of each other). The first time a fresh frontier touches the
other side's visited set, the sum of the two depths is the shortest path
length. No bounds checks anywhere: the guard bits and the open mask make
every shift land on a real cell or get masked away, so edges never wrap and
rows never run together.

## Measured speed

Timed locally (CPython 3.12, median of 5 runs, CPU time per case; the null
entry — a do-nothing Python program — costs ~25,000 µs on this machine, and
the grader subtracts it). All three public examples are correct.

| case | cells | CPU µs | net of null |
| --- | --- | --- | --- |
| ex1-brief | 23 | 28,586 | ~3,500 |
| ex2-edges | 287 | 30,505 | ~5,400 |
| p1-practice | ~212,000 | 41,917 | ~16,800 |
| **all three** | | | **~25,800** |

For comparison, the same solver as a plain per-row bitset BFS (phase 1
only) costs ~44,400 µs net on the practice case, and the whole-grid form
(phase 2 only) costs ~14,500 µs net there but is ~2x slower on long
serpentine corridors. The hybrid takes the fast side of each. A 120x120
serpentine maze with a 7,139-step answer and a 120x120 fully open grid both
solve in ~15 ms of solver time, and 60 randomized fuzz batches (hundreds of
mazes, all shapes and densities) match an independent deque-BFS reference
exactly.

## Usage

```sh
python3 main.py < mazes.in
```

Input format: first line `T` (number of mazes), then per maze a line `R C`
followed by `R` lines of exactly `C` characters (`.`, `#`, `S`, `E`).
Output: `T` lines, one shortest-path length per maze in input order.

## License

MIT. See [LICENSE](LICENSE).

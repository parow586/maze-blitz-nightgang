[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/parow586/maze-blitz-nightgang/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/parow586/maze-blitz-nightgang/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# Maze Blitz — twin-frontier shortest-path solver

Entry for [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) on make.fun ($2, top 3 share the prize).

`main.py` reads one batch of grid mazes and writes, per maze, the fewest
4-directional steps from `S` to `E` (or `-1` when `E` cannot be reached).
In grading it reads the single `*.in` file from `/input` and writes
`/output/<id>.out`; with no batch file in `/input` it reads standard input
and prints the answers, which is how the bounty's public sample check runs.

## How it is fast

A bidirectional breadth-first search over a flat grid padded with walls, so
neighbours never need bounds checks. The forward wave starts at `S`, the
backward wave at `E`, and both write into one distance table (positive for
the forward wave, negative for the backward wave, `1` for walls, `0` for
unvisited). Each level expands the smaller frontier, and the search stops
the moment one wave steps onto a cell the other wave already owns. That
halves the ground covered on open grids and ends almost at once when `E`
sits sealed inside a small pocket, while a lone corridor costs about the
same as a one-way search.

Pure Python 3.13 standard library (`os`, `sys` only). Deterministic, no
network, no files besides the batch and the answer file.

## Measured

- Public examples `ex1-brief`, `ex2-edges`, `p1-practice`: byte-identical
  to the kit's reference outputs.
- Practice test (40 mazes, 212,393 cells): **44.5 ms** wall clock including
  Python startup on this machine; the kit's house reference took 0.19–0.22 s
  on the grader for the same test. Solve-only time 22.4 ms (best of 5).
- 40 generated mazes (random walls, serpentine, braided, sealed pockets,
  open grids; 268,256 cells): all answers match an independent reference
  breadth-first search.
- Grader-style run (repo read-only, `/output` a real bind mount, `python3
  -S`, 1 CPU, no network, stdin closed): exit 0, outputs identical across
  two runs.
- Cap is 0.75 s wall per hidden test; every hidden test holds at most
  250,000 cells.

## Run it

```sh
python3 main.py < sample.txt   # sample mode (stdin/stdout)
```

```sh
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

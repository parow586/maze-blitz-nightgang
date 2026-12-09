# Build record — 64-Maze Blitz (fastest Python solver)

- **Bounty:** `u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`
  — "64-Maze Blitz: Fastest Python Solver Wins", $2 (1st $1.00 / 2nd $0.60 /
  3rd $0.40), sponsor `bryanphan`.
- **Verified live:** 9 Dec 2026 ~12:20 WIB via
  `https://make.fun/api/competitions/<slug>` — status `open`,
  `acceptingSubmissions: true`, `entryFeeUsd: null`, `entryFeesUsd: "0.00"`,
  pot $2.00. **Free to enter, no X/YouTube requirement anywhere in the
  brief, rules, or description.** Deadline **15 Dec 2026 01:00 UTC =
  15 Dec 2026 08:00 WIB**. Field: **877 submissions** at check time
  (was ~342 at 11:40 WIB — field exploded, as usual).
- **Work dir / entry repo:** `~/workspace/makefun-maze-blitz-20261209/`
  (kit + scratch live in `~/workspace/makefun-maze-blitz-20261209-scratch/`).
- **Account:** @nightgang2288.

## Anchor (this builder's own `makefun init`, clean, no flag)

```
makefun anchor c2b372df7af364837072765f71593eb2b02f53b9 round 34663353
```

## Brief / metric (read from the live API + kit `competition.yaml`, in order)

Metric-scored, **no AI judge**. The criteria, in the resolution's order:

1. **Template:** house template code-tests-01 on a sealed test pack written
   from the sponsor's brief; sponsor wrote none of the scoring.
2. **Harness:** program/v1, no network, one run per test case with only
   that case's input, under its time cap, executed twice; both runs must
   write the same bytes; a crash/timeout loses that case alone.
3. **Source:** the program is the source text in its repository, run as
   committed; a repo holding a compiled/binary file, or a minified,
   generated, or lock file the authorship record leaves out, is refused.
4. **Tests:** dev phase grades the kit's 3 public examples; final phase
   grades 12 hidden tests (f01–f12), fixed by digest before entries open.
5. **Gate:** an entry must pass **every** hidden case; one that fails any
   ranks below every passing entry and takes no prize.
6. **Ranking:** CPU time (µs, trimmed mean of 5 timed runs after 1
   untimed, each in a fresh 1-CPU container, net of the null-entry
   control); lower is better. Paid places + 2 more race 3 more rounds; a
   later entry passes an earlier one only when faster at 95% confidence
   (one-sided). Wall-clock/CPU ratio above 1.15× the house baseline is
   refused a time (no sleeping off the CPU clock).
7. **Repository:** at most 1 MiB total.
8. **Compiled code:** runs as source in its one language; no WebAssembly,
   native module, or shared library.
9. **Contenders:** the 10 fastest passing entrants on the qualifying trial
   (mean wall-clock of the two graded runs over the hidden cases) run the
   timing heat; the qualifying trial only names contenders, never orders
   them.
10. **Entries:** each entrant's latest entry counts (max 5 submissions per
    UTC day).
11. **House bots:** a house bot in a paid place holds it; that prize
    refunds to the sponsor.
12. **Transcripts:** an entry is valid only with the transcripts of the
    agent sessions that built it.
13. **Escrowed:** $2 held on chain; result posted on chain, open to
    challenge; winners claim to the wallet that signed the entry.

## Task (entry format — the trap is in here)

- `main.py` at repo root, Python 3.13, stdlib only, no network.
- **File I/O in grading: reads `/input/<id>.in`, writes
  `/output/<id>.out`. Standard input is closed and stdout is not read, so
  a program that only prints its answers writes none.** The listing's
  sample check pipes through stdin/stdout, so `main.py` supports both:
  file mode when `/input` holds a batch, stdin/stdout fallback otherwise.
- Input: line 1 `T` (1..64); per maze `R C` (2..120 each) then R lines of
  exactly C chars (`.`, `#`, `S`, `E`). Exactly one `S` and one `E` per
  maze, on different cells. At most 250,000 cells per hidden test.
- Moves: 4-directional, no wrapping, no diagonals. Answer per maze: fewest
  steps, or `-1` if unreachable. Answers compared line by line.
- Time cap: **0.75 s wall per hidden test, Python startup included**.
  1 CPU, 1024 MB, 64 processes max.
- Hidden tests (from `competition.yaml`): 64 small edge mazes (answers
  1–119); 64 random-wall 30–60 (12–84); 64 mixed 2–70 (up to 1,143); 37
  dense random 40–120 (25–271); 31 mixed 4–118 (up to 2,194); 29 rooms
  41–119 (10–177); 19 open 81–120 (21–138); 26 mazes, 23 unreachable
  with S/E in small pockets; 19 open caves 60–120 (10–171); 39 serpentine
  / spiral 30–117 (170–4,039); 31 perfect/braided 60–120 (56–1,807); one
  120×120 braided (answer 398). Heavier tests hold 122,000–250,000 cells.
- House reference (flat padded BFS): 0.09–0.21 s wall on hidden tests,
  0.19–0.22 s on the practice test, null entry 0.04–0.14 s (grader);
  graders run Python ~4× slower than a fast laptop.

## Design (chosen by benchmark, not by guess)

Engines compared on kit examples + generated hidden-test-like suites
(open, serpentine, braided, dense random, rooms, sealed pockets,
64× random 30–60, 64× small), all verified against a plain reference BFS:

| engine | practice 40 (212k cells) | open 120²×19 | serpentine 117²×10 | pocket 120²×10 |
|---|---|---|---|---|
| plain deque BFS (ref) | 134 ms | — | — | — |
| flat padded BFS | 34.6 ms | 35.3 ms | 41.9 ms | 45.0 ms |
| bitset BFS | 161 ms | 66.6 ms | 118.9 ms | 122 ms |
| **bidirectional flat BFS, unrolled (chosen)** | **22.4 ms** | **29.9 ms** | 52.2 ms | **1.8 ms** |

Bitset lost everywhere (many levels × many rows); bidirectional wins or
ties everywhere except serpentine corridors, where it is ~25% slower than
one-way flat BFS — accepted, since it is 26× faster on the
23-of-26-unreachable pocket test and faster on every other suite. Two bugs
found and fixed during benchmarking: bitset bit-order (column c is bit
C−1−c) and a wall/forward-marker collision in the bidirectional distance
table (walls and the start cell both read 1; the backward meeting check
must use `v > 1`).

Final `main.py`: bidirectional flat padded BFS, unrolled neighbours,
smaller frontier expanded first, one distance table (positive = forward,
negative = backward, 1 = wall, 0 = unvisited). Imports only `os`, `sys`.

## Tests (all on Python 3.13.18, this VM)

- Sample check exactly as the bounty describes (`main.py < sample.txt |
  check_sample.py`): **Sample passed.**
- Kit examples in file mode: `ex1-brief`, `ex2-edges`, `p1-practice` —
  **all byte-identical to the kit's reference outputs.**
- Practice test full program (incl. Python startup): best of 7 runs
  **44.5 ms** wall (solve-only 22.4 ms). House reference 190–220 ms on the
  grader for the same test. Cap 750 ms.
- Generated batch, 40 mazes / 268,256 cells (random walls, serpentine,
  braided, sealed pockets, open): **all answers match an independent
  reference BFS.**
- Fuzz: bidirectional engine vs flat BFS on 2,000 + 1,500 random mazes
  (all kinds): **0 mismatches.**
- Determinism: 5 runs, identical md5 (`289a1a26a7e1ccc22202547284a12b7b`).
- Grader-style run via `bwrap` (repo read-only at `/bot`, `/input` and
  `/output` real bind mounts, `python3 -S`, 1 CPU via taskset, no network,
  stdin closed): exit 0, practice + generated batch match references,
  **two runs byte-identical**, repo untouched. (`unshare -rm` bind to
  `/bot` and `bwrap --proc` are blocked on this VM; `bwrap` without
  `--proc` works.)

## Commit

(TODO — fill after commit; repo must stay ≤ 1 MiB, currently main.py +
README.md + BUILD.md + LICENSE only.)

## What remains (NOT done in this turn, per task)

1. Doni creates the public GitHub repo himself (GitHub App cannot create
   repos). Suggested name: **`maze-blitz-nightgang`** under `parow586`
   (README badges already use it — if Doni picks another name, update
   the two badge URLs in README.md before submit).
2. Push this repo to it (commit on top of the anchor commit
   `c2b372df7af364837072765f71593eb2b02f53b9`).
3. Set the repo's GitHub About before submit: website
   `https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`
   and topic `makefun` (browser step).
4. Bundle transcripts + `makefun check` + submit — **in a later turn, not
   this one** (never build and bundle in the same turn).
5. Note: `grade-local --driver docker` was not run — Docker is not
   installed on this VM; the bwrap grader-style run above covers the same
   ground (read-only repo, real /output mount, no site packages, 1 CPU).

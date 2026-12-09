#!/usr/bin/env python3
"""Twin-frontier maze sprinter for 64-Maze Blitz.

Reads one batch of grid mazes and writes, for each maze, the fewest
4-directional steps from 'S' to 'E' (or -1 when 'E' cannot be reached).

Grading mode (the real one): the batch is the single ``*.in`` file inside
``/input`` and the answers go to ``/output/<same id>.out``. Standard input
is closed while grading, so printing answers would write nothing.
Sample mode: when ``/input`` holds no batch file, the program instead reads
the batch from standard input and prints the answers, which is how the
bounty's public sample check runs it.

Engine: a bidirectional breadth-first search over a flat grid padded with
walls, so neighbours never need bounds checks. The forward wave starts at
'S', the backward wave at 'E'; both write into one distance table (positive
values for the forward wave, negative for the backward wave, 1 for walls, 0
for unvisited). Each level expands the smaller frontier, and the search
stops the moment one wave steps onto a cell the other wave already owns.
That halves the ground covered on open grids and ends almost at once when
'E' sits sealed inside a small pocket, while a lone corridor costs about
the same as a one-way search. Pure standard library, deterministic, no
network, no files besides the batch and the answer file.
"""

import os
import sys

# '#' -> 1 (wall), every other byte -> 0 (open cell).
_WALL_TABLE = bytes(1 if i == 35 else 0 for i in range(256))


def _shortest(rows, nrows, ncols):
    """Fewest steps from 'S' to 'E' in one maze, or -1 if unreachable."""
    width = ncols + 2
    dist = [1] * ((nrows + 2) * width)
    start = end = -1
    for r in range(nrows):
        row = rows[r]
        base = (r + 1) * width + 1
        j = row.find(b"S")
        if j >= 0:
            start = base + j
        j = row.find(b"E")
        if j >= 0:
            end = base + j
        dist[base:base + ncols] = row.translate(_WALL_TABLE)
    dist[start] = 1
    dist[end] = -1
    # A wall and the start cell both read 1, so the backward wave must
    # treat only values above 1 as forward-owned; 1 on its own is never a
    # meeting point (the forward wave finds 'E' itself when the two waves
    # truly touch there).
    fore = [start]
    back = [end]
    push_fore = fore.append
    push_back = back.append
    head_fore = head_back = 0
    depth_fore = depth_back = 0
    while head_fore < len(fore) and head_back < len(back):
        if len(fore) - head_fore <= len(back) - head_back:
            stamp = depth_fore + 2
            stop = len(fore)
            while head_fore < stop:
                cell = fore[head_fore]
                head_fore += 1
                nxt = cell - 1
                seen = dist[nxt]
                if seen == 0:
                    dist[nxt] = stamp
                    push_fore(nxt)
                elif seen < 0:
                    return depth_fore + 1 + (-seen - 1)
                nxt = cell + 1
                seen = dist[nxt]
                if seen == 0:
                    dist[nxt] = stamp
                    push_fore(nxt)
                elif seen < 0:
                    return depth_fore + 1 + (-seen - 1)
                nxt = cell - width
                seen = dist[nxt]
                if seen == 0:
                    dist[nxt] = stamp
                    push_fore(nxt)
                elif seen < 0:
                    return depth_fore + 1 + (-seen - 1)
                nxt = cell + width
                seen = dist[nxt]
                if seen == 0:
                    dist[nxt] = stamp
                    push_fore(nxt)
                elif seen < 0:
                    return depth_fore + 1 + (-seen - 1)
            depth_fore += 1
        else:
            stamp = -(depth_back + 2)
            stop = len(back)
            while head_back < stop:
                cell = back[head_back]
                head_back += 1
                nxt = cell - 1
                seen = dist[nxt]
                if seen == 0:
                    dist[nxt] = stamp
                    push_back(nxt)
                elif seen > 1:
                    return depth_back + 1 + (seen - 1)
                nxt = cell + 1
                seen = dist[nxt]
                if seen == 0:
                    dist[nxt] = stamp
                    push_back(nxt)
                elif seen > 1:
                    return depth_back + 1 + (seen - 1)
                nxt = cell - width
                seen = dist[nxt]
                if seen == 0:
                    dist[nxt] = stamp
                    push_back(nxt)
                elif seen > 1:
                    return depth_back + 1 + (seen - 1)
                nxt = cell + width
                seen = dist[nxt]
                if seen == 0:
                    dist[nxt] = stamp
                    push_back(nxt)
                elif seen > 1:
                    return depth_back + 1 + (seen - 1)
            depth_back += 1
    return -1


def _solve_batch(blob):
    """Solve every maze in one batch blob; return the answer text."""
    tokens = blob.split()
    total = int(tokens[0])
    pos = 1
    answers = []
    for _ in range(total):
        nrows = int(tokens[pos])
        ncols = int(tokens[pos + 1])
        pos += 2
        rows = tokens[pos:pos + nrows]
        pos += nrows
        answers.append(str(_shortest(rows, nrows, ncols)))
    return ("\n".join(answers) + "\n").encode()


def _batch_path(indir):
    """Path of the single ``*.in`` file in indir, or None when absent."""
    try:
        names = sorted(os.listdir(indir))
    except OSError:
        return None
    for name in names:
        if name.endswith(".in"):
            return os.path.join(indir, name)
    return None


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    src = _batch_path(indir)
    if src is None:
        sys.stdout.buffer.write(_solve_batch(sys.stdin.buffer.read()))
        return 0
    with open(src, "rb") as handle:
        blob = handle.read()
    stem = os.path.basename(src)[:-3]
    dest = os.path.join(outdir, stem + ".out")
    with open(dest, "wb") as handle:
        handle.write(_solve_batch(blob))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

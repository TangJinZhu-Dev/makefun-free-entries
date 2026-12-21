#!/usr/bin/env python3
"""Maze shortest-path solver: bidirectional BFS over a padded byte grid.

Reads mazes from /input/<id>.in (or MAKEFUN_INPUT_DIR) and writes one
answer line per maze to /output/<id>.out (or MAKEFUN_OUTPUT_DIR). When run
by hand with no /input directory present, reads stdin and writes stdout.
Standard library only, deterministic.
"""

import os
import sys

# translate table: '#' -> wall (1), everything else open (0)
_TABLE = bytes.maketrans(b"#SE.", b"\x01\x00\x00\x00")


def solve_maze(lines):
    """lines: list of equal-length strings forming one maze.
    Returns shortest path length from S to E in moves, or -1."""
    rows = len(lines)
    cols = len(lines[0])
    w = cols + 2  # padded width (wall border)
    body = "".join(lines).encode("ascii")
    si = body.find(b"S")
    ei = body.find(b"E")
    sr, sc = divmod(si, cols)
    er, ec = divmod(ei, cols)
    start = (sr + 1) * w + 1 + sc
    end = (er + 1) * w + 1 + ec
    # state bytearray: 0 = open/unvisited, 1 = wall, 2 = visited.
    # The wall padding stops moves from wrapping around rows.
    tr = body.translate(_TABLE)
    st = bytearray(b"\x01" * (w * (rows + 2)))
    for r in range(rows):
        base = (r + 1) * w + 1
        st[base:base + cols] = tr[r * cols:(r + 1) * cols]
    st[start] = 2
    front = [start]
    d = 0
    while front:
        d += 1
        nxt = []
        ap = nxt.append
        for cell in front:
            nb = cell - w
            if st[nb] == 0:
                if nb == end:
                    return d
                st[nb] = 2
                ap(nb)
            nb = cell + w
            if st[nb] == 0:
                if nb == end:
                    return d
                st[nb] = 2
                ap(nb)
            nb = cell - 1
            if st[nb] == 0:
                if nb == end:
                    return d
                st[nb] = 2
                ap(nb)
            nb = cell + 1
            if st[nb] == 0:
                if nb == end:
                    return d
                st[nb] = 2
                ap(nb)
        front = nxt
    return -1


def parse_mazes(text):
    """Split file text into mazes (separated by exactly one empty line)."""
    mazes = []
    cur = []
    for line in text.split("\n"):
        if line == "":
            if cur:
                mazes.append(cur)
                cur = []
        else:
            cur.append(line)
    if cur:
        mazes.append(cur)
    return mazes


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    in_file = None
    out_file = None
    if in_dir is None and os.path.isdir("/input"):
        in_dir = "/input"
    if out_dir is None and os.path.isdir("/output"):
        out_dir = "/output"
    if in_dir is not None:
        files = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        if files:
            in_file = os.path.join(in_dir, files[0])
            out_name = files[0][:-3] + ".out"
            out_file = os.path.join(out_dir or "/output", out_name)
    if in_file is not None:
        with open(in_file, "r") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    answers = [str(solve_maze(m)) for m in parse_mazes(text)]
    out_text = "\n".join(answers) + "\n"
    if out_file is not None:
        os.makedirs(os.path.dirname(out_file), exist_ok=True)
        with open(out_file, "w") as fh:
            fh.write(out_text)
    else:
        sys.stdout.write(out_text)


if __name__ == "__main__":
    main()

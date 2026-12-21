#!/usr/bin/env python3
"""Sum of squares of the even integers on one input line.

Reads the line from /input/<id>.in (or MAKEFUN_INPUT_DIR) and writes the
sum to /output/<id>.out (or MAKEFUN_OUTPUT_DIR). When run by hand with no
/input directory present, reads stdin and writes stdout.
Standard library only, deterministic. Exact Python integers throughout.
"""

import os
import sys

_EVEN_LAST_DIGITS = frozenset("02468")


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

    total = 0
    for tok in text.split():
        # Even iff the last decimal digit is even; this avoids parsing
        # the (often huge) odd integers at all.
        if tok[-1] in _EVEN_LAST_DIGITS:
            x = int(tok)
            total += x * x

    out_text = str(total) + "\n"
    if out_file is not None:
        os.makedirs(os.path.dirname(out_file), exist_ok=True)
        with open(out_file, "w") as fh:
            fh.write(out_text)
    else:
        sys.stdout.write(out_text)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Run-length encoder: letter + decimal run length, no separators.

Reads one line from /input/<id>.in (or MAKEFUN_INPUT_DIR) and writes the
encoding to /output/<id>.out (or MAKEFUN_OUTPUT_DIR). When run by hand
with no /input directory present, reads stdin and writes stdout.
Standard library only, deterministic.
"""

import os
import sys
from itertools import groupby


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
        with open(in_file, "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()

    # Strip any line ending (LF, CRLF or none) so it is never encoded.
    if data.endswith(b"\r\n"):
        data = data[:-2]
    elif data.endswith(b"\n") or data.endswith(b"\r"):
        data = data[:-1]

    parts = []
    append = parts.append
    for ch, grp in groupby(data):
        append(chr(ch))
        append(str(len(list(grp))))
    out_text = "".join(parts) + "\n"
    if out_file is not None:
        os.makedirs(os.path.dirname(out_file), exist_ok=True)
        with open(out_file, "w") as fh:
            fh.write(out_text)
    else:
        sys.stdout.write(out_text)


if __name__ == "__main__":
    main()

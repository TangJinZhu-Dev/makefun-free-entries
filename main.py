#!/usr/bin/env python3
"""Write one complaint from a refrigerator at 2 AM to /output/entry.txt.

Deterministic: standard library only, no network, no randomness, no time.
The output is a single line of at most 139 characters.
"""

import os

LINE = "2 AM. You open me, stare into my light like it owes you answers, then take the pickles. The pickles were mine."

assert 1 <= len(LINE) <= 139, "line must be 1-139 characters"
assert LINE.strip(), "line must not be only whitespace"
assert "\n" not in LINE, "line must be a single line"


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(LINE + "\n")


if __name__ == "__main__":
    main()

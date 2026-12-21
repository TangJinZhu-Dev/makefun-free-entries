#!/usr/bin/env python3
"""Write one funny toddler negotiation line to /output/entry.txt.

Deterministic: standard library only, no network, no randomness, no time.
The output is a single line of at most 120 characters.
"""

import os

LINE = "If I eat all my broccoli, do I get to be the boss of bedtime tonight?"

assert 1 <= len(LINE) <= 120, "line must be 1-120 characters"
assert LINE.strip(), "line must not be only whitespace"
assert "\n" not in LINE, "line must be a single line"


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(LINE + "\n")


if __name__ == "__main__":
    main()

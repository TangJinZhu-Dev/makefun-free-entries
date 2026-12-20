#!/usr/bin/env python3
"""Write one funny excuse for missing a meeting to /output/entry.txt.

Deterministic: standard library only, no network, no randomness, no time.
The output is a single English sentence of at most 20 words.
"""

import os

EXCUSE = "My alarm went off, I hit snooze, and my snooze button apparently filed for PTO."

WORDS = EXCUSE.split()
assert 1 <= len(WORDS) <= 20, "excuse must be at most 20 words"
assert 1 <= len(EXCUSE) <= 150, "excuse must be 1-150 characters"
assert EXCUSE.strip(), "excuse must not be only whitespace"


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(EXCUSE + "\n")


if __name__ == "__main__":
    main()

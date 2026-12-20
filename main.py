#!/usr/bin/env python3
"""Entry program: writes the entry text to /output/entry.txt.

Standard library only, no network, fully deterministic.
"""

import os

# The line, spoken by the plant itself: a specific watering grievance,
# deadpan and fully given up ("I am done"), so any plant-killer feels
# accused on first read. One line, no stage directions, no winking.
TEXT = 'You watered me twice in March and told everyone you have a green thumb. I am brown, and I am done.'


def main():
    # Gate self-check: one line, 1-160 characters, as the competition requires.
    line = TEXT.strip()
    assert 1 <= len(line) <= 160, "entry must be 1-160 characters"
    assert "\n" not in line, "entry must be a single line"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(line)


if __name__ == "__main__":
    main()

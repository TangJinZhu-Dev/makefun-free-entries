#!/usr/bin/env python3
"""The Funniest One-Line Text From Your Alarm Clock After the Fifth Snooze
— make.fun entry.

Writes the single funniest line an alarm clock would text its owner after
the fifth snooze to /output/entry.txt: one line, 135 characters
(gate: 1-139). Specific morning details: the blanket, the missed meeting,
the cold floor.

Run: python3 main.py
"""

import os

LINE = ("5th snooze. The blanket has filed for custody of you, your meeting "
        "started without you, and the floor is freezing. Get up. - Your alarm")


def main():
    assert 1 <= len(LINE) <= 139, f"line is {len(LINE)} chars"
    assert "\n" not in LINE, "must be a single line"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(LINE)
    print(f"wrote /output/entry.txt ({len(LINE)} chars)")


if __name__ == "__main__":
    main()

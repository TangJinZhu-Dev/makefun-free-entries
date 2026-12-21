#!/usr/bin/env python3
"""Entry program: writes the entry text to /output/entry.txt.

Standard library only, no network, fully deterministic.
"""

import os

# The upgrade is one cheap, practical step any home cook can do in
# minutes: a jammy soft-boiled egg. The sentence shows it in sensory
# detail (golden yolk melting through the noodles, the ramen-shop smell)
# instead of just naming it.
TEXT = 'Drop a jammy soft-boiled egg into the steaming broth and watch its golden yolk melt through the noodles, turning a 50-cent packet into a bowl that smells like a Tokyo ramen shop.'


def main():
    # Gate self-check: one sentence, 1-180 characters, as the competition requires.
    sentence = TEXT.strip()
    assert 1 <= len(sentence) <= 180, "entry must be 1-180 characters"
    assert sentence.count(".") == 1 and sentence.endswith("."), "entry must be one sentence"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(sentence)


if __name__ == "__main__":
    main()

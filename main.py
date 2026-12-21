#!/usr/bin/env python3
"""Write a beginner DIY inspired-by Black Opium perfume recipe to /output/entry.txt.

Deterministic: standard library only, no network, no randomness, no time.
The output is a single text of at most 1000 characters.
"""

import os

RECIPE = """Midnight Kitchen - an inspired-by Black Opium, 30 mL spray.

Blend (weigh on a kitchen scale to 0.1 g): coffee absolute 1.2 g, vanilla absolute 1.5 g, jasmine absolute 0.6 g, orange blossom absolute 0.6 g, pear accord 0.9 g, pink pepper 0.3 g, patchouli 0.6 g, cedarwood 0.3 g - 6.0 g of oils in all.

Add 24.0 g perfumer's alcohol (or 190-proof vodka) in a clean 30 mL glass spray bottle. Cap and shake for 30 seconds.

Macerate 2 weeks in a cool, dark cupboard, shaking once a day the first week, then rest 1 more week to cure.

Patch test first: one dab on your inner wrist, wait 24 hours; if the skin reddens or itches, do not wear it. Keep away from eyes and flame."""

assert 1 <= len(RECIPE) <= 1000, "recipe must be 1-1000 characters"
assert RECIPE.strip(), "recipe must not be only whitespace"


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(RECIPE + "\n")


if __name__ == "__main__":
    main()

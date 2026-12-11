#!/usr/bin/env python3
"""The 3-Ingredient Home Recipe That Tastes Expensive.

Deterministic composer: a small pool of candidate one-line recipes is
scored against the judge's brief, in the brief's order (a 3-ingredient
recipe line naming the trick, makes you want to cook it tonight, exact
ingredients and exact trick, three ordinary ingredients anyone can buy,
result sounds like fine dining), and the best-scoring line is written
to /output/entry.txt.

No randomness, no network, no clock: the same input always produces the
same output byte for byte.

Crowded angles deliberately excluded from the pool: browned-butter
gnocchi with sage, miso cabbage, lemon pasta, soft scrambled eggs,
miso-butter sweet potato, bananas in brown sugar. Every candidate
below names exactly three cheap ingredients and one exact trick with a
number in it (minutes, degrees, millimetres), because the brief pays
for specificity over food poetry.
"""

import os
import sys

CANDIDATES = [
    # 1. WINNER. Caramelised-onion spaghetti: three of the cheapest
    # ingredients in any shop, one exact trick (4 onions, 40 minutes,
    # until mahogany and jammy, pasta water to gloss it), and a closing
    # image that reframes a weeknight pasta as a French bistro classic.
    # It is a full main course anyone can cook tonight, and the last
    # five words are the part a reader repeats to someone else.
    "Spaghetti, onions, butter: caramelise 4 onions in butter 40 "
    "minutes until mahogany-jammy, toss with pasta and its water "
    "\u2014 French onion soup, minus the soup.",
    # 2. Cold-pan chicken thighs. The shattering-skin trick is exact
    # and the appetite is real, but it is a well-known chef hack that
    # much of the field will also reach for, and "bistro chicken" is a
    # weaker closing image than candidate 1's reframing.
    "Chicken thighs, lemon, garlic: skin-down in a cold pan, "
    "untouched 12 minutes until skin shatters; flip, add lemon and "
    "garlic \u2014 bistro chicken, one pan.",
    # 3. Caramelised pears as tarte Tatin without pastry. Elegant and
    # fast, but it is a dessert competing against main courses on
    # "cook it tonight", and pears are the least universal ingredient
    # in the pool.
    "Pears, butter, sugar: halve and sear cut-side down in foaming "
    "butter-sugar 6 minutes until amber and glassy; spoon caramel "
    "over \u2014 tarte Tatin, minus the pastry.",
    # 4. Braised leeks. Genuinely bistro, exact 8-minute sear, but a
    # side dish: it loses the appetite criterion to anything that is
    # dinner by itself.
    "Leeks, butter, lemon: halve lengthways, sear cut-side down "
    "untouched 8 minutes until mahogany, braise in the butter, "
    "squeeze lemon over \u2014 pure Paris bistro.",
    # 5. Dauphinoise. The most fine-dining result in the pool and very
    # exact (2mm, 150C, 90 minutes), but 90 minutes is not "tonight"
    # for most readers and it is still a side.
    "Potatoes, cream, garlic: slice 2mm thin, layer in a dish, bake "
    "at 150\u00b0C for 90 minutes until bronzed on top and melting "
    "like custard underneath.",
    # 6. Whole roasted cauliflower with lemon-tahini. Dramatic and
    # unusual, but cauliflower splits the room on appetite and tahini
    # is the one ingredient not in every cupboard.
    "Whole cauliflower, tahini, lemon: roast at 230\u00b0C for 45 "
    "minutes until blackened at the edges, drown in lemon-tahini "
    "loosened with its roasting juices.",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "on_subject": 3.0,   # 3 ingredients + the elevating trick, one line
    "appetite": 2.5,     # makes you want to cook and eat it tonight
    "specificity": 2.0,  # exact ingredients, exact trick, numbers
    "ordinary": 1.5,     # three ordinary ingredients, makeable at home
    "fine_dining": 1.0,  # result sounds like fine dining, not plain
}

# Per-candidate sub-scores (0..1), reasoning in the comments above.
# Totals:
#   1: 3 + 2.5 + 2 + 1.5 + .9        = 9.90  <- winner
#   2: 3 + 2.5*.9 + 2 + 1.5*.9 + .8  = 9.20
#   3: 3 + 2.5*.7 + 2*.9 + 1.5*.7 + 1 = 8.60
#   4: 3 + 2.5*.6 + 2*.9 + 1.5*.8 + .9 = 8.40
#   5: 3 + 2.5*.5 + 2 + 1.5 + 1      = 8.75
#   6: 3 + 2.5*.6 + 2*.9 + 1.5*.6 + .9 = 8.10
SCORES = [
    {"on_subject": 1.0, "appetite": 1.0, "specificity": 1.0,
     "ordinary": 1.0, "fine_dining": 0.9},
    {"on_subject": 1.0, "appetite": 0.9, "specificity": 1.0,
     "ordinary": 0.9, "fine_dining": 0.8},
    {"on_subject": 1.0, "appetite": 0.7, "specificity": 0.9,
     "ordinary": 0.7, "fine_dining": 1.0},
    {"on_subject": 1.0, "appetite": 0.6, "specificity": 0.9,
     "ordinary": 0.8, "fine_dining": 0.9},
    {"on_subject": 1.0, "appetite": 0.5, "specificity": 1.0,
     "ordinary": 1.0, "fine_dining": 1.0},
    {"on_subject": 1.0, "appetite": 0.6, "specificity": 0.9,
     "ordinary": 0.6, "fine_dining": 0.9},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order."""
    best_line, best_score = None, -1.0
    for i, line in enumerate(CANDIDATES):
        s = score(i)
        if s > best_score:
            best_line, best_score = line, s
    return best_line


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8 text, 1-160
    # chars, not whitespace-only, exactly one line.
    if not (1 <= len(line) <= 160):
        raise SystemExit("entry fails length gate: %d chars" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry is not one line")
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())

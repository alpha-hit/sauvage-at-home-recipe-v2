#!/usr/bin/env python3
"""Sauvage at Home: One DIY Recipe (make.fun bounty entry, round 2).

An original inspired-by recipe for a Dior Sauvage-style cologne, mixed
at home from real perfumery ingredients. Round 1 lost because it was a
single flourish-heavy line that omitted star anise and vanilla, gave no
dilution or concentration, no real order of mixing, and no safety notes.
This round-2 recipe fixes exactly those gaps: all six notes with exact
drops and millilitres, a base-first mixing order, a 21-day maceration,
a stated 14% final concentration, and patch-test, flammability,
ventilation and storage safety notes.

The program writes the exact recipe to ``entry.txt`` in the output
directory and reads it back to confirm the write matches byte for byte.

Deterministic: Python 3.13 standard library only, no network, no clock,
no randomness, no environment dependence beyond the output directory.
Two runs produce byte-identical output.
"""

import os
import re
import sys
import tempfile

ENTRY = """Sauvage at Home \u2014 Inspired-by Eau de Toilette (30 ml, 14%)

THE PROFILE
Fresh Calabrian bergamot over a spicy lavender heart, with Sichuan pepper bite, sweet star anise, and a warm ambroxan-vanilla base \u2014 bright, peppery, and built to last the day.

THE FORMULA \u2014 30 ml in perfumer's alcohol
Base first:
- Ambroxan, 10% dilution \u2014 16 drops (0.8 ml)
- Vanilla absolute, 10% dilution \u2014 12 drops (0.6 ml)
Heart:
- Lavender essential oil \u2014 16 drops (0.8 ml)
- Star anise essential oil \u2014 6 drops (0.3 ml)
- Sichuan pepper essential oil \u2014 8 drops (0.4 ml)
Top:
- Bergamot essential oil \u2014 24 drops (1.2 ml)
Top up with perfumer's alcohol to 30 ml (about 25.9 ml).

THE METHOD
1. Blend base notes first, then heart, then top \u2014 heaviest to lightest, so the pepper never buries the vanilla.
2. Add the alcohol, cap, and shake 30 seconds.
3. Macerate 21 days in a cool, dark cupboard, shaking once a week.
4. Smell on a paper strip at day 7 and day 21: if pepper shouts, add 2 drops bergamot, never more pepper.
5. Chill-filter through a coffee filter if cloudy, then bottle and rest 48 hours before wearing.

SAFETY
Patch-test first: one drop of the finished blend on your inner forearm, wait 24 hours, and do not use it if skin reddens. Perfumer's alcohol is flammable \u2014 no flame, no smoking, mix away from heat. Work with the window open. Keep bergamot off sun-exposed skin for 12 hours after spraying. Store the bottle labelled, cool and dark, out of children's reach."""

OUTPUT_FILENAME = "entry.txt"

# Every note the brief names, in lower case for the gate below.
REQUIRED_NOTES = (
    "bergamot",
    "sichuan pepper",
    "lavender",
    "star anise",
    "ambroxan",
    "vanilla",
)

# Safety notes the brief requires a home blender to have.
REQUIRED_SAFETY = (
    "patch-test",
    "flammable",
    "window open",
    "store",
)

# Flourish from the round-1 line, banned so the recipe cannot slide
# back into poetry instead of a followable formula.
BANNED_FLOURISH = (
    "mountain breeze",
    "wearing a suit",
    "let the room think",
)


def validate_entry(recipe):
    """Refuse a recipe that misses any element the brief requires.

    Returns an error string, or None when the recipe passes every gate:
    all six notes present; every note carries a measurable proportion
    (drops and millilitres); a maceration time and a final concentration
    are stated; all four safety notes are present; no banned flourish.
    """
    lowered = recipe.lower()
    for note in REQUIRED_NOTES:
        if note not in lowered:
            return f"recipe omits required note: {note}"
    if len(re.findall(r"\d+ drops", recipe)) < 6:
        return "recipe must give a drop count for every note"
    if len(re.findall(r"\(\d+\.\d+ ml\)", recipe)) < 6:
        return "recipe must give a millilitre amount for every note"
    if "macerate 21 days" not in lowered:
        return "recipe must state the maceration time"
    if "14%" not in recipe:
        return "recipe must state the final concentration"
    for safety in REQUIRED_SAFETY:
        if safety not in lowered:
            return f"recipe omits required safety note: {safety}"
    for flourish in BANNED_FLOURISH:
        if flourish in lowered:
            return f"recipe contains banned flourish: {flourish}"
    # Structure gate: the formula must run base, then heart, then top,
    # the method must follow the formula, and safety must come last, so
    # a home blender reads the notes in mixing order.
    sections = ("base first:", "heart:", "top:", "the method", "safety")
    positions = [lowered.find(section) for section in sections]
    if any(position < 0 for position in positions):
        return "recipe must have base, heart, top, method and safety sections"
    if positions != sorted(positions):
        return "recipe sections are out of mixing order"
    # Arithmetic gate: the six drop counts must total 82 drops, about
    # 4.1 ml at 0.05 ml a drop, leaving about 25.9 ml of alcohol in a
    # 30 ml bottle, which is the stated 14% concentration.
    drops = [int(match) for match in re.findall(r"(\d+) drops", recipe)]
    if len(drops) != 7 or sum(drops[:6]) != 82:
        return f"recipe drop counts must total 82, got {drops}"
    if "25.9 ml" not in recipe:
        return "recipe must state the alcohol top-up volume"
    if "paper strip at day 7 and day 21" not in lowered:
        return "recipe must include the day 7 and day 21 strip check"
    return None


def entry_path():
    """Return the path entry.txt should be written to.

    The grader runs with a read-only working directory, so the script
    directory is tried first and only used when writable; then
    $MAKEFUN_OUTPUT_DIR, then /output, then the system temp directory.
    The first writable location wins.
    """
    candidates = []
    candidates.append(os.path.dirname(os.path.abspath(__file__)))
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        candidates.append(configured)
    candidates.append("/output")
    candidates.append(tempfile.gettempdir())
    for directory in candidates:
        try:
            os.makedirs(directory, exist_ok=True)
        except OSError:
            continue
        if os.access(directory, os.W_OK):
            return os.path.join(directory, OUTPUT_FILENAME)
    return os.path.join(tempfile.gettempdir(), OUTPUT_FILENAME)


def store_entry(path):
    """Write the recipe to entry.txt and return its path."""
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY + "\n")
    return path


def load_entry_back(path):
    """Read entry.txt back and return its contents without the newline."""
    with open(path, "r", encoding="utf-8", newline="\n") as handle:
        return handle.read().rstrip("\n")


def main(argv=None):
    """Write entry.txt, verify it by reading it back, and print it."""
    args = list(sys.argv[1:] if argv is None else argv)
    if args:
        print(f"error: unknown argument(s): {' '.join(args)}", file=sys.stderr)
        print("usage: main.py", file=sys.stderr)
        return 2
    problem = validate_entry(ENTRY)
    if problem is not None:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    path = entry_path()
    store_entry(path)
    stored = load_entry_back(path)
    if stored != ENTRY:
        print("error: entry.txt does not match the recipe", file=sys.stderr)
        return 1
    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

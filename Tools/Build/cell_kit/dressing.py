"""
Which core, wall and sky suit a cell, out of the parts already drawn: `cell_parts.py suggest <key>[,<key>]`.

There are more than 1,600 parts, so nobody can hold them all in mind, and cells dressed from memory end in the same few. This reads
what the cell says about itself (its name, and the text at the top of its file) and what every part shows and suits (the tables of
Docs/CELL_PARTS.md), and lists the ones that share the rarest words, the least worn first when two suit alike. It leaves out
what the cell's own prisms would hide. It is advice by words: look at the part, then choose.
"""
from __future__ import annotations

import collections
import glob
import math
import os
import re

COMMON = set("""the and for with that has had have was were who not but out all from there this you when what then did its into over said put own
down off made each way very only just where everybody somebody nobody something here back would could should round about two three four which
whole other time because before after again every still more core cell wall sky their does than they his her him she are one been being will can
cannot any some them these those onto upon while like get got goes gone going come came take took""".split())
KINDS = {"nucleus": (0, .35), "membrane": (1, .60), "sky": (1, .80)}      # which measure of `covered` hides it, and past how much
CROWDED = .3                                  # what each cell already wearing a part takes off its score
PLAIN = 3.2                                   # a word this common among the cells (one in twenty-five) says nothing


def stem(word):
    """One form for a word's endings: bridge, bridges and bridging are the same word."""
    for end in ("ing", "ies", "es", "ed", "s"):
        if word.endswith(end) and len(word) - len(end) >= 3:
            word = word[:-len(end)]
            break
    return word.rstrip("ey") if len(word) > 4 else word


COMMON |= {stem(w) for w in COMMON}


def words(text):
    return {w for w in map(stem, re.findall(r"[a-z]{3,}", text.lower())) if w not in COMMON}


def weights(bags):
    """How telling each word is, 0 for one that every bag holds."""
    count = collections.Counter(w for bag in bags for w in bag)
    return {w: math.log(len(bags) / n) for w, n in count.items()}


def telling(folder):
    """The same over what all the cells say about themselves: "top" and "went" tell nothing, "jellyfish" does."""
    bags = []
    for path in glob.glob(os.path.join(folder, "*.py")):
        with open(path, encoding="utf-8") as fh:
            bags.append(words(fh.read(1500).split('"""')[1]))
    return weights(bags)


def tables(guide, about):
    """What each part shows and suits: {name: text}, from the tables of the guide (a path) and the one-line list `about`."""
    with open(guide, encoding="utf-8") as fh:
        rows = {m[1]: m[2] for m in re.finditer(r"(?m)^\| (\w+) \| (.*) \|$", fh.read())}
    return {name: f"{rows.get(name, '')} {line}" for name, line in about.items()}


def ranked(title, text, shows, worn, tells, many=6):
    """The parts that share the most telling words with a cell: [(score, name, the words)]. `tells` is from `telling`."""
    bags = {name: words(line) for name, line in shows.items()}
    rare = weights(list(bags.values()))
    named, told = words(title), words(text)
    out = []
    for name, has in bags.items():
        value = {w: rare[w] * max(tells.get(w, 9) - PLAIN, 0) * (1.3 if w in named else 1) for w in (named | told) & has}
        if sum(value.values()) > 0:
            score = sum(value.values()) / math.sqrt(1 + .12 * len(has)) - CROWDED * min(worn[name], 12)
            out.append((score, name, sorted((w for w in value if value[w] > 0), key=lambda w: -value[w])))
    return sorted(out, key=lambda x: (-x[0], x[1]))[:many]


def suggest(cell_module, hidden, kinds, worn, tells):
    """Lines of advice for one cell. `hidden` is the pair `covered` measures, or None for a cell not written yet; `kinds` is
    {slot: {name: what it shows and suits}} and `worn` counts the cells by (slot, name)."""
    lines = [f"{cell_module.KEY}: {cell_module.NAME}"]
    for slot, (which, most) in KINDS.items():
        if hidden and hidden[which] > most:
            lines.append(f"  {slot:<9} the cell's own prisms hide {hidden[which]:.0%} of it: a plain bold one will do")
            continue
        found = ranked(cell_module.NAME, cell_module.__doc__ or "", kinds[slot], {n: worn[slot, n] for n in kinds[slot]}, tells)
        lines += [f"  {slot:<9} {name:<26} worn by {worn[slot, name]:<4} for: {', '.join(shared[:4])}"
                  for _, name, shared in found] or [f"  {slot:<9} none shares a word with this cell: `cell_parts.py list` has them all"]
    return lines

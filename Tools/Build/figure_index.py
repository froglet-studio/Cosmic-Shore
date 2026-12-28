#!/usr/bin/env python3
"""What every drawn plant IS, and what the Spawn Matrix says of every species, in one line each: read it before drawing a new one.

A FigureFlora plant's name is a riddle (GreenCoins is a chloroplast), so searching the names for "chloroplast" finds
nothing and the thing is drawn twice. This prints what the drawing function's own docstring says it is. Species that
other tools made have no drawing function here, so their Spawn Matrix descriptions are read as well.

    python3 Tools/Build/figure_index.py                 # all of them, one line each
    python3 Tools/Build/figure_index.py "nerve|brain"   # those whose name, docstring or description holds a word (creatures too)
    python3 Tools/Build/figure_index.py --like "why the wind at the shore turns round at night"   # the ten nearest
    python3 Tools/Build/figure_index.py --twins         # the pairs whose sentences are most alike

Use --like with the sentence you would write under the new drawing: a word search only finds the word you thought of.
"""
from __future__ import annotations

import ast
import collections
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def figures():
    """(species, module, what its drawing function says it is, the description players' tools show)."""
    for path in sorted(HERE.glob("*_figures.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        says = {n.name: " ".join((ast.get_docstring(n) or "").split()) for n in tree.body if isinstance(n, ast.FunctionDef)}
        for node in tree.body:
            if not (isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "SPECIES" and isinstance(node.value, ast.Dict)):
                continue
            for key, value in zip(node.value.keys, node.value.values):
                parts = value.elts if isinstance(value, ast.Tuple) else []
                draws = getattr(parts[0], "id", "") if parts else ""
                shown = next((p.value for p in parts if isinstance(p, ast.Constant) and isinstance(p.value, str)), "")
                yield key.value, path.stem, says.get(draws, ""), shown


def described():
    """(species, "spawn matrix", what the roster script says of it, ""): every species, whatever tool made it."""
    tree = ast.parse((HERE / "author_spawn_matrix_roster.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "DESCRIPTIONS":
            for key, value in ast.literal_eval(node.value).items():
                yield key, "spawn matrix", value, ""


# Words every sentence uses to lay a picture out: they say nothing about what the picture is of.
LAYOUT = set("""a an the of and its it in with on by one two three four from to at as that is up over under out into each for down so
them their side left right top below above who how why his her itself all every no not but when which seen pictures picture small long
round great like has or are""".split())


OPENING = 7      # a docstring says what the thing IS in its first few words and spends the rest on its parts


def words(text: str) -> collections.Counter:
    """How often each telling word is said; one said in the opening counts three times."""
    said = [re.sub(r"(ing|es|s|ed)$", "", w) for w in re.findall(r"[a-z]+", text.lower()) if w not in LAYOUT]
    return collections.Counter(said + 2 * said[:OPENING])


def alike(rows: list[tuple], sentence: str = "") -> list[tuple[float, str, str]]:
    """(likeness 0 to 1, line, line), most alike first: every pair of rows, or every row against one sentence."""
    lines = [f"{name} [{module}] {says or shown}" for name, module, says, shown in rows]
    counts = [words(f"{says or shown}") for _, _, says, shown in rows]
    if sentence:
        lines.append(sentence)
        counts.append(words(sentence))
    seen_in = collections.Counter(w for c in counts for w in c)
    vectors = []
    for c in counts:
        v = {w: (1.0 + math.log(k)) * math.log((1.0 + len(counts)) / seen_in[w]) for w, k in c.items()}
        length = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vectors.append({w: x / length for w, x in v.items()})
    firsts = [len(counts) - 1] if sentence else range(len(counts))
    pairs = [(sum(x * vectors[j].get(w, 0.0) for w, x in vectors[i].items()), lines[i], lines[j]) for i in firsts for j in range(i)]
    if sentence:                                                         # a short sentence against a long text: how much of it is there?
        asked = vectors[-1]
        whole = sum(asked.values()) or 1.0
        pairs = [(0.5 * score + 0.5 * sum(x for w, x in asked.items() if w in counts[j]) / whole, one, other)
                 for j, (score, one, other) in enumerate(pairs)]
    return sorted(pairs, reverse=True)


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--like":
        if len(argv) < 2 or not words(argv[1]):
            print('say what the new drawing is of: --like "a crab leaving its old shell"')
            return 2
        drawn = list(figures())
        names = {row[0] for row in drawn}
        for score, _, line in alike(drawn + [row for row in described() if row[0] not in names], argv[1])[:10]:
            print(f"{score:.2f} {line}"[:220])
        return 0
    if argv and argv[0] == "--twins":
        for score, one, other in alike(list(figures()))[:80]:
            print(f"{score:.2f} {one[:120]}\n     {other[:120]}")
        return 0
    wanted = re.compile(argv[0], re.IGNORECASE) if argv else None
    found = 0
    drawn = list(figures())
    names = {row[0] for row in drawn}
    for name, module, says, shown in drawn + [row for row in described() if row[0] not in names]:
        if wanted and not wanted.search(f"{name} {says} {shown}"):
            continue
        found += 1
        print(f"{name} [{module}] {says or shown}"[:220 if wanted else 130])
    print(f"{found} species" + (f" hold '{argv[0]}'" if wanted else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

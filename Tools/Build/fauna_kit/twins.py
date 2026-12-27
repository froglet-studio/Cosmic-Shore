#!/usr/bin/env python3
"""Finds one species drawn twice, however the two drawings are named.

    python3 Tools/Build/fauna_kit/twins.py            # every pair in specs/ that states the same species; exit 1 if any
    python3 Tools/Build/fauna_kit/twins.py Acrocinus  # who already draws it, by Latin or common name; exit 1 if anyone does
    python3 Tools/Build/fauna_kit/twins.py --list     # every creature with its real animal: read it before choosing a new one

Ask as a step of its own, BEFORE drawing. A camel spider and a whip spider were drawn a second time on 2026-12-26 because
the question was asked in the same step as the drawing.

A search by our own name misses these: the harlequin beetle was drawn as `harlequin` and again as `acrocinus`. Each spec
states its animal by its common and its Latin name, and that is what is compared.
"""
from __future__ import annotations

import collections
import pathlib
import re
import sys

SPECS = pathlib.Path(__file__).resolve().parent / "specs"
# "Harlequin beetle (Acrocinus longimanus)" and the older "Fregata magnificens (magnificent frigatebird)" both occur, so
# the two words at the start and the two after the bracket are both read.
# Breeds share one Latin name and are not one drawing: a poodle is no dachshund. Asked for by name they are still listed.
BREEDS = {"Canis familiaris"}
NAME = re.compile(r"(?:^|\()([A-Z][a-z]+ [a-z]{3,})")


def species_names() -> dict[str, set[str]]:
    """species name -> the specs that draw it."""
    found = collections.defaultdict(set)
    for path in sorted(SPECS.glob("*.py")):
        text = path.read_text(encoding="utf-8")
        for line in re.findall(r'"real":\s*"([^"]*)"', text) + re.findall(r"THE REAL ANIMAL \(([^)]*)\)", text):
            for name in NAME.findall(line):
                found[name].add(path.stem)
    return found


def stated_animals() -> dict[str, str]:
    """spec -> the real animal it states, common and Latin name, as written."""
    found = {}
    for path in sorted(SPECS.glob("[!_]*.py")):
        text = path.read_text(encoding="utf-8")
        parts = re.findall(r'"real":\s*"([^"]*)"', text) + re.findall(r"THE REAL ANIMAL \(([^)]*)\)", text)
        found[path.stem] = "; ".join(dict.fromkeys(parts)) or "states no animal"
    return found


def main(args: list[str]) -> int:
    if args == ["--list"]:
        for spec, animal in stated_animals().items():
            print(f"{spec}: {animal}")
        return 0
    names = species_names()
    if args:
        wanted = [a.lower() for a in args]
        hits = {n: s for n, s in names.items() if any(a in n.lower() for a in wanted)}
        for spec, animal in stated_animals().items():
            if any(a in f"{spec} {animal}".lower() for a in wanted) and not any(spec in s for s in hits.values()):
                hits[animal] = {spec}
    else:
        hits = {n: s for n, s in names.items() if len(s) > 1 and n not in BREEDS}
    for name, specs in sorted(hits.items()):
        print(f"{name}: {', '.join(sorted(specs))}")
    if not hits:
        print(f"no {'drawing of ' + ' or '.join(args) if args else 'species drawn twice'} among {len(names)} names")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

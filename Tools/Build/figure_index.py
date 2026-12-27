#!/usr/bin/env python3
"""What every drawn plant IS, in one line each: read it before drawing a new one.

A FigureFlora plant's name is a riddle (GreenCoins is a chloroplast), so searching the names for "chloroplast" finds
nothing and the thing is drawn twice. This prints what the drawing function's own docstring says it is.

    python3 Tools/Build/figure_index.py                 # all of them, one line each
    python3 Tools/Build/figure_index.py "nerve|brain"   # those whose name, docstring or description holds a word
"""
from __future__ import annotations

import ast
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


def main(argv: list[str]) -> int:
    wanted = re.compile(argv[0], re.IGNORECASE) if argv else None
    found = 0
    for name, module, says, shown in figures():
        if wanted and not wanted.search(f"{name} {says} {shown}"):
            continue
        found += 1
        print(f"{name} [{module}] {says or shown}"[:220 if wanted else 130])
    print(f"{found} figures" + (f" hold '{argv[0]}'" if wanted else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

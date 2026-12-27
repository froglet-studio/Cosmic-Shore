#!/usr/bin/env python3
"""After a reshape meant to change only how a creature LOOKS: which prisms and limbs of its prefabs moved?

    python3 Tools/Build/fauna_kit/ladder/moved.py [REV]     # every changed creature prefab against REV (default HEAD)

A creature's reach, its attack and the room it takes are its prisms and limbs, so "only wider" is a claim to prove: this
compares every named node's place and scale. The points an attack whips from (Whip nodes) follow the drawn line and may
shift a little; they are counted apart. Exit 1 when anything else moved.
"""
from __future__ import annotations

import re
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def nodes(text):
    """{node name: [(place, scale), ...]} of a prefab's YAML."""
    blocks = re.split(r"\n--- ", text)
    names = {}
    for block in blocks:
        name = re.search(r"m_Name: (.*)", block)
        if block.startswith("!u!1 ") and name:
            names[block.split("&")[1].split()[0]] = name[1]
    out = defaultdict(list)
    for block in blocks:
        if not block.startswith("!u!4 "):
            continue
        owner = re.search(r"m_GameObject: \{fileID: (\S+?)\}", block)
        place, scale = re.search(r"m_LocalPosition: (.*)", block), re.search(r"m_LocalScale: (.*)", block)
        if owner and owner[1] in names and place:
            out[names[owner[1]]].append((place[1], scale[1] if scale else ""))
    return out


def compare(rev, path):
    """(prefab, nodes that moved or came or went, whip points that shifted)."""
    old = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True, text=True)
    if old.returncode:
        return path, ["(new)"], 0          # not in REV: nothing to compare with
    before, now = nodes(old.stdout), nodes((ROOT / path).read_text(encoding="utf-8"))
    moved = [n for n in sorted(set(before) | set(now)) if before.get(n) != now.get(n)]
    return path, [n for n in moved if "Whip" not in n], sum("Whip" in n for n in moved)


def main(argv: list[str]) -> int:
    rev = argv[0] if argv else "HEAD"
    paths = subprocess.run(["git", "diff", "--name-only", "--diff-filter=M", rev, "--", "Assets/_Prefabs/FloraAndFauna/*.prefab"],
                           cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")[:-1]
    bad = 0
    with ProcessPoolExecutor() as pool:
        for path, moved, whips in pool.map(partial(compare, rev), paths, chunksize=8):
            if moved:
                bad += 1
                print(f"{Path(path).stem}: {len(moved)} moved: {', '.join(moved[:4])}" + (f" (and {whips} whip points)" if whips else ""))
    print(f"{len(paths)} changed prefabs, {bad} with a prism or limb that moved")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

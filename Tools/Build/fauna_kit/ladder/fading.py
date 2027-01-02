#!/usr/bin/env python3
"""Which creatures fade away in the game? Ranks every spec by how much of it still shows there, faintest first.

    python3 Tools/Build/fauna_kit/ladder/fading.py                      # the 30 faintest, with their bare limbs
    python3 Tools/Build/fauna_kit/ladder/fading.py --show 60 --sheet out.png
    python3 Tools/Build/fauna_kit/ladder/fading.py harvestman gerris    # only these

It draws each body the way `view.py --in-game` does (a strand under a pixel wide dims) and counts the bright pixels of
the view that shows most. A low count is a body to LOOK at, not always a fault: a heron is thin. For one that has lost its
legs, name the bare limbs it lists in `K.stout_all(["Stilt#_#"], limbs, membranes, N, (1.8, 1.2))` at the end of the
spec, before FORMS: that gives each a band of its own and moves no limb and no prism.
"""
import argparse
import importlib.util
import math
import multiprocessing
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
SPECS = os.path.join(KIT, "specs")
sys.path[:0] = [HERE, KIT, SPECS]
import view  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

VIEW, CAPTION, BRIGHT, CELL, ACROSS = 560, 30, 75, 240, 8


def load(name):
    at = importlib.util.spec_from_file_location("spec_" + name, os.path.join(SPECS, name + ".py"))
    module = importlib.util.module_from_spec(at)
    at.loader.exec_module(module)
    return module.SPEC


def names_in(web):
    for value in web.values():
        for v in value if isinstance(value, (list, tuple)) else [value]:
            if isinstance(v, str):
                yield v


def bare(spec, most=4):
    """The limb families with no web on them, the longest total first: "Stilt#_# x8, 49 long"."""
    webbed = {n for web in spec.get("membranes", []) for n in names_in(web)}
    families = {}
    for limb in spec["spindles"]:
        path = limb.get("path")
        if path and limb["name"] not in webbed and limb["name"] not in ("Core", "Tail"):
            long = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
            families.setdefault(re.sub(r"\d+", "#", limb["name"]), []).append(long)
    ranked = sorted(families.items(), key=lambda f: -sum(f[1]))[:most]
    return ", ".join(f"{f} x{len(long)}, {sum(long) / len(long):.0f} long" for f, long in ranked)


def measure(name):
    try:
        spec = load(name)
        with tempfile.TemporaryDirectory() as folder:
            picture = Image.open(view.draw_in_game(spec, os.path.join(folder, "v.png"))).convert("RGB")
    except Exception as problem:  # one broken spec must not hide the other eight hundred
        return name, None, str(problem), None
    views = [picture.crop((VIEW * i, 0, VIEW * (i + 1), VIEW)) for i in range(4)]
    counts = [sum(v.convert("L").crop((0, CAPTION, VIEW, VIEW)).histogram()[BRIGHT + 1:]) for v in views]
    best = max(range(4), key=lambda i: counts[i])
    return name, counts[best], bare(spec), views[best].resize((CELL, CELL), Image.BOX).tobytes()


def sheet(rows, out):
    page = Image.new("RGB", (ACROSS * CELL, -(-len(rows) // ACROSS) * CELL))
    pen = ImageDraw.Draw(page)
    for i, (name, count, _, pixels) in enumerate(rows):
        corner = (i % ACROSS * CELL, i // ACROSS * CELL)
        page.paste(Image.frombytes("RGB", (CELL, CELL), pixels), corner)
        pen.text((corner[0] + 4, corner[1] + 4), f"{name} {count}", fill="white")
    page.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="spec names; every spec when left out")
    ap.add_argument("--show", type=int, default=30, help="how many of the faintest to list")
    ap.add_argument("--sheet", help="also write their pictures to this file")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    given = ap.parse_args()
    names = given.names or sorted(f[:-3] for f in os.listdir(SPECS) if f.endswith(".py") and not f.startswith("_"))
    with multiprocessing.Pool(given.jobs) as pool:
        rows = pool.map(measure, names, chunksize=4)
    broken = [r for r in rows if r[1] is None]
    faintest = sorted((r for r in rows if r[1] is not None), key=lambda r: r[1])[:given.show]
    for name, count, limbs, _ in faintest:
        print(f"{count:7d}  {name:18s} {limbs}")
    for name, _, problem, _ in broken:
        print(f" BROKEN  {name:18s} {problem[:120]}")
    if given.sheet and faintest:
        sheet(faintest, given.sheet)
        print("wrote", given.sheet)
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())

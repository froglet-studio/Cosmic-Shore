#!/usr/bin/env python3
"""doubles.py: is this story already a cell?

    python3 Tools/Build/cell_kit/cell.py doubles <key> ...      each drafted cell against every other cell
    python3 Tools/Build/cell_kit/cell.py doubles --say "a man climbs a ladder for the birds' nests"    before anything is drawn
    --also <file>     more stories, one to a line, as name<TAB>story
    --drafts <dir>    a folder of cell files that are not in the kit yet
    --top 4           how many of the nearest to print

Names never give a double away, and a searched word finds only the cells that used that word. This compares whole stories:
every word counts, and a rare one ("tortoise") counts for far more than a common one. It cannot decide. Under about 0.2 is
nearly always a different place, over about 0.25 is worth reading, and either can be wrong, so read the nearest few and ask
if a player would say "I have been here before".

It reads this checkout, bleeding-edge as last fetched, and the open pull requests that `cell.py names` fetched, so run that first.
"""
import argparse
import ast
import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

CELLS = Path(__file__).resolve().parent / "cells"
FIELDS = ("NAME", "TAGLINE", "DESCRIPTION", "ORIGIN")
ENDINGS = ("ingly", "ing", "ies", "ers", "ed", "er", "es", "ly", "s")


def stem(word):
    """ladders and ladder are one word; so are climbing and climbs."""
    for end in ENDINGS:
        if word.endswith(end) and len(word) - len(end) >= 3:
            word = word[:-len(end)]
            break
    return word[:-1] if len(word) > 4 and word[-1] in "ey" else word


def words(text):
    return [stem(w) for w in re.findall(r"[a-z]+", text.lower().replace("-", " ").replace("'s", "")) if len(w) > 2]


def story(key, text):
    """The words a cell file says about itself, read without running it."""
    said = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in FIELDS:
            said[node.targets[0].id] = " ".join(n.value for n in ast.walk(node.value)
                                                if isinstance(n, ast.Constant) and isinstance(n.value, str))
    return said.get("NAME", key), " ".join(said.values())


def folder(path):
    return {p.stem: story(p.stem, p.read_text(encoding="utf-8")) for p in sorted(path.glob("*.py")) if not p.stem.startswith("_")}


def elsewhere(known):
    """The cells that this checkout lacks: on bleeding-edge as last fetched, and in the pull requests that `cell.py names` fetched."""
    def git(*args, **more):
        return subprocess.run(("git", *args), cwd=CELLS, capture_output=True, check=True, **more).stdout
    here = "Tools/Build/cell_kit/cells/"
    refs = git("for-each-ref", "--format=%(refname)", "refs/remotes/origin/bleeding-edge", "refs/cells").decode().split()
    blobs = {}
    for ref in refs:
        for line in git("ls-tree", "--full-tree", ref, here).decode().splitlines():
            about, path = line.split("\t")
            key = Path(path).stem
            if path.endswith(".py") and not key.startswith("_") and key not in known:
                blobs.setdefault(key, about.split()[2])
    if not blobs:
        return {}
    got, at, found = git("cat-file", "--batch", input="\n".join(blobs.values()).encode() + b"\n"), 0, {}
    for key in blobs:
        end = got.index(b"\n", at)
        size = int(got[at:end].split()[2])
        found[key] = story(key, got[end + 1:end + 1 + size].decode("utf-8"))
        at = end + 1 + size + 1
    return found


def vectors(stories):
    counts = {k: Counter(words(text)) for k, (_, text) in stories.items()}
    seen = Counter(w for c in counts.values() for w in c)
    rare = {w: math.log(len(counts) / n) for w, n in seen.items()}
    out = {}
    for key, c in counts.items():
        v = {w: (1 + math.log(n)) * rare[w] ** 1.5 for w, n in c.items() if rare[w] > 0}
        size = math.sqrt(sum(x * x for x in v.values())) or 1.0
        out[key] = {w: x / size for w, x in v.items()}
    return out


def nearest(key, vecs, top):
    mine = vecs[key]
    score = []
    for other, v in vecs.items():
        if other != key:
            shared = {w: mine[w] * v[w] for w in mine.keys() & v.keys()}
            score.append((sum(shared.values()), other, sorted(shared, key=shared.get, reverse=True)[:7]))
    return sorted(score, reverse=True)[:top]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--say", action="append", default=[])
    ap.add_argument("--also", action="append", default=[])
    ap.add_argument("--drafts", action="append", default=[])
    ap.add_argument("--top", type=int, default=4)
    args = ap.parse_args(argv)
    if not (args.keys or args.say):
        ap.error("name a cell, or use --say")
    stories = folder(CELLS)
    for path in args.drafts:
        stories.update(folder(Path(path)))
    stories.update(elsewhere(stories))
    names = {name for name, _ in stories.values()}
    for file in args.also:
        for line in Path(file).read_text(encoding="utf-8").splitlines():
            name, _, text = line.partition("\t")
            name = re.sub(r'^NAME = |"', "", name).strip()
            if name and name not in names:
                names.add(name)
                stories[name] = (name, f"{name} {text}")
    asked = list(args.keys)
    for i, text in enumerate(args.say):
        stories[f"say {i + 1}"] = (text, text)
        asked.append(f"say {i + 1}")
    missing = [k for k in asked if k not in stories]
    if missing:
        sys.exit(f"no such cell: {', '.join(missing)}")
    vecs = vectors(stories)
    for key in asked:
        print(f"\n{stories[key][0]}")
        for score, other, shared in nearest(key, vecs, args.top):
            print(f"  {score:.2f}  {stories[other][0]}  ({', '.join(shared)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

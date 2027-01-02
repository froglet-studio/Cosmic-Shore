#!/usr/bin/env python3
"""
Merge bleeding-edge into a cell branch and rebuild the lists every cell and lifeform is written into, in one command:

    python3 Tools/Build/cell_kit/merge_trunk.py            # fetch, merge, rebuild, check; leaves the merge staged
    python3 Tools/Build/cell_kit/merge_trunk.py --rebuild  # only rebuild and check (after you resolved the rest by hand)

A branch that only adds cells no longer needs this: its cells are WAITING (waiting.py) and share no file with another branch, so
a plain `git merge` does. So are its new species after `author_ecology_species_catalog.py --wait`. Use it for a branch that
changes the Spawn Matrix beside another that does, and for a branch that listed its cells before 2026-12-24: that branch's cells
come out of this waiting.

Two branches that each write the lists meet in the same few files (GENERATED below), and always in the same way: both
appended. Those files are written by scripts, so the answer is never to edit them. This takes the trunk's side, because the
trunk's order is already in people's hands (the species catalog's index is a network id), and runs the scripts again, which
append this branch's part. Any other conflict is yours: it is listed, and nothing is rebuilt until it is resolved.

A scene is only taken when every conflict in it is in the cell list. Anything else in a scene stays a conflict.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parked  # noqa: E402
BUILD = "Tools/Build/"
TRUNK = "origin/bleeding-edge"

# taken whole from the trunk, then written again by STEPS
GENERATED = ("Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset", "Assets/_SO_Assets/Toys/Toy_SpawnMatrix.asset",
             "Assets/Resources/WorldLibrary.asset", "Assets/_SO_Assets/Cell Catalogs/Menu Cell Catalog.asset",
             "Assets/_SO_Assets/Cell Catalogs/Voyage Cell Catalog.asset")
SCENES = ("Assets/_Scenes/Menu_Main.unity", "Assets/_Scenes/Voyage.unity")
# A conflict in a scene is the cell list's when each of its lines is one of these. Since 2026-12-28 a scene's Cell names a
# catalog (cellCatalog) and lists nothing itself; a trunk from before that still lists by reference. Taking the trunk's
# scene brings that list back, and author_cell_catalog.py (first of STEPS) moves it out again, the trunk's order winning.
LIST_LINE = re.compile(r"\s*(value: ?\d*|objectReference: \{fileID: (11400000|0)(, guid: \w{32},)?\}?|type: [23]\}|"
                       r"- target: \{fileID: \d+, guid: \w{32},|propertyPath: '?CellConfigs\.Array\.(data\[\d+\]|size)'?|"
                       r"propertyPath: cellCatalog|- \{fileID: 11400000, guid: \w{32}, type: 2\})\s*$")
# The handles (Assets/Resources/OnDemand) are written by whichever step changes a list, and swept by the last.
STEPS = ("cell_kit/parked.py --listed",   # first: the catalog retires the slot of a cell whose config it cannot find under Assets/
         "author_cell_catalog.py", "author_figure_flora_assets.py", "author_drawn_flora_assets.py", "cell_kit/cell.py write",
         "author_flora_sync_assets.py", "author_ecology_species_catalog.py", "author_spawn_matrix_roster.py", "on_demand.py",
         "cell_kit/parked.py")       # last: a cell lives where the lists, as just written, say (Parked/ while it waits)
CHECKS = ("author_cell_catalog.py --check", "author_figure_flora_assets.py --check", "cell_kit/cell.py --check",
          "author_flora_sync_assets.py --check", "author_ecology_species_catalog.py --check",
          "author_spawn_matrix_roster.py --check", "on_demand.py --check", "cell_kit/parked.py --check")


def git(*args, check=True):
    r = subprocess.run(("git", *args), cwd=REPO, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip() or r.stdout.strip()}")
    return r.stdout


def conflicted():
    return git("diff", "--name-only", "--diff-filter=U").split("\n")[:-1]


def only_the_list(text):
    """True when every conflicted line of a scene belongs to its list of cells."""
    hunks = re.findall(r"(?ms)^<<<<<<< .*?\n(.*?)^>>>>>>> .*?$", text)
    lines = [x for h in hunks for x in h.split("\n") if x.strip() and not x.startswith(("=======", "|||||||"))]
    return bool(hunks) and all(LIST_LINE.match(x) for x in lines)


def run(step):
    """(ok, the lines worth reading) of one script."""
    r = subprocess.run([sys.executable, *(BUILD + step).split()], cwd=REPO, capture_output=True, text=True)
    lines = (r.stdout + r.stderr).strip().split("\n")
    bad = [x for x in lines if "FAIL" in x or "Error" in x]
    return r.returncode == 0, bad[:8] or lines[-1:]


def rebuild():
    for step in STEPS:
        ok, words = run(step)
        print(f"{'  wrote ' if ok else '  FAIL  '}{step}: {' / '.join(words)[:300]}")
        if not ok:
            sys.exit("stopped: fix this and run again with --rebuild")
    procs = [(c, subprocess.Popen([sys.executable, *(BUILD + c).split()], cwd=REPO, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True)) for c in CHECKS]
    bad = 0
    for c, p in procs:
        out = p.communicate()[0].strip().split("\n")
        bad += p.returncode != 0
        print(f"{'  ok    ' if p.returncode == 0 else '  FAIL  '}{c}: {out[-1][:200]}")
    git("add", "-A")
    if bad:
        sys.exit(f"{bad} checks fail")


def main(argv):
    if set(argv) - {"--rebuild"}:                   # --help must not start a merge
        print(__doc__.strip())
        return 0 if argv[0] in ("-h", "--help") else 2
    if "--rebuild" not in argv:
        if git("status", "--porcelain").strip():
            sys.exit("commit or stash your work first: a merge on top of loose changes cannot be undone")
        git("fetch", "-q", "origin", "bleeding-edge")
        if not git("log", "--oneline", f"HEAD..{TRUNK}").strip():
            print("already up to date with bleeding-edge")
            return 0
        out = subprocess.run(("git", "merge", "--no-ff", "--no-commit", TRUNK), cwd=REPO, capture_output=True, text=True)
        if out.returncode and not conflicted():
            sys.exit(out.stderr.strip() or out.stdout.strip())
        for path in conflicted():
            full = os.path.join(REPO, path)
            if path in GENERATED or (path in SCENES and only_the_list(open(full, encoding="utf-8").read())):
                git("checkout", "--theirs", "--", path)
                git("add", "--", path)
                print(f"  took bleeding-edge's {path}")
    if parked.unmerged():                           # a branch from before the cells were parked: see parked.resolve
        parked.resolve()
    left = conflicted()
    if left:
        print("yours to resolve, then `git add` them and run this again with --rebuild:\n  " + "\n  ".join(left))
        return 1
    rebuild()
    print("OK - merged and rebuilt. Look at `git status`, then commit with `git commit --no-edit`.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""What `cell.py --check` remembers, so that a cell nobody touched is not built again.

Building a cell is nearly all of its check, and it depends on Python alone: the cell's own file and the kit modules loaded with it. The
result is already on disk, as the layout the cell ships. So when a cell passes, a small note is kept outside the repo: the hash of every
one of those files, the hash of the layout, and the few things the layout does not hold (which part each prism belongs to, what was
refused or taken out). Next time, if every hash still agrees, the world is read back from its layout.

Only the building is skipped. The clipping, the budget, the balance, the plants and creatures, the shipped assets and the scene lists are
checked every time against what is there now. A remembered world that fails anything is built afresh before the failure counts, so this
can save time but cannot fail a cell by itself. `--fresh`, or CELL_KIT_MEMORY=off, builds everything.
"""
import hashlib
import itertools
import json
import os
import re
import sys

import numpy as np

import world as W

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FRESH = "CELL_KIT_MEMORY"
READS = re.compile(r"\bopen\(|\blifeforms\b|np\.load|loadtxt|\bsubprocess\b|os\.environ")    # a cell that reads anything else is always built
_hashes = {}


def folder():
    """Where the notes are, or None when nothing is to be remembered."""
    where = os.environ.get(FRESH, "")
    if where == "off":
        return None
    return where or os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache"), "cosmic-shore", "cell_kit")


def digest(path):
    """The hash of a file as it is on disk now, line endings aside; None when it is gone. Read once in a run."""
    if path not in _hashes:
        try:
            with open(path, "rb") as fh:
                data = fh.read()
            _hashes[path] = hashlib.sha256(data if path.endswith(".bytes") else data.replace(b"\r\n", b"\n")).hexdigest()
        except OSError:
            _hashes[path] = None
    return _hashes[path]


def tools():
    return [sys.version.split()[0], np.__version__, getattr(sys.modules.get("scipy"), "__version__", "")]


def loaded():
    """Every module of the repo this process holds, by path. More than one cell needs, never less."""
    files = (getattr(m, "__file__", None) for m in list(sys.modules.values()))
    return sorted({os.path.relpath(f, REPO).replace(os.sep, "/") for f in files if f and os.path.abspath(f).startswith(REPO + os.sep) and f.endswith(".py")})


def paths(m):
    own = os.path.join(HERE, "cells", f"{m.KEY}.py")
    layout = os.path.join(REPO, "Assets", "_SO_Assets", "Cell Configs", f"{m.NAME} Cell", f"{m.KEY}.bytes")
    where, mine = folder(), digest(own)
    note = os.path.join(where, f"{m.KEY}.{mine[:12]}.json") if where and mine else None
    return own, layout, note


def recall(m):
    """(world, fit) as `cell.build` would give them, or None when anything it was built from has changed."""
    own, layout, note = paths(m)
    if not note or not os.path.isfile(note):
        return None
    try:
        with open(note, encoding="utf-8") as fh:
            kept = json.load(fh)
        if (kept["tools"][:2] != tools()[:2] or kept["own"] != digest(own) or kept["layout"] != digest(layout)
                or any(digest(os.path.join(REPO, p)) != h for p, h in kept["code"].items())):
            return None
        with open(layout, "rb") as fh:
            flat = W.decode(fh.read())
        w = W.World(m.SEED)
        w.c, w.s = list(flat["pos"].astype(float)), list(flat["size"].astype(float))
        w.R = list(rotations(flat["quat"].astype(float)))
        w.dom, w.kind = flat["dom"].astype(int).tolist(), flat["kind"].astype(int).tolist()
        w.sites = [(at.astype(float), up.astype(float), kind) for at, up, kind in flat["sites"]]
        w.tag = [part for part, n in kept["tags"] for _ in range(n)]
        w.refused, w.crushed, w.outside = kept["refused"], kept["crushed"], kept["outside"]
        fit = dict(kept["fit"], thinned={int(team): f for team, f in kept["fit"]["thinned"].items()})      # JSON made words of the team numbers
        return (w, fit) if len(w.tag) == len(w.c) else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError, AssertionError):    # a note that cannot be read is no note
        return None


def remember(m, w, fit):
    """Keep a note of a cell that has just been built and has passed."""
    own, layout, note = paths(m)
    if not note or not digest(layout):
        return
    with open(own, encoding="utf-8") as fh:
        if READS.search(fh.read()):
            return
    kept = {"tools": tools(), "own": digest(own), "layout": digest(layout), "code": {p: digest(os.path.join(REPO, p)) for p in loaded()},
            "tags": [[part, len(list(run))] for part, run in itertools.groupby(w.tag)],
            "refused": w.refused, "crushed": w.crushed, "outside": w.outside, "fit": fit}
    try:
        os.makedirs(os.path.dirname(note), exist_ok=True)
        with open(f"{note}.{os.getpid()}", "w", encoding="utf-8") as fh:
            json.dump(kept, fh, default=lambda x: x.item())
        os.replace(f"{note}.{os.getpid()}", note)
    except (OSError, TypeError, AttributeError):                             # a full disk or a read-only home only costs time
        pass


def rotations(q):
    """The matrices of an array of quaternions (x, y, z, w): world.quaternion the other way."""
    x, y, z, w = (q / np.linalg.norm(q, axis=1, keepdims=True)).T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], 1)

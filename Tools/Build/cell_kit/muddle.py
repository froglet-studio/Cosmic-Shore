"""How muddled a cell's colours are: for each part, how often a prism's nearest neighbours of the same part wear another team.

0 is one colour to a part or to a region; 0.67 is colours dealt out at random. Pale prisms (BLUE) are left out, because pale lines explain a form.
A high score is a reason to LOOK, not a fault: Arches (0.35) and Paperfold (0.60) are banded on purpose and read well, while Moth Court at 0.25
hid its moths.

    python3 Tools/Build/cell_kit/cell.py muddle [key ...]      worst first; every cell when no key is given (about 2 s a cell)
"""
import numpy as np
from scipy.spatial import cKDTree

import world as W

NEAR = 8          # neighbours looked at
FEWEST = 20       # a part with fewer coloured prisms than this says nothing


def by_part(w):
    """{part: (score, coloured area)} of a built world."""
    at, dom, tag = np.array(w.c), np.array(w.dom), np.array(w.tag)
    sides = np.sort(np.array(w.s), axis=1)
    area = sides[:, 1] * sides[:, 2]
    out = {}
    for part in sorted(set(tag)):
        i = np.where((tag == part) & (dom != W.BLUE))[0]
        if len(i) < FEWEST:
            continue
        _, near = cKDTree(at[i]).query(at[i], k=NEAR + 1)
        other = (dom[i][near[:, 1:]] != dom[i][:, None]).mean(axis=1)
        out[part] = float((area[i] * other).sum() / area[i].sum()), float(area[i].sum())
    return out


def score(w):
    """(score of the whole cell, its three worst parts by how much they add)."""
    parts = by_part(w)
    total = sum(a for _, a in parts.values())
    if not total:
        return 0.0, []
    worst = sorted(parts, key=lambda p: -parts[p][0] * parts[p][1])[:3]
    return sum(s * a for s, a in parts.values()) / total, [(p, parts[p][0]) for p in worst if parts[p][0] > 0.1]

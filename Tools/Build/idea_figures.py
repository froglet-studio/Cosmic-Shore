#!/usr/bin/env python3
"""Two things nobody has held: an atom and a band with one side (FigureFlora).

    python3 Tools/Build/idea_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from orbit_figures import globe
from wild_figures import ROOM, UP
import world as W

np = W.np


def atom():
    """An atom as it is drawn on a blackboard: a tight cluster of round balls with the crystal among them, three long thin loops crossing one another round it, and a bright bead riding each loop."""
    f = Figure()
    F = W.unit(NEAR * 0.97 + UP * 0.12)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(F, X)
    for i in range(9):          # the middle: balls packed round the crystal
        z = 1.0 - 2.0 * (i + 0.5) / 9
        d = F * z + (X * math.cos(i * W.GOLDEN) + Y * math.sin(i * W.GOLDEN)) * math.sqrt(1 - z * z)
        if z > 0.8:
            continue
        globe(f, d * 23.0, 9.4, "core", UP, root=i == 4)
    for k in range(3):          # the loops
        t = k * TAU / 6 + TAU / 4
        u = X * math.cos(t) + Y * math.sin(t)
        v = np.cross(F, u)
        tip = W.unit(v * 0.92 + F * 0.40 * (1 if k != 1 else -1))
        n = 76
        ride = (0.6, 2.5, 4.4)[k]
        pts = [u * 116.0 * math.cos(i * TAU / n) + tip * 41.0 * math.sin(i * TAU / n) for i in range(n)]
        bead = u * 116.0 * math.cos(ride) + tip * 41.0 * math.sin(ride)
        nrm = W.unit(np.cross(u, tip))
        for i in range(n):
            p, q = pts[i], pts[(i + 1) % n]
            c = (p + q) / 2
            if np.linalg.norm(c - bead) < 9.0:
                continue
            f.plate(c, nrm, W.unit(q - p), (3.8, 3.4, float(np.linalg.norm(q - p)) * 0.95), "loop")
        globe(f, bead, 10.5, "bead", UP)
        for s in (-1, 1):          # a stay from the middle, so the loop is held
            f.plate(tip * s * 36.0, u, tip, (2.0, 2.0, 7.0), "stay")
    return f.finish(13.0, heart=ROOM)


def one_side():
    """A Moebius band: one broad ribbon of flat tiles bent round into a ring with a single half twist in it, edged with a thicker cord, so the outside becomes the inside once in every turn. The crystal sits in the open middle."""
    f = Figure()
    F = W.unit(NEAR * 0.80 + UP * 0.58)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(F, X)
    R, half = 84.0, 27.0
    n = 62
    first = True
    for i in range(n):
        a = i * TAU / n
        o = X * math.cos(a) + Y * math.sin(a)
        t = -X * math.sin(a) + Y * math.cos(a)
        tw = a / 2 + 0.9
        w = F * math.cos(tw) + o * math.sin(tw)          # across the ribbon
        nrm = np.cross(t, w)
        for k in range(-2, 3):
            c = o * R + w * k * half * 0.40
            reach = abs(float(c @ o)) / R
            f.plate(c, nrm, t, (half * 0.385, 2.6, TAU * R / n * reach * 0.94), "band", root=first)
            first = False
        for s in (-1, 1):
            c = o * R + w * s * (half + 3.4)
            f.plate(c, nrm, t, (4.6, 5.2, TAU * R / n * abs(float(c @ o)) / R * 0.97), "edge")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Atom": (atom, "an atom as it is drawn on a blackboard, a tight cluster of round balls, three long thin loops crossing one another round it and a bright bead riding each loop",
        "It is not like this at all. Everyone agrees to draw it anyway. Each element is its own plant."),
    "OneSide": (one_side, "one broad ribbon bent round into a ring with a single half twist in it, so the outside becomes the inside once in every turn",
        "Fly along it until you are back where you began. You will be upside down. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))

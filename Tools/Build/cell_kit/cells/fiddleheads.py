"""Fern crowns uncurl along one creeping rootstock, a hollow ribbed tube that winds once round the core.

The croziers are plants (Fiddlehead, Tools/Build/author_drawn_flora_assets.py). The world is the rootstock they rise
from: rings of plates open enough to see out of and wide enough to fly down.
"""
import math

import numpy as np

import world as W

KEY = "fiddleheads"
SEED = 16
NAME = "Fiddleheads"
DESCRIPTION = "Young ferns uncurl along a hollow root. Fly down the root, burst out under a crown, and loop the coil of the tallest fern."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each fern is one shoot that winds up as it grows",
    "today": "the Fiddlehead species grows the ferns at this cell's PlantScale; the rootstock is laid by the world",
    "needs": "a plant that creeps: a root that grows along the ground and sends up a crown every so often",
}
R0, BORE = 484.0, 54.0
CROWNS = 12
RINGS = 192
TWIST = 20 * math.tau / 10 / RINGS     # ten strands meet themselves again after the loop


def seam(t):
    """The line of a tennis ball's seam: once round, visiting every side of the core, never crossing itself."""
    a = t * math.tau
    b = 0.62
    x = (1 - b / 2) * math.cos(a) + b / 2 * math.cos(3 * a)
    y = (1 - b / 2) * math.sin(a) - b / 2 * math.sin(3 * a)
    z = 2 * math.sqrt((1 - b / 2) * b / 2) * math.sin(2 * a)
    return W.unit(np.array([x, z, y]))


def build(w):
    ts = np.linspace(0, 1, 4001)
    P = np.array([seam(t) for t in ts]) * R0
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    at = lambda s: np.array([np.interp(s * run[-1], run, P[:, i]) for i in range(3)])
    step = RINGS // CROWNS
    def ring(k):
        """The root at ring k: its centre, its frame, its bore, and how many rings off the nearest crown it is."""
        c = at((k % RINGS) / RINGS)
        along = W.unit(at(((k + 0.5) / RINGS) % 1) - at(((k - 0.5) / RINGS) % 1))
        up = W.unit(c)
        side = W.unit(np.cross(up, along))
        near = min(k % step, step - k % step)
        return c, along, up, side, BORE + 13 * math.exp(-(near / 2.2) ** 2), near

    STRANDS = 10
    for k in range(RINGS):
        c, along, up, side, bore, near = ring(k)
        crown = k // step
        dom = W.TEAMS[((k + step // 2) // step) % 3]
        # the root is a rope: strands twisted along it, bound by a hoop at every fourth ring
        if k % 4 == 0:
            w.part = "hoop"
            n = 18
            for j in range(n):
                a = j * math.tau / n
                if near == 0 and math.cos(a) > 0.45:        # the way out, under the crown
                    continue
                o = up * math.cos(a) + side * math.sin(a)
                w.plate(c + o * (bore + 6), o, np.cross(along, o), (7, 4, math.tau * (bore + 6) / n * 0.82), W.BLUE)
        if k % 2 == 0:
            w.part = "strand"
            c2, _al, up2, side2, bore2, _n = ring(k + 2)
            for j in range(STRANDS):
                a = j * math.tau / STRANDS + TWIST * k
                if min(near, abs(near - 2)) == 0 and math.cos(a) > 0.45:
                    continue
                b = a + 2 * TWIST
                p = c + (up * math.cos(a) + side * math.sin(a)) * bore
                q = c2 + (up2 * math.cos(b) + side2 * math.sin(b)) * bore2
                w.plate((p + q) / 2, W.unit((p + q) / 2 - (c + c2) / 2), q - p, (9, 4, np.linalg.norm(q - p) * 0.93), dom)
        if near == 5 and k % 2:
            w.part = "rootlet"                       # wiry roots let down from the sides
            for s in (-1, 1):
                q = c + side * s * (bore + 5)
                w.rod([q + side * s * x * 34 + up * (6 * math.sin(3 * x) + 26 * x * x) + along * 22 * x * s for x in np.linspace(0, 1.6, 9)],
                      4, 4, 11, W.BLUE, taper=lambda t: 1.3 - 0.8 * t)
        if near == 3:
            for s in (-1, 1):
                w.sow(c + (up * 0.75 + side * s * 0.66) * (bore + 4), W.unit(up + side * s), W.BED)
        if near == 7:
            w.sow(c + up * (bore + 4), up, W.LEDGE)
        if k % step == 0:
            top = c + up * (bore + 2)
            big = crown % 2 == 0
            w.sow(top + along * 62, W.unit(up + along * 0.10), W.WATER if big else W.BASKET)
            w.sow(top - along * 62 + side * 26, W.unit(up - along * 0.30 + side * 0.25), W.BASKET)
            w.sow(top - along * 58 - side * 34, W.unit(up - along * 0.35 - side * 0.5), W.CLIMB)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 18, "radius": 1010, "distance": 0.74, "centreOrigin": True, "fov": 48},
    "crown": {"pos": [1010, 210, 420], "target": [560, 260, 60], "fov": 64},
    "along": {"pos": [840, 60, -420], "target": [420, 250, 260], "fov": 78},
    "root": {"root": True, "pos": [0, 0, 0], "target": [0, 0, 1], "fov": 88},
}
_a, _b = seam(0.045) * R0, seam(0.075) * R0
SHOTS["root"] = {"pos": [float(x) for x in _a], "target": [float(x) for x in _b], "fov": 88}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 6, "cap": 6, "sites": W.WATER, "scale": 5.6},
    {"species": "Fiddlehead", "element": "Time", "count": 18, "cap": 18, "sites": W.BASKET, "scale": 4.6},
    {"species": "Fiddlehead", "element": "Charge", "count": 12, "cap": 12, "sites": W.CLIMB, "scale": 2.6},
    {"species": "MossCampion", "element": "Time", "count": 16, "cap": 22, "sites": W.BED, "scale": 2.4},
    {"species": "Frond", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.2},
    {"species": "RockTripe", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 2.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Dragonfly", "Space"), ("Dragonfly", "Time"), ("Rootvole", "Mass"), ("Weaver", "Time"), ("Wisp", "Space"))]
HIVES = []

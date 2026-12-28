"""A ship that nobody built. Somebody planted it.

Shipwrights used to walk the woods looking for a branch that was already the shape of a rib. This one had more patience: two
rows of saplings either side of a long log, and every year a little more bend. The ribs are alive. They have gone on past the
rail and come into leaf, and the masts have boughs for yards. It has the core for its cargo.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "grownship"
SEED = 1071
NAME = "The Grown Ship"
DESCRIPTION = "A ship that was never built, only planted. Two rows of trees were bent, a little every year, until they met in ribs around the core, and past the rail they have come into leaf. One side has its planks on. The other is still open, so fly in between the ribs, along the hold, and up past a mast with branches for yards."
ORIGIN = {
    "maker": "living flora, and a shipwright who could wait",
    "today": "flora grows to its own plan",
    "needs": "a flora that takes a shape it is held to, so a player who stays can train a cell into something",
}
F = W.unit(np.array([0.82, 0.28, 0.50]))                        # the way she would sail
UP = W.unit(np.cross(np.cross(F, np.array([0.1, 0.96, 0.2])), F))
S = np.cross(F, UP)
RIBS = 13


def hull(s, a, out=0.0):
    """A point of the skin: s from stern -1 to stem 1, a the angle from the keel up one side (signed)."""
    b = 640 * max(0.0, 1 - abs(s) ** (2.6 if s > 0 else 4.2)) ** 0.62 + 20
    d = 560 * (1 - 0.52 * abs(s) ** 2.4)
    rise = 90 * abs(s) ** 2
    q = abs(a)
    y = b * math.sin(min(q, 1.75)) ** 0.85 if q else 0.0
    z = -d * math.cos(q) + rise
    p = F * (s * 985) + S * math.copysign(y + (out if q else 0), a) + UP * z
    return p


def leaves(w, p, u, n, L, dom, k):
    """A tuft at a twig's end: a fan of real leaves."""
    x, y = W.tangent_pair(u)
    for j in range(n):
        a = j * W.GOLDEN + k
        o = x * math.cos(a) + y * math.sin(a)
        h = W.unit(u * (0.9 - 1.1 * j / n) + o)
        T.leaf(w, p + h * 16, h, W.unit(u - h * (u @ h)), L, L * 0.58, dom, fold=0.35, thick=5)


def build(w):
    wood, plank, leaf = W.TEAMS
    w.part = "keel"
    T.stem(w, [hull(s, 0) - UP * 16 for s in np.linspace(-1, 1, 40)], lambda t: 27, 6, 46, plank, thick=11, stagger=0.5)
    # the stem goes on, up and over, and curls like a fern
    w.part = "scroll"
    c = hull(1, 0) + UP * 330 + F * 4
    path = [hull(1, 0) + (UP * 330 + F * 4) * t + F * 26 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]
    path += [c - F * 78 + (F * math.cos(b) + UP * math.sin(b)) * (78 - 6.6 * b) for b in np.linspace(0.2, 9.6, 46)]
    w.rod(W.resample(path, 27), 34, 26, 27, wood, normal=lambda p: S, taper=lambda t: 1.25 - 0.8 * t)
    rows = np.linspace(-0.90, 0.88, RIBS)
    for i, s in enumerate(rows):
        for z in (-1, 1):
            top = 1.80 + 0.05 * math.sin(i * 2.0)
            w.part = "rib"
            q = [hull(s, z * a) for a in np.linspace(0.07, top, 22)]
            end = q[-1]
            g = W.unit(q[-1] - q[-3])
            H = (230, 300, 180)[(i + (z > 0)) % 3] * (1 - 0.35 * abs(s))
            tip = lambda t: end + g * H * t + (UP * 0.35 + S * z * 0.15) * H * t * t
            q += [tip(t) for t in np.linspace(0.12, 1, 8)]
            T.stem(w, q, lambda t: 30 * (1.15 - 0.62 * t), 6, 36, wood, thick=8, stagger=0.5)
            for j in range(6):                                  # and past the rail it is a tree again
                t = 0.22 + 0.15 * j
                o = T.round_about(g, j * W.GOLDEN + i)
                p = tip(t)
                L = 118 * (1.2 - 0.5 * t)
                e = p + W.unit(o + UP * 0.35) * L
                if np.linalg.norm(e) > 1110:
                    continue
                w.part = "bough"
                w.rod([p + (e - p) * v for v in (0.1, 0.55, 1.0)], 11, 11, L / 2, wood)
                w.part = "leaf"
                leaves(w, e, W.unit(e - p), 7, 56, leaf, j)
            w.part = "leaf"
            leaves(w, tip(1.0), W.unit(g + UP * 0.4), 9, 60, leaf, i)
    # planking: all of one side to the rail, and on the other the first few strakes only
    w.part = "plank"
    for z in (-1, 1):
        strakes = 10 if z < 0 else 3
        for k in range(strakes):
            a = 0.20 + 0.150 * k
            m = 38
            for j in range(m):
                s0, s1 = -0.93 + 1.84 * j / m, -0.93 + 1.84 * (j + 1) / m
                if z < 0 and k in (6, 7) and j in (12, 13, 24, 25):  # ports
                    continue
                if z > 0 and j > 26 - 5 * k:                    # where the work stopped
                    continue
                p0, p1 = hull(s0, z * a, 50), hull(s1, z * a, 50)
                up = hull((s0 + s1) / 2, z * (a + 0.150), 50) - hull((s0 + s1) / 2, z * a, 50)
                w.plate((p0 + p1) / 2 + up / 2, np.cross(p1 - p0, up), p1 - p0, (np.linalg.norm(up) * 0.90, 8, np.linalg.norm(p1 - p0) * 0.94), plank)
    # two living masts, with boughs for yards and one great leaf bent to each
    for i, s in enumerate((-0.56, 0.60)):
        foot = hull(s, 0) + UP * 26
        H = 1190 if i else 1230
        at = lambda t: foot + UP * H * t - F * 30 * math.sin(2 * t)
        w.part = "mast"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 30)], lambda t: 40 - 24 * t, 7, 40, wood, thick=9, stagger=0.5)
        for j, t in enumerate((0.60, 0.80)):
            L = (330, 235)[j]
            y = lambda v: at(t) + S * L * v + UP * 34 * (1 - v * v) + F * 40
            w.part = "yard"
            w.rod([y(v) for v in np.linspace(-1, 1, 17)], 19, 19, L / 8, wood)
            D = (225, 190)[j]
            sail = lambda u, v: y((2 * u - 1) * 0.93 * (1 - 0.22 * v)) - UP * (24 + D * v) + F * (92 * math.sin(math.pi * v) * (1 - (2 * u - 1) ** 2) + 10)
            w.part = "sail"
            T.sheet(w, sail, np.linspace(0, 1, 11), np.linspace(0, 1, 6), leaf, thick=6)
        w.part = "leaf"
        leaves(w, at(1.0), UP, 11, 62, leaf, i)
        w.part = "stay"                                         # vines for rigging, down to the rail
        for z in (-1, 1):
            for q in range(3):
                b = hull(s - 0.16 + 0.16 * q, z * 1.62)
                a_ = at(0.78)
                w.rod([a_ + (b - a_) * v - UP * 26 * math.sin(math.pi * v) for v in np.linspace(0.05, 0.96, 17)], 9, 9, np.linalg.norm(b - a_) / 17, plank)
    for i in range(26):                                         # moss and mushrooms in the bilge, and ferns on the ground
        s = -0.8 + 1.6 * ((i * 0.618) % 1)
        a = 0.35 * (1 if i % 2 else -1) * (0.5 + (i % 3) * 0.6)
        p = hull(s, a, -52)
        if np.linalg.norm(p) > 440:
            w.sow(p, -W.unit(p - F * (p @ F)), W.BED)
    for i in range(10):
        p = hull(-0.8 + 0.17 * i, 1.7 * (1 if i % 2 else -1), 34)
        w.sow(p, W.unit(p), W.WATER)


SHOTS = {
    "whole": {"pos": (S * 1010 - UP * 120 + F * 420).tolist(), "target": (UP * 20 - F * 60).tolist(), "fov": 104},
    "bow": {"pos": (F * 1010 + S * 520 + UP * 130).tolist(), "target": (F * 560 - S * 60 + UP * 40).tolist(), "fov": 98},
    "hold": {"pos": (F * 480 - UP * 330 + S * 190).tolist(), "target": (-F * 200 - UP * 420).tolist(), "fov": 104},
    "deck": {"pos": (-F * 840 + UP * 560 + S * 150).tolist(), "target": (F * 400 + UP * 330).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Paddlesteamer", "membrane": "Arkworks", "cytoplasm": ("Treasurefleet", "streams"), "sky": "Nave"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.7},
    {"species": "FallFern", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Space"), ("Heron", "Time"), ("Hummingbird", "Charge"), ("Gecko", "Mass"), ("Beetle", "Time"), ("LeafInsect", "Space"))]
HIVES = []

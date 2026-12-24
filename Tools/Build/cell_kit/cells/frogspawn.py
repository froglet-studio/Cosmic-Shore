"""A pond at spawning time: six clutches of eggs among reeds, and the long strings a toad winds round the stems.

The eggs are plants (Frogspawn, Tools/Build/author_drawn_flora_assets.py), and the crystal is the life in each. The world
lays the reeds, the curled young beside every crystal, and three double strings of small eggs from reed to reed.
"""
import math

import numpy as np

import world as W

KEY = "frogspawn"
SEED = 23
NAME = "Frogspawn"
DESCRIPTION = "Spawning time in a pond with no surface. Weave through clutches of clear eggs with something curled in each, then follow a string of little ones round the reeds. One egg in every clutch has gone bad, and stings."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): an egg is a ball of shoots, each opening one flat star of jelly",
    "today": "the Frogspawn species grows the eggs at this cell's PlantScale; the young, reeds and strings are laid by the world",
    "needs": "an egg that hatches: a plant whose crystal, left alone long enough, becomes a small creature of its element",
}
CORNERS = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
EGG = 72.0


def young(w, at, axis, turn, size):
    """A tadpole curled round the crystal: a blunt head, and a tail that thins as it winds."""
    u, v = W.tangent_pair(axis)
    p = lambda a: at + (u * math.cos(a + turn) + v * math.sin(a + turn)) * 27 * size + axis * (6 * math.sin(a)) * size
    w.part = "young"
    w.rod([p(a) for a in np.linspace(0, 4.7, 22)], 17 * size, 13 * size, 10.5 * size, W.BLUE, normal=axis,
          taper=lambda t: (1.25 if 0.06 < t < 0.24 else 0.95) * (1.12 - 0.92 * t))


def reed(w, foot, d, lean, H, dom, head):
    """A round stem in jointed lengths, two long blades that fold over, and a mace at the top of some."""
    u, v = W.tangent_pair(d)
    side = u * math.cos(lean) + v * math.sin(lean)
    at = lambda t: foot + d * H * t + side * 70 * t * t
    w.part = "reed"
    w.rod([at(t) for t in np.linspace(0, 1, 30)], 11, 11, 24, lambda k, n: W.BLUE if k % 6 == 5 else dom, normal=side, taper=lambda t: 1.3 - 0.6 * t)
    w.part = "blade"
    for m in (-1, 1):
        o = W.unit(np.cross(d, side) * m + side * 0.5)
        L = H * (0.72 if m > 0 else 0.55)
        b = lambda s: at(0.10) + o * (9 + L * 0.42 * s * s) + d * L * (s - 0.42 * s ** 3)
        w.rod([b(s) for s in np.linspace(0, 1, 24)], 15, 2.6, 23, dom, normal=o, taper=lambda t: 1.15 - 0.95 * t ** 2)
    if head:
        w.part = "mace"
        for r in range(7):
            c = at(0.80 + 0.03 * r)
            w.ring(c, d, 15 if 0 < r < 6 else 11, 9.5, 5, 8, W.BLUE if r in (0, 6) else dom)
    return at


def build(w):
    for i, d in enumerate(CORNERS):
        c = d * 800
        u, v = W.tangent_pair(d)
        for k, q in enumerate(W.fibonacci(9)):
            q = W.unit(q @ np.array([u, v, d]))
            at = c + q * 196
            kind = W.CLIMB if k == 4 else W.WATER if k % 2 else W.BASKET
            w.sow(at, d, kind)
            young(w, at, W.unit(q + u * math.cos(k * 2.4) + v * math.sin(k * 2.4)), k * 1.7, 0.62 if k == 4 else 1.0 if k % 2 else 0.86)
    reeds = []
    for i, d in enumerate(W.fibonacci(21)):
        if max(abs(d)) > 0.93:
            continue
        lean = i * W.GOLDEN
        at = reed(w, d * 420, d, lean, 430 + 150 * ((i * 0.618) % 1), W.TEAMS[i % 3], i % 2 == 0)
        reeds.append((d, at))
        w.sow(at(1.0) + d * 14, d, W.LEDGE)
        u, v = W.tangent_pair(d)
        w.sow(d * 420 + u * 46, d, W.BED)
    # the strings: each winds up one reed, crosses to the next and winds down it
    for s in range(3):
        mine = reeds[s::3][:5]
        pts = []
        for k, (d, at) in enumerate(mine):
            u, v = W.tangent_pair(d)
            for t in np.linspace(0, 1, 26):
                h = 0.22 + 0.55 * (t if k % 2 == 0 else 1 - t)
                a = t * math.tau * 1.25
                pts.append(at(h) + (u * math.cos(a) + v * math.sin(a)) * 40)
        line = [np.array(pts[0])]
        for p in pts[1:]:                           # the crossings bow outward, clear of the core
            a = line[-1]
            gap = np.linalg.norm(p - a)
            for q in range(1, int(gap / 30)):
                f = q / int(gap / 30)
                m = W.unit(W.unit(a) * (1 - f) + W.unit(p) * f) * (np.linalg.norm(a) * (1 - f) + np.linalg.norm(p) * f + 60 * math.sin(math.pi * f))
                line.append(m)
            line.append(p)
        w.part = "string"
        p = W.resample(np.array(line), 19)
        for k in range(1, len(p) - 1):
            go = W.unit(p[k + 1] - p[k - 1])
            u, v = W.tangent_pair(go)
            o = u * math.cos(k * 0.3) + v * math.sin(k * 0.3)
            for m in (-1, 1):                       # two rows of eggs twisted together, each a bead and its jelly
                c = p[k] + o * m * 9
                w.add(c, W.frame(go, o), (9, 9, 9) if k % 2 else (5, 5, 14), W.TEAMS[(s + k // 60) % 3] if k % 2 else W.BLUE)


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 20, "radius": 1010, "distance": 0.78, "centreOrigin": True, "fov": 48},
    "clutch": {"pos": [1130, 330, 400], "target": [800, 0, 0], "fov": 66},
    "egg": {"pos": [930, 190, 250], "target": [820, 40, 30], "fov": 80},
    "reeds": {"pos": [560, 520, 560], "target": [420, 330, 80], "fov": 84},
}
FLORA = [
    {"species": "Frogspawn", "element": "Time", "count": 24, "cap": 24, "sites": W.WATER, "scale": 6.4},
    {"species": "Frogspawn", "element": "Space", "count": 24, "cap": 24, "sites": W.BASKET, "scale": 4.2},
    {"species": "Frogspawn", "element": "Charge", "count": 6, "cap": 6, "sites": W.CLIMB, "scale": 3.4},
    {"species": "Rosette", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "Saxifrage", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.6},
    {"species": "Frond", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("Heron", "Space"), ("Wisp", "Time"), ("Tadpole", "Mass"), ("Tadpole", "Space"))]
HIVES = []

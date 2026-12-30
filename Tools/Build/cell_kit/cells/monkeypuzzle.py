"""Monkey puzzles: trees older than the animals that gave up climbing them.

The branches are ropes of blades, every blade overlapping the next, all the way out to the tip. The young trees keep
theirs down to the ground. The old ones have dropped all but the top, and stand like umbrellas.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "monkeypuzzle"
SEED = 881
NAME = "Monkey Puzzles"
DESCRIPTION = "Trees older than the animals that gave up climbing them. Every branch is a rope of blades from trunk to tip. Fly the stair of tiers up a young tree, or the ceiling under an old one, and look for the cone that has split open."
ORIGIN = {
    "maker": "a living conifer from before there were flowers",
    "today": "conifers here carry sprays of needles on thin twigs",
    "needs": "a branch that is all leaf, so taking its blades one by one leaves nothing but the cord",
}
N = 10


def rope(w, e, L, r, dom, edge, k):
    """A cord with blades in rings of four, each ring turned an eighth from the last and lapping it."""
    n = max(3, round(L / 34))
    pts = [e(t) for t in np.linspace(0, 1, n + 1)]
    w.part = "cord"
    w.rod(pts, r * 0.55, r * 0.55, L / n, edge)
    w.part = "blade"
    for j in range(n):
        a, b = pts[j], pts[j + 1]
        g = W.unit(b - a)
        x, y = W.tangent_pair(g)
        s = r * (1.15 - 0.45 * j / n)
        for i in range(4):
            q = i * math.tau / 4 + (j % 2) * math.pi / 4 + k
            o = x * math.cos(q) + y * math.sin(q)
            m = W.unit(g + o * 0.62)
            w.plate((a + b) / 2 + o * s * 0.95 + g * 5, np.cross(m, np.cross(g, o)), m, (s * 1.05, 4, 37), dom)


def cone(w, c, up, R, dom, k, broken):
    w.part = "cone"
    skip = (lambda i, j: i in (0, 1, 2, 3) and 1 <= j <= 6) if broken else None
    T.turned(w, c, up, lambda v: (R * math.sin(math.pi * (0.06 + 0.88 * v)), -R * math.cos(math.pi * (0.06 + 0.88 * v))), 14, 8, dom, skip=skip, thick=8, k=k, fill=0.86)


def build(w):
    feet = T.spread(N, 881, jitter=0.35)
    for i, d in enumerate(feet):
        old = i % 5 in (1, 3)
        dom = W.TEAMS[i % 3]
        blade = T.after(dom, 1 + (i // 3) % 2)
        ball = T.after(dom, 2 - (i // 3) % 2)
        H = 590 if old else (520, 610, 560)[i % 3]
        lean = T.round_about(d, i * 2.0)
        at = lambda t: d * (T.FLOOR + 5 + H * t) + lean * 36 * t * t
        w.part = "trunk"
        r = (lambda t: 38 - 16 * t + 16 * math.exp(-10 * t)) if old else (lambda t: 27 - 17 * t + 8 * math.exp(-10 * t))
        T.stem(w, [at(t) for t in np.linspace(0, 1, 22)], r, 7, 30, dom, thick=8, stagger=0.5)
        tiers = [0.74, 0.86, 0.97] if old else [0.20, 0.38, 0.55, 0.71, 0.85, 0.96]
        for z, t in enumerate(tiers):
            m = (8, 7, 5)[z] if old else (6, 6, 5, 5, 4, 3)[z]
            L = (300, 240, 130)[z] if old else 265 * (1.08 - t) + 40
            for j in range(m):
                o = T.round_about(d, j * math.tau / m + z * 0.62 + i)
                p = at(t)
                u = r(t) + 6
                if old:                                         # out flat, then up: the ribs of an umbrella
                    e = lambda q, p=p, o=o, L=L, u=u: p + o * (u + L * q) + d * L * (0.42 * q * q - 0.22 * q)
                else:                                           # down with the weight, then up to the light
                    e = lambda q, p=p, o=o, L=L, u=u: p + o * (u + L * q) + d * L * (0.62 * q * q - 0.50 * q)
                rope(w, e, L * 1.05, 14 if old else 12.5, blade, dom, j)
                if (old and z == 0 and j % 4 == 1) or (not old and z in (2, 4) and j == 1):
                    big = old and j == 1
                    R = 62 if big else 34
                    cone(w, e(1.0) + W.unit(e(1.0) - e(0.92)) * (R + 5), W.unit(d + o * 0.3), R, ball, j, big)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + j * math.tau / 3), 118, 2)
            w.sow(b, b, W.BED)
        p = at(0.62 if old else 0.12) + lean * (r(0.5) + 12)
        w.sow(p, lean, W.LEDGE)


F = T.spread(N, 881, jitter=0.35)
D0, D1 = F[3], F[5]
X0, Y0 = W.tangent_pair(D0)
X1, Y1 = W.tangent_pair(D1)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "umbrella": {"pos": (D0 * 700 + X0 * 420).tolist(), "target": (D0 * 930).tolist(), "fov": 88},
    "tiers": {"pos": (D1 * 800 + Y1 * 470).tolist(), "target": (D1 * 740).tolist(), "fov": 80},
    "under": {"pos": (D0 * 640 + Y0 * 150).tolist(), "target": (D0 * 1010 - X0 * 60).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Gorillatower", "membrane": "Walkingthedog", "cytoplasm": ("Swingby", "twine"), "sky": "Redwoods"}
FLORA = [
    {"species": "Horsetail", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Cycad", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Space", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.9},
    {"species": "BeardLichen", "element": "Charge", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Raccoon", "Time"), ("Pterosaur", "Space"), ("Draco", "Charge"), ("Gecko", "Mass"), ("Swift", "Charge"), ("Beetle", "Space"))]
HIVES = []

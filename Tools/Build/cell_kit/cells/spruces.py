"""A spruce wood seen from among the boughs: skirts upon skirts, each tree a stack of dark roofs with a floor of air between.

A spruce adds one whorl of boughs a year and never drops them, so the tree is a tower of storeys. The boughs bow and lift
again at the tips, the twigs hang from them in fringes, and between one storey and the next there is room to bank round
the trunk.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "spruces"
SEED = 311
NAME = "Spruce Towers"
DESCRIPTION = "Fourteen spruces stand in storeys of drooping boughs. Bank round a trunk between two storeys, drop a floor, and slalom from tower to tower through the fringes."
ORIGIN = {
    "maker": "living trees that add one storey a year and keep every storey they ever made",
    "today": "Pine grows whorls on one stem from a crystal, at any PlantScale",
    "needs": "a plant that opens one whorl each phase and holds the old ones, so its age can be counted by flying up it",
}
TREES = T.spread(14, 97, jitter=0.35)


def bough(w, at, d, o, L, dom, k):
    """Out and down, up at the tip, with a fringe of twigs hanging along both sides."""
    s = np.cross(d, o)
    p = lambda t: at + o * L * t + d * L * (-0.62 * t + 0.42 * t * t * t) + s * 5 * math.sin(3 * t + k)
    w.part = "bough"
    n = max(3, int(L / 30))
    ts = np.linspace(0.06, 1, n + 1)
    for j in range(n):
        a, b = p(ts[j]), p(ts[j + 1])
        w.add((a + b) / 2, W.frame(b - a, d), (8.5 - 4.5 * j / n, 7 - 3 * j / n, np.linalg.norm(b - a) * 0.92), dom)
    w.part = "fringe"
    m = max(3, int(L / 22))
    for j in range(m):
        t = 0.20 + 0.78 * (j + 0.5) / m
        c = p(t)
        size = L * 0.36 * (1.12 - t) + 11
        for q in (-1, 1):
            h = W.unit(s * q + o * 0.70 - d * 0.34)
            face = W.unit(d - h * np.dot(d, h))
            w.plate(c + h * (4 + size / 2), face, h, (L / m * 0.50, 3, size), W.BLUE if (j * 2 + (q > 0) + k) % 13 == 0 else dom)
    e = W.unit(p(1.0) - p(0.93))
    w.plate(p(1.0) + e * 9, d, e, (9, 3, 17), W.BLUE)


def tree(w, d, k, dom):
    H = 590 + 60 * math.sin(k * 2.1) - (150 if k % 4 == 3 else 0)
    lean = T.round_about(d, k * 2.4)
    axis = lambda t: d * (T.FLOOR + 5 + H * t) + lean * 20 * math.sin(math.pi * t)
    bark = W.TEAMS[(W.TEAMS.index(dom) + 1) % 3]
    w.part = "trunk"
    T.stem(w, [axis(t) for t in np.linspace(0, 1, 14)], lambda t: 24 * (1 - 0.88 * t) + 13 * math.exp(-t * 14), 6, 29, bark, thick=6, stagger=0.5)
    z, i = 62.0, 0
    while z < H - 26:                                           # the storeys come closer together as they get younger
        t = z / H
        L = (188 if k % 4 != 3 else 150) * (1 - t) ** 0.80 + 16
        n = 9 if L > 110 else 7 if L > 60 else 5
        for j in range(n):
            o = T.round_about(d, j * math.tau / n + i * 0.37 + k)
            bough(w, axis(t) + o * (20 * (1 - t) + 6), d, o, L * (1 if j % 2 else 0.90), dom, i + j + k)
        if i % 2 == 0 and L > 60:
            o = T.round_about(d, i * 0.37 + k + math.tau / n / 2)
            w.sow(axis(t) + o * L * 0.5 - d * L * 0.36, -d, W.LEDGE)
        z += 34 + L * 0.31
        i += 1
    w.part = "cone"
    for j in range(5):
        o = T.round_about(d, j * math.tau / 5 + k)
        c = axis(0.90 - 0.03 * j) + o * 34 - d * 30
        for r in range(4):
            for q in range(3):
                g = T.round_about(d, q * math.tau / 3 + r * 1.05)
                w.plate(c - d * 9 * r + g * (6.5 - 0.9 * r), g - d * 0.5, -d + g * 0.5, (8, 3, 10), W.TEAMS[(W.TEAMS.index(dom) + 2) % 3])
    w.part = "root"
    for j in range(6):
        o = T.round_about(d, j * math.tau / 6 + k)
        w.rod([T.ground(d, o, 34 + 88 * t, 4 + 18 * (1 - t) ** 2) for t in np.linspace(0, 1, 6)], 10, 8, 20, bark, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
        b = T.ground(d, T.round_about(d, j * math.tau / 6 + k + 0.5), 104, 2)
        w.sow(b, b, W.BED)
    w.sow(axis(0.045) + lean * 38, lean, W.CLIMB)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, W.TEAMS[(k // 3 + k) % 3])


D0 = TREES[2]
O0 = T.round_about(D0, 1.0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "storey": {"pos": (D0 * 640 + O0 * 210).tolist(), "target": (D0 * 640 - O0 * 40).tolist(), "fov": 92},
    "between": {"pos": (W.unit(D0 + O0 * 0.42) * 780).tolist(), "target": (W.unit(D0 - O0 * 0.3) * 720).tolist(), "fov": 90},
    "top": {"pos": (D0 * 1120 + O0 * 250).tolist(), "target": (D0 * 780).tolist(), "fov": 80},
}
PARTS = {"nucleus": "Treehouse", "membrane": "Straightenthestar", "cytoplasm": ("Treeline", "pillars"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 20, "cap": 28, "sites": W.BED, "scale": 1.0},
    {"species": "Fiddlehead", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "GreatCap", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 18, "cap": 26, "sites": W.LEDGE, "scale": 0.8},
    {"species": "ShelfStair", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Stag", "Mass"), ("BarnOwl", "Time"), ("BarnOwl", "Charge"), ("SugarGlider", "Space"), ("Silkmoth", "Time"), ("Ant", "Time"))]
HIVES = [("Bee Hive", "Time")]

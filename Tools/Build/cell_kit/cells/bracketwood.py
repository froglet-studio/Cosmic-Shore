"""Eight hollow trunks run from the core to the rim, and a stair of shelves winds up each.

The trunks and their shelves are plants (ShelfStair, Tools/Build/fungi_figures.py), one grown on the head of another, so
a whole flight is two crystals high. The world laid here is what was there before the fungus: the flared roots, the
broken crowns, and the fallen boughs between the trunks with their bark peeling open. The core is bare wood under it all,
engraved by beetles: one long gallery each, and the tunnels of her young running out from both sides of it. Spores and leaves fall.
"""
import math

import numpy as np

import detail as D
import world as W
from ground import FLOOR, neighbours

KEY = "bracketwood"
SEED = 6
NAME = "Bracket Wood"
DESCRIPTION = "Eight dead trunks, each with shelves of fungus winding up it like a stair. Spiral up the shelves or drop down the hollow middle past the two lights inside."
ORIGIN = {
    "maker": "living plants: the shelves and the weave they climb grew out from the crystal inside the trunk",
    "today": "Shelf Stair grows each flight at this cell's PlantScale; roots, crowns and boughs are laid by the world",
    "needs": "plants that take root on another plant's old body, so a second flight starts by itself where the first one ended",
}
TRUNKS = [W.unit(np.array([a, b, c], float)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
SCALE = 6.3
FLIGHT = 58.0 * SCALE              # one plant's height
FIRST = FLOOR + 14


def roots(w, d, dom, turn):
    """Buttress roots: ten ridges that leave the trunk's foot, fork and creep out over the core."""
    u, v = W.tangent_pair(d)
    w.part = "root"
    for k in range(10):
        a = turn + k * math.tau / 10
        for m in (-1, 1):
            def path(t, m=m):
                b = a + m * 0.17 * t ** 1.6 + 0.10 * math.sin(4 * t + k)
                o = u * math.cos(b) + v * math.sin(b)
                return W.unit(d * FLOOR + o * (60 + 128 * t)) * (FLOOR + 3 + 58 * (1 - t) ** 3) + np.cross(d, o) * m * 7
            w.rod([path(t) for t in np.linspace(0, 1, 12)], 9, 11, 17, dom if m > 0 else W.BLUE, normal=W.unit, taper=lambda t: 1.3 - 0.85 * t)


def crown(w, d, dom, turn):
    """Where the trunk broke: long splinters standing at different heights round an open mouth."""
    u, v = W.tangent_pair(d)
    top = min(FIRST + 2 * FLIGHT + 6, 1126)          # the tallest splinter still clears the wall
    w.part = "crown"
    for k in range(18):
        a = turn + k * math.tau / 18
        o = u * math.cos(a) + v * math.sin(a)
        L = 10 + 13 * (1 + math.sin(3 * a + turn)) * (1.0 if k % 2 else 0.6)
        w.plate(d * (top + L / 2) + o * 54, W.unit(o - d * 0.1), W.unit(d + o * 0.1), (12, 4, L), dom if k % 3 else W.BLUE)


def bough(w, a, b, dom, k):
    """A fallen bough lying from one root to the next: strips of bark round a hollow, peeling back along the top."""
    side = W.unit(np.cross(a, b))
    span = math.acos(float(np.dot(a, b)))
    w.part = "bough"
    n = 30
    for j in range(n):
        t = 0.24 + 0.52 * j / (n - 1)
        g = span * t
        d = W.unit((a * math.sin(span - g) + b * math.sin(g)) / math.sin(span))
        along = W.unit(np.cross(side, d))
        r = 25 + 5 * math.sin(j * 0.5 + k)
        c = d * (FLOOR + 30 + 16 * math.sin(math.pi * j / (n - 1))) + side * 18 * math.sin(j * 0.21 + k)
        for i in range(9):
            q = i * math.tau / 9 + 0.12 * j
            up = math.cos(q)
            if up > 0.72:                                 # split open along its back
                continue
            o = d * up + side * math.sin(q)
            peel = 6 * max(0.0, up) * (1 + math.sin(j * 0.9 + i))
            w.plate(c + o * (r + peel), o, along, (11, 3, span * 0.52 / n * FLOOR * 0.92), W.BLUE if i == 4 else dom)
        if j % 6 == 3:
            m = 1 if j % 12 == 3 else -1
            w.sow(c + side * m * (r + 5) + d * 4, W.unit(side * m + d * 0.7), W.LEDGE)
        if j % 6 == 0:
            at = W.unit(c + side * (52 if j % 12 else -52))
            w.sow(at * (FLOOR + 2), at, W.BED)


def gallery(w, room, d, go, size, dom):
    """A bark beetle's engraving: the mother's straight tunnel, and her young's, that fan out and widen as they grew."""
    side = np.cross(d, go)
    spot = lambda x, y: W.unit(d * FLOOR + go * x + side * y)
    w.part = "gallery"
    mid = [spot(x, 0) * 433 for x in np.linspace(-size * 0.55, size * 0.55, 8)]
    if all(room.free(p, 8, 16) for p in mid):
        w.rod(mid, 9, 4, size / 5, dom, normal=W.unit)
    for k in range(11):
        x = (k - 5) / 5
        for m in (-1, 1):
            L = size * (0.62 - 0.20 * x * x + 0.07 * math.sin(k * 2.7 + m))
            path = [spot(size * (0.52 * x + 0.52 * x * t * t * 0.8), m * (9 + L * t)) * 432 for t in np.linspace(0, 1, 5)]
            for j in range(4):
                p, q = path[j], path[j + 1]
                if room.free((p + q) / 2, 6, 14):
                    w.plate((p + q) / 2, W.unit(p), q - p, (3.4 + 1.5 * j, 3, np.linalg.norm(q - p) * 0.84), W.BLUE if j < 3 else dom)


def leaf(w, at, up, go, size, dom):
    """A lobed leaf coming down: a stalk, and three blades of two panes that spread from it."""
    side = np.cross(up, go)
    w.part = "leaf"
    w.rod([at - go * size * 0.62, at - go * size * 0.05], 3, 3, size * 0.3, W.BLUE)
    for m in (-1, 0, 1):
        o = W.unit(go + side * m * 1.15 + up * 0.2)
        long = size * (1.0 if m == 0 else 0.8)
        for x, wide in ((0.30, 0.34), (0.74, 0.24)):
            w.plate(at + o * long * x, W.unit(up - o * 0.2), o, (size * wide, 2.6, long * 0.40), dom)


def floor(w, rng):
    room = D.Room(w)
    grain = D.wander(37, 1.1)
    n = 0
    for d in D.scatter(rng, 90, 0.27):
        if room.free(d * 440, 14, 14):
            gallery(w, room, d, grain(d), 78 + 34 * rng.random(), W.TEAMS[n % 3])
            n += 1
    room.see()
    n = 0
    for _ in range(900):
        d = W.unit(rng.normal(size=3))
        size = 26 + 24 * rng.random()
        p = d * rng.uniform(500, 1110)
        if any(np.linalg.norm(p - t * (p @ t)) < 190 and p @ t > 0 for t in TRUNKS):      # the stairs' own air
            continue
        if n < 130 and room.free(p, size + 12):
            up = W.unit(d + 0.8 * rng.normal(size=3))
            leaf(w, p, up, W.tangent_pair(up)[n % 2], size, W.TEAMS[n % 3])
            room.see()
            n += 1

    def spore(at, d, k, i):
        w.part = "spore"
        w.plate(at, W.unit(d + 0.5 * np.cross(d, W.unit(at + 1.0))), d, (6, 3, 9), W.TEAMS[i % 3] if k % 3 == 0 else W.BLUE)
    D.falls(w, room, rng, 90, spore, apart=30.0)


def build(w):
    for i, d in enumerate(TRUNKS):
        roots(w, d, W.TEAMS[i % 3], i * 0.6)
        crown(w, d, W.TEAMS[(i + 1) % 3], i * 1.1)
        w.sow(d * FIRST, d, W.WATER)
        w.sow(d * (FIRST + FLIGHT), d, W.CLIMB)
    for k, (i, j) in enumerate(neighbours(TRUNKS, 3)):
        bough(w, TRUNKS[i], TRUNKS[j], W.TEAMS[k % 3], k)
    floor(w, np.random.default_rng(SEED))


C0 = TRUNKS[7]
U0, V0 = W.tangent_pair(C0)
SHOTS = {
    "whole": {"azimuth": 26, "elevation": 20, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "stair": {"pos": (C0 * 640 + U0 * 330 + V0 * 60).tolist(), "target": (C0 * 830).tolist(), "fov": 74},
    "hollow": {"pos": (C0 * 1050 + U0 * 8).tolist(), "target": (C0 * 600 + U0 * 20).tolist(), "fov": 88},
    "floor": {"pos": [560, 330, 40], "target": [350, 330, 400], "fov": 84},
}
PARTS = {"nucleus": "Henlegs", "membrane": "Toadstools", "cytoplasm": ("Spore", "layers"), "sky": "Woodland"}
FLORA = [
    {"species": "ShelfStair", "element": "Time", "count": 8, "cap": 8, "sites": W.WATER, "scale": SCALE},
    {"species": "ShelfStair", "element": "Space", "count": 8, "cap": 8, "sites": W.CLIMB, "scale": SCALE / 2},
    {"species": "Trumpet", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.9},
    {"species": "Trumpet", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.5},
    {"species": "Morel", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 2.0},
    {"species": "GhostBells", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.1},
    {"species": "LanternCap", "element": "Mass", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Time"), ("Swift", "Space"), ("Rootvole", "Space"), ("Wisp", "Time"), ("Weaver", "Time"))]
HIVES = [("Bee Hive", "Time")]

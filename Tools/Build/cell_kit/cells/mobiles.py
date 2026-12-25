"""Hanging mobiles, truly balanced, over standing sculptures cut from the same sheet.

Each arm hangs from the point where the load on one end and the load on the other pull evenly, so the long ends carry the small leaves,
as they must. Down is toward the core. On the ground stand the ones that do not move: fins meeting in arches, to fly under.
"""
import math

import numpy as np

import land
import wood
import world as W

KEY = "mobiles"
SEED = 359
NAME = "Hanging Balance"
DESCRIPTION = "Eight cascades of painted leaves hang on wires, each arm in balance with all that hangs below it. Spiral up inside one from leaf to leaf, then duck under the arches of the sculptures that stand beneath."
ORIGIN = {
    "maker": "spiders that hang one leaf from another and move each thread until nothing turns",
    "today": "a spider's thread is a wall in a web and carries no weight (ECOSYSTEM 41.3.3)",
    "needs": "a thread with a load on it, and a spider that feels which way it leans",
}
TURN = W.frame([0.34, 0.90, 0.27], [0.86, -0.38, 0.33])
HOOKS = [TURN @ W.unit([x, y, z]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
FEET = [TURN @ np.array(v, float) for v in ([1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1])]
PAINT = [W.TEAMS[k] for k in (0, 1, 2, 0, 1, 2, 1, 2)]           # one colour to a mobile
SIZES = [(205 * 0.865 ** k, 104 * 0.875 ** k) for k in range(9)]  # half length and half width of each leaf, from the top down
SWING = 0.62                                                    # how far each arm has swung on from the one above


def leaf(w, stem, along, up, size, team):
    """One leaf cut from sheet: a point at either end, a pale rim, and its midrib a little lower than its edges."""
    L, B = size
    side = np.cross(up, along)

    def at(u, v):
        half = B * math.sin(math.pi * min(1.0, 0.03 + 0.94 * u)) ** 0.72 * (1.18 - 0.36 * u)
        return stem + along * (2 * L * u) + side * half * v + up * (0.13 * B * v * v + 0.10 * L * math.sin(math.pi * u))
    n = max(7, round(2 * L / 30))
    m = 6 if B > 80 else 5 if B > 60 else 4 if B > 40 else 3
    w.part = "leaf"
    wood.sheet(w, at, np.linspace(0, 1, n + 1), np.linspace(-0.92, 0.92, m + 1), team)
    w.part = "rim"
    for s in (-1, 1):
        edge = [at(u, s) for u in np.linspace(0.0, 1.0, 15)]
        w.rod([p + side * s * 11 + along * 9 * (2 * q / 14 - 1) for q, p in enumerate(edge)], 8, 8, 34, W.BLUE, normal=up)


def hang(w, i):
    """A cascade: every arm carries one leaf on its long end and all the rest on its short one."""
    d = HOOKS[i]
    u, v = W.tangent_pair(d)
    turn = 1.7 * i
    hand = 1 if i % 2 else -1
    load = [a * b for a, b in SIZES]
    hub = d * 965.0                                              # low enough that the longest arm clears the wall
    w.part = "wire"
    w.rod([d * 1150, hub], 6, 6, 34, W.BLUE)
    for k in range(len(SIZES) - 1):
        g = turn + hand * SWING * k
        a = u * math.cos(g) + v * math.sin(g)
        long = 300 * 0.885 ** k
        mine, rest = load[k], sum(load[k + 1:])
        out, back = long * rest / (mine + rest), long * mine / (mine + rest)    # where the two ends pull evenly
        w.part = "arm"
        pts = [hub + a * x - d * 26 * 0.9 ** k * (x / out if x > 0 else -x / back) ** 2 for x in np.linspace(-back, out, 9)]
        w.rod(pts, 9, 9, 40, W.BLUE)
        leaf(w, pts[-1] + a * 4, a, W.unit(d + 0.34 * hand * np.cross(d, a)), SIZES[k], PAINT[i])
        if k == len(SIZES) - 2:
            leaf(w, pts[0] - a * 4, -a, d, SIZES[k + 1], PAINT[i])
            break
        w.part = "wire"
        low = pts[0] - d * 60 * 0.95 ** k
        w.rod([pts[0], low], 5, 5, 24, W.BLUE)
        hub = low
    w.sow(d * 1090 + u * 40, -d, W.BASKET)


def feet():
    return FEET


def stabile(w, i, d):
    """Curved fins that leave the ground apart, lean together and pass one another, cut from one sheet and edged in white."""
    u, v = W.tangent_pair(d)
    fins = 3 + i % 2
    size = (1.45, 1.15)[i // 2 % 2]
    team = PAINT[(i // 2 + 1) % 3]
    for f in range(fins):
        g = 0.8 * i + math.tau * f / fins
        o = u * math.cos(g) + v * math.sin(g)
        q = np.cross(d, o)

        def mid(t):
            return d * (452 + 262 * size * t ** 0.92) + o * size * (150 * (1 - t) ** 1.9 - 40 * t * t + 18) + q * 38 * size * t * t

        def at(t, y):
            go = W.unit(mid(min(1, t + 0.01)) - mid(max(0, t - 0.01)))
            wide = size * (16 + 82 * math.sin(math.pi * min(1, 0.14 + 0.82 * t)) ** 1.3) * (1.0 - 0.52 * t)
            return mid(t) + W.unit(np.cross(q, go)) * wide * y / 2
        w.part = "fin"
        wood.sheet(w, at, np.linspace(0, 1, round(11 * size) + 1), np.linspace(-0.88, 0.88, 5), team)
        w.part = "edge"
        for s in (-1, 1):
            w.rod([at(t, s) + (at(t, s) - mid(t)) * 11 / np.linalg.norm(at(t, s) - mid(t)) for t in np.linspace(0, 0.97, 17)], 10, 10, 36, W.BLUE, normal=q)
        w.sow(d * 455 + o * size * 200, d, (W.BED, W.LEDGE, W.CLIMB)[f % 3])


def ground(w, spots):
    """Painted ground: rings of flat colour round each standing piece, running together between them."""
    V, _F = land.ball()
    A = np.clip(V @ np.array(spots).T, -1, 1)
    field = -np.log(np.exp(-np.arccos(A) * 7.0).sum(1)) / 7.0    # a soft nearest, so rings join like water
    w.part = "paint"
    for j in range(9):
        for run in land.lines(field, 0.05 + 0.062 * j):
            if land.span(run) < 0.12:
                continue
            C, G, L = land.even(run, max(3, round(land.span(run) * 445 / 46)))
            for k, (c, g, l) in enumerate(zip(C, G, L)):
                w.plate(c * 445, c, g, (25, 5, l * 445 * 0.94), PAINT[(int(np.argmax(np.array(spots) @ c)) // 2 + 1) % 3] if j % 3 else W.BLUE)
                if (k * 3 + j) % 29 == 0:
                    w.sow(c * 453, c, W.WATER)


def build(w):
    spots = feet()
    for i in range(len(HOOKS)):
        hang(w, i)
    for i, d in enumerate(spots):
        stabile(w, i, d)
    ground(w, spots)


def by(d, x, y, r, tx, ty, tr, fov=84):
    u, v = W.tangent_pair(d)
    return {"pos": (d * r + u * x + v * y).tolist(), "target": (d * tr + u * tx + v * ty).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "mobile": by(HOOKS[4], 430, 250, 800, 0, 0, 900, 82),
    "leaves": by(HOOKS[6], 60, 90, 610, 0, 0, 1000, 92),
    "stabile": by(feet()[2], 230, 210, 520, 0, 0, 620, 88),
    "under": by(HOOKS[0], 70, 40, 480, 0, 0, 1000, 96),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Veins", "cytoplasm": ("Petal", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "RockJasmine", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.8},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Swift", "Charge", 4), ("Dragonfly", "Space", 5), ("Beetle", "Mass", 4), ("Copepod", "Space", 3))]
HIVES = []

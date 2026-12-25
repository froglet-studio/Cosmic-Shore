"""Hanging mobiles, truly balanced, over standing sculptures cut from the same sheet.

Each arm hangs from the point where the load on one end and the load on the other pull evenly, so the long ends carry the small leaves,
as they must. Down is toward the core. On the ground stand the ones that do not move: fins meeting in arches, to fly under.
"""
import math

import numpy as np

import land
import world as W

KEY = "mobiles"
SEED = 359
NAME = "Hanging Balance"
DESCRIPTION = "Great painted leaves hang on wires, every arm in balance with the one below it. Slip between the leaves, and under the arches of the sculptures that stand beneath them."
ORIGIN = {
    "maker": "spiders that hang one leaf from another and move each thread until nothing turns",
    "today": "a spider's thread is a wall in a web and carries no weight (ECOSYSTEM 41.3.3)",
    "needs": "a thread with a load on it, and a spider that feels which way it leans",
}
HOOKS = W.fibonacci(12)
#        half length, half width of each leaf, from the lowest arm up
LEAVES = [((104, 62), (84, 50)), ((120, 72),), ((136, 82),), ((156, 96),)]


def leaf(w, c, along, up, size, team):
    """One flat leaf: whole across its middle, drawn to a point at both ends, lying almost level."""
    L, B = size
    side = np.cross(up, along)
    w.part = "leaf"
    n = max(7, round(2 * L / 26))
    for k in range(n):
        x0, x1 = -L + 2 * L * k / n, -L + 2 * L * (k + 1) / n
        x = (x0 + x1) / 2
        half = B * (1 - abs(x / L) ** 2.1) ** 0.8 * (1.0 + 0.22 * x / L)
        cup = 7 * (x / L) ** 2
        m = 4 if half > 66 else 3 if half > 44 else 2 if half > 22 else 1
        for j in range(m):
            y = (j - (m - 1) / 2) * 2 * half / m
            w.plate(c + along * x + side * y + up * cup, W.unit(up - along * 0.16 * x / L), along, (2 * half / m * 0.96, 6, (x1 - x0) * 0.97), team)


def hang(w, i):
    d = HOOKS[i]
    u, v = W.tangent_pair(d)
    rng = np.random.default_rng(SEED + i)
    turn = rng.uniform(0, math.tau)
    tall = len(LEAVES)
    # weights from the bottom, so each arm can be cut where it balances
    area = [[a * b for a, b in row] for row in LEAVES]
    below = [0.0] * tall
    for k in range(1, tall):
        below[k] = below[k - 1] + sum(area[k - 1])
    top = 1105.0
    at = d * top
    drop = 56.0
    paint = [W.TEAMS[(i + k) % 3] for k in range(tall)]
    w.part = "wire"
    w.rod([d * 1146, d * (top - drop)], 4, 4, 50, W.BLUE)
    hub = d * (top - drop)
    for k in range(tall - 1, -1, -1):
        g = turn + (tall - 1 - k) * 2.05                         # each arm has swung on from the one above
        a = u * math.cos(g) + v * math.sin(g)
        long = 235 + 26 * k                                      # the whole arm
        mine = area[k][0]
        other = below[k] if k else area[0][1]
        out = long * other / (mine + other)                      # to the leaf
        back = long - out
        out, back = max(out, 74.0 + LEAVES[k][0][0] * 0.15), max(back, 34.0)
        bow = 15
        w.part = "arm"
        pts = [hub + a * x - d * bow * (x / out if x > 0 else -x / back) ** 2 for x in np.linspace(-back, out, 7)]
        w.rod(pts, 9, 9, 48, W.BLUE)
        leaf(w, pts[-1] + a * LEAVES[k][0][0] * 0.92 - d * 5, a, W.unit(d + 0.18 * np.cross(d, a) * (1 if k % 2 else -1)), LEAVES[k][0], paint[k])
        if k == 0:
            leaf(w, pts[0] - a * LEAVES[0][1][0] * 0.92 - d * 5, -a, d, LEAVES[0][1], W.TEAMS[(i + 2) % 3])
        else:
            w.part = "wire"
            low = pts[0] - d * (62 + 8 * k)
            w.rod([pts[0], low], 4, 4, 40, W.BLUE)
            hub = low
    w.sow(d * 1090 + u * 40, -d, W.BASKET)


def feet():
    """Where the standing ones go: the gaps under the hanging ones."""
    V = W.fibonacci(400)
    out = []
    near = (V @ HOOKS.T).max(1)
    while len(out) < 9:
        k = int(np.argmin(near))
        out.append(V[k])
        near = np.maximum(near, V @ V[k])
    return out


def stabile(w, i, d):
    """Four fins that leave the ground apart, lean together, and go on past each other to a point."""
    u, v = W.tangent_pair(d)
    base = 0.8 * i
    fins = 3 + i % 2
    size = (1.35, 1.05, 1.6)[i % 3]
    w.part = "fin"
    team = W.TEAMS[i % 3]
    for f in range(fins):
        g = base + math.tau * f / fins
        o = u * math.cos(g) + v * math.sin(g)
        q = np.cross(d, o)
        n = 12
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            t = (t0 + t1) / 2

            def mid(t):
                return d * (452 + 262 * size * t ** 0.92) + o * size * (128 * (1 - t) ** 1.9 - 34 * t ** 2 + 16)
            p0, p1 = mid(t0), mid(t1)
            run = p1 - p0
            wide = size * (20 + 74 * math.sin(math.pi * min(1, 0.16 + 0.80 * t)) ** 1.4) * (1.0 - 0.55 * t)
            out = np.cross(q, run)
            m = 3 if wide > 84 else 2 if wide > 44 else 1
            for j in range(m):
                y = (j - (m - 1) / 2) * wide / m
                w.plate((p0 + p1) / 2 + W.unit(out) * y, q, run, (wide / m * 0.97, 8, np.linalg.norm(run) * 0.98), team if (f + i) % fins else W.TEAMS[(i + 1) % 3])
        w.sow(d * 455 + o * size * 178, d, (W.BED, W.LEDGE, W.CLIMB)[f % 3])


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
                w.plate(c * 445, c, g, (25, 5, l * 445 * 0.94), (W.TEAMS[1], W.TEAMS[1], W.BLUE, W.TEAMS[0], W.TEAMS[0], W.BLUE, W.TEAMS[2], W.TEAMS[2], W.BLUE)[j])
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
    "mobile": by(HOOKS[4], 420, 120, 760, 0, 0, 860),
    "leaves": by(HOOKS[6], 90, 150, 700, -40, -40, 1000, 92),
    "stabile": by(feet()[2], 230, 210, 520, 0, 0, 620, 88),
    "under": by(feet()[0], 20, 10, 500, 260, 160, 760, 98),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Veins", "cytoplasm": ("Petal", "streams"), "sky": "Nursery"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.6},
    {"species": "RockJasmine", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.8},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Swift", "Charge", 4), ("Dragonfly", "Space", 5), ("Beetle", "Mass", 4), ("Copepod", "Space", 3))]
HIVES = []

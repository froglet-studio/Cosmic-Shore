"""A jigsaw of the whole sky, round the core, a third of it still to do, and the pieces for the gaps floating outside it.

The picture was drawn first and cut up after, so a loose piece carries the bit of the picture that is missing where it belongs. Every seam is
a tab on one side and a hole of the same shape on the other.
"""
import math

import numpy as np

import land
import world as W

KEY = "jigsaw"
SEED = 661
NAME = "Last Piece"
DESCRIPTION = "Somebody is making a jigsaw the size of the sky and has left the hardest part till last. Dive through a gap with a knob on each side, and find the piece that fits it."
ORIGIN = {
    "maker": "workers that each lay one tile and can tell by its edge where it goes",
    "today": "builders lay prisms in a pattern but never sort ready made parts (ECOSYSTEM 41.3)",
    "needs": "parts with an edge that only one place fits",
}
SHELL = 690.0
P, C = 4, 8                                                    # pieces along the edge of a cube's face, and tiles along a piece
G = W.frame([0.3, 0.75, 0.55], [0.8, -0.5, 0.2])


def on(face, a, b):
    """A direction from a place on one of the cube's six faces, a and b from -1 to 1, spread so that tiles come out nearly equal."""
    x, y = math.tan(a * math.pi / 4), math.tan(b * math.pi / 4)
    v = [(1, x, y), (-1, -x, y), (-x, 1, y), (x, -1, y), (x, y, 1), (x, -y, -1)][face]
    return G @ W.unit(np.array(v, float))


def picture(d):
    """What the puzzle shows: a sun low over hills, with its light going up in rays."""
    x, y, z = G.T @ d
    sun = math.acos(np.clip(np.array([0.70, 0.60, 0.39]) @ W.unit(np.array([x, y, z])), -1, 1))
    hill = -0.12 + 0.20 * math.sin(3 * math.atan2(y, x) + 0.6) + 0.07 * math.sin(7 * math.atan2(y, x))
    if z < hill - 0.42:
        return W.BLUE                                            # water
    if z < hill:
        return W.TEAMS[0]                                        # hills
    if sun < 0.42:
        return W.TEAMS[2]
    s = W.unit(np.array([0.70, 0.60, 0.39]))
    u, v = W.tangent_pair(s)
    ray = math.atan2(np.array([x, y, z]) @ v, np.array([x, y, z]) @ u)
    return W.TEAMS[1] if math.sin(8 * ray) > -0.25 or sun < 0.52 else W.TEAMS[2]


def pieces():
    """{(face, i, j): [(tile i, tile j)]}, tabs and holes and all."""
    rng = np.random.default_rng(SEED)
    out = {}
    for face in range(6):
        own = {(a, b): (a // C, b // C) for a in range(P * C) for b in range(P * C)}
        for i in range(P):
            for j in range(P):
                for di, dj in ((1, 0), (0, 1)):
                    if i + di >= P or j + dj >= P:
                        continue
                    way = 1 if rng.random() < 0.5 else -1        # which of the two has the tab
                    edge = (i + di) * C if di else (j + dj) * C
                    mid = (j if di else i) * C + C // 2 + int(rng.integers(-1, 2))
                    for deep, half in ((0, 1), (1, 2)):          # a neck, then a wider head
                        at = edge + deep if way > 0 else edge - 1 - deep
                        for s in range(mid - half, mid + half):
                            own[(at, s) if di else (s, at)] = (i, j) if way > 0 else (i + di, j + dj)
        for cell, (i, j) in own.items():
            out.setdefault((face, i, j), []).append(cell)
    return out


def tiles(face, cells):
    """[(place on the shell, along, width, length, colour)] for a piece: square tiles, drawn back from its seams."""
    has = set(cells)
    n = P * C
    f = lambda q: 2 * q / n - 1
    side = lambda c: 0.025 if c in has else 0.21
    out = []
    for a, b in cells:
        lo_a, hi_a = a + side((a - 1, b)), a + 1 - side((a + 1, b))
        lo_b, hi_b = b + side((a, b - 1)), b + 1 - side((a, b + 1))
        ca, cb = f((lo_a + hi_a) / 2), f((lo_b + hi_b) / 2)
        d = on(face, ca, cb)
        p, q = (on(face, f(hi_a), cb) - on(face, f(lo_a), cb)) * SHELL, (on(face, ca, f(hi_b)) - on(face, ca, f(lo_b))) * SHELL
        out.append((d * SHELL, p, abs(q @ W.unit(np.cross(d, p))), np.linalg.norm(p) * 0.99, picture(d)))
    return out


def build(w):
    rng = np.random.default_rng(SEED + 1)
    P_ = pieces()
    keys = sorted(P_)
    gaps = [W.unit(G @ np.array(v, float)) for v in ((1, -0.5, 0.35), (-0.9, 0.25, -0.5), (-0.2, -0.75, -0.9), (-0.3, 0.8, 0.75))]
    loose = []
    for k, key in enumerate(keys):
        T = tiles(key[0], P_[key])
        mid = W.unit(sum(t[0] for t in T))
        if min(math.acos(np.clip(mid @ g, -1, 1)) for g in gaps) < 0.50 or rng.random() < 0.05:
            loose.append((mid, T))
            continue
        w.part = "puzzle"
        for c, along, wide, long, team in T:
            w.plate(c, c, along, (wide, 14, long), team)
        if k % 3 == 0:
            w.sow(mid * (SHELL + 9), mid, (W.LEDGE, W.CLIMB, W.BASKET)[k // 3 % 3])
        if k % 5 == 0:
            w.sow(mid * (SHELL - 9), -mid, W.WATER)
    done = []
    for n, (mid, T) in enumerate(loose):                         # float the rest outside, tumbled, or drop them on the table
        w.part = "loose"
        inside = n % 5 == 4
        for _ in range(400):
            d = W.unit(mid + 0.75 * rng.normal(size=3))
            r = 520 if inside else rng.uniform(905, 1010)
            if all(np.linalg.norm(d * r - q) > 300 for q in done):
                break
        else:
            continue
        done.append(d * r)
        F0 = W.frame(W.tangent_pair(mid)[0], mid)
        up = d if inside else W.unit(d + 0.75 * rng.normal(size=3))
        F1 = W.frame(W.unit(np.cross(up, rng.normal(size=3))), up)
        turn = F1 @ F0.T
        for c, along, wide, long, team in T:
            p = d * r + turn @ (c - mid * SHELL)
            w.plate(p, turn @ W.unit(c), turn @ along, (wide, 14, long), team)
        if not inside:
            w.sow(d * r + up * 12, up, W.LEDGE)
    table(w)


def table(w):
    """The table it is all being done on: long boards, each with its own few knots."""
    w.part = "table"
    H = W.frame([0.1, 0.2, 0.97], [1, 0, 0])
    rows = 23
    for j in range(rows):
        b = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 446 * math.sin(b) / 82))
        for i in range(m):
            a = math.tau * (i + 0.37 * (j % 3)) / m
            d = H @ np.array([math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)])
            w.plate(d * 440, d, np.cross(H[:, 2], d), (54, 6, math.tau * 440 * math.sin(b) / m * 0.95), W.TEAMS[j // 2 % 3] if (3 * i + 5 * j) % 7 == 0 else W.BLUE)
            if (3 * i + 7 * j) % 17 == 0:
                w.sow(d * 446, d, W.BED)


def eye(v, r, v2, r2, fov=86):
    a, b = W.unit(G @ np.array(v, float)), W.unit(G @ np.array(v2, float))
    return {"pos": (a * r).tolist(), "target": (b * r2).tolist(), "fov": fov, "up": a.tolist()}


SHOTS = {
    "whole": {"azimuth": 125, "elevation": 20, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "sun": eye((0.9, 0.55, 0.85), 1140, (0.70, 0.60, 0.39), 690, 92),
    "gap": eye((1, -0.75, 0.6), 1080, (1, -0.45, 0.3), 600, 88),
    "inside": eye((-0.6, 0.1, -0.9), 575, (-0.9, 0.35, -0.3), 700, 98),
    "loose": eye((-0.3, 0.45, 1.0), 1090, (-0.35, 0.9, 0.6), 860, 90),
}
PARTS = {"nucleus": "Bud", "membrane": "Spillikins", "cytoplasm": ("Lastpiece", "layers"), "sky": "Smoke"}
FLORA = [
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Swallow", "Time", 5), ("Hare", "Space", 4), ("Firefly", "Charge", 5), ("Crane", "Space", 3), ("Ram", "Mass", 3))]
HIVES = []

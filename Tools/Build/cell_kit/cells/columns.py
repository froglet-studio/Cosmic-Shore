"""A sea cave between two forests of six-sided columns: one stands on the core, one hangs from the rim, and where the
tallest of each meet they make the pillars of the halls.

The columns stand on the middles of a Goldberg tiling, so every one is a hexagon but twelve. Only what shows is laid:
the cap of each column, and each face down to where the neighbour's cap covers it, cracked across as basalt is.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "columns"
SEED = 23
NAME = "Columns"
DESCRIPTION = "Six-sided columns stand on the core and hang from the rim, with a low cave between them. Skim the caps like steps, bank round the pillars, and climb the wells where the ceiling stops short."
ORIGIN = {
    "maker": "a living plant that grows as a cushion: each column is one shoot, six-sided because its neighbours press on it, and a column stops when it runs out of growth",
    "today": "Llareta and MossCampion grow packed shoots from one crystal, but round ones that do not press on each other; this ground is laid by the world",
    "needs": "shoots that share the space between them, so that a crowded cushion grows as columns with flat sides",
}
FLOOR, ROOF = 432.0, 1150.0


def tiles(freq):
    """The middles of a Goldberg tiling with 10 * freq^2 + 2 tiles, and each tile's ring of neighbours."""
    g = (1 + 5 ** 0.5) / 2
    V = [W.unit(np.array(v, float)) for v in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    P = {}
    for a, b, c in F:
        for i in range(freq + 1):
            for j in range(freq + 1 - i):
                p = W.unit(V[a] * i + V[b] * j + V[c] * (freq - i - j))
                P[tuple(np.round(p, 5))] = p
    P = np.array(list(P.values()))
    dots = P @ P.T
    ring = []
    for i in range(len(P)):
        near = np.argsort(-dots[i])[1:7]
        five = dots[i, near[5]] < 1 - 1.45 * (1 - dots[i, near[4]])
        near = near[:5] if five else near
        u, v = W.tangent_pair(P[i])
        ring.append(near[np.argsort(np.arctan2(P[near] @ v, P[near] @ u))])
    return P, ring


HALLS = W.fibonacci(9)                                        # where the cave opens widest
PILLARS = [W.unit(HALLS[i] + HALLS[j]) for i in range(9) for j in range(i + 1, 9) if HALLS[i] @ HALLS[j] > 0.25]


def swell(d):
    """1 in the middle of a hall, falling to nought between halls."""
    return float(np.exp(-((1 - (HALLS @ d).max()) / 0.075) ** 1.0))


def noise(d, k, s):
    return math.sin(d @ np.array([3.1, 1.7, -2.2]) * k + s) + math.sin(d @ np.array([-1.3, 2.9, 2.4]) * k + 2 * s)


def pillar(d):
    return max(0.0, 1 - math.acos(min(1, max(p @ d for p in PILLARS))) / 0.24)


def forest(w, P, ring, h, up, dom, back):
    """Columns whose shown ends are at radius h[i] (None: no column). `back` is where a column with no neighbour ends."""
    sign = 1 if up else -1
    for i, d in enumerate(P):
        if h[i] is None:
            continue
        n, r, out, colour = ring[i], h[i], d * sign, dom(d)
        tip = [W.unit(d + P[n[k]] + P[n[(k + 1) % len(n)]]) for k in range(len(n))]
        faces, reach, wide, mid = [], [], [], []               # each side: which way it looks, how far out, how wide, its middle
        for k in range(len(n)):
            a, b = tip[k - 1] / (tip[k - 1] @ d), tip[k] / (tip[k] @ d)
            f = W.unit(np.cross(b - a, d))
            f = f * np.sign(f @ a)
            faces.append(f)
            reach.append(float(f @ a) * 0.965)
            wide.append(float(np.linalg.norm(b - a)))
            mid.append(np.cross(d, f) * float(np.cross(d, f) @ (a + b) / 2) * 0.965)
        inner = min(reach)
        meet = [h[j] is not None and abs(h[j] - r) < 1e-6 for j in n]
        for k, j in enumerate(n):
            end = back if h[j] is None else h[j]
            drop = (r - end) * sign
            if drop < 16:
                continue
            cells = max(1, int(round(drop / 88)))
            w.part = "side"
            for c in range(cells):
                at = r - sign * (drop * (c + 0.5) / cells + 6)
                w.plate(d * at + faces[k] * (reach[k] * at - 4) + mid[k] * at, faces[k], d, (wide[k] * at * 0.86 - 6, 6, drop / cells * 0.88), colour)
        if all(meet) and h[i] in (PEAK,):
            continue
        w.part = "rim"                                         # the pale hexagon that ends each column
        band = inner * r * 0.20
        for k, f in enumerate(faces):
            w.plate(d * r + f * (reach[k] * r - band / 2 - 1) + mid[k] * r * 0.8, out, np.cross(d, f), (band, 9, wide[k] * r * 0.78 - 3), W.BLUE)
        w.part = "cap"
        w.plate(d * r - out * 3, out, np.cross(d, faces[0]), (inner * r * 1.16, 7, inner * r * 1.16), colour)


PEAK = 775.0                                                  # where a pillar's two halves meet


def build(w):
    P, ring = tiles(7)
    step = w.rng.uniform(-1, 1, (2, len(P)))                  # each column stops where it stopped
    floor, roof = [], []
    for i, d in enumerate(P):
        p = pillar(d)
        lo = FLOOR + 62 + 20 * noise(d, 1.6, 0.4) + 30 * step[0, i] + 430 * p ** 1.2
        hi = ROOF - 96 - 60 * (1 - swell(d)) - 20 * noise(d, 1.4, 2.0) + 40 * step[1, i] - 420 * p ** 1.2
        if lo > hi - 40:
            lo = hi = PEAK
        floor.append(max(FLOOR + 6, lo))
        well = float((HALLS @ d).max()) + 0.012 * step[1, i]
        roof.append(None if well > math.cos(0.36) else min(ROOF - 30, hi))
    third = lambda d, s: W.TEAMS[int(math.floor((math.atan2(d[2], d[0]) / math.tau + 0.42 * d[1] + s + 0.03 * math.sin(9 * d[1])) * 6)) % 3]
    forest(w, P, ring, floor, True, lambda d: third(d, 0.0), FLOOR)
    forest(w, P, ring, roof, False, lambda d: third(d, 1 / 6), ROOF)
    open_floor = [i for i in w.rng.permutation(len(P)) if floor[i] < 560]
    for k, i in enumerate(open_floor[:130]):
        w.sow(P[i] * (floor[i] + 6), P[i], (W.BED, W.LEDGE, W.BED, W.CLIMB)[k % 4])
    hang = [i for i in w.rng.permutation(len(P)) if roof[i] and roof[i] > 900]
    for k, i in enumerate(hang[:80]):
        w.sow(P[i] * (roof[i] - 6), -P[i], (W.WATER, W.WATER, W.BASKET)[k % 3])


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "cave": {"pos": (PILLARS[0] * 700 + W.tangent_pair(PILLARS[0])[0] * 420).tolist(), "target": (PILLARS[0] * 760).tolist(), "fov": 84},
    "hall": {"pos": (HALLS[4] * 760).tolist(), "target": (PILLARS[3] * 700).tolist(), "fov": 86},
    "steps": {"pos": (HALLS[2] * 560).tolist(), "target": (W.unit(HALLS[2] + 0.8 * W.tangent_pair(HALLS[2])[1]) * 560).tolist(), "fov": 84},
}
PARTS = {"nucleus": "Stonecircle", "cytoplasm": ("Copepod", "layers"), "sky": "Straightthrough"}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.89},
    {"species": "Coral", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.89},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.59},
    {"species": "TubeWorm", "element": "Time", "count": 8, "cap": 10, "sites": W.CLIMB, "scale": 2.17},
    {"species": "GlowThreads", "element": "Time", "count": 12, "cap": 14, "sites": W.WATER, "scale": 2.03},
    {"species": "BeardLichen", "element": "Space", "count": 8, "cap": 12, "sites": W.WATER, "scale": 1.16},
    {"species": "CaveFlower", "element": "Time", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 1.95},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Clawfish", "Time"), ("Brittlestar", "Mass"), ("Ray", "Time"), ("Tern", "Space"), ("Copepod", "Time"), ("Diadem", "Charge"), ("Octopus", "Time"))]
HIVES = []

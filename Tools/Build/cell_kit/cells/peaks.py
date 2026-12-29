"""A mountain range drawn the way a map draws one: every line joins places of one height, and the mountains are only the lines.

Lines crowd where the ground is steep and spread where it is gentle, so the shape reads though nothing is filled in, and a pilot can
fly into a mountain as into a cage of rings. Short strokes run down the slopes that face away from the light, rivers run
down the valleys to lakes, and a beacon stands on every summit.
"""
import math

import numpy as np

import detail
import land
import world as W

KEY = "peaks"
SEED = 157
NAME = "Contour Peaks"
DESCRIPTION = "A mountain range drawn as a map draws it, in rings of equal height. Follow a river up its valley, cross a pass, then dive in at a summit and out through the side of the mountain."
ORIGIN = {
    "maker": "a tide of loose prisms that sank a step at a time, and left a line round every slope each time it paused",
    "today": "a cell's mass has no level and nothing in it sinks (ECOSYSTEM 41.3.3)",
    "needs": "loose mass that settles at one height all over the cell, and a cell that lets that height fall in steps",
}
LOW, HIGH, STEP = 446.0, 1130.0, 36.0
SUN = W.unit([0.5, 0.75, 0.45])
#         towards          top   breadth  team
SUMMITS = [(W.unit(np.array(d, float)), h, b) for d, h, b in (
    ((0.1, 1, 0.15), 660, 0.42), ((1, 0.35, 0.2), 600, 0.38), ((-0.2, 0.3, 1), 640, 0.40), ((-1, 0.3, 0.1), 570, 0.36), ((0.3, 0.2, -1), 620, 0.40),
    ((0.2, -1, -0.1), 650, 0.42), ((0.75, -0.55, 0.65), 470, 0.31), ((-0.75, -0.55, 0.6), 520, 0.33), ((-0.6, -0.45, -0.8), 500, 0.33),
    ((0.95, -0.35, -0.6), 420, 0.28), ((0.7, 0.75, -0.55), 400, 0.27), ((-0.65, 0.8, -0.6), 440, 0.28), ((0.65, 0.65, 0.85), 330, 0.25), ((-0.75, 0.7, 0.75), 360, 0.26))]
RANGES = ((0, 10), (10, 1), (10, 4), (0, 11), (11, 3), (11, 4), (0, 13), (13, 2), (1, 12), (12, 2), (1, 6), (6, 5), (5, 7), (7, 3), (5, 8), (8, 4), (1, 9), (9, 5))
TOPS = np.array([s[0] for s in SUMMITS])
crag = land.noise(SEED, 7.0)
fine = land.noise(SEED + 1, 17.0)


def height(D):
    """How high the ground stands over the lowest line, at directions D."""
    D = np.atleast_2d(D)
    ang = np.arccos(np.clip(D @ TOPS.T, -1, 1))
    for i, d in enumerate(TOPS):                                         # spurs: arms that run out from a summit and bend as they go
        u, v = W.tangent_pair(d)
        a = np.arctan2(D @ v, D @ u) + 1.6 * ang[:, i] * (-1) ** i
        n = 3 + i % 3
        arm = -np.cos(n * (a + i)) + 0.35 * np.sin(2 * a + i)
        ang[:, i] *= 1 + 0.27 * arm * np.minimum(1, ang[:, i] / 0.12)
    ang = ang * (1 + 0.10 * crag(D)[:, None] + 0.02 * fine(D)[:, None])
    cone = np.stack([h * np.maximum(0, 1 - ang[:, i] / (1.30 * b)) ** 1.35 for i, (_d, h, b) in enumerate(SUMMITS)], 1)
    h = (cone ** 2.4).sum(1) ** (1 / 2.4)
    for i, j in RANGES:                                                  # a ridge from summit to summit, with a pass in it
        a, b = TOPS[i], TOPS[j]
        n = W.unit(np.cross(a, b))
        t = np.arctan2(D @ np.cross(n, a), D @ a) / math.acos(np.clip(a @ b, -1, 1))
        off = np.abs(np.arcsin(np.clip(D @ n, -1, 1))) * (1 + 0.2 * fine(D))
        saddle = 0.34 * min(SUMMITS[i][1], SUMMITS[j][1])
        h = np.maximum(h, np.where((t > 0) & (t < 1), saddle * (1 + 0.25 * crag(D)) * np.maximum(0, 1 - off / 0.13), 0))
    return h


def slope(d, e=0.012):
    u, v = W.tangent_pair(d)
    q = height(np.array([W.unit(d + u * e), W.unit(d - u * e), W.unit(d + v * e), W.unit(d - v * e)]))
    return (u * (q[0] - q[1]) + v * (q[2] - q[3])) / (2 * e)


def nearest(d):
    return int((TOPS @ d).argmax())


def contours(w):
    V, _F = land.ball(6)
    H = height(V)
    level, k = 14.0, 0
    while level < 640:
        r = LOW + level
        w.part = "contour"
        for run in land.lines(H, level):
            long = land.span(run) * r
            if long < 60:
                continue
            n = max(5, round(long / (36 if k % 5 else 40)))
            C, G, L = land.even(run, n)
            heavy = k % 5 == 0                                          # every fifth line is drawn heavier, as on a map
            for c, g, l in zip(C, G, L):
                room = 0.80 * STEP * r / max(np.linalg.norm(slope(c)), 1e-9)     # the way out to the next line
                top = nearest(c)
                own = W.TEAMS[top % 3]
                dom = W.BLUE if heavy else own                   # a mountain has one colour, its heavy lines are pale
                if level > 0.80 * SUMMITS[top][1]:                       # snow
                    dom = W.BLUE if k % 2 else own
                w.plate(c * r, c, g, (max(6, min(room, 30 if heavy else 18)), (10 if heavy else 6), l * r * 0.86), dom)
        level += STEP
        k += 1


def shade(w):
    """Strokes down the slopes that lie in shadow."""
    w.part = "stroke"
    for i, d in enumerate(W.fibonacci(2600)):
        h = float(height(d)[0])
        if h < 30:
            continue
        s = slope(d)
        steep = np.linalg.norm(s)
        out = -s / max(steep, 1e-9)
        if steep < 500 or out @ SUN > -0.18:
            continue
        j = round((h - 14) / STEP - 0.5)
        mid = 14 + (j + 0.5) * STEP
        d2 = W.unit(d + out * (h - mid) / steep)
        run = STEP * (LOW + mid) / steep
        go = W.unit(d2 * STEP - out * run)
        top = nearest(d)
        w.plate(d2 * (LOW + mid), np.cross(go, np.cross(d2, out)), go, (8, 4, 0.62 * math.hypot(STEP, run)), W.TEAMS[top % 3] if i % 4 else W.BLUE)


def rivers(w):
    """Water from every pass down to the lowest ground, each river three threads wide where it is widest."""
    w.part = "river"
    ends = []
    for k, d in enumerate(detail.scatter(np.random.default_rng(SEED + 9), 60, 0.24, lambda d: 40 < float(height(d)[0]) < 190)):
        path, p, was = [d], d, None
        for _ in range(70):
            g = -slope(p, 0.04)
            g = W.unit(g + (0 if was is None else was * 1.1 * np.linalg.norm(g)))
            q = W.unit(p + g * 0.018)
            if float(height(q)[0]) < 3 or any(q @ e > math.cos(0.045) for e in ends):
                break
            p, was = q, g
            path.append(p)
        if len(path) < 5:
            continue
        ends += path[::3]
        own = W.TEAMS[k % 3]
        w.rod([c * (LOW + float(height(c)[0]) + 13) for c in path], 17, 6, 30, lambda j, n: W.BLUE if j % 3 else own, normal=lambda c: c, taper=lambda t: 0.5 + 0.7 * t)


def lakes(w):
    """The lowest ground is water: still lines that follow the shore inward."""
    V, _F = land.ball(6)
    far = np.zeros(len(V))
    H = height(V)
    dry = V[H > 6]
    from scipy.spatial import cKDTree
    far, _i = cKDTree(dry).query(V)
    w.part = "lake"
    for j, at in enumerate((0.055, 0.115, 0.175, 0.235)):
        for i, run in enumerate(land.lines(far, at)):
            if land.span(run) < 0.2:
                continue
            C, G, L = land.even(run, max(4, round(land.span(run) * LOW / 40)))
            for m, (c, g, l) in enumerate(zip(C, G, L)):
                if (m + j) % 7 == 6:
                    continue
                w.plate(c * (LOW - 2), c, g, (13, 4, l * LOW * 0.78), W.BLUE if j % 2 == 0 else W.TEAMS[i % 3])
            if j == 1:
                w.sow(C[0] * (LOW + 8), C[0], W.BASKET)


def beacons(w):
    """On each summit a cairn, a mast and a ring of light; and lines of flags from one summit to the next."""
    for k, (d, h, _b) in enumerate(SUMMITS):
        r = LOW + min(618, float(height(d)[0]))
        own = W.TEAMS[k % 3]
        u, v = W.tangent_pair(d)
        w.part = "beacon"
        w.rod([d * x for x in (r + 8, r + 92)], 9, 9, 21, lambda j, n: W.BLUE if j % 2 else own, normal=u)
        for i in range(8):
            a = math.tau * i / 8
            g = u * math.cos(a) + v * math.sin(a)
            w.plate(d * (r + 66) + g * 34, d, g, (8, 5, 30), own if i % 2 else W.BLUE)
    w.part = "flags"
    for i, (p, q) in enumerate(RANGES):
        if i % 2:
            continue
        a, b = (TOPS[x] * (LOW + min(600, float(height(TOPS[x])[0])) + 88) for x in (p, q))
        for j in range(1, 20):
            t = j / 20
            c = a * (1 - t) + b * t
            c = W.unit(c) * (np.linalg.norm(a) * (1 - t) + np.linalg.norm(b) * t - 260 * t * (1 - t))
            go = W.unit(b - a)
            w.plate(c - W.unit(c) * 9, np.cross(go, c), W.unit(c), (17, 4, 26), W.BLUE if j % 4 == 0 else W.TEAMS[j % 3])


def build(w):
    beacons(w)
    rivers(w)
    contours(w)
    shade(w)
    lakes(w)
    for i, d in enumerate(detail.scatter(np.random.default_rng(SEED + 3), 90, 0.22, lambda d: 40 < float(height(d)[0]) < 330)):
        s = slope(d)
        up = W.unit(d * 900 - s)
        w.sow(d * (LOW + float(height(d)[0])) + up * 12, up, (W.BED, W.LEDGE, W.CLIMB)[i % 3])


def view(d, h, d2, h2, fov=78):
    d, d2 = W.unit(d), W.unit(d2)
    over = lambda x, y: x * (LOW + float(height(x)[0]) + y)
    return {"pos": over(d, h).tolist(), "target": over(d2, h2).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 215, "elevation": 22, "radius": 980, "distance": 0.92, "centreOrigin": True, "fov": 48},
    "range": view([0.75, 0.1, 0.75], 420, [0.2, 0.75, 0.55], 20, 74),
    "inside": {"pos": (TOPS[0] * 700).tolist(), "target": (W.unit([0.3, 1, 0.3]) * 470).tolist(), "fov": 96, "up": TOPS[0].tolist()},
    "valley": view([-0.75, -0.05, 0.62], 150, [-0.3, 0.05, 0.95], 120, 84),
    "pass": view([0.55, 0.05, 0.75], 170, [0.9, 0.45, 0.35], 150, 84),
}
PARTS = {"nucleus": "Mountaintop", "membrane": "Stilldrawingit", "cytoplasm": ("Schoolroom", "layers"), "sky": "Sierra"}
FLORA = [
    {"species": "RockJasmine", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 2.6},
    {"species": "Llareta", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Spire", "element": "Charge", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Frond", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 7, "sites": W.BASKET, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Time"), ("Swift", "Charge"), ("Glasscud", "Mass"), ("Rootvole", "Mass"), ("Dragonfly", "Space"), ("Beetle", "Time"))]
HIVES = []

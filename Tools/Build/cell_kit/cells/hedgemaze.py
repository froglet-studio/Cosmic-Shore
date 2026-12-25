"""A garden nobody clips any more: a maze of hedges over the whole core, and the topiary grown out at its corners.

The plan is a spanning tree, so there is a way from anywhere to anywhere, with a few extra gaps cut for loops. The hedges
stand high enough that a pilot down in the lanes cannot see over, and the topiary at the corners is what to steer by.
"""
import math

import numpy as np
from scipy.spatial import SphericalVoronoi

import detail
import world as W
import wood as T

KEY = "hedgemaze"
SEED = 251
NAME = "Hedge Maze"
DESCRIPTION = "Tall hedges wall the whole core into a maze, with clipped spires at the corners. Race the lanes blind, or pop up over the hedge to find your way and drop back in."
ORIGIN = {
    "maker": "living hedges, clipped once by grazers that kept to their lanes, and now growing out",
    "today": "prisms a creature eats leave a gap that nothing keeps open",
    "needs": "a plant that thickens where it is grazed and stays away from a lane in daily use, so traffic draws the maze",
}
ROOMS = T.spread(46, 5, jitter=0.35)
HIGH = 250


def plan():
    """Every wall between two rooms, and which of them stand: [(corner, corner, room, room, stands)]."""
    sv = SphericalVoronoi(ROOMS, 1.0)
    edge = {}
    for r, reg in enumerate(sv.regions):
        c = sv.vertices[reg]
        x, y = W.tangent_pair(ROOMS[r])
        order = [reg[i] for i in np.argsort(np.arctan2(c @ y, c @ x))]
        for a, b in zip(order, order[1:] + order[:1]):
            edge.setdefault((min(a, b), max(a, b)), []).append(r)
    rng = np.random.default_rng(12)
    walls = [(a, b, *r) for (a, b), r in sorted(edge.items()) if len(r) == 2]
    long = [np.linalg.norm(sv.vertices[a] - sv.vertices[b]) for a, b, _p, _q in walls]
    group = list(range(len(ROOMS)))

    def top(i):
        while group[i] != i:
            i = group[i]
        return i
    stands = [True] * len(walls)
    for i in sorted(range(len(walls)), key=lambda i: rng.random() - 0.5 * (long[i] > 0.24)):
        a, b = top(walls[i][2]), top(walls[i][3])
        if long[i] > 0.17 and a != b:
            group[a] = b
            stands[i] = False
    loops = [i for i in range(len(walls)) if stands[i] and long[i] > 0.28]
    for i in rng.permutation(loops)[:9]:
        stands[i] = False
    return sv.vertices, walls, stands


CORNERS, WALLS, STANDS = plan()


def hedge(w, a, b, dom, k):
    """Leaves in herringbone on both faces, a level clipped top, and a few long shoots nobody has cut."""
    n = max(2, round(np.linalg.norm(a - b) * 560 / 27))
    rows = 7
    for i in range(n):
        d = W.unit(a + (b - a) * (i + 0.5) / n)
        go = W.unit((b - a) - d * np.dot(b - a, d))
        s = np.cross(d, go)
        for j in range(rows):
            r = T.FLOOR + 4 + HIGH * (j + 0.5) / rows
            wide = np.linalg.norm(a - b) * r / n
            for m in (-1, 1):
                if (i * 5 + j * 3 + (m > 0) + k) % 9 == 0:
                    continue
                w.part = "hedge"
                slant = 0.62 if (i + j) % 2 else -0.62
                out = W.unit(d + go * slant + s * m * 0.45)      # the tip stands off the hedge, so every leaf shows an edge
                f = W.unit(s * m - out * np.dot(s * m, out))
                w.plate(d * r + go * wide * 0.25 * (j % 2) + s * m * (14 + 3 * ((i + j) % 2)), f, out, (wide * 0.62, 3.2, HIGH / rows * 1.14), W.BLUE if (i * 3 + j * 5 + k) % 19 == 0 else dom)
        w.part = "top"
        w.plate(d * (T.FLOOR + 14 + HIGH), d, go, (31, 6, np.linalg.norm(a - b) * (T.FLOOR + HIGH) / n * 0.9), dom)
        if (i + k) % 3 == 0:
            w.part = "shoot"
            h = 46 + 34 * ((i * 7 + k) % 5) / 4
            g = W.unit(d + s * 0.28 * math.sin(k + i))
            base = d * (T.FLOOR + 20 + HIGH)
            w.add(base + g * h / 2, W.frame(g, s), (3.4, 3.4, h * 0.9), dom)
            for q in range(3):
                e = W.unit(T.round_about(d, q * 2.1 + i) + g * 0.8)
                w.plate(base + g * h * (0.45 + 0.27 * q) + e * 13, W.unit(g - e * np.dot(g, e)), e, (11, 2.2, 22), dom)
    m = W.unit(a + b)
    w.sow(m * (T.FLOOR + 21 + HIGH), m, W.LEDGE)


def arch(w, a, b, dom):
    """Where the hedge is cut through, the two ends are trained over to meet."""
    d = W.unit(a + b)
    go = W.unit((b - a) - d * np.dot(b - a, d))
    half = np.linalg.norm(a - b) * 560 / 2 - 16
    pts = [d * (T.FLOOR + 6 + (HIGH + 62) * math.sin(q) ** 0.72) - go * half * math.cos(q) for q in np.linspace(0.02, math.pi - 0.02, 40)]
    w.part = "arch"
    for m in (-1, 1):
        off = np.cross(d, go) * 14 * m
        w.rod([p + off for p in pts], 13, 8, 27, dom, normal=lambda p: W.unit(p - d * (T.FLOOR + 100)))
    path = W.resample(pts, 54)
    for i in range(1, len(path) - 1):
        w.add(path[i], W.frame(np.cross(d, go), path[i] - d * (T.FLOOR + 100)), (9, 6, 44), W.BLUE)


def topiary(w, d, kind, dom, k):
    base = T.FLOOR + 18 + HIGH
    x, y = W.tangent_pair(d)
    o = lambda a: x * math.cos(a) + y * math.sin(a)
    w.part = "topiary"
    w.add(d * (T.FLOOR + HIGH / 2 + 8), W.frame(d, x), (30, 30, HIGH), dom)
    if kind == 0:                                               # a corkscrew
        H = 330
        n = 74
        for i in range(n):
            t = i / n
            a = t * math.tau * 3.6 + k
            r = 62 * (1 - 0.82 * t)
            g = W.unit(np.cross(d, o(a)) + d * 0.42)
            w.plate(d * (base + 18 + H * t) + o(a) * r * 0.62, W.unit(d - g * np.dot(d, g) + o(a) * 0.35), g, (r * 0.95 + 6, 9, 25), W.BLUE if i % 12 == 0 else dom)
        w.rod([d * (base + (H + 26) * t) for t in np.linspace(0, 1, 10)], 9, 9, 38, dom)
    elif kind == 1:                                             # three balls on a pole
        z = base + 8
        for r in (58, 42, 28):
            c = d * (z + r)
            for q in W.fibonacci(int(26 * (r / 42) ** 1.2)):
                w.plate(c + q * r, q, np.cross(q, d + 0.01), (r * 0.50, 5, r * 0.50), W.BLUE if np.dot(q, d) > 0.86 else dom)
            z += 2 * r + 22
        w.rod([d * (base + (z - base) * t) for t in np.linspace(0, 1, 9)], 9, 9, 40, dom)
    else:                                                       # stacked skirts
        for j in range(6):
            r = 66 - 9.5 * j
            n = 12 - j
            for i in range(n):
                a = (i + 0.5 * (j % 2)) * math.tau / n
                g = W.unit(o(a) - d * 0.55)
                w.plate(d * (base + 50 + 46 * j) + o(a) * r * 0.62, W.unit(d - g * np.dot(d, g)), g, (math.tau * r / n * 0.70, 5, r * 0.80), W.BLUE if (i + j) % 8 == 0 else dom)
        w.rod([d * (base + 320 * t) for t in np.linspace(0, 1, 9)], 9, 9, 40, dom)


def build(w):
    for k, (a, b, p, _q) in enumerate(WALLS):
        dom = W.TEAMS[(p + k) % 3 if k % 4 == 0 else p % 3]
        if STANDS[k]:
            hedge(w, CORNERS[a], CORNERS[b], dom, k)
        elif np.linalg.norm(CORNERS[a] - CORNERS[b]) > 0.2:
            arch(w, CORNERS[a], CORNERS[b], dom)
    keep = []
    for c in np.argsort([(i * 37) % len(CORNERS) for i in range(len(CORNERS))]):
        if all(np.dot(CORNERS[c], CORNERS[j]) < math.cos(0.42) for j in keep):
            keep.append(c)
    for k, c in enumerate(keep):
        topiary(w, CORNERS[c], k % 3, W.TEAMS[(k // 3 + k) % 3], k)
    for r, d in enumerate(ROOMS):
        w.sow(d * (T.FLOOR + 2), d, W.BED if r % 3 else W.WATER)
        for i in range(2):
            b = T.ground(d, T.round_about(d, r + i * math.pi), 48, 2)
            w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, topiary=W.TEAMS[0], hedge=W.TEAMS[1], top=W.TEAMS[1], shoot=W.TEAMS[1], arch=W.TEAMS[2])


R0 = ROOMS[7]
O0 = W.unit(ROOMS[np.argsort(-(ROOMS @ R0))[1]] - R0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1010, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "lane": {"pos": (W.unit(R0 - O0 * 0.12) * 540).tolist(), "target": (W.unit(R0 + np.cross(R0, O0) * 0.5) * 570).tolist(), "fov": 98},
    "over": {"pos": (R0 * 860 - O0 * 120).tolist(), "target": (W.unit(R0 + O0 * 0.8) * 640).tolist(), "fov": 82},
    "spires": {"pos": (R0 * 780).tolist(), "target": (W.unit(R0 + O0 * 0.9) * 850).tolist(), "fov": 84},
}
PARTS = {"nucleus": "Meander", "membrane": "Canopy", "cytoplasm": ("Leaf", "even"), "sky": "Spiral"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Peacock", "element": "Time", "count": 6, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Time", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.0},
    {"species": "Foxglove", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Mass"), ("Beetle", "Space"), ("Butterfly", "Time"), ("Swift", "Charge"), ("Rootvole", "Time"), ("Gecko", "Time"))]
HIVES = [("Bee Hive", "Mass")]

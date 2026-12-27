"""A shell of sandstone eaten through by wind until only the walls between the pits are left, thin as lace. The beds the
sand was laid in run straight across all of it.
"""
import math

import numpy as np
from scipy.spatial import SphericalVoronoi

import quilt as Q
import world as W

KEY = "lacerock"
SEED = 241
NAME = "Lace Rock"
DESCRIPTION = "Sandstone the wind has eaten until only the walls between the pits are left. Every pit is a winding tunnel to the core, and most have a window into the next. The old beds run through all of them in bands of colour."
ORIGIN = {
    "maker": "hollowed by grazers that keep to the pit they were born in and stop when they hear a neighbour",
    "today": "grazers eat flora and trails, never the ground, and pay no heed to each other",
    "needs": "a grazer of rock that leaves a wall when it hears another through it",
}
BED = W.unit(np.array([0.36, 0.88, -0.31]))
LOW, HIGH, ROWS = 610.0, 1072.0, 10
# where three, and five to nine, pilots have room, for about 190 stones: a few more windows worn through
STARTS = ((3, 980, 75), (5, 700, 240), (6, 980, 105), (7, 940, 210), (8, 960, 15), (9, 900, 285))


def pits():
    """Pits of very different sizes: crowded and small at one side, few and wide at the other."""
    rng = np.random.default_rng(SEED)
    X = W.unit(rng.normal(size=(46, 3)))
    side = W.unit(np.array([0.7, -0.2, 0.68]))
    P = W.unit(rng.normal(size=(24000, 3)))
    weight = np.exp(1.25 * (P @ side))
    for _ in range(60):
        near = np.argmax(P @ X.T, axis=1)
        X = np.array([W.unit((P[near == i] * weight[near == i, None]).sum(0)) for i in range(len(X))])
    return X


PITS = pits()


def warp(x, z):
    """Where a point of the wall stands: direction x on the sphere, z from the inner lip 0 to the outer lip 1."""
    a = 0.42 * (z - 0.5) + 0.06 * math.sin(5 * (x @ BED) + 4 * z)
    b, c = W.tangent_pair(BED)
    p = x + 0.055 * (b * math.sin(7 * x[1] + 5 * z) + c * math.sin(6 * x[0] - 4 * z))
    h = BED * (p @ BED)
    flat = p - h
    p = h + flat * math.cos(a) + np.cross(BED, flat) * math.sin(a)
    return W.unit(p) * (LOW + (HIGH - LOW) * z)


def bed(p):
    s = (p @ BED) / 235 + 0.22 * math.sin(p[0] / 330) + 0.18 * math.sin(p[2] / 270)      # few beds, each deep enough to hold a whole pit
    k = math.floor(s)
    return W.BLUE if s - k < 0.07 else W.TEAMS[k % 3]


def build(w):
    sv = SphericalVoronoi(PITS, radius=1.0)
    sv.sort_vertices_of_regions()
    edges = {}
    for i, reg in enumerate(sv.regions):
        for a, b in zip(reg, reg[1:] + reg[:1]):
            edges.setdefault((min(a, b), max(a, b)), []).append(i)
    for (a, b), (i, *rest) in edges.items():
        A, B = sv.vertices[a], sv.vertices[b]
        ang = math.acos(np.clip(A @ B, -1, 1))
        arc = lambda x: W.unit(A * math.sin((1 - x) * ang) + B * math.sin(x * ang)) if ang > 1e-4 else A
        long = ang * (LOW + HIGH) / 2
        many = max(1, round(long / 50))
        for k in range(ROWS):
            z0, z1 = k / ROWS, (k + 1) / ROWS
            for q in range(many):
                x0, x1 = q / many, (q + 1) / many
                w.part = "wall"
                x, z = (x0 + x1) / 2, (z0 + z1) / 2
                if long > 190 and ((x - 0.5) * long / 62) ** 2 + ((z - 0.45) * (HIGH - LOW) / 74) ** 2 < 1:
                    continue                                   # a window worn through a wide wall
                P = [warp(arc(s), t) for s, t in ((x0, z0), (x1, z0), (x0, z1), (x1, z1))]
                across, up = (P[1] + P[3] - P[0] - P[2]) / 2, (P[2] + P[3] - P[0] - P[1]) / 2
                n = W.unit(np.cross(across, up))
                m = sum(P) / 4
                w.plate(m, n, up, (np.linalg.norm(across) * 0.84, 12, np.linalg.norm(up) * 0.90), bed(m))
            if many > 2 and k in (2, 7):
                m = warp(arc(0.18), (k + 0.5) / ROWS)
                e = warp(arc(0.24), (k + 0.5) / ROWS) - m
                n = W.unit(np.cross(e, m))
                w.sow(m + n * 9, n, (W.CLIMB, W.BASKET)[(a + b) % 2])
        w.part = "lip"                                         # worn round lips, outside and in
        for z, size in ((1.035, 17), (-0.035, 15)):
            line = np.array([warp(arc(s), z) for s in np.linspace(0, 1, 12)])
            w.rod(line, size, size, 47, W.BLUE, normal=W.unit)
    w.part = "sand"                                            # and the sand it lost, blown into ripples on the core, in the same beds
    for x in W.fibonacci(1250):
        g = W.unit(np.cross(BED, x)) if abs(x @ BED) < 0.99 else W.tangent_pair(x)[0]
        s = (x @ BED) * 13 + 0.9 * math.sin(4 * (x @ W.tangent_pair(BED)[0]))
        f = s % 1
        run = np.cross(x, g)
        w.plate(x * (466 + 10 * math.sin(math.tau * f)), W.unit(x - run * 0.4 * math.cos(math.tau * f)), g, (41, 10, 41), W.BLUE if f < 0.13 else bed(x * 840))
        if 0.24 < f < 0.29:
            w.sow(x * 480, x, (W.BED, W.LEDGE)[math.floor(s) % 2])
    Q.open_lane(w, STARTS)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_side = W.unit(np.array([0.7, -0.2, 0.68]))
_wide = PITS[int(np.argmin(PITS @ _side))]
_mid = PITS[int(np.argsort(PITS @ _side)[6])]
_small = PITS[int(np.argmax(PITS @ _side))]
SHOTS = {
    "whole": eye(warp(_mid, 1.0) * 1.075, warp(_mid, 1.0) * 0.55 - W.tangent_pair(_mid)[1] * 420, 96),
    "pit": eye(warp(_wide, 1.05), warp(_wide, 0.2), 94),
    "out": eye(warp(_wide, -0.1), warp(_wide, 0.8), 98),
    "lace": eye(warp(_small, 1.0) * 1.08, warp(_small, 0.3) + W.tangent_pair(_small)[0] * 60, 96),
}
PARTS = {"nucleus": "DesertRose", "cytoplasm": ("Drought", "streams"), "sky": "Sunburst"}
FLORA = [
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.6},
    {"species": "GhostBells", "element": "Space", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 0.6},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Gecko", "Space"), ("Harvestman", "Charge"), ("Flittermouse", "Time"), ("Beetle", "Time"))]
HIVES = []

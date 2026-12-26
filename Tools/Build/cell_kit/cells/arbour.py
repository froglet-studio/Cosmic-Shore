"""A walk of hoops with a vine over it, bent round until it met itself.

The vine is older than the hoops. They have been replaced nine times, from the inside, without letting it down.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "arbour"
SEED = 1381
NAME = "The Arbour"
DESCRIPTION = "A covered walk that goes all the way round and comes back in at its own beginning. The vine has the roof, the grapes hang down inside it, and the core stands in the court in the middle. Run the walk under the bunches, slip out between two posts into the light, and look for the table, which is laid."
ORIGIN = {
    "maker": "somebody's great-grandfather, and then everybody after",
    "today": "a flora holds itself up, or leans on another flora",
    "needs": "a plant that will grow the way it is asked to, for as long as somebody goes on asking",
}
U = W.unit(np.array([0.12, 0.98, 0.12]))
G = W.unit(np.array([0.35, 0.0, 0.93]) - U * (np.array([0.35, 0.0, 0.93]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



RING, HALF, SPRING, FOOT = 800.0, 190.0, 40.0, -390.0
HOOPS = 36


def way(a, x, y):
    """`a` round the court, x across the walk (out is +), y up."""
    return P((RING + x) * math.sin(a), y, (RING + x) * math.cos(a))


def vault(a, q, r=0.0):
    """q from 0 (inner spring) over the crown to 1 (outer spring)."""
    b = math.pi * q
    return way(a, -(HALF + r) * math.cos(b), SPRING + (270 + r) * math.sin(b))


def bunch(w, at, L, dom, stalk):
    n = 38
    w.rod([at, at - U * 34], 11, 11, 34, stalk)
    for k in range(n):
        t = (k + 0.5) / n
        r = L * 0.34 * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.8 * (1.12 - 0.62 * t)
        o = T.round_about(U, k * W.GOLDEN)
        w.plate(at - U * (40 + L * t) + o * r, o, U, (L * 0.145, L * 0.125, L * 0.145), dom)


def build(w):
    vine, grape, wood = W.TEAMS
    door = lambda k: k % 9 == 0                                  # four ways through into the court
    w.part = "hoop"
    for k in range(HOOPS):
        a = k * math.tau / HOOPS
        for z in (-1, 1):
            w.rod([way(a, z * HALF, y) for y in np.linspace(FOOT, SPRING, 9)], 34, 34, 54, wood)
        w.rod(W.resample([vault(a, q) for q in np.linspace(0, 1, 24)], 50), 34, 26, 50, wood, normal=lambda p: W.unit(p - way(a, 0, SPRING)))
    w.part = "batten"
    for q in (0.0, 0.17, 0.34, 0.5, 0.66, 0.83, 1.0):
        w.rod(W.resample([vault(a, q, 26) for a in np.linspace(0, math.tau, 181)], 58), 18, 18, 58, wood)
    for z in (-1, 1):                                           # a low rail, open at the doors
        for k in range(HOOPS):
            if door(k) or z > 0 and k % 9 == 4:
                continue
            a0, a1 = k * math.tau / HOOPS + 0.02, (k + 1) * math.tau / HOOPS - 0.02
            for y in (-300, -200):
                w.rod([way(a, z * HALF, y) for a in np.linspace(a0, a1, 4)], 14, 14, 46, wood)
    # the vines: one stem at every third post, twisted as an old vine is, then along the roof
    w.part = "vine"
    leaves = []
    for k in range(0, HOOPS, 3):
        a = k * math.tau / HOOPS + 0.06
        z = 1 if (k // 3) % 2 else -1
        pts = [way(a + 0.02 * math.sin(5 * t), z * (HALF + 34 + 12 * math.sin(6 * t)), FOOT + (SPRING - FOOT) * t) for t in np.linspace(0, 1, 14)]
        q0 = 0.0 if z < 0 else 1.0
        run = [vault(a + 0.44 * t * t, q0 + (0.5 * t + 0.10 * math.sin(4 * t + k)) * (1 if z < 0 else -1), 52) for t in np.linspace(0, 1, 40)]
        line = W.resample(pts + run, 44)
        w.rod(line, 40, 34, 44, vine, taper=lambda t: 1.35 - 0.95 * t)
    w.part = "leaf"
    count = 0
    for k in range(620):
        a = k * math.tau / 620 * 13 + 0.01 * math.sin(k)
        q = 0.5 + 0.56 * math.sin(k * 2.399) * (0.35 + 0.65 * ((k * 0.618) % 1))
        a = (k * 0.6180339 % 1) * math.tau
        dens = 0.5 + 0.5 * math.sin(3 * a + 1)
        if (k * 0.7548 % 1) > 0.55 + 0.45 * dens:
            continue
        p = vault(a, q, (56, 82, 108)[k % 3]) if 0 <= q <= 1 else way(a, (HALF + 66) * (1 if q > 1 else -1), SPRING - 900 * (q - 1 if q > 1 else -q))
        n = W.unit(p - way(a, 0, SPRING - 60))
        h = W.unit(T.round_about(n, k * 1.9) - U * 0.5)
        h = W.unit(h - n * (h @ n))
        x = np.cross(n, h)
        for m, (tw, L) in enumerate(((0, 92), (1.15, 74), (-1.15, 74))):   # three lobes to a leaf
            d = W.unit(h * math.cos(tw) + x * math.sin(tw) - n * 0.15)
            w.plate(p + d * L * 0.70, np.cross(d, np.cross(n, d)), d, (46, 9, L), vine)
        count += 1
    w.part = "grape"
    for k in range(58):
        a = (k + 0.5) * math.tau / 58
        q = 0.5 + 0.27 * math.sin(k * 2.4)
        if any(np.linalg.norm(vault(a, q) - U * 110 - np.array(s["pos"])) < 230 for s in SHOTS.values()):
            continue
        bunch(w, vault(a, q, -14), 150 + 34 * math.sin(k * 1.7), grape, vine)
    # tendrils that let go
    w.part = "tendril"
    for k in range(26):
        a = k * math.tau / 26 + 0.1
        z = 1 if k % 2 else -1
        s = way(a, z * (HALF + 58), SPRING + 40)
        o = W.unit(way(a, 1, 0) - way(a, 0, 0)) * z
        x = np.cross(U, o)
        pts = [s + o * 44 * t - U * 210 * t + (o * math.cos(9 * t) + x * math.sin(9 * t)) * 32 * t for t in np.linspace(0, 1, 40)]
        w.rod(W.resample(pts, 26), 10, 10, 26, vine)
    # the path, in rings of brick, and beds outside it
    w.part = "path"
    for r, x in enumerate(np.linspace(-165, 165, 6)):
        n = int(math.tau * (RING + x) / 74)
        for k in range(n):
            a = (k + 0.5 * (r % 2)) * math.tau / n
            if (k * 7 + r * 5) % 23 == 0:
                continue
            p = way(a, x, FOOT - 30)
            w.plate(p, U, np.cross(U, W.unit(p - U * (p @ U))), (54, 16, 64), wood if (k + r) % 4 else grape)
    # the court: a low ring of beds round the core's foot, and an old press
    w.part = "bed"
    for k in range(120):
        a = k * math.tau / 120
        p = P(500 * math.sin(a), FOOT - 40, 500 * math.cos(a))
        o = W.unit(p - U * (p @ U))
        h = W.unit(U + o * 0.5 * math.sin(k * 1.9) + np.cross(U, o) * 0.5 * math.sin(k * 2.7))
        w.plate(p + h * 46, o, h, (15, 10, 86), vine)
        if k % 4 == 0:
            for q in range(5):
                d = W.unit(T.round_about(h, q * math.tau / 5) + h * 0.4)
                w.plate(p + h * 92 + d * 17, h, d, (17, 9, 26), grape)
        if k % 15 == 0:
            w.sow(p + U * 8, U, W.BED)
    # the table, laid for four, with a jug and a dish; benches
    w.part = "table"
    a0 = 0.50
    c = way(a0, 0, FOOT + 100)
    o = W.unit(way(a0, 1, 0) - way(a0, 0, 0))
    x = np.cross(U, o)
    T.sheet(w, lambda s, g: c + x * s + o * g, np.linspace(-190, 190, 9), np.linspace(-66, 66, 4), wood, thick=14)
    for s in (-150, 150):
        for g in (-46, 46):
            w.rod([c + x * s + o * g - U * v for v in (14, 60, 104)], 17, 17, 44, wood)
    for s in (-140, -48, 48, 140):
        w.ring(c + x * s + o * 38 * (1 if s % 96 else -1) + U * 14, U, 20, 16, 8, 8, grape, face="axis")
    T.turned(w, c + U * 10 + x * 4, U, lambda v: (float(np.interp(v, [0, .4, .75, 1], [20, 34, 17, 23])), 88 * v), 9, 5, grape, thick=8)
    for g in (-128, 128):
        w.rod([c + x * s + o * g - U * 50 for s in np.linspace(-180, 180, 8)], 44, 14, 50, wood, normal=lambda p: U)
    # a ladder, a picking basket, and the pickers who were not asked
    w.part = "ladder"
    a1 = math.tau - 0.62
    b, e = way(a1, HALF + 95, FOOT + 60), way(a1, HALF * 0.55, SPRING + 330)
    x1 = np.cross(U, W.unit(b - U * (b @ U)))
    for z in (-1, 1):
        w.rod([b + (e - b) * t + x1 * z * (52 - 16 * t) for t in np.linspace(0, 1, 13)], 20, 20, 52, wood)
    for q in range(1, 10):
        w.plate(b + (e - b) * q / 10.5, U, x1, (15, 15, 84 - 2.6 * q), wood)
    T.turned(w, way(a1 + 0.22, 40, FOOT - 10), U, lambda v: (66 + 26 * v, 84 * v), 12, 4, lambda i, j: wood if (i + j) % 2 else grape, thick=10)
    w.part = "starling"
    for k in range(9):
        a = k * math.tau / 9 + 0.2
        c = vault(a, 0.35 + 0.3 * math.sin(k * 2), 190)
        if any(np.linalg.norm(c - np.array(s["pos"])) < 260 for s in SHOTS.values()):
            continue
        go = W.unit(np.cross(U, W.unit(c)) * (-1) ** k + U * 0.2 * math.sin(k))
        bird(w, c, go, W.unit(U - go * (U @ go)), 128, grape, wood, 0.4 + 0.3 * math.sin(k * 1.7))
    for d in T.spread(18, 107, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(0, 680, 900).tolist(), "target": P(0, -110, 0).tolist(), "fov": 112},
    "walk": {"pos": way(-0.50, 10, -110).tolist(), "target": way(0.42, 30, -90).tolist(), "fov": 100},
    "court": {"pos": P(-420, 90, 290).tolist(), "target": way(0.55, 0, -60).tolist(), "fov": 96},
    "outside": {"pos": P(960, -90, 590).tolist(), "target": P(200, -60, 60).tolist(), "fov": 108},
}
PARTS = {"nucleus": "DesertRose", "membrane": "Trellis", "cytoplasm": ("Leaf", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Beetle", "Mass"), ("Hummingbird", "Charge"), ("LeafInsect", "Mass"))]
HIVES = []

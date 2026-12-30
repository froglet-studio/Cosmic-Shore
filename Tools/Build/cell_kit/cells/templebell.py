"""A great bell in a wood of cedars, hung so low that a grown man can stand under it.

It is struck from outside, by a tree on two ropes. It has no tongue of its own. It has never needed one until now.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "templebell"
SEED = 1559
NAME = "Once a Year"
DESCRIPTION = "They strike it once a year with the trunk of a tree, and for the rest of the time it listens. The core has got in underneath and hangs where a tongue would be. Come in low beneath the rim, go up round the core in the green dark, and out where the bronze has cracked. Then run down the log and see how close you can get."
ORIGIN = {
    "maker": "a village that melted its mirrors",
    "today": "a cell is silent until something in it is hit",
    "needs": "a dead flora that keeps the last thing it was struck by, and gives it back slowly",
}
U = W.unit(np.array([0.02, 1.0, 0.03]))
G = W.unit(np.array([0.64, 0.0, 0.77]) - U * (np.array([0.64, 0.0, 0.77]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


LOW, SHOULDER, CROWN = -250.0, 430.0, 655.0


def bell(t):
    """The bell's side, from the rim (0) to the middle of its crown (1): how wide, and how high."""
    if t < 0.72:
        x = t / 0.72
        return 566 + 78 * max(0.0, 1 - 3.4 * x) ** 2 - 34 * x, LOW + (SHOULDER - LOW) * x
    a = (t - 0.72) / 0.28 * math.pi / 2
    return 532 * math.cos(a) ** 0.8 + 4, SHOULDER + (CROWN - SHOULDER) * math.sin(a)


def land(s, g):
    r = math.hypot(s, g)
    return -min(700 + 14 * math.sin(s / 110) * math.cos(g / 130), math.sqrt(max(1.0, 1140 ** 2 - r * r)))


def build(w):
    bronze, timber, gold = W.TEAMS
    round_ = lambda a: P(math.cos(a), 0, math.sin(a))
    n, m = 40, 22
    def crack(i, j):
        a, v = math.tau * (i + 0.5) / n, bell((j + 0.5) / m)[1]
        return abs(((a - 1.05 + math.pi) % math.tau - math.pi) - 0.10 * math.sin(v / 90)) < 0.20 - 0.00016 * (v - LOW) and v < 430 \
            or math.hypot(((a - 3.9 + math.pi) % math.tau - math.pi) * 560, v - 120) < 150
    w.part = "bell"
    T.turned(w, U * 0, U, bell, n, m, bronze, skip=lambda i, j: crack(i, j), thick=20)
    w.part = "bands"                                            # the lines cast round it, and the straps down it
    for t in (0.015, 0.10, 0.36, 0.44, 0.71):
        r, v = bell(t)
        for i in range(48):
            a = math.tau * (i + 0.5) / 48
            if not crack(int((a / math.tau) * n), min(m - 1, int(t * m))):
                o = round_(a)
                w.plate(o * (r + 24) + U * v, o, np.cross(U, o), (17, 16, math.tau * r / 48 * 0.92), gold if t in (0.015, 0.71) else bronze)
    for q in range(4):
        for z in (-0.045, 0.045):
            a = math.pi / 2 * q + math.pi / 4 + z
            path = [round_(a) * (bell(t)[0] + 22) + U * bell(t)[1] for t in np.linspace(0.12, 0.70, 10)]
            w.rod(path, 14, 14, 52, bronze, normal=lambda p: W.unit(p - U * (p @ U)))
    w.part = "bosses"                                           # a hundred and eight, less those the crack has had
    for q in range(4):
        for i in range(6):
            for j in range(4):
                a = math.pi / 2 * q + math.pi / 4 + 0.22 + 0.225 * i
                r, v = bell(0.485 + 0.055 * j)
                if not crack(int(((a % math.tau) / math.tau) * n), int((0.485 + 0.055 * j) * m)):
                    o = round_(a)
                    w.plate(o * (r + 28) + U * v, o, U, (24, 34, 24), gold)
    w.part = "seats"                                            # the two lotus flowers where it is struck
    for z in (-1, 1):
        c = S * z * (bell(0.16)[0] + 22) + U * -90
        for k in range(12):
            h = T.round_about(S * z, math.tau * k / 12)
            w.plate(c + h * 74, S * z, h, (30, 15, 58), gold)
        w.plate(c, S * z, U, (64, 18, 64), gold)
    w.part = "loop"                                             # the loop it hangs by: two dragons with one back
    path = [P(150 * math.cos(a), 640 + 168 * math.sin(a), 0) for a in np.linspace(0.0, math.pi, 13)]
    w.rod(path, 44, 40, 40, gold, normal=lambda p: G)
    for z in (-1, 1):
        for q in range(3):
            w.plate(P(z * (172 + 20 * q), 672 + 26 * q, 0), G, W.unit(S * z + U * (0.9 - 0.5 * q)), (18, 30, 62), gold)
    # the house over it: four leaning posts, rails, and a roof with turned up corners
    w.part = "posts"
    foot = lambda x, z: P(792 * x, -640, 540 * z)
    head = lambda x, z: P(600 * x, 740, 400 * z)
    for x in (-1, 1):
        for z in (-1, 1):
            a, b = foot(x, z), head(x, z)
            T.stem(w, [a + (b - a) * t for t in np.linspace(0, 1, 5)], lambda t: 42, 7, 74, timber, thick=16)
            T.turned(w, a - U * 34, U, lambda t: (88 - 22 * t, 50 * t), 8, 2, bronze, thick=20)
    w.part = "beams"
    for v in (740, -330):
        t = (v + 640) / 1380
        c = lambda x, z: foot(x, z) + (head(x, z) - foot(x, z)) * t
        for q in (-1, 1):
            if v > 0:
                a, b = c(-1.16, q), c(1.16, q)
                w.rod([a + (b - a) * k for k in np.linspace(0, 1, 8)], 34, 46, 92, timber)
            a, b = c(q, -1.18), c(q, 1.18)
            w.rod([a + (b - a) * k for k in np.linspace(0, 1, 8)], 34, 46, 92, timber)
    w.rod([P(s, 812, 0) for s in np.linspace(-690, 690, 9)], 62, 56, 96, timber)
    w.part = "roof"
    def roof(t, s, z):
        lift = 74 * (abs(s) / 520) ** 3 * t
        return P(s * (0.80 + 0.20 * t), 1068 - 262 * t ** 0.72 + lift, z * (22 + 660 * t))
    for z in (-1, 1):
        T.sheet(w, lambda t, s: roof(t, s, z), np.linspace(0, 1, 11), np.linspace(-520, 520, 17), lambda i, j: gold, thick=17, skip=lambda i, j: z > 0 and j in (3, 4) and i in (5, 6))
        for j in range(17):                                     # the round tiles that cover the joins
            s = -520 + 65 * j
            w.rod([roof(t, s, z) + U * 22 for t in np.linspace(0.05, 0.98, 6)], 17, 17, 118, timber)
    w.rod([P(s, 1092 + 0.00016 * s * s, 0) for s in np.linspace(-400, 400, 9)], 34, 34, 80, timber)
    # the tree on two ropes
    w.part = "striker"
    c = lambda t: P(-(700 + 400 * t), -90 + 62 * t, 0)
    T.stem(w, [c(t) for t in np.linspace(0, 1, 7)], lambda t: 66, 10, 56, timber, thick=17)
    for t in (0.0, 1.0):
        T.turned(w, c(t), S * (1 if t == 0 else -1), lambda q: (62 * (1 - q) + 4, 5), 10, 2, gold, thick=15)
    for t in (0.24, 0.76):
        w.ring(c(t), W.unit(c(1) - c(0)), 78, 30, 20, 12, gold)
        for z in (-1, 1):
            a, b = c(t) + G * z * 70 + U * 30, P(-590 - 60 * t, 730, z * 60)
            w.rod([a + (b - a) * k for k in np.linspace(0, 1, 9)], 13, 13, 58, gold)
    a = c(0.1)
    w.rod([a + P(-60 * t, -60 - 330 * t, 90 * math.sin(3 * t)) for t in np.linspace(0, 1, 8)], 13, 13, 48, gold)
    # the ground: a stone floor, steps, and moss under cedars
    w.part = "floor"
    for i in range(-9, 10):
        for j in range(-6, 7):
            p = P(92 * i, -712, 96 * j)
            if math.hypot(92 * i, 96 * j) < 860 and np.linalg.norm(p) < 1110:
                w.plate(p + U * 5 * math.sin(3 * i + 5 * j), U, S, (44, 20, 42), bronze)
    w.part = "moss"
    for k in range(420):
        a, r = k * W.GOLDEN, 700 + 380 * math.sqrt((k + 0.5) / 420)
        s, g = r * math.cos(a), r * math.sin(a)
        if abs(s) < 880 and abs(g) < 640:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * 0.9)
        p = P(s, land(s, g), g) * 0.985
        w.plate(p, up, T.round_about(U, k), (60, 15, 64), bronze)
        if k % 26 == 0:
            w.sow(p + up * 14, up, W.BED)
    w.part = "cedars"
    for k in range(13):
        a = math.tau * (k + 0.35 * math.sin(3 * k)) / 13
        r = 965 + 40 * math.sin(5 * k)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g), g)
        H = 640 + 160 * abs(math.sin(2 * k))
        if abs(g) < 190 and s < 0 or not (clear(p + U * H * 0.4, 400) and clear(p + U * H * 0.8, 340)):
            continue
        fir(w, p, H, 170, bronze, tiers=8, n=8, snow=timber)
    w.part = "lamps"                                            # two stone lanterns by the steps
    for z in (-1, 1):
        c0 = P(330 * z, -700, 800)
        T.turned(w, c0, U, lambda t: ([66, 34, 28, 30, 72][min(4, int(t * 4.99))], [0, 30, 110, 170, 196][min(4, int(t * 4.99))]), 6, 4, timber, thick=14)
        w.plate(c0 + U * 236, G, U, (36, 36, 38), gold)
        T.turned(w, c0 + U * 276, U, lambda t: (104 * (1 - t) ** 1.2 + 6, 62 * t), 6, 3, timber, thick=15)
    for d in T.spread(14, 199, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(470, -250, 1000).tolist(), "target": P(0, 40, 0).tolist(), "fov": 112},
    "striker": {"pos": P(-1010, 60, 330).tolist(), "target": P(-60, -20, 0).tolist(), "fov": 106},
    "under": {"pos": P(330, -560, 640).tolist(), "target": P(0, 60, 0).tolist(), "fov": 108},
    "beside": {"pos": P(60, 260, 1090).tolist(), "target": P(0, 130, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Orrery", "membrane": "Pagodatower", "cytoplasm": ("Needles", "layers"), "sky": "Shafts"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Gecko", "Mass"), ("Beetle", "Mass"), ("Dragonfly", "Charge"))]
HIVES = []

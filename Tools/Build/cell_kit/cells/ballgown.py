"""A ball gown on a stand in a glade, made of nothing that was not growing there.

Six hundred petals, and every one was asked first.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "ballgown"
SEED = 1499
NAME = "The Gown"
DESCRIPTION = "It has to be ready by midnight, and the birds are still holding up the hem. Four skirts of petals, one over another, with the core glowing under them like a lamp under a shade. Slip in where the skirts part at the front, go round inside, and come out below. Whoever it is for, there will only ever be one of it."
ORIGIN = {
    "maker": "wrens, a spider, and somebody's godmother",
    "today": "a flower in the HyperSea opens for whatever wants to eat from it",
    "needs": "a living flora that opens for an occasion, all its flowers at once, and is over by the morning",
}
U = W.unit(np.array([0.03, 0.99, 0.06]))
G = W.unit(np.array([0.92, 0.0, 0.38]) - U * (np.array([0.92, 0.0, 0.38]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


VS = [-660, -560, -330, -100, 130, 300, 420, 500, 560]
RS = [745, 725, 690, 630, 556, 430, 300, 205, 165]
FRONT = math.pi / 2


def cloth(a, v, r=0.0):
    """The skirt: radius by height, falling in folds that deepen toward the hem."""
    q = float(np.interp(v, VS, RS))
    deep = 0.075 * max(0.0, min(1.0, (420 - v) / 900))
    q = q * (1 + deep * math.cos(14 * a)) + r
    return P(q * math.cos(a), v + 16 * math.cos(14 * a) * (v < -540), q * math.sin(a))


def off(a):
    return abs((a - FRONT + math.pi) % math.tau - math.pi)


def build(w):
    leafy, rose, gold = W.TEAMS
    hems = (-660, -430, -110, 190)
    tops = (-400, -80, 215, 555)
    w.part = "skirt"
    N = 84
    for q, (lo, hi) in enumerate(zip(hems, tops)):
        an = np.linspace(0, math.tau, N + 1)
        vn = np.linspace(lo, hi, 7)
        part = lambda i: off((an[i] + an[i + 1]) / 2) < (0.44 - 0.12 * q if q < 3 else 0)
        T.sheet(w, lambda a, v: cloth(a, v, 34 * (hi - v) / (hi - lo)), an, vn, lambda i, j: gold if j == 0 else (rose if q % 2 == 0 else leafy) if q < 3 else rose, thick=13, fill=0.95, skip=lambda i, j: part(i))
        if q < 3:                                               # each hem ends in petals, turned up a little
            w.part = "petal"
            m = (46, 40, 34)[q]
            for i in range(m):
                a = math.tau * (i + 0.5) / m
                if off(a) < 0.47 - 0.12 * q:
                    continue
                p = cloth(a, lo, 46)
                o = P(math.cos(a), 0, math.sin(a))
                h = W.unit(o * 0.75 - U)
                T.leaf(w, p + h * 8, h, W.unit(o + U * 0.7), 78 if q == 0 else 112, 84, rose if q % 2 == 0 else leafy, fold=0.25, thick=12)
            w.part = "skirt"
    # the two front edges, turned back like curtains, with roses down them
    w.part = "rose"
    for z in (-1, 1):
        for k in range(12):
            v = -625 + 74 * k
            q = 0 if v < -400 else 1 if v < -80 else 2
            if v > 180:
                break
            a = FRONT + z * (0.45 - 0.12 * q)
            c = cloth(a, v, 74)
            n = W.unit(P(math.cos(a), 0.15, math.sin(a)))
            for ring, (r, m, tilt) in enumerate(((44, 6, 0.3), (24, 5, 0.9))):
                for i in range(m):
                    o = T.round_about(n, math.tau * i / m + ring)
                    h = W.unit(o + n * tilt)
                    w.plate(c + o * r + n * 20 * ring, W.unit(n - o * tilt), h, (38 - 8 * ring, 10, 40 - 8 * ring), gold)
    # the bodice, laced; the neck of the stand above it; two puffed sleeves
    w.part = "bodice"
    prof = lambda v: (float(np.interp(v, [0, .12, .45, .8, 1], [168, 160, 190, 236, 214])), 575 + 330 * v)
    T.turned(w, U * 0.0, U, prof, 22, 9, lambda i, j: gold if j == 8 else leafy if i % 11 in (0,) else rose, thick=14, flute=lambda a: 1 + 0.10 * math.cos(2 * a))
    w.ring(U * 560, U, 186, 60, 22, 22, gold, face="out")
    w.part = "stand"
    T.turned(w, U * 0.0, U, lambda v: (float(np.interp(v, [0, .3, .7, .85, 1], [150, 74, 66, 96, 30])), 915 + 170 * v), 11, 6, leafy, thick=13)
    for q in range(4):
        o = T.round_about(U, q * math.pi / 2 + 0.4)
        w.rod(W.resample([P(0, -500, 0), P(0, -900, 0), P(0, -960, 0) + o * 90, P(0, -1060, 0) + o * 330], 50) if q == 0 else W.resample([P(0, -960, 0) + o * 90, P(0, -1060, 0) + o * 330], 50), 46, 40, 50, leafy)
    w.part = "sleeve"
    for z in (-1, 1):
        c = P(z * 345, 840, 0)
        ax = W.unit(S * z - U * 0.7)
        T.turned(w, c, ax, lambda v: (float(np.interp(v, [0, .15, .5, .85, 1], [70, 128, 158, 120, 72])), 270 * (v - 0.5)), 16, 7, lambda i, j: gold if j == 6 else rose if (i // 2) % 2 else leafy, thick=13, skip=lambda i, j: False)
        for i in range(9):
            o = T.round_about(ax, i * math.tau / 9)
            T.leaf(w, c + ax * 140 + o * 66, W.unit(ax + o * 0.7), W.unit(o - ax * 0.4), 70, 52, gold, fold=0.25, thick=9)
    # the sash, and the bow at the back of it
    w.part = "bow"
    b = P(0, 560, -230)
    for z in (-1, 1):
        f = lambda t, x: b + S * z * (30 + 250 * math.sin(math.pi * t) ** 0.8 * 1.0) + U * (170 * (t - 0.35) + 0.0) - G * (30 + 60 * math.sin(math.pi * t) + 70 * x)
        T.sheet(w, f, np.linspace(0.04, 0.96, 10), np.linspace(0, 1, 3), gold, thick=12)
        g = lambda t, x: b + S * z * (40 + 230 * t + 90 * x) - U * (30 + 900 * t) - G * (60 + 560 * min(1, t * 1.25) ** 0.8 + 26 * math.sin(8 * t))
        T.sheet(w, g, np.linspace(0, 0.92, 16), np.linspace(0, 1, 3), gold, thick=12)
    w.plate(b - G * 40, G, U, (70, 46, 86), leafy)
    # birds holding up the hem, each with a ribbon in its beak
    w.part = "bird"
    for k, a in enumerate((FRONT - 0.95, FRONT + 0.95, FRONT + 2.2, FRONT - 2.2)):
        o = P(math.cos(a), 0, math.sin(a))
        c = o * 985 - U * 380
        h = cloth(a, -620, 40)
        if clear(c, 200):
            bird(w, c, W.unit(o * 0.5 + U), W.unit(o - U * 0.4), 170, leafy if k % 2 else gold, rose, 0.4)
            w.rod(W.resample([c - U * 90 - o * 10, (c + h) / 2 + o * 26, h], 34), 13, 13, 34, gold)
    # the glade: young birches that have bent over to make a room of it
    w.part = "birch"
    for k in range(17):
        a = math.tau * k / 17 + 0.10
        if off(a) < 0.62:
            continue
        o = P(math.cos(a), 0, math.sin(a))
        pts = [o * r + U * v for r, v in ((560, -960), (890, -640), (1035, -250), (1065, 120), (985, 480), (780, 790), (520, 985))]
        if not all(clear(p, 210) for p in pts):
            continue
        path = W.resample(pts, 56)
        for i in range(len(path) - 1):
            p, d = (path[i] + path[i + 1]) / 2, path[i + 1] - path[i]
            w.plate(p, np.cross(d, np.cross(o, U)), d, (44 * (1.15 - 0.8 * i / len(path)), 26, 53), rose if (i + k) % 4 == 0 else gold)
        for i in range(len(path) // 3, len(path)):
            for q in range(3):
                h = W.unit(np.cross(U, o) * (q - 1) + o * 0.3 * math.sin(i) - U * 0.35)
                c = path[i] + h * 44
                if np.linalg.norm(c) < 1120:
                    T.leaf(w, c, h, W.unit(np.cross(h, np.cross(o, h)) + o * 0.1), 82, 54, leafy, fold=0.3, thick=10)
    w.part = "floor"
    for k in range(240):
        a, r = k * W.GOLDEN, 90 + 470 * math.sqrt((k + 0.5) / 240)
        p = P(r * math.cos(a), -1010 + 0.00020 * r * r, r * math.sin(a))
        if np.linalg.norm(p) < 1150:
            w.plate(p, W.unit(U + 0.25 * T.round_about(U, k * 1.7)), T.round_about(U, 2 * k), (46, 14, 58), leafy if k % 5 else rose)
            if k % 30 == 0:
                w.sow(p + U * 12, U, W.BED)
    for d in T.spread(14, 159, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(150, 60, 1120).tolist(), "target": P(0, 30, 0).tolist(), "fov": 114},
    "side": {"pos": P(1070, 300, 130).tolist(), "target": P(0, 60, 0).tolist(), "fov": 108},
    "under": {"pos": P(430, -860, 520).tolist(), "target": P(0, -100, 0).tolist(), "fov": 110},
    "within": {"pos": P(-520, -430, 330).tolist(), "target": P(160, 40, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Parasols", "membrane": "Upforthewedding", "cytoplasm": ("Redskirts", "layers"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Butterfly", "Space"), ("Hummingbird", "Charge"), ("Beetle", "Mass"), ("Wisp", "Space"))]
HIVES = []

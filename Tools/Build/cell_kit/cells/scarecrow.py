"""Two sticks and a coat, put up in a field to stand for somebody.

The crows were frightened of him for a morning. By the evening one of them had tried the hat.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "scarecrow"
SEED = 1301
NAME = "The Scarecrow"
DESCRIPTION = "He was put up to keep the crows off, and now they live in him. The coat hangs open round the core. Go in between the lapels, down past the straw and out under the hem, or along a sleeve and out at the cuff. There is a crow on each arm, one in the hat, and a wood coming up where the field was."
ORIGIN = {
    "maker": "a farmer who ran out of afternoons",
    "today": "fauna keep away from what is stronger than they are, and nothing pretends",
    "needs": "a dead flora that a fauna will take for one of its own, until it finds out",
}
U = W.unit(np.array([-0.10, 0.99, 0.08]))
G = W.unit(np.array([0.52, 0.04, 0.85]) - U * (np.array([0.52, 0.04, 0.85]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


HEM, NECK = -640.0, 560.0


def coat(a, t, r=0.0):
    """`a` from the front, t 0 at the shoulder to 1 at the hem: narrow, then a skirt that swings."""
    k = float(np.interp(t, [0, 0.08, 0.2, 0.45, 0.62, 1], [250, 400, 480, 482, 500, 660])) + r
    fold = 1 + 0.075 * max(0, t - 0.5) * 2 * math.sin(9 * a + 1.0) + 0.02 * math.sin(5 * a + 9 * t)
    sway = 90 * max(0, t - 0.45) ** 1.5
    return P(1.06 * k * fold * math.sin(a) + sway, NECK + (HEM - NECK) * t + 40 * math.cos(2 * a) * max(0, t - 0.6), 0.96 * k * fold * math.cos(a))


def sleeve(z, t):
    return P(z * (330 + 610 * t), 420 - 40 * t - 60 * math.sin(math.pi * t) + 50 * t * (z > 0), 70 * t)


def straw(w, c, d, n, L, spread_, dom, k0=0):
    for k in range(n):
        o = T.round_about(d, k * W.GOLDEN + k0)
        h = W.unit(d + o * spread_ * (0.4 + 0.6 * ((k * 0.7549) % 1)))
        l = L * (0.7 + 0.3 * math.sin(k * 2.1))
        w.plate(c + o * 26 * math.sqrt(k / n) * 2 + h * l / 2, o, h, (15, 10, l), dom)


def build(w):
    cloth, patchy, hay = W.TEAMS
    an = np.linspace(0.20, math.tau - 0.20, 37)                 # open down the front
    ts = np.linspace(0.0, 1, 23)
    patches = {(6, 13): 1, (7, 13): 1, (6, 14): 1, (7, 14): 1, (27, 10): 1, (28, 10): 1, (27, 11): 1, (28, 11): 1, (29, 11): 1, (17, 16): 1, (18, 16): 1, (17, 17): 1, (18, 17): 1, (19, 17): 1}

    def torn(i, j):
        if j >= 20 and (i * 7 + j * 3) % 5 < j - 19:            # the hem, in rags
            return True
        a = (an[i] + an[i + 1]) / 2
        if 2 <= j <= 4 and abs(abs(math.sin(a)) - 1) < 0.10:     # where the sleeves go in
            return True
        return abs(a - 3.5) < 0.30 and 8 <= j <= 11 and (i + j) % 5 > 0 or abs(a - 1.25) < 0.22 and 15 <= j <= 18
    w.part = "coat"
    T.sheet(w, coat, an, ts, lambda i, j: patchy if (i, j) in patches else hay if j == 11 and i % 9 == 4 else cloth, thick=12, skip=torn, fill=0.95)
    w.part = "lapel"
    for z in (-1, 1):
        f = lambda u, t, z=z: coat(z * (0.20 + u * (0.46 - 0.42 * t)), 0.03 + 0.42 * t, 26 + 30 * math.sin(math.pi * u))
        T.sheet(w, f, np.linspace(0, 1, 4), np.linspace(0, 1, 10), patchy, thick=12)
        for k in range(4):
            c = coat(z * 0.31, 0.52 + 0.09 * k, 22)
            w.ring(c, W.unit(c - U * (c @ U)), 24, 16, 14, 8, hay, face="axis")
    w.part = "scarf"
    pts = [P(240 * math.sin(a), 585 + 26 * math.sin(2 * a), 225 * math.cos(a)) for a in np.linspace(0, math.tau, 40)]
    w.rod(W.resample(pts, 52), 86, 40, 52, lambda k, n: patchy if (k // 2) % 2 else hay, normal=lambda p: W.unit(p - U * (p @ U)))
    for q in range(3):
        f = lambda t: P(-60 - 34 * q - 420 * t, 560 - 150 * t + 70 * math.sin(6 * t), 270 + 210 * t + 40 * math.sin(5 * t + 0.4 * q))
        w.rod(W.resample([f(t) for t in np.linspace(0, 1, 30)], 50), 32, 14, 50, lambda k, n: patchy if (k // 2) % 2 else hay, normal=lambda p: G)
    # the cross he hangs on
    w.part = "pole"
    w.rod([P(0, v, -455) for v in np.linspace(-1060, 660, 32)], 56, 56, 54, hay, normal=lambda p: G)
    for z in (-1, 1):
        w.part = "sleeve"
        path = [sleeve(z, t) for t in np.linspace(0.12, 0.92, 9)]
        T.stem(w, path, lambda t: 118 - 14 * t + 10 * math.sin(14 * t), 12, 54, lambda k, i: patchy if k == 8 or (z > 0 and k in (3, 4) and i in (2, 3, 4)) else cloth, thick=12, fill=0.95)
        w.part = "straw"
        e, d = sleeve(z, 0.94), W.unit(sleeve(z, 1) - sleeve(z, 0.9))
        straw(w, e, d, 26, 190, 0.6, hay, z)
        w.part = "arm"
        w.rod([sleeve(z, t) for t in np.linspace(0.05, 0.96, 12)], 30, 30, 52, hay)
    w.part = "stuffing"
    for k in range(60):                                         # out at the hem, and out at the tears
        a = 0.3 + 5.7 * k / 59
        p = coat(a, 0.93, -24)
        o = W.unit(p - U * (p @ U))
        h = W.unit(-U + o * 0.3 * math.sin(k * 1.7) + np.cross(U, o) * 0.3 * math.sin(k * 2.9))
        w.plate(p + h * 84, o, h, (17, 11, 170 + 40 * math.sin(k)), hay)
    for a, t in ((3.5, 0.44), (1.25, 0.74)):
        p = coat(a, t, -8)
        straw(w, p, W.unit(W.unit(p - U * (p @ U)) - U * 0.5), 18, 150, 0.8, hay, a)
    # a sack for a head, and a hat
    h0 = P(10, 745, 40)
    ax = W.unit(U + S * 0.14)
    w.part = "head"
    face = lambda i, j: (i in (2, 13) and j == 5) or (j == 2 and i in (0, 1, 14, 15))
    x, y = W.tangent_pair(ax)
    turn = math.atan2(G @ y, G @ x)
    prof = lambda v: (188 * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.6, -150 + 300 * v)
    T.turned(w, h0, ax, prof, 16, 9, hay, thick=14, k=turn, skip=face)
    for z in (-1, 1):                                           # crosses for eyes
        c = h0 + G * 176 + S * z * 78 + ax * 40
        for q in (-1, 1):
            w.plate(c + G * (4 + 8 * (q > 0)), W.unit(G + S * z * 0.4), W.unit(ax + np.cross(ax, G) * q), (17, 7, 78), patchy)
    for q in range(7):
        w.plate(h0 + G * (186 - 5 * abs(q - 3)) + S * 26 * (q - 3) - ax * (62 - 5 * (q - 3) ** 2), G, ax, (9, 9, 42), patchy)
    w.part = "hat"
    b = h0 + ax * 118
    T.sheet(w, lambda a, r: b + (x * math.cos(a) + y * math.sin(a)) * r + ax * (26 * math.sin(2 * a) * (r / 330) ** 2 - 40 * ((r - 130) / 200) ** 2), [i * math.tau / 26 for i in range(27)], [130, 196, 262, 328], cloth, thick=16, skip=lambda i, j: j == 2 and i % 9 == 4)
    T.turned(w, b, W.unit(ax - S * 0.12), lambda v: (float(np.interp(v, [0, 0.7, 0.9, 1], [158, 128, 84, 20])), 6 + 176 * v), 14, 6, lambda i, j: patchy if j == 0 else cloth, thick=16)
    # crows: one on each arm, one leaving the hat, the rest thinking about it
    w.part = "crow"
    seats = [(sleeve(-1, 0.62) + U * 160, S * 0.5 + G, 0.0), (sleeve(1, 0.55) + U * 160, -S + G * 0.4, 0.0), (sleeve(1, 0.83) + U * 160, G, 0.0)]
    for k in range(8):
        a = 0.8 + k * 0.75
        c = P(math.sin(a) * 830, -250 + 150 * math.sin(k * 2.3), math.cos(a) * 830)
        seats.append((c, np.cross(U, W.unit(c)) + U * 0.25, 0.55))
    for k, (c, go, lift) in enumerate(seats):
        if any(np.linalg.norm(c - np.array(s["pos"])) < 330 for s in SHOTS.values()):
            continue
        go = W.unit(go - U * (go @ U) * (lift == 0))
        up = W.unit(U - go * (U @ go))
        bird(w, c, go, up, 165, patchy, cloth, lift if lift else -0.45)
    # the field, gone back to wood
    w.part = "furrow"
    for r in range(8):
        g = -430 + 123 * r
        for s0 in np.arange(-620, 621, 62):
            if math.hypot(s0, g) < 720:
                w.plate(P(s0, -905 + 16 * math.sin(s0 / 90 + r), g), W.unit(U + G * 0.5 * (-1) ** r), S, (70, 20, 57), hay if r % 2 else patchy)
    w.part = "sapling"
    for k in range(24):
        a = k * W.GOLDEN
        r = 640 * math.sqrt((k + 0.6) / 24)
        foot = P(r * math.cos(a), -890, r * math.sin(a) + 20)
        if abs(foot @ S) < 90 and foot @ G > 300:
            continue
        H = 150 + 80 * math.sin(k * 1.9) + 190 * (r > 560)
        w.rod([foot + U * H * t for t in np.linspace(0, 1, 5)], 16, 16, H / 4, hay)
        for j in range(12):
            o = T.round_about(U, j * W.GOLDEN + k)
            d = W.unit(o + U * 0.5)
            T.leaf(w, foot + U * H * (0.30 + 0.062 * j) + d * 10, d, W.unit(U - d * (U @ d)), 84 - 3 * j, 46, cloth, fold=0.3, thick=11)
        if k % 2:
            w.sow(foot + S * 30, U, W.BED)
    for d in T.spread(16, 87, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(250, 60, 1130).tolist(), "target": P(0, 30, 0).tolist(), "fov": 110},
    "face": {"pos": P(-110, 700, 900).tolist(), "target": P(10, 690, 0).tolist(), "fov": 92},
    "hem": {"pos": P(-250, -700, 860).tolist(), "target": P(0, -330, 0).tolist(), "fov": 104},
    "sleeve": {"pos": P(-1050, 330, 330).tolist(), "target": P(-300, 330, 0).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Allotment", "membrane": "Trellis", "cytoplasm": ("Harvest", "layers"), "sky": "Scarecrows"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "FallFern", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Ant", "Mass"), ("LeafInsect", "Charge"))]
HIVES = []

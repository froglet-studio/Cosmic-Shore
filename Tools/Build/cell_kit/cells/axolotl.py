"""An axolotl curled right round the core, tail over the top, smiling because its face is that shape.

It never grew up, and it has worked out that it does not have to.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "axolotl"
SEED = 457
NAME = "Never Grew Up"
DESCRIPTION = "An axolotl has curled itself round the core with its tail over the top, and is smiling, because its face is that shape. Fly in over its nose, between the six feathered gills that stand up round its head, and along the fin down its back."
PARTS = {"nucleus": "Ark", "membrane": "Waterpark", "cytoplasm": ("Rolledup", "layers"), "sky": "Pleats"}
ORIGIN = {
    "maker": "a living axolotl, at the bottom of the last clean canal",
    "today": "a creature that loses a part of itself goes without it",
    "needs": "a creature that mends: a prism shot off it grows back in a minute or two, so that chasing it for its prisms never ends",
}
Y = W.unit(np.array([0.02, 0.99, -0.08]))
Z = W.unit(np.array([-0.55, 0.0, -0.84]) - Y * (np.array([-0.55, 0.0, -0.84]) @ Y))      # the way it faces
X = np.cross(Y, Z)
SKIN, GILL, WEED = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def animal(w):
    fur = lambda part, body, rows, pane, dom, long=1.12, along=1, sd=0: (setattr(w, "part", part), B.tufts(w, body, rows, pane, dom, along=along, out=0.03, long=long, thick=15, seed=60 + sd))
    freckle = lambda s, f, i, q: W.BLUE if (5 * i + 3 * q) % 17 == 0 else SKIN
    spine = B.path(np.array([hold(at(*p), 640, 960) for p in ((0, -590, 400), (0, -760, 60), (-120, -790, -330), (-330, -480, -690), (-480, 60, -700), (-470, 540, -480), (-300, 790, -130), (-20, 850, 170), (270, 790, 330))]), 120)
    trunk = B.Body(spine, [(0, 178), (0.12, 196), (0.38, 190), (0.55, 128), (0.8, 66), (1, 16)], [(0, 150), (0.12, 172), (0.38, 172), (0.55, 128), (0.8, 78), (1, 20)], back=Y)
    skull = B.Body(B.path([at(0, -610, 330), at(0, -590, 480), at(0, -565, 640), at(0, -545, 775)], 40), [(0, 178), (0.35, 306), (0.72, 292), (0.92, 200), (1, 110)], [(0, 150), (0.35, 178), (0.72, 142), (1, 58)], back=Y)
    for m in (-1, 1):
        f = max(np.linspace(-math.pi, math.pi, 73), key=lambda f: skull.out(0.66, f) @ W.unit(X * m * 0.80 + Y * 0.55 + Z * 0.2))
        q, o = skull.at(0.66, f, 8), skull.out(0.66, f)
        o = W.unit(o + Z * 0.55 + Y * 0.1)
        w.part = "eye"
        w.plate(q + o * 34, o, Y, (46, 16, 46), W.BLUE)
        for i, r in enumerate((46, 72)):
            w.ring(q + o * (23 - 12 * i), o, r, 23, 19, (12, 17)[i], GILL, face="axis")
    w.part = "smile"
    line = []
    for q in np.linspace(-1.28, 1.28, 40):
        line.append(at(330 * math.sin(q), -588 + 62 * (abs(q) / 1.28) ** 2.4, 560 + 262 * math.cos(q)))
    w.rod(W.resample(np.array(line), 38), 24, 20, 37, GILL, normal=Z)
    fur("head", skull, 15, 42, freckle, sd=1)
    for m in (-1, 1):                                                      # three gills a side, feathered along the back edge
        for k, (tx, ty, tz) in enumerate(((560, 60, 640), (850, -190, 520), (830, -560, 330))):
            a = at(m * 235, -500 - 40 * k, 430 - 45 * k)
            b = hold(at(m * tx, ty, tz), 520, 1095)
            mid = (a + b) / 2 + Y * (80 - 60 * k) + X * m * 60
            stem = W.resample(np.array([hold(p, 500, 1100) for p in B.bezier([a, mid, b], 40)]), 33)
            w.part = "gill"
            for i, p in enumerate(stem[:-1]):
                g = W.unit(stem[i + 1] - p)
                w.ring(p, g, 34 * (1 - 0.65 * i / len(stem)) + 6, 31, 15, 6, SKIN)
            w.part = "feather"
            for i in range(3, len(stem) - 1):
                s = i / len(stem)
                g = W.unit(stem[i + 1] - stem[i - 1])
                o = W.unit(Z - g * (Z @ g))
                x = W.unit(np.cross(o, g))
                L = 175 * math.sin(math.pi * min(1, 0.22 + 0.72 * s))
                for h in (-1, 1):
                    d = W.unit(x * h + g * 0.55 - Z * 0.25)
                    root = stem[i] + d * 26
                    w.rod([hold(root + d * e - Y * 0.0008 * e * e, 480, 1130) for e in np.linspace(0, L, 5)], 23, 27, L / 4 * 0.95, W.BLUE if i % 4 == 0 else GILL, normal=o, taper=lambda u: 1.2 - 0.6 * u)
    # the fin: from behind the head, right along the back and round the tail
    w.part = "fin"
    for i in range(74):
        s = 0.10 + 0.89 * i / 73
        t = W.unit(spine(min(1, s + 0.01)) - spine(max(0, s - 0.01)))
        for h, f in ((1, 0.0), (-1, math.pi)):
            if h < 0 and s < 0.52:
                continue
            o = trunk.out(s, f)
            L = (30 + 135 * math.sin(math.pi * min(1, max(0, (s - 0.05) * 1.02))) ** 0.8) * (1 if h > 0 else 0.7) * (1.0 if s > 0.45 else 0.45)
            root = trunk.at(s, f, 10)
            for q in range(2):
                p = root + W.unit(o + t * 0.45) * L * (q + 0.5) / 2
                if 480 < np.linalg.norm(p) < 1130:
                    w.plate(p, np.cross(o, t), W.unit(o + t * 0.45), (25, 24, L / 2 * 0.92), W.BLUE if i % 5 == 0 else GILL)
    fur("body", trunk, 50, 42, freckle, sd=2)
    for k, (s, m, foot) in enumerate(((0.07, -1, (-470, -790, 560)), (0.07, 1, (470, -790, 560)), (0.40, -1, (-760, -700, -330)), (0.40, 1, (250, -880, -520)))):
        f = max(np.linspace(-math.pi, math.pi, 73), key=lambda f: trunk.out(s, f) @ W.unit(at(*foot) - trunk.path(s)))
        a, e = trunk.at(s, f, -20), hold(at(*foot), 520, 1080)
        leg = B.Body(B.path(np.array([hold(q, 520, 1080) for q in B.bezier([a, (a + e) / 2 + Y * 70, e], 24)])), [(0, 74), (0.5, 50), (1, 40)])
        fur("leg", leg, 10, 32, lambda s_, f_, i, q: SKIN, sd=4 + k)
        w.part = "toe"
        d0 = W.unit(e - a)
        d0 = W.unit(d0 - W.unit(e) * (d0 @ W.unit(e)) * 0.8)
        x = np.cross(W.unit(e), d0)
        for j in range(4):
            b = (j - 1.5) * 0.44
            d = W.unit(d0 * math.cos(b) + x * math.sin(b))
            w.rod([hold(e + d * L, 480, 1125) for L in (30, 62, 94, 122)], 23, 22, 31, SKIN, normal=W.unit, taper=lambda u: 1.2 - 0.6 * u)
    w.sow(trunk.at(0.3, 0, 16), trunk.out(0.3, 0), W.CLIMB)


def canal(w):
    """The bottom of the canal: weed in long ribbons, all leaning with what little current there is."""
    rm = D.Room(w)
    n = 0
    for i, d in enumerate(W.fibonacci(680)):
        if d @ Y > -0.30 or (d @ Z > 0.55):
            continue
        u = W.unit(Y - d * (Y @ d))
        x = np.cross(d, u)
        L = 380 + 150 * math.sin(i * 1.7)
        P = []
        for t in np.linspace(0, 1, 12):
            q = d * (1138 - 150 * t) + u * L * t + x * (70 * t * t + 34 * math.sin(6 * t + i))
            P.append(hold(q, 520, 1138))
        run = [p for p in W.resample(np.array(P), 48) if rm.free(p, 22, 4)]
        if len(run) < 4 or max(np.linalg.norm(run[j + 1] - run[j]) for j in range(len(run) - 1)) > 70:
            continue
        w.part = "weed"
        w.rod(run, 38, 8, 47, W.BLUE if i % 6 == 0 else WEED, normal=W.unit, taper=lambda t: 0.75 + 0.7 * math.sin(math.pi * min(1, t * 0.9 + 0.12)))
        if n % 9 == 0:
            w.sow(run[0] * 0.97, -d, W.CLIMB)
        n += 1
    w.part = "bubble"
    for k in range(9):
        c = hold(at(150 + 40 * math.sin(k * 2), -330 + 135 * k, 800 - 30 * k), 520, 1080)
        if rm.free(c, 40, 4):
            r = 16 + 3 * k
            for z, q in ((-0.6, 0.8), (0, 1), (0.6, 0.8)):
                w.ring(c + Y * r * z, Y, r * q, r * 0.55, 9, 9, W.BLUE)


def build(w):
    animal(w)
    canal(w)
    B.first(w, "eye", "smile", "gill", "toe", "head", "feather", "fin", "leg", "body")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 90, 1150).tolist(), "target": at(0, -130, 0).tolist(), "fov": 108},
    "face": {"pos": at(-60, -230, 1130).tolist(), "target": at(0, -470, 560).tolist(), "fov": 88},
    "tail": {"pos": at(-900, 560, 260).tolist(), "target": at(-60, 160, -120).tolist(), "fov": 104},
    "above": {"pos": at(330, 1040, 330).tolist(), "target": at(0, 0, 40).tolist(), "fov": 108},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Frogspawn", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Axolotl", "Mass"), ("Daphne", "Time"), ("Polliwog", "Space"), ("Crayfish", "Charge"))]
HIVES = []

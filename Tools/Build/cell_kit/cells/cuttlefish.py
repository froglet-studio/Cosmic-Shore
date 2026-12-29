"""A cuttlefish holding the core in eight arms, with the stripes running down its back to keep it quiet.

The stripes are not a pattern. They are a performance, and it is colour-blind.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "cuttlefish"
SEED = 461
NAME = "Look Into My Eyes"
DESCRIPTION = "A cuttlefish has wrapped itself round the core and is holding it still in eight banded arms while the stripes run down its back. Fly the ripples of the fin that goes right round it, along the bands, and in past an eye shaped like a W."
PARTS = {"nucleus": "Andtheotherseven", "membrane": "Eighthands", "cytoplasm": ("Copepod", "layers"), "sky": "Tentacles"}
ORIGIN = {
    "maker": "a living cuttlefish, which has very nearly got its lunch to come to it",
    "today": "a hunter wins by being faster",
    "needs": "a hunter that sends bands of colour down its own prisms, and holds still any creature that is facing it, for as long as the bands keep moving",
}
Y = W.unit(np.array([0.22, 0.95, 0.20]))
Z = W.unit(np.array([0.15, 0.0, 0.98]) - Y * (np.array([0.15, 0.0, 0.98]) @ Y))        # the open side
X = np.cross(Y, Z)
BAND, SKIN, FIN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def cyl(a, r, y):
    """`a` round the core from the open side."""
    return (X * math.sin(a) + Z * math.cos(a)) * r + Y * y


def body(w):
    line = B.path(np.array([cyl(a, r, y) for a, r, y in ((1.30, 800, 30), (1.7, 800, 60), (2.3, 805, 40), (2.9, 805, 10), (3.5, 800, 0), (4.0, 790, 10), (4.35, 780, 20))]), 120)
    # wide up and down, so that its back faces the core and its fins stand above and below
    tall = [(0, 190), (0.12, 262), (0.45, 300), (0.75, 236), (0.93, 110), (1, 30)]
    deep = [(0, 130), (0.12, 172), (0.45, 186), (0.75, 150), (0.93, 80), (1, 26)]
    hood = B.Body(line, tall, deep, back=-W.unit(cyl(2.8, 1, 0)))
    n = 46
    w.part = "mantle"
    for i in range(n):                                                      # bands that run round it, bent like a chevron
        s = (i + 0.5) / n
        per = 2 * math.pi * 0.5 * (np.interp(s, [q[0] for q in tall], [q[1] for q in tall]) + np.interp(s, [q[0] for q in deep], [q[1] for q in deep]))
        m = max(6, int(per / 49))
        for k in range(m):
            f = 2 * math.pi * (k + 0.5 * (i % 2)) / m
            c, o = hood.at(s, f, 8), hood.out(s, f)
            t = W.unit(line(min(1, s + 0.01)) - line(max(0, s - 0.01)))
            t = W.unit(t - o * (t @ o))
            phase = s * 11 + 0.55 * abs(math.sin(f)) - 0.4 * math.sin(5 * s)
            band = phase % 1.0
            w.plate(c, o, t, (per / m * 0.90, 16, 1310 * 1.75 / n * 0.90), W.BLUE if band < 0.16 else BAND if band < 0.58 else SKIN)
    for h in (-1, 1):                                                       # the fin: one ribbon, rippling, all the way round
        P = []
        for t in np.linspace(0.05, 0.99, 170):
            f = max((h * math.pi / 2, -h * math.pi / 2), key=lambda f: hood.out(0.4, f) @ (Y * h))
            P.append((t, hood.at(t, f, 6), hood.out(t, f)))
        w.part = "fin"
        L = np.cumsum([0] + [np.linalg.norm(P[i + 1][1] - P[i][1]) for i in range(len(P) - 1)])
        for i, l in enumerate(np.arange(14, L[-1], 29)):
            j = int(np.searchsorted(L, l))
            t, c, o = P[min(j, len(P) - 1)]
            g = W.unit(line(min(1, t + 0.01)) - line(max(0, t - 0.01)))
            x = W.unit(np.cross(o, g))
            wave = math.sin(l * 0.0185)
            wide = 172 * math.sin(math.pi * min(1, 0.08 + 0.88 * t)) ** 0.5
            for q in range(3):
                e = (q + 0.5) / 3
                d = W.unit(o + x * wave * 0.85 * e)
                p = c + o * wide * e * 0.95 + x * wave * 62 * e * e
                if 480 < np.linalg.norm(p) < 1135:
                    w.plate(p, np.cross(d, g), d, (26, 12, wide / 3 * 0.92), W.BLUE if q == 2 else FIN)
    return line


def head_(w):
    c0, c1 = cyl(1.32, 800, 30), cyl(0.92, 770, 0)
    skull = B.Body(B.path(np.array([cyl(1.36, 800, 34), cyl(1.18, 800, 18), cyl(0.98, 780, 4), cyl(0.84, 760, -4)]), 40), [(0, 170), (0.4, 196), (0.8, 170), (1, 120)], [(0, 130), (0.4, 158), (0.8, 146), (1, 110)], back=Y)
    front = W.unit(c1 - c0)
    for look in (W.unit(Z * 0.9 + Y * 0.16 + X * 0.35), W.unit(-W.unit(cyl(1.15, 1, 0)) + Y * 0.12)):       # one eye for us, one for the core
        f = max(np.linspace(-math.pi, math.pi, 73), key=lambda f: skull.out(0.5, f) @ look)
        q, o = skull.at(0.5, f, 8), skull.out(0.5, f)
        g = W.unit(front - o * (front @ o))
        u = np.cross(o, g)
        if u @ Y < 0:
            u = -u
        w.part = "eye"
        for i in range(-6, 7):                                             # the W
            yy = 24 * abs(abs(i) - 3) - 36
            w.plate(q + o * 34 + g * i * 13 + u * yy, o, u, (12, 14, 38), W.BLUE)
        for i, r in enumerate((88, 112, 136)):
            w.ring(q + o * (20 - 17 * i), o, r, 23, 18, 19 + 5 * i, (FIN, BAND, FIN)[i], face="axis")
    w.part = "head"
    B.tufts(w, skull, 10, 42, lambda s, f, i, q: BAND if i % 4 == 0 else SKIN, along=1, out=0.03, long=1.1, thick=16, seed=9)


def arms(w):
    """Four over and four under, each banded, with its suckers on the core."""
    for k in range(8):
        lat = (0.98, 0.70, 0.44, 0.20, -0.20, -0.44, -0.70, -0.98)[k]
        reach = (2.15, 1.75, 1.35, 1.0, 1.0, 1.4, 1.8, 2.2)[k]
        root = cyl(0.86, 760, 150 * math.sin(lat * 1.3))
        P = [root]
        for t in np.linspace(0.12, 1, 40):
            a = 0.80 - reach * t
            la = lat * (0.25 + 0.75 * min(1, t * 2.2)) * (1 - 0.30 * max(0, t - 0.6))
            r = 760 - 212 * min(1, t * 1.8) + 40 * max(0, t - 0.8) * 5 * (1 if k % 2 else 0.3)
            P.append(((X * math.sin(a) + Z * math.cos(a)) * math.cos(la) + Y * math.sin(la)) * r)
        line = W.resample(np.array([hold(p, 512, 1100) for p in P]), 33)
        n = len(line)
        for i in range(1, n - 1):
            s = i / n
            o, g = W.unit(line[i]), W.unit(line[i + 1] - line[i - 1])
            x = W.unit(np.cross(o, g))
            r = 46 * (1 - 0.74 * s)
            w.part = "arm"
            for j in range(5):
                b = (j - 2) * 0.72
                d = o * math.cos(b) + x * math.sin(b)
                w.plate(line[i] + d * r, d, g, (r * 0.62 + 2, 13, 31), BAND if i % 6 < 2 else SKIN)
            if i % 2 == 0 and s < 0.9:
                w.part = "sucker"
                for h in (-1, 1):
                    c = line[i] + x * h * r * 0.42 - o * 4
                    if np.linalg.norm(c) > 494:
                        w.plate(c, -o, g, (r * 0.42 + 3, 17, 20), FIN)


def sand(w):
    """Rippled sand under it, and a scatter of weed."""
    rm = D.Room(w)
    w.part = "sand"
    n = 0
    for d in W.fibonacci(3600):
        if d @ Y > -0.60 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        q = 17 * (d @ X) + 1.3 * math.sin(6 * (d @ Z))
        p = d * (1134 + 9 * math.sin(q))
        if not rm.free(p, 24, 3):
            continue
        g = W.unit(X - d * (X @ d))
        w.plate(p, W.unit(-d - g * 0.36 * math.cos(q)), np.cross(d, g), (48, 14, 52), W.BLUE if math.sin(q) > 0.88 else FIN)
        if n % 60 == 0:
            w.sow(p - d * 24, -d, W.CLIMB)
        n += 1


def build(w):
    head_(w)
    arms(w)
    body(w)
    sand(w)
    B.first(w, "eye", "sucker", "arm", "head", "fin", "mantle")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 200, 1110).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "eye": {"pos": at(930, 420, 560).tolist(), "target": at(640, 0, 330).tolist(), "fov": 88},
    "back": {"pos": at(-60, 900, -330).tolist(), "target": at(0, -40, -560).tolist(), "fov": 108},
    "side": {"pos": at(-1010, 330, 330).tolist(), "target": at(0, 0, -100).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Coral", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaFan", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Cuttlefish", "Charge"), ("Angelfish", "Space"), ("Krill", "Mass"), ("Scallop", "Time"))]
HIVES = []

"""A wobbegong lying over the core like a rug that somebody has thrown over a chair.

It is a shark. It is not doing anything. It has been not doing anything for days.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wobbegong"
SEED = 1159
NAME = "Mind the Rug"
DESCRIPTION = "It has a pattern like a good carpet, and it has a fringe. It lies on whatever there is and takes the shape of it, and things walk about on it. Little fish come and look at the fringe, because the fringe looks like something to eat. It is not a clever plan. It does not need to be, because it has all week. The core was the only lump on this part of the reef. Go in under the edge, where it does not touch, and round the core in the dark, and be careful which end you come out."
PARTS = {"nucleus": "Submarine", "membrane": "Bigtank", "cytoplasm": ("Eelgrass", "streams"), "sky": "River"}
ORIGIN = {
    "maker": "a living wobbegong on a reef",
    "today": "a shark goes, or it sinks",
    "needs": "a creature that takes the shape of what it lies on, and has a fringe round its mouth",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
REEF, HIDE, RUG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def spread(s, u):
    """The rug. `s` runs from the nose to the tail over the top of the core, `u` from one edge to the other."""
    wide = np.interp(s, [0, 0.06, 0.18, 0.32, 0.45, 0.6, 0.8, 1.0], [380, 540, 640, 600, 460, 360, 200, 60])
    R = 590 + 60 * math.sin(s * 9)
    th = 1.46 - 3.2 * s                                                    # down the front, over the top, down the back
    c = at(120 * math.sin(s * 5), math.cos(th) * R, math.sin(th) * R * 1.12)
    bend = u * wide / 560                                                  # and it hangs down at the sides
    side = at(math.sin(bend) * 640, 0, 0)
    drop = (1 - math.cos(bend)) * 520
    return c + side - Y * drop * (0.55 + 0.45 * abs(math.cos(th))) + W.unit(at(0, c[1], c[2])) * 26 * math.sin(u * 5 + s * 14) * abs(u)


def rug(w):
    rows = 46
    for i in range(rows):
        s = (i + 0.5) / rows
        L = np.linalg.norm(spread(s, 0.95) - spread(s, 0)) * 2
        n = max(3, int(L / 62))
        for q in range(n):
            u = (q + 0.5) / n * 2 - 1
            p = spread(s, u)
            du = spread(s, u + 1 / n) - spread(s, u - 1 / n); ds = spread(min(1, s + 0.5 / rows), u) - spread(max(0, s - 0.5 / rows), u)
            nn = W.unit(np.cross(du, ds)); nn = nn if nn @ p > 0 else -nn
            band = math.sin(s * 34 + 1.6 * math.sin(u * 4))                # saddles, with pale spots in them
            dot = math.sin(u * 11 + 2 * s) * math.sin(s * 40)
            w.part = "rug"
            w.plate(hold(p, 470, 1125), nn, W.unit(ds), (np.linalg.norm(du) * 0.88, 26, np.linalg.norm(ds) * 0.88), W.BLUE if dot > 0.72 else HIDE if band > 0.35 else RUG)
    for i in range(6, rows - 3):                                           # the edge of it, a little thicker
        s = (i + 0.5) / rows
        for m in (-1, 1):
            p = spread(s, m * 1.05); g = W.unit(spread(s + 0.01, m * 1.05) - spread(s - 0.01, m * 1.05))
            w.part = "edge"
            w.plate(hold(p, 470, 1128), W.unit(p), g, (30, 34, np.linalg.norm(spread(s + 0.5 / rows, m) - spread(s - 0.5 / rows, m)) * 0.88), W.BLUE if i % 3 == 0 else HIDE)
    for s, k in ((0.44, 1.0), (0.60, 0.8)):                                # two fins, folded over
        for m in (-1, 1):
            r = spread(s, m * 0.25); o = W.unit(r)
            g = W.unit(spread(s + 0.02, m * 0.25) - r)
            if m > 0:
                continue
            for j in range(6):
                for e in range(4 - j // 2):
                    w.part = "fin"
                    w.plate(hold(r + o * (40 + 38 * j) * k + g * (40 * e + 26 * j), 480, 1132), W.unit(np.cross(o, g)), o, (36, 20, 34), W.BLUE if j == 5 else HIDE)
    for m in (-1, 1):                                                      # wide fins, spread on the floor
        for q in range(9):
            a = -0.7 + 0.26 * q
            r = spread(0.24, m * 1.0)
            d = W.unit(at(m * math.cos(a), -0.42, math.sin(a)))
            w.part = "wing"
            w.rod([hold(r + d * (50 + 40 * j) - Y * 4 * j * j, 480, 1130) for j in range(7)], 48, 18, 39, lambda j, *_: W.BLUE if j == 4 else RUG if j % 2 else HIDE, normal=W.unit(Y + Z * 0.2), taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t))


def front(w):
    """The end to be careful of."""
    n = 25
    for i in range(n):                                                     # the fringe
        u = (i + 0.5) / n * 2 - 1
        r = spread(0.015, u); L = 3 + (i * 7) % 4
        d0 = W.unit(at(0.5 * u, -0.86, 0.45))
        for k in (0, 1, -1):
            if k and L < 5:
                continue
            c = r + d0 * (0 if k == 0 else 70)
            d = W.unit(d0 + at(0.7 * k, 0.1, 0.1))
            w.part = "tassel"
            w.rod([hold(c + d * (20 + 34 * j) + at(8 * math.sin(i + j), 0, 0), 480, 1136) for j in range(L - 2 * abs(k))], 34, 20, 33, lambda j, *_: W.BLUE if j % 3 == 1 else RUG, normal=Z, taper=lambda t: 1.25 - 0.8 * t)
    for e, dom in ((0, W.BLUE), (1, REEF)):                                # a very wide mouth
        for i in range(17):
            u = (i + 0.5) / 17 * 1.7 - 0.85
            p = spread(0.05, u) * 1.0 + at(0, -46 - 40 * e - 60 * u * u, 40 - 26 * e)
            g = W.unit(spread(0.05, u + 0.05) - spread(0.05, u - 0.05))
            w.part = "mouth"
            w.plate(hold(p, 470, 1134), W.unit(at(0.3 * u, -0.25, 1)), g, (34, 26, 52), dom)
    for m in (-1, 1):
        r = spread(0.15, m * 0.36); o = W.unit(r + X * m * 200); g = W.unit(np.cross(o, X))
        s_ = np.cross(g, o)
        w.part = "eye"
        for k in range(10):
            a = k / 10 * math.tau
            w.plate(hold(r + o * 40 + (s_ * math.cos(a) * 1.3 + g * math.sin(a)) * 56, 480, 1136), o, W.unit(-s_ * math.sin(a) + g * math.cos(a)), (30, 34, 38), HIDE)
        w.plate(hold(r + o * 56, 480, 1136), o, s_, (50, 30, 84), REEF)
        w.plate(hold(r + o * 78, 480, 1136), o, s_, (18, 18, 56), W.BLUE)


def reef(w):
    for i in range(430):
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 430)
        x, z = r * math.cos(a), r * math.sin(a)
        y = -770 + 60 * math.sin(x * 0.009) * math.cos(z * 0.011) - 0.00012 * r * r
        p = at(x, y, z)
        if np.linalg.norm(p) > 1120:
            continue
        w.part = "reef"
        w.plate(p, W.unit(Y + 0.5 * at(math.sin(i * 2.1), 0, math.cos(i * 3.3))), at(1, 0.1, 0.3), (70, 18, 70), W.BLUE if i % 6 == 0 else REEF)
    for k in range(13):                                                    # branching corals round about
        a = k / 13 * math.tau + 0.24
        c = at(780 * math.cos(a), -740, 780 * math.sin(a))
        for f in range(5):
            d = W.unit(at(math.cos(a) * 0.1 + 0.6 * math.cos(f * 1.26), 1.2, math.sin(a) * 0.1 + 0.6 * math.sin(f * 1.26)))
            w.part = "coral"
            w.rod([hold(c + d * 38 * j, 480, 1120) for j in range(5 + (k + f) % 3)], 38, 34, 36, lambda j, *_: W.BLUE if j % 3 == 2 else REEF, normal=Z, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    front(w)
    rug(w)
    reef(w)
    B.first(w, "eye", "mouth", "tassel", "fin", "wing", "edge", "rug", "coral", "reef")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "front": {"pos": at(520, 560, 940).tolist(), "target": at(0, 220, 360).tolist(), "fov": 100},
    "over": {"pos": at(-700, 900, -60).tolist(), "target": at(0, 120, 0).tolist(), "fov": 112},
    "under": {"pos": at(820, -260, 680).tolist(), "target": at(0, 60, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaFan", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wobbegong", "Mass"), ("Minnow", "Charge"), ("Seahorse", "Time"), ("Cuttlefish", "Space"))]
HIVES = []

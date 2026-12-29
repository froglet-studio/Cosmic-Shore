"""A tuatara from above, with the core for the third eye on the top of its head.

It is not a lizard. It has outlived everybody who could have told you what it is.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tuatara"
SEED = 1166
NAME = "It Has One More Than You Do"
DESCRIPTION = "There is an eye in the top of its head. It has a lens, and a back to it, and it works, more or less. By the time it is grown up there is skin over it, and it goes on looking up through the skin, and what it can see is whether it is daytime. It breathes about seven times an hour. Its relations were all here before the dinosaurs and none of them have come to anything since. Land on the end of its nose, go up between its eyes, round the core, and down along the spines."
PARTS = {"nucleus": "Pincushion", "membrane": "Dragonsiege", "cytoplasm": ("Drought", "layers"), "sky": "River"}
ORIGIN = {
    "maker": "a living tuatara at the mouth of its burrow",
    "today": "two eyes are enough",
    "needs": "a creature with an eye in the top of its head that can only see whether it is day",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FERN, SPINE, HIDE = W.TEAMS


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


def top(u, v):
    """The top of its head. `v` runs from the tip of the nose (0) to the neck (1), `u` from side to side."""
    y = -930 + 1560 * v
    wide = float(np.interp(v, [0, 0.05, 0.2, 0.32, 0.45, 0.62, 0.82, 1.0], [80, 220, 440, 640, 720, 770, 740, 520]))
    x = wide * math.sin(u * 1.45)
    z = 60 + 330 * max(0.0, 0.62 - v) ** 1.3 - 350 * (1 - math.cos(u * 1.45)) - 420 * max(0.0, v - 0.72) + 90 * math.exp(-((v - 0.31) / 0.10) ** 2) * math.exp(-((abs(u) - 0.68) / 0.22) ** 2)
    return at(x, y, z)


def head(w):
    E = [top(m * 0.68, 0.31) for m in (-1, 1)]
    nv = 30
    for j in range(nv):
        v = (j + 0.5) / nv
        a = top(-1, v); b = top(1, v)
        span = sum(np.linalg.norm(top(-1 + (i + 1) / 12, v) - top(-1 + i / 12, v)) for i in range(24))
        n = max(4, int(span / 58))
        for i in range(n):
            u = -1 + 2 * (i + 0.5 + 0.25 * (j % 2)) / (n + 0.25)
            p = top(u, v)
            r = math.hypot(p @ X, p @ Y)
            if np.linalg.norm(p) < 480 or r < 430 or min(np.linalg.norm(p - e) for e in E) < 136:
                continue
            du = top(u + 0.02, v) - p; dv = top(u, v + 0.01) - p
            nn = W.unit(np.cross(du, dv)); nn = nn if nn @ Z > 0 else -nn
            mouth = abs(u) > 0.90
            stripe = abs(math.sin(v * 15 + abs(u) * 4)) > 0.93
            w.part = "lip" if mouth else "head"
            w.plate(hold(p, 480, 1130), nn, W.unit(dv), (span / n * 0.88, 14, 46), W.BLUE if stripe or r < 480 else SPINE if mouth else HIDE)
    for m, e in zip((-1, 1), E):                                           # the two everybody has
        o = W.unit(at(m * 0.55, 0.05, 1)); s_ = W.unit(np.cross(Y, o)); v_ = np.cross(o, s_)
        for r, n, dom, up, sz in ((112, 15, SPINE, 30, 46), (70, 10, FERN, 48, 42), (30, 5, FERN, 60, 34), (0, 1, SPINE, 82, 96)):
            for k in range(n):
                a = k / n * math.tau + (math.pi / 2 if n == 2 else 0)
                d = s_ * math.cos(a) + v_ * math.sin(a)
                w.part = "eye"
                w.plate(hold(e + o * up + d * r, 480, 1130), o, s_ * -math.sin(a) + v_ * math.cos(a), (40, 26, sz * 0.92), dom)
        n_ = top(m * 0.42, 0.05)
        w.part = "nostril"
        w.plate(hold(n_ + Z * 34, 480, 1130), Z, Y, (30, 24, 44), W.BLUE)
    for k in range(26):                                                    # and the lid of the third, all the way round it
        a = k / 26 * math.tau
        d = at(math.cos(a), math.sin(a), 0)
        w.part = "lid"
        w.plate(d * 484 + Z * 30, W.unit(Z + d * 0.6), at(-math.sin(a), math.cos(a), 0), (44, 50, math.tau * 484 / 26 * 0.86), W.BLUE if k % 13 == 6 else SPINE)


def body(w):
    P = curve([at(0, 600, -420), at(40, 790, -540), at(160, 700, -760), at(330, 330, -900), at(280, -140, -900), at(-60, -480, -820), at(-470, -560, -640), at(-820, -420, -420), at(-960, -60, -230), at(-930, 260, -60)], 640, 960, 48)
    k = [(0, 330), (0.12, 250), (0.35, 235), (0.55, 170), (0.75, 100), (1, 26)]
    b = B.Body(B.path(P), k, [(s, r * 0.72) for s, r in k])
    skin(w, b, len(P), 60, 12, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 and q % 2 else HIDE))
    for i in range(1, 2 * len(P) - 6):                                     # soft white spines down the middle
        s = i / (2 * len(P))
        L = float(np.interp(s, [0, 0.06, 0.12, 0.25, 0.4, 0.8, 1], [60, 130, 60, 130, 150, 70, 30]))
        o = b.out(s, 0); g = W.unit(b.path(min(1, s + 0.01)) - b.path(max(0, s - 0.01)))
        for r in range(max(1, int(L / 40))):
            p = b.at(s, 0, 26 + 38 * r)
            if 480 < np.linalg.norm(p) < 1134:
                w.part = "spine"
                w.plate(p, np.cross(o, g), W.unit(o - g * 0.3), (34 - 5 * r, 32, 36), W.BLUE if r == int(L / 40) - 1 and i % 2 else SPINE)
    for m in (-1, 1):                                                      # front feet, either side of the chin
        A = [at(m * 640, 330, -560), at(m * 900, 60, -440), at(m * 930, -330, -240), at(m * 800, -600, -120)]
        C = W.resample(np.array([hold(p, 520, 1080) for p in A]), 40)
        w.part = "arm"
        w.rod(C, 130, 50, 38, lambda i, *_: W.BLUE if i % 4 == 3 else HIDE, normal=Z, taper=lambda t: 1.2 - 0.45 * t)
        for q in range(5):
            a = -0.7 + 0.35 * q
            d = W.unit(at(math.sin(a) * 0.9 - m * 0.2, -math.cos(a), 0.15))
            w.part = "toe"
            w.rod([hold(C[-1] + d * (52 + 34 * j), 480, 1125) for j in range(5)], 34, 24, 33, lambda j, *_: SPINE if j == 4 else HIDE, normal=Z)


def ferns(w):
    for q, d in enumerate(W.fibonacci(1300)):
        if d @ Y > -0.62 or d @ Z > -0.25:
            continue
        p = d * (1086 + 20 * math.sin(q * 2.1))
        w.part = "ground"
        w.plate(p, -d, W.unit(np.cross(d, X)), (84, 24, 84), W.BLUE if q % 8 == 0 else FERN)
    for x, y, z, tx in ((-1010, -160, 60, 1), (1010, -180, 80, -1), (-830, -640, 260, 1), (820, -660, 280, -1), (-620, 860, -80, 1), (640, 850, -60, -1)):
        c = hold(at(x, y, z), 480, 1090); g = W.unit(at(tx * 0.35, 0.8 if y < 0 else -0.8, 0.45))
        for r in range(9):
            q = c + g * 42 * r - Z * 3.0 * r * r + X * tx * 2.0 * r * r
            if not 520 < np.linalg.norm(q) < 1125:
                continue
            w.part = "stalk"
            w.plate(q, Z, g, (18, 18, 38), W.BLUE)
            for e in (-1, 1):
                L = 150 * (1 - r / 10)
                s_ = W.unit(np.cross(g, Z)) * e
                w.part = "frond"
                w.plate(hold(q + (s_ + g * 0.4) * (L / 2 + 14), 480, 1134), Z, W.unit(s_ + g * 0.4), (30, 16, L), FERN)


def build(w):
    head(w)
    body(w)
    ferns(w)
    B.first(w, "eye", "nostril", "lid", "toe", "arm", "lip", "head", "spine", "body", "stalk", "frond", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "nose": {"pos": at(420, -560, 900).tolist(), "target": at(0, -120, -60).tolist(), "fov": 108},
    "side": {"pos": at(-1000, 300, 520).tolist(), "target": at(0, 60, -200).tolist(), "fov": 112},
    "back": {"pos": at(820, 700, -330).tolist(), "target": at(60, 40, -420).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maidenhair", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Moth", "Charge"), ("VelvetWorm", "Time"), ("Beetle", "Space"))]
HIVES = []

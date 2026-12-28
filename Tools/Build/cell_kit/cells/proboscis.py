"""A proboscis monkey, face on, and the core is his nose.

He has to hold it out of the way to eat.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "proboscis"
SEED = 1246
NAME = "It Gets in the Way of Dinner"
DESCRIPTION = "It grows all his life. When he is old it hangs down past his mouth and he has to push it to one side to get a leaf in. When he shouts it stands straight out. All the lady monkeys think that it is wonderful, and the bigger the better, so here it is, and the rest of him is only there to carry it. He can swim, too, and drops out of trees into the river from forty feet up, flat on his front. Come in over the top of the nose, between the eyes, round under it to the mouth, and out past the leaf."
PARTS = {"nucleus": "Youmissedabit", "membrane": "Elevenofthem", "cytoplasm": ("Tropics", "even"), "sky": "Somebodywillbethere"}
ORIGIN = {
    "maker": "a living proboscis monkey in a mangrove by a river",
    "today": "a creature has a nose for finding things",
    "needs": "a creature who has one to be looked at",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MANGROVE, SKIN, FUR = W.TEAMS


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


def face(w):
    for q, d in enumerate(W.fibonacci(1500)):                              # the bare part, a dish of skin that the nose comes out of
        x, y, z = d @ X, d @ Y, d @ Z
        if z < -0.10 or z > 0.80 or x * x / 0.72 + (y - 0.10) ** 2 / 0.86 > 1.0 or (z > 0.62 and y < 0.3):
            continue
        w.part = "skin"
        w.plate(d * (508 + 26 * math.sin(3.2 * y)), d, W.unit(np.cross(d, X)), (47, 40, 47), W.BLUE if q % 13 == 0 else SKIN)
    for m in (-1, 1):
        o = at(m * 200, 450, 470); n_ = W.unit(at(m * 0.22, 0.10, 1.0)); a_ = W.unit(np.cross(n_, Y)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, o, (a_, b_, n_), (100, 92, 70), 60, (34, 26, 34), lambda q, d: W.BLUE if math.hypot(d[0], d[1]) < 0.55 else SKIN, keep=lambda d: d[2] > 0.1)
        for r, (rr, dm, part) in enumerate(((124, FUR, "lid"), (160, SKIN, "lid"))):
            for q in range(18 + 5 * r):
                t = q / (18 + 5 * r) * math.tau; g = a_ * math.cos(t) * 1.12 + b_ * math.sin(t); w.part = part
                w.plate(hold(o + g * rr + n_ * (26 - 20 * r), 474, 1130), n_, W.unit(g), (33, 30, 32), W.BLUE if r == 1 and q % 4 == 0 else dm)
        Q = curve([at(m * 50, 620, 500), at(m * 210, 690, 470), at(m * 400, 590, 400)], 500, 1100, 30); w.part = "brow"
        w.rod(Q, 62, 40, 29, lambda j, *_: W.BLUE if j % 5 == 4 else FUR, normal=Z)
        for q in range(15):                                                # ears
            t = q / 15 * math.tau; w.part = "ear"
            w.plate(hold(at(m * 640, 330, 60) + X * m * 74 * math.cos(t) + Y * 104 * math.sin(t), 474, 1130), Z, W.unit(X * m * 74 * math.cos(t) + Y * 104 * math.sin(t)), (40, 34, 44), SKIN)
    for r, (y0, dy) in enumerate(((-470, 0), (-560, 1))):                  # a wide mouth, underneath, on its way to the leaf
        P = curve([at(-330, y0 + 100, 380), at(-150, y0 - 20 * dy, 500), at(150, y0 - 20 * dy, 500), at(330, y0 + 100, 380)], 500, 1100, 32); w.part = "lip"
        w.rod(P, 50, 44, 31, lambda j, *_, r=r: W.BLUE if j % 6 == 3 else (SKIN, FUR)[r], normal=Z)


def hair(w):
    """Combed forward on top like a cap, and out at the sides like a collar."""
    n = 0
    for ring in range(6):
        c = 20 + 4 * ring
        for q in range(c):
            a = (q + 0.5 * (ring % 2)) / c * math.tau; e = math.sin(a) * X + math.cos(a) * Y
            if math.cos(a) < -0.72 or ring > 3 and math.cos(a) < 0.1:
                continue
            th = 1.60 - 0.11 * ring if math.cos(a) > 0.1 else 1.62 + 0.20 * ring; b = (Z * math.cos(th) + e * math.sin(th)) * (560 + 22 * ring); g = W.unit(Z * (0.30 if math.cos(a) > 0.25 else 0.15) + e * 1.05 - Y * 0.15)
            L = 6 + n % 3; n += 1; w.part = "hair"
            w.rod([hold(b + g * (10 + 36 * i) + e * 3 * i * i, 480, 1120) for i in range(L)], 58, 22, 36, lambda i, *_, L=L: W.BLUE if i == L - 1 or i == 2 else FUR, normal=W.unit(np.cross(g, np.cross(e, Z))), taper=lambda t: 1.2 - 0.6 * t)


def rest(w):
    P = curve([at(0, -500, -330), at(0, -680, -200), at(0, -860, -160), at(0, -980, -200)], 560, 1060, 40)
    skin(w, B.Body(B.path(P), [(0, 260), (0.4, 330), (1, 300)], [(0, 200), (0.4, 230), (1, 200)], back=Z), len(P), 48, 16, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else FUR))
    for m in (-1, 1):
        T = [at(m * 300, -520, -240), at(m * 720, -600, 0), at(m * 830, -560, 330), at(m * 560, -640, 600)] if m > 0 else [at(-300, -520, -240), at(-740, -420, 0), at(-850, -190, 230), at(-640, -400, 480), at(-400, -540, 600)]
        Q = curve(T, 520, 1080, 33); k = len(Q)
        skin(w, B.Body(B.path(Q), [(0, 130), (0.5, 88), (1, 62)], [(0, 130), (0.5, 88), (1, 62)], back=Y), k, 38, 16, lambda s, f, i, q: ("arm", W.BLUE if i % 5 == 4 else FUR))
        g = W.unit(Q[-1] - Q[-3]); u = W.unit(np.cross(g, Z)); v = np.cross(g, u)
        for j in range(4):
            w.part = "finger"
            w.rod([hold(Q[-1] + v * (j - 1.5) * 34 + g * (30 + 27 * i) + u * m * 5 * i * i, 480, 1130) for i in range(5)], 32, 30, 27, SKIN)
    # the leaf in question
    o = at(-250, -590, 690); g = W.unit(at(0.75, 0.40, 0.05)); n_ = W.unit(at(0.10, -0.25, 1)); s = np.cross(n_, g)
    for j in range(13):
        wd = 118 * math.sin(math.pi * (j + 0.6) / 13.4) ** 0.8; w.part = "dinner"
        w.plate(hold(o + g * (34 * j - 60), 474, 1130), n_, g, (15, 22, 32), W.BLUE)
        for m in (-1, 1):
            for r in range(max(1, int(wd / 38))):
                w.plate(hold(o + g * (34 * j - 60) + s * m * (26 + 36 * r) - g * 12 * r, 474, 1130), n_, W.unit(s * m + g * 0.6), (30, 16, 36), MANGROVE)


def mangrove(w):
    for q in range(7):
        a = 1.35 + (math.tau - 2.7) * q / 6; e = at(math.sin(a), 0, math.cos(a)); lean = 0.1 * math.sin(3 * q)
        T = [e * 640 - Y * 930, e * 850 - Y * 560, e * 960 - Y * 60, W.unit(e + X * lean) * 900 + Y * 480, W.unit(e + X * lean) * 660 + Y * 830]; Q = curve(T, 640, 1090, 36); k = len(Q)
        skin(w, B.Body(B.path(Q), [(0, 60), (0.4, 40), (1, 18)], [(0, 60), (0.4, 40), (1, 18)], back=Y), k, 34, 26, lambda s, f, i, q_: ("trunk", W.BLUE if i % 5 == 4 else MANGROVE))
        for j in range(3):                                                 # stilts
            b = Q[5 + 3 * j]; d = W.unit(np.cross(e, Y)) * (1 if j % 2 else -1); w.part = "stilt"
            w.rod([hold(b + d * (34 * i) - Y * 9 * i * i, 600, 1125) for i in range(8)], 26, 24, 34, lambda i, *_: W.BLUE if i == 7 else MANGROVE)
        for j in range(12):
            t = 0.52 + 0.47 * j / 12; i0 = int(t * (k - 1)); d = W.unit(np.cross(Q[i0], Q[min(k - 1, i0 + 2)] - Q[i0 - 1])) * (1 if j % 2 else -1); g = W.unit(d + Y * 0.3 + 0.4 * at(math.sin(j + q), 0, math.cos(2 * j))); w.part = "leaf"
            w.rod([hold(Q[i0] + g * (40 + 34 * i), 560, 1128) for i in range(5)], 54, 14, 33, lambda i, *_: W.BLUE if i == 2 else MANGROVE, normal=W.unit(np.cross(g, np.cross(Q[i0], g))), taper=lambda t: 0.6 + 1.2 * math.sin(math.pi * min(1, t + 0.1)))


def build(w):
    face(w)
    hair(w)
    rest(w)
    mangrove(w)
    B.first(w, "eye", "lid", "lip", "dinner", "brow", "finger", "ear", "skin", "hair", "arm", "body", "leaf", "trunk", "stilt")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "leaf": {"pos": at(-260, -760, 1060).tolist(), "target": at(-60, -260, 300).tolist(), "fov": 100},
    "eyes": {"pos": at(330, 760, 1040).tolist(), "target": at(0, 420, 330).tolist(), "fov": 92},
    "side": {"pos": at(1060, 120, 420).tolist(), "target": at(0, 40, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StiltPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crocodile", "Mass"), ("Dragonfly", "Charge"), ("Mudskipper", "Time"), ("Kingfisher", "Space"))]
HIVES = []

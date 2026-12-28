"""A colugo in the middle of a jump, with every bit of skin it has pulled out flat and the core holding on underneath.

It cannot fly. It just takes a very long time to come down.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "colugo"
SEED = 1214
NAME = "It Is Mostly Skin"
DESCRIPTION = "It has skin from its chin to its hands, and from its hands to its feet, and from its feet to the end of its tail, and in between its fingers in case any had been missed. It climbs to the top of a tree and lets go. A hundred and fifty metres later it arrives at another tree. The small round one goes too, holding on to the front, and has never been told that this is unusual. Come up from the treetops, go round the core, slip out past an elbow, over the top of the kite, and down along the tail."
PARTS = {"nucleus": "Kangaroo", "membrane": "Racecourse", "cytoplasm": ("Overthethird", "even"), "sky": "Joeys"}
ORIGIN = {
    "maker": "a living colugo over the forest at night",
    "today": "a creature has wings",
    "needs": "a creature that is all sail and carries its young on the way",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREES, VEIN, SKIN = W.TEAMS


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


EDGE = [(-90, 1010), (-66, 760), (-42, 1010), (-6, 770), (31, 1070), (58, 760), (90, 700)]


def rim(a):
    """How far out the skin goes, for an angle in the picture: a point at each hand, each foot and the tail, and a hollow between."""
    b = math.degrees(math.asin(math.sin(a)))
    for (p, u), (q, v) in zip(EDGE, EDGE[1:]):
        if b <= q:
            t = (b - p) / (q - p); return u + (v - u) * (0.5 - 0.5 * math.cos(math.pi * t))
    return EDGE[-1][1]


def spot(r, a):
    return at(r * math.cos(a), r * math.sin(a), -190 + 330 * ((r - 480) / 560) ** 1.3 if r > 480 else -190)


def kite(w):
    for i in range(13):
        r = 500 + 47 * i; n = int(math.tau * r / 50)
        for q in range(n):
            a = (q + 0.5 * (i % 2)) / n * math.tau
            if r > rim(a) - 24:
                continue
            p = spot(r, a); t = W.unit(spot(r + 5, a) - spot(r - 5, a)); s_ = at(-math.sin(a), math.cos(a), 0); b = math.degrees(math.asin(math.sin(a)))
            line = min(abs(b - x) for x in (-75, -58, -24, -14, 4, 14, 46, 68)) < 1500 / r
            w.part = "skin"
            w.plate(p, np.cross(s_, t), t, (math.tau * r / n * 0.90, 15, 43), W.BLUE if line else VEIN if (i * 7 + q * 3) % 13 == 0 else SKIN)
    n = 118
    for q in range(n):                                                     # a hem
        a = (q + 0.5) / n * math.tau; r = rim(a); p = spot(r, a); g = W.unit(spot(rim(a + 0.02), a + 0.02) - spot(rim(a - 0.02), a - 0.02))
        L = np.linalg.norm(spot(rim(a + math.pi / n), a + math.pi / n) - spot(rim(a - math.pi / n), a - math.pi / n))
        w.part = "hem"
        w.plate(hold(p, 486, 1130), W.unit(np.cross(g, Z)), g, (34, 26, L * 0.9), VEIN if q % 4 else W.BLUE)


def limbs(w):
    look = lambda name: lambda s, f, i, q: (name, W.BLUE if i % 5 == 4 else VEIN)
    for m in (-1, 1):
        for name, Q, r in (("arm", [at(m * 170, 600, 40), at(m * 430, 590, 70), at(m * 680, 540, 140), at(m * 890, 535, 230)], 66), ("leg", [at(m * 260, -520, 0), at(m * 420, -590, 60), at(m * 600, -640, 130), at(m * 740, -665, 200)], 66)):
            P = curve(Q, 520, 1080, 34)
            skin(w, B.Body(B.path(P), [(0, r), (1, 40)], [(0, r), (1, 40)], back=Z), len(P), 34, 22, look(name))
            g = W.unit(P[-1] - P[-3])
            for e in range(5):                                             # fingers, spread, with skin between
                a = (e - 2) * 0.34; d = W.unit(g * math.cos(a) + np.cross(Z, g) * math.sin(a))
                w.part = "finger"
                w.rod([hold(P[-1] + d * (44 + 29 * j), 500, 1132) for j in range(4)], 21, 24, 26, lambda j, *_: W.BLUE if j == 3 else VEIN)
    P = curve([at(0, -500, -40), at(0, -640, 0), at(0, -820, 60), at(0, -990, 120)], 500, 1080, 34)
    skin(w, B.Body(B.path(P), [(0, 60), (1, 22)], [(0, 60), (1, 22)], back=Z), len(P), 32, 20, look("tail"))


def head(w):
    c = at(0, 650, 210); F = W.unit(at(0.20, -0.22, 1)); S = W.unit(np.cross(Y, F)); V = np.cross(F, S)
    ok = lambda o, rad: lambda d: 486 < np.linalg.norm(o + S * d[0] * rad[0] + V * d[1] * rad[1] + F * d[2] * rad[2]) < 1130
    w.part = "head"
    ball(w, c, (S, V, F), (186, 152, 160), 230, (42, 24, 42), lambda q, d: W.BLUE if q % 9 == 0 else VEIN, keep=ok(c, (186, 152, 160)))
    m_ = c + F * 168 - V * 44; w.part = "muzzle"
    ball(w, m_, (S, V, F), (78, 58, 84), 60, (33, 22, 33), lambda q, d: W.BLUE if q % 8 == 0 else SKIN, keep=lambda d: d[2] > -0.5 and ok(m_, (78, 58, 84))(d))
    w.part = "nose"
    w.plate(hold(m_ + F * 100 + V * 22, 486, 1134), F, S, (30, 26, 48), VEIN)
    for m in (-1, 1):
        n_ = W.unit(S * m * 0.66 + F * 0.75 + V * 0.10); e = c + S * m * 118 + F * 104 + V * 34; u = W.unit(np.cross(n_, V)); v = np.cross(n_, u)
        w.part = "eye"
        for q in range(12):
            a = q / 12 * math.tau; o = u * math.cos(a) + v * math.sin(a)
            w.plate(hold(e + n_ * 34 + o * 66, 486, 1134), n_, o, (32, 32, 31), SKIN)
        w.plate(hold(e + n_ * 48, 486, 1134), n_, v, (72, 32, 72), W.BLUE)
        for r in range(3):
            for q in range(4):
                a = (q / 3 - 0.5) * 1.9; o = W.unit(S * m * 0.8 + V * 0.6) * math.cos(a) + W.unit(S * m * 0.6 - V * 0.8) * math.sin(a)
                w.part = "ear"
                w.plate(hold(c + S * m * 150 + V * 112 - F * 10 + o * (22 + 27 * r), 486, 1130), W.unit(F + S * m * 0.3), o, (24 + 11 * r, 23, 25), W.BLUE if r == 0 else SKIN)


def forest(w):
    """The tops of the trees it is going over."""
    for q in range(30):
        a = q * W.GOLDEN; r = 0.78 * math.sqrt((q * 0.7549) % 1); d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r)
        if d @ Z > 0.62:
            continue
        k = 0.8 + 0.4 * ((q * 0.5698) % 1); c = d * 1010; rad = (112 * k, 70 * k, 112 * k); s_ = W.unit(np.cross(d, Z)); v = np.cross(s_, d)
        w.part = "crown"
        ball(w, c, (s_, -d, v), rad, int(74 * k), (44, 28, 44), lambda i, e, q=q: W.BLUE if (i + q) % 7 == 0 else TREES, keep=lambda e, c=c, s_=s_, d=d, v=v, rad=rad: e[1] > -0.45 and np.linalg.norm(c + s_ * e[0] * rad[0] - d * e[1] * rad[1] + v * e[2] * rad[2]) < 1125)


def build(w):
    head(w)
    limbs(w)
    kite(w)
    forest(w)
    B.first(w, "eye", "nose", "muzzle", "ear", "head", "finger", "arm", "leg", "tail", "hem", "skin", "crown")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 480, 1060).tolist(), "target": at(20, 640, 220).tolist(), "fov": 92},
    "below": {"pos": at(420, -760, 740).tolist(), "target": at(0, 160, 0).tolist(), "fov": 116},
    "above": {"pos": at(-560, 720, -660).tolist(), "target": at(0, 120, 0).tolist(), "fov": 116},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Ladybird", "Charge"), ("Owl", "Time"), ("Colugo", "Space"))]
HIVES = []

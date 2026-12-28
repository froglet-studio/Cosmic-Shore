"""A cormorant on a post with its wings hung out to dry, and the core in front of its chest.

It is a diving bird. Its feathers are not waterproof. It has got used to this.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cormorant"
SEED = 1160
NAME = "Nobody Told Its Feathers"
DESCRIPTION = "It dives all day, for a living, and it is very good at it, and it gets soaked to the skin. A duck does not. A duck has oil. So in between it has to stand on a post with its arms out until it is dry, like somebody waiting to be measured for a coat, and everyone who goes by has a look. The core is warm, so it has come to stand behind that. Come in over the water, up under one wing, between its chest and the core, and out over the other. Do not drip."
PARTS = {"nucleus": "Pelicanpost", "membrane": "Baobab", "cytoplasm": ("Quayside", "layers"), "sky": "Sunburst"}
ORIGIN = {
    "maker": "a living cormorant on a harbour post",
    "today": "a creature is made right for what it does",
    "needs": "a diver that gets wet, and has to be hung up afterwards",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, WING, BIRD = W.TEAMS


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


def bird(w):
    P = curve([at(0, -560, -560), at(0, -300, -640), at(0, 60, -650), at(0, 390, -580), at(0, 600, -430)], 560, 1000)
    b = B.Body(B.path(P), [(0, 120), (0.3, 235), (0.6, 250), (0.85, 170), (1, 105)], [(0, 100), (0.3, 190), (0.6, 200), (0.85, 145), (1, 95)], back=-Z)
    skin(w, b, len(P), 54, 12, lambda s, f, i, q: ("body", W.BLUE if (i % 5 == 4 or (abs(f) > 2.7 and i % 2)) else BIRD))
    N = curve([at(0, 600, -430), at(30, 760, -330), at(130, 830, -190), at(110, 880, -20), at(-20, 900, 110)], 560, 960)
    k = [(0, 105), (0.4, 72), (1, 66)]
    skin(w, B.Body(B.path(N), k, k, back=Y), len(N), 42, 18, lambda s, f, i, q: ("neck", W.BLUE if i % 5 == 4 else BIRD))
    F = W.unit(at(-0.72, 0.10, 0.62)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    h = N[-1] + F * 60 + Y * 14
    w.part = "head"
    ball(w, h, (S_, V, F), (92, 86, 122), 80, (38, 24, 38), lambda q, d: W.BLUE if d[1] < -0.55 else BIRD)
    w.part = "bill"
    w.rod([hold(h + F * (116 + 36 * j) + V * (4 if j < 6 else -22), 480, 1138) for j in range(7)], 52, 48, 35, lambda j, *_: W.BLUE if j in (2, 6) else WING, normal=V, taper=lambda t: 1.25 - 0.6 * t)
    for q in range(5):
        w.part = "crest"
        d = W.unit(V * 0.8 - F * (0.2 + 0.3 * q))
        w.rod([hold(h + d * (76 + 30 * j) - F * 10 * q, 480, 1138) for j in range(3)], 24, 16, 29, BIRD, normal=S_, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        o = W.unit(S_ * m + V * 0.15 + F * 0.2)
        w.part = "eye"
        w.plate(hold(h + S_ * m * 90 + V * 24 + F * 40, 480, 1138), o, V, (56, 26, 56), SEA)
        w.plate(hold(h + S_ * m * 112 + V * 24 + F * 42, 480, 1138), o, V, (22, 18, 22), W.BLUE)
        T = [at(m * (40 + 26 * q), -590, -560) for q in range(3)]
        for q, r in enumerate(T):
            d = W.unit(at(m * 0.14 * q, -1, -0.55))                        # tail
            w.part = "tail"
            w.rod([hold(r + d * 40 * j, 480, 1090) for j in range(7)], 44, 16, 39, lambda j, *_: W.BLUE if j == 5 else BIRD, normal=Z)
        for q in range(4):                                                 # one large foot each
            d = W.unit(at(m * (0.05 + 0.30 * (q - 1.2)), -0.15, 1))
            w.part = "foot"
            w.rod([hold(at(m * 120, -668, -520) + d * (20 + 36 * j), 480, 1100) for j in range(5)], 46, 22, 35, lambda j, *_: W.BLUE if j == 4 else WING, normal=Y)


def wings(w):
    for m in (-1, 1):
        A = curve([at(m * 170, 470, -480), at(m * 420, 690, -330), at(m * 690, 760, -90), at(m * 860, 600, 130), at(m * 950, 420, 230)], 640, 1080, 44)
        w.part = "arm"
        w.rod(A, 120, 40, 42, lambda i, *_: W.BLUE if i % 5 == 4 else BIRD, normal=Y, taper=lambda t: 1.25 - 0.6 * t)
        n = len(A)
        for i in range(1, n):
            t = i / (n - 1)
            g = W.unit(A[i] - A[i - 1]); d = W.unit(at(m * (0.02 + 0.34 * max(0.0, t - 0.55)), -1, 0.10 + 0.12 * t))
            nn = W.unit(np.cross(g, d))
            L = int(np.interp(t, [0, 0.3, 0.62, 0.85, 1], [10, 15, 20, 21, 17]))
            for row, (a, z, lift) in enumerate(((4, L, 0), (0, 5, 26))):   # long feathers, hung in a row, and a short row over them
                Q = [A[i] + d * (60 + 42 * j) + nn * lift * (1 if nn[2] > 0 else -1) for j in range(a, z)]
                Q = [p for p in Q if 500 < np.linalg.norm(p) < 1126 and p[1] > -800]
                if len(Q) < 2:
                    continue
                w.part = "covert" if row else "feather"
                w.rod(Q, 42, 24, 42, lambda j, *_, i=i, row=row: W.BLUE if (row and j == 3) or (not row and (j + i) % 6 == 0) else BIRD if row else WING, normal=nn, taper=lambda t: 1.0 - 0.25 * t)
                if not row and i % 3 == 0:                                 # still dripping
                    e = Q[-1]
                    for k in range(3):
                        w.part = "drop"
                        w.plate(hold(e - Y * (50 + 62 * k), 480, 1118), Z, Y, (22, 18, 38 - 6 * k), SEA)


def post(w):
    for j in range(5):
        for i in range(16):
            a = i / 16 * math.tau
            p = at(230 * math.cos(a), -745 - 62 * j, -470 + 180 * math.sin(a))
            if np.linalg.norm(p) < 1110:
                w.part = "post"
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (74, 24, 54), W.BLUE if (i + j) % 5 == 0 else BIRD)
    for i in range(60):
        a = i * W.GOLDEN; r = 215 * math.sqrt((i + 0.5) / 60)
        w.part = "post"
        w.plate(at(r * math.cos(a), -712, -470 + 0.8 * r * math.sin(a)), Y, X, (46, 18, 46), W.BLUE if i % 4 == 0 else BIRD)
    for k in range(4, 15):                                                 # the sea, in rings round the post
        r = 70 * k; n = int(math.tau * r / 74)
        for i in range(n):
            a = i / n * math.tau
            p = at(r * math.cos(a), -880 + 24 * math.cos(k * 1.7), -470 + r * math.sin(a))
            if np.linalg.norm(p) > 1118:
                continue
            d = at(math.cos(a), 0, math.sin(a))
            w.part = "sea"
            w.plate(p, W.unit(Y + d * 0.4 * math.sin(k * 1.7)), d, (math.tau * r / n * 0.88, 28, 58), W.BLUE if k % 3 == 0 and i % 2 else SEA)


def build(w):
    bird(w)
    wings(w)
    post(w)
    B.first(w, "eye", "bill", "head", "crest", "neck", "foot", "arm", "covert", "body", "tail", "feather", "drop", "post", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(-560, 820, 860).tolist(), "target": at(60, 680, -120).tolist(), "fov": 92},
    "wing": {"pos": at(880, -420, 800).tolist(), "target": at(200, 240, -100).tolist(), "fov": 112},
    "over": {"pos": at(380, 960, -700).tolist(), "target": at(0, 100, -60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "SeaHolly", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Minnow", "Charge"), ("Eel", "Time"), ("Tern", "Space"))]
HIVES = []

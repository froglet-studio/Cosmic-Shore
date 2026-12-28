"""A robin and an earthworm, who have different ideas about where the earthworm is going, with the core in the loop between them.

It has bristles, and it is using all of them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "earthworm"
SEED = 1170
NAME = "Somebody Has Hold of the Other End"
DESCRIPTION = "It came up because it was raining, and it only came up half way, in case. Now there is a robin on one end and the rest of it is still at home. It has four pairs of very small bristles on every ring, and it has dug in all of them that are indoors. The robin has its feet against the ground and its eyes shut. This is generally a draw. Start at the bird, go down the worm and once round the core, and finish up in the hole."
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Upperiscope", "cytoplasm": ("Lawn", "layers"), "sky": "Slowlyatfirst"}
ORIGIN = {
    "maker": "a living robin and a living earthworm on a wet lawn",
    "today": "one creature catches another, and that is that",
    "needs": "a long creature that holds on to its own front door with both ends of itself in dispute",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, FEATHER, WORM = W.TEAMS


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


H = at(-330, 700, 250)
F = W.unit(at(0.80, -0.30, 0.28))                                          # it is pulling away from where it looks
V = W.unit(Y - F * (Y @ F))
S_ = np.cross(V, F)


def robin(w):
    P = [H - F * 70 - V * 60, at(-560, 520, 120), at(-690, 260, 20), at(-700, 0, -60), at(-640, -190, -120)]
    b = B.Body(B.path(curve(P, 640, 930, 40)), [(0, 118), (0.3, 205), (0.6, 232), (0.85, 150), (1, 70)], [(0, 118), (0.3, 200), (0.6, 220), (0.85, 140), (1, 60)])
    n = 17

    def coat(s, f, i, q):
        o = b.out(s, f)
        bib = o @ W.unit(at(0.8, 0.05, 0.6)) > 0.28 and s < 0.66
        return ("bib", W.BLUE if (i + q) % 9 == 0 else WORM) if bib else ("body", W.BLUE if (2 * i + q) % 7 == 0 else FEATHER)
    skin(w, b, n, 50, 20, coat)
    w.part = "head"
    ball(w, H, (S_, V, F), (124, 118, 138), 128, (40, 22, 40), lambda q, d: WORM if d[2] > 0.05 - 0.5 * (d[1] < -0.2) else FEATHER)
    for k in range(5):
        for e in (-1, 1):
            w.part = "bill"
            w.plate(hold(H + F * (146 + 32 * k) + V * e * (24 - 3 * k), 480, 1130), V * e, F, (56 - 9 * k, 26 - 2 * k, 31), W.BLUE if k == 4 else GRASS)
    for m in (-1, 1):
        o = W.unit(S_ * m + F * 0.42 + V * 0.22)
        s_ = W.unit(np.cross(V, o)); v_ = np.cross(o, s_)
        w.part = "eye"                                                     # shut tight, with the effort
        for k in range(5):
            x = (k - 2) * 24
            w.plate(H + o * 138 + s_ * x + v_ * (-14 + 0.012 * x * x), o, W.unit(s_ + v_ * 0.012 * x), (18, 26, 25), W.BLUE)
    for m in (-1, 1):                                                      # wings out behind for balance
        r0 = b.at(0.30, m * 1.15, 14)
        for r in range(8):
            d = W.unit(at(-0.55 - 0.05 * r, 0.62 - 0.17 * r, 0) + Z * m * (0.75 - 0.05 * r))
            Q = [r0 + d * (40 + 42 * j) - Y * 20 * r for j in range(9 - abs(r - 2) // 2)]
            Q = [p for p in Q if 484 < np.linalg.norm(p) < 1132]
            if len(Q) > 1:
                w.part = "wing"
                w.rod(Q, 48, 16, 41, lambda j, *_, n=len(Q): W.BLUE if j == n - 1 or j == 3 else FEATHER, normal=W.unit(at(0.3, 0.8, 0) + Z * m * 0.2))
    e = b.path(1.0)
    for q in range(-3, 4):
        d = W.unit(at(-0.42, -0.72, -0.35) + Z * 0.17 * q)
        w.part = "tail"
        w.rod([hold(e + d * (30 + 42 * j), 480, 1118) for j in range(8)], 46, 16, 41, lambda j, *_: W.BLUE if j == 7 else FEATHER, normal=W.unit(at(-0.8, 0.5, 0)))
    for m in (-1, 1):                                                      # and its heels dug in
        L = W.resample(np.array([at(-600, -100, 20 + 110 * m), at(-560, -330, 60 + 130 * m), at(-330, -640, 130 + 150 * m)]), 36)
        w.part = "leg"
        w.rod(L, 38, 32, 34, lambda j, *_: W.BLUE if j % 4 == 3 else GRASS, normal=Z)
        for q in range(4):
            d = W.unit(at(0.85, -0.10, 0) + Z * 0.55 * (q - 1)) if q < 3 else W.unit(at(-0.8, -0.35, 0))
            w.part = "foot"
            w.rod([hold(L[-1] + d * (26 + 34 * j), 480, 1100) for j in range(4)], 28, 24, 33, lambda j, *_: W.BLUE if j == 3 else GRASS, normal=Y)


def worm(w):
    tip = H + F * 300
    P = curve([tip - V * 6, at(250, 540, 400), at(520, 330, 430), at(690, 0, 330), at(560, -330, 280), at(200, -520, 330), at(-190, -480, 440), at(-440, -230, 460), at(-520, 60, 380) if False else at(-430, -40, 430),
               ], 560, 900, 30) if False else curve([tip - V * 6, at(330, 520, 330), at(620, 260, 260), at(690, -80, 130), at(500, -400, -20), at(120, -560, -180), at(-300, -420, -420), at(-430, -40, -560), at(-220, 360, -600), at(200, 470, -540), at(560, 260, -480), at(720, -160, -360), at(640, -560, -200), at(560, -830, -120), at(520, -990, -100)], 560, 1110, 32)
    n = len(P)
    r = [(0, 34), (0.03, 52), (0.18, 62), (0.24, 90), (0.33, 90), (0.38, 74), (0.8, 78), (1, 70)]
    b = B.Body(B.path(P), r, r)

    def ring(s, f, i, q):
        if 0.24 < s < 0.34:
            return ("saddle", W.BLUE if q % 4 == 0 else FEATHER)           # every grown worm has one
        return ("worm", W.BLUE if i % 4 == 3 else WORM)
    skin(w, b, n, 42, 18, ring)
    for i in range(2, n - 1, 2):
        s = (i + 0.5) / n
        for f in (2.0, 2.5, -2.0, -2.5):
            p = b.at(s, f, 24)
            if np.linalg.norm(p) > 484:
                w.part = "bristle"
                w.plate(p, W.unit(np.cross(b.out(s, f), W.unit(P[i] - P[i - 1]))), b.out(s, f), (9, 9, 30), W.BLUE)


def lawn(w):
    c = at(520, -930, -100)
    for q, d in enumerate(W.fibonacci(1700)):
        if d @ Y > -0.66:
            continue
        p = d * (1068 + 22 * math.sin(q * 1.9))
        r = np.linalg.norm(p - c * (1068 / np.linalg.norm(c)))
        if r < 130:
            continue
        w.part = "earth"
        w.plate(p, -d, W.unit(np.cross(d, X)), (72, 12, 72), W.BLUE if q % 6 == 0 else FEATHER)
        if q % 3 == 0 and r > 200:                                         # grass
            lean = W.unit(Y * 1.0 + X * 0.35 * math.sin(q) + Z * 0.35 * math.cos(q * 1.7))
            G = [p - d * 20 + lean * 40 * j + X * 2.2 * math.sin(q) * j * j for j in range(5 + q % 4)]
            G = [g for g in G if np.linalg.norm(g) > 640]
            if len(G) > 1:
                w.part = "grass"
                w.rod(G, 32, 30, 38, lambda j, *_, n=len(G): W.BLUE if j == n - 1 else GRASS, normal=W.unit(np.cross(lean, X)), taper=lambda t: 1.15 - 0.8 * t)
    o = -W.unit(c); u = W.unit(np.cross(o, Z)); v = np.cross(o, u)
    for k in range(3):                                                     # the front door
        for i in range(12):
            a = (i + 0.5 * k) / 12 * math.tau
            w.part = "door"
            w.plate(hold(c * (1060 / np.linalg.norm(c)) + (u * math.cos(a) + v * math.sin(a)) * (138 - 10 * k) + o * 38 * k, 480, 1125), u * math.cos(a) + v * math.sin(a), o, (62, 32, 36), W.BLUE if i % 4 == k else FEATHER)


def build(w):
    robin(w)
    worm(w)
    lawn(w)
    B.first(w, "eye", "bill", "head", "foot", "leg", "bib", "body", "wing", "tail", "saddle", "worm", "bristle", "door", "grass", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "robin": {"pos": at(560, 760, 720).tolist(), "target": at(-420, 560, 150).tolist(), "fov": 100},
    "worm": {"pos": at(980, -240, 520).tolist(), "target": at(60, -120, -60).tolist(), "fov": 112},
    "over": {"pos": at(180, 980, -560).tolist(), "target": at(-40, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Mass"), ("Ladybird", "Charge"), ("Centipede", "Time"), ("Beetle", "Space"))]
HIVES = []

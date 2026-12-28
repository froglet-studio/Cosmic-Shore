"""A prairie dog with its arms in the air and its head back, shouting, and everybody else catching it off him.

The core has gone up with him.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "prairiedog"
SEED = 1332
NAME = "He Started It and Now They Are All Doing It"
DESCRIPTION = "One of them jumps up on his back legs, throws his arms in the air and his head right back, and goes WEE-oo. He goes over backwards sometimes. The one next to him has to do it too then. She can't help it. It goes out across the whole town like that, one after another, the way a yawn goes round a room, and it comes back again from the other end. People thought it meant that a snake had gone. What it does is find out who's awake. The more of them that join in, and the faster, the longer he will go on eating with his head down."
SUBJECT = "A black-tailed prairie dog doing the jump-yip, a contagious call that spreads through the colony like a wave."
PARTS = {"nucleus": "Wagontrain", "membrane": "Nineintheair", "cytoplasm": ("Walkies", "even"), "sky": "Saguaro"}
ORIGIN = {
    "maker": "living prairie dogs, a town of them",
    "today": "a creature whose shout is catching",
    "needs": "a thing that goes round from one creature to the next like a yawn",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, EARTH, DOG = W.TEAMS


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


def dog(w, o, u, f, k, lift):
    """One, standing up. `lift` 0 has its paws on its chest and 1 has its arms in the air."""
    u = W.unit(u); f = W.unit(f - u * (f @ u)); s = np.cross(u, f)
    def p(x, y, z): return o + (s * x + u * y + f * z) * k
    big = k > 0.6; n = 13 if big else 6
    P = [p(0, 40 + 430 * i / (n - 1), -14 * math.sin(math.pi * i / (n - 1)) * 2) for i in range(n)]; W_ = [(0, 128 * k), (0.3, 150 * k), (0.7, 112 * k), (1, 82 * k)]
    b = B.Body(B.path(P), W_, [(a, 0.86 * v) for a, v in W_], back=-f)
    skin(w, b, n * 2 if big else n, 36 if big else 27, 6, lambda s_, g, i, q: ("body", W.BLUE if (abs(g) > 2.3 and i % 2) or i % 7 == 6 else DOG))
    hb = W.unit(f * (1 - 0.85 * lift) + u * (0.15 + 0.95 * lift)); hu = W.unit(u - f * lift * 0.9 - hb * ((u - f * lift * 0.9) @ hb)); c = p(0, 545, 26 - 30 * lift); hs = np.cross(hu, hb); w.part = "head"      # head back
    ball(w, c, (hs, hu, hb), (88 * k, 84 * k, 112 * k), 130 if big else 22, (30 if big else 24, 18, 30 if big else 24), lambda i, d: W.BLUE if i % 9 == 0 else DOG)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + (hs * m * 78 + hu * 38 + hb * 34) * k, 474, 1145), W.unit(hs * m + hu * 0.3), hb, (max(18, 32 * k), 22, max(18, 32 * k)), EARTH)
        if big:
            for i in range(3):
                w.part = "tooth"
                w.plate(hold(c + (hb * (118 + 15 * i) + hs * m * 14) * k - hu * 6, 474, 1145), hu, hb, (22, 22, 19), W.BLUE if i else GRASS)
        up = W.unit(u * (1.5 * lift - 0.35) + s * m * (0.30 + 0.35 * lift) + f * (0.9 - 0.7 * lift)); L = 9 if big else 4; w.part = "arm"
        w.rod([hold(p(m * 112, 400, 20) + up * (18 + 29 * i) * (1 if big else 0.9) + s * m * 1.5 * i * i * k, 446, 1145) for i in range(L)], 46 * k + 8, 40 * k + 8, 29, lambda i, *_, L=L: W.BLUE if i == L - 2 and L > 4 else DOG, taper=lambda t: 1.15 - 0.35 * t)
        if big:
            for a in (-0.7, -0.2, 0.3, 0.8):
                g = W.unit(up + s * a + s * m * 0.3); q0 = p(m * 112, 400, 20) + up * 285 + s * m * 110 * k; w.part = "paw"
                w.rod([hold(q0 + g * 21 * i, 446, 1150) for i in range(1, 4)], 17, 17, 21, lambda i, *_: W.BLUE if i == 2 else EARTH)
        w.part = "foot"
        w.rod([hold(p(m * 84, 14, 40 + 30 * i / k * 0.8), 474, 1130) for i in range(5 if big else 2)], 50 * k + 6, 30 * k + 8, 25, lambda i, *_: W.BLUE if i == 4 else DOG)
    if big:
        w.part = "tail"
        w.rod([hold(p(60 + 24 * i, 60 + 6 * i, -110 - 16 * i), 474, 1130) for i in range(8)], 44, 32, 27, lambda i, *_: EARTH if i > 5 else DOG)
        for i in range(4):                                                 # WEE-oo
            r = 60 + 46 * i; kk = int(math.tau * r / 40)
            for q in range(kk):
                t = q / kk * math.tau; w.part = "shout"; v = c + hb * (190 + 40 * i) * k + (hs * math.cos(t) + hu * math.sin(t)) * r
                if 474 < np.linalg.norm(v) < 1140:
                    w.plate(v, hb, -hs * math.sin(t) + hu * math.cos(t), (26, 24, 33), W.BLUE if i % 2 else GRASS)


def mound(w, c, u, R, big):
    a = W.unit(np.cross(u, Z + 0.1 * X)); b = np.cross(u, a)
    for i in range(5 if big else 3):
        r = R * (0.42 + 0.2 * i if big else 0.5 + 0.3 * i); k = max(6, int(math.tau * r / 46))
        for q in range(k):
            t = (q + 0.5 * (i % 2)) / k * math.tau; e = a * math.cos(t) + b * math.sin(t); v = c + e * r + u * (18 - (0.10 + 0.05 * i) * r); w.part = "mound"
            if 474 < np.linalg.norm(v) < 1125:
                w.plate(v, W.unit(u + e * 0.45), W.unit(np.cross(u, e)), (R * 0.17 if big else 26, 14, math.tau * r / k * 0.86), W.BLUE if (q + i) % 6 == 0 else EARTH)


def town(w):
    N = 15
    for q in range(N):                                                     # all the way round, each a bit behind the last
        a = math.radians(-90 + 38 + 284 * (q + 0.5) / N); o = at(math.cos(a), math.sin(a), 0); lift = 0.5 + 0.5 * math.cos(q * 0.85); R = 1010; c = o * R * 0.98 + Z * (60 if q % 2 else -170)
        dog(w, c * (1035 / np.linalg.norm(c)), -o, Z, 0.42, lift); mound(w, c * (1050 / np.linalg.norm(c)), -o, 118, False)
    for q in range(170):                                                   # grass, kept short
        a = q * W.GOLDEN; r = 1060; y = -1 + 2 * (q + 0.5) / 170; e = at(math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)); w.part = "grass"
        if e @ Z < 0.25:
            for h in range(3):
                w.plate(e * (r - 27 * h), W.unit(np.cross(e, X + 0.2 * Y)), e, (40 - 8 * h, 36, 25), W.BLUE if h == 2 else GRASS)


def build(w):
    dog(w, at(0, -1010, 300), at(0, 1, 0.10), Z, 0.94, 1.0)
    mound(w, at(0, -1010, 300), Y, 330, True)
    town(w)
    B.first(w, "eye", "tooth", "paw", "head", "arm", "foot", "body", "tail", "shout", "mound", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(360, -260, 1080).tolist(), "target": at(0, -560, 300).tolist(), "fov": 84},
    "town": {"pos": at(-420, 560, 760).tolist(), "target": at(-820, 480, -60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Mouse", "Space"))]
HIVES = []

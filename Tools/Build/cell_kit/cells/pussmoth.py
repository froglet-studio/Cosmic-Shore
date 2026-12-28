"""A puss moth caterpillar drawn up to frighten something, with the core for its real head.

The face is painted on. The face it actually has is in the middle, and quite small.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pussmoth"
SEED = 1158
NAME = "This Face Is for Visitors"
DESCRIPTION = "Something came too near. It has pulled in its head until its neck stands up round it in a ring, and the ring is red, and there are two black eyes on it, and all at once there is a large round face where there was a small green caterpillar. It has also put up its tail, which is in two parts, and is waving them. If that does not do it, it will spit. It is so far doing it. You are to be frightened. Go in through the face, past the core, down the long back, and up between the two whips."
PARTS = {"nucleus": "Chrysalis", "membrane": "Nothingtowear", "cytoplasm": ("Foragers", "even"), "sky": "Whoareyou"}
ORIGIN = {
    "maker": "a living puss moth caterpillar on a willow twig",
    "today": "a face is what a creature looks out of",
    "needs": "a creature with a second face, a good deal larger, that it keeps for visitors",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, COAT, FACE = W.TEAMS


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


def ruff(a, r, back=0.0):
    """The ring its neck makes: a dish, tipped back a little at the top."""
    d = at(math.cos(a), math.sin(a), 0)
    return d * r * at(1, 1.02, 1) + Z * (330 - 0.00055 * (r - 430) ** 2 - back - 90 * max(0.0, d[1])) + Y * 20


def face(w):
    for j in range(8):
        r = 452 + 52 * j
        n = int(math.tau * r / 64)
        for i in range(n):
            a = (i + 0.5) / n * math.tau
            p = ruff(a, r)
            u = ruff(a + 0.01, r) - p; v = ruff(a, r + 4) - p
            nn = W.unit(np.cross(u, v))
            nn = nn if nn[2] > 0 else -nn
            if any(np.linalg.norm(p - ruff(b, 700)) < 118 for b in (1.02, math.pi - 1.02)):
                continue
            w.part = "face"
            w.plate(hold(p, 470, 1120), nn, W.unit(v), (math.tau * r / n * 0.88, 24, 45), W.BLUE if j == 0 or (i % 12 == 0 and j < 6) else FACE)
    for b in (1.02, math.pi - 1.02):                                       # two eyes that cannot see
        c = ruff(b, 700); o = W.unit(at(0.12 * math.cos(b), 0.25, 1)); s_ = W.unit(np.cross(Y, o)); v = np.cross(o, s_)
        for r, dom, up, n in ((98, W.BLUE, 26, 14), (58, COAT, 44, 9), (16, COAT, 44, 3)):
            for k in range(n):
                a = k / n * math.tau
                w.part = "spot"
                w.plate(hold(c + o * up + (s_ * math.cos(a) + v * math.sin(a)) * r, 480, 1134), o, s_ * -math.sin(a) + v * math.cos(a), (36, 28, math.tau * r / n * 0.86), dom)
    n = 58
    for i in range(n):                                                     # a rolled edge
        a = i / n * math.tau
        p = ruff(a, 850, 10)
        w.part = "hem"
        for k in range(4):
            b = -0.4 + k * 0.8
            o = W.unit(at(math.cos(a), math.sin(a), 0) * math.cos(b) + Z * math.sin(b))
            w.plate(hold(p + o * 46, 480, 1126), o, at(-math.sin(a), math.cos(a), 0), (40, 24, math.tau * 850 / n * 0.86), W.BLUE if i % 6 == 0 else COAT)


def small(w):
    """The real one, round the front of the core: six simple eyes and a mouth for leaves."""
    for m in (-1, 1):
        for k in range(6):
            a = -0.5 + 0.22 * k
            d = W.unit(at(m * (0.62 + 0.06 * math.sin(k)), a * 0.7 - 0.12, 0.86))
            w.part = "real eye"
            w.plate(d * 455, d, Y, (30, 28, 30), COAT if k % 2 else W.BLUE)
        w.part = "jaw"
        for k in range(4):
            d = W.unit(at(m * (0.34 - 0.07 * k), -0.62 - 0.05 * k, 0.72))
            w.plate(d * (456 + 6 * k), d, X * m, (52, 36, 46), COAT)


def body(w):
    P = curve([at(0, 0, -440), at(0, -190, -620), at(0, -330, -810), at(120, -240, -960), at(370, 40, -950), at(560, 340, -800), at(640, 640, -560), at(560, 850, -300)], 560, 1080)
    prof = [(0, 330), (0.14, 300), (0.4, 235), (0.75, 150), (1, 62)]
    b = B.Body(B.path(P), prof, prof, back=Y)
    skin(w, b, len(P), 58, 12, lambda s, f, i, q: ("coat", W.BLUE if (i % 6 == 5 or abs(abs(f) - 1.05) < 0.13) else FACE if abs(f) < 0.92 - 0.6 * abs(s - 0.35) else COAT))
    for i in range(4, int(len(P) * 0.75), 4):                              # legs like cushions, holding the twig
        for m in (-1, 1):
            s = i / len(P)
            w.part = "leg"
            for k in range(2):
                f = m * (2.35 + 0.25 * k)
                w.plate(hold(b.at(s, f, 34 + 30 * k), 520, 1085), b.out(s, f), X, (78 - 16 * k, 40, 78 - 16 * k), COAT if k == 0 else W.BLUE)
    e = P[-1]
    for m in (-1, 1):                                                      # and the whips
        T = curve([e, e + at(m * 70 - 40, 90, 190), at(m * 250 + 220, 985, 130), at(m * 420 + 60, 930, 370), at(m * 560 - 20, 800, 560)], 700, 1115, 36)
        w.part = "whip"
        w.rod(T, 56, 50, 34, lambda i, *_: W.BLUE if i % 4 == 3 else FACE, normal=Z, taper=lambda t: 1.35 - 0.85 * t)


def twig(w):
    P = curve([at(-960, -480, 60), at(-560, -760, -160), at(-80, -830, -260), at(420, -790, -200), at(900, -520, 40)], 700, 1080)
    prof = [(0, 88), (0.5, 72), (1, 40)]
    b = B.Body(B.path(P), prof, prof, back=Y)
    skin(w, b, len(P), 44, 18, lambda s, f, i, q: ("twig", W.BLUE if (i * 2 + q) % 7 == 0 else LEAF))
    for k, i in enumerate(range(3, len(P) - 2, 4)):
        g = W.unit(P[i + 1] - P[i - 1]); m = 1 if k % 2 else -1
        d = W.unit(g * 0.5 + at(0, 0.12 - 0.5 * (k % 3 == 0), 1.0 * m))
        n_ = W.unit(Y - d * (Y @ d)); s_ = np.cross(d, n_)
        eaten = k % 3 == 1
        for j in range(9):                                                 # willow leaves, some of them started
            wd = 92 * math.sin(math.pi * (j + 1) / 10.5)
            q = P[i] + d * (84 + 42 * j) - Y * 3.2 * j * j
            for e in (-1, 1):
                if eaten and e == 1 and 2 < j < 8:
                    continue
                w.part = "leaf"
                w.plate(hold(q + s_ * e * (wd / 2 + 6), 480, 1095), W.unit(n_ + s_ * e * 0.3), d, (wd * 0.92, 24, 37), LEAF)
            w.part = "rib"
            w.plate(hold(q + n_ * 10, 480, 1130), n_, d, (13, 16, 38), W.BLUE)


def build(w):
    small(w)
    face(w)
    body(w)
    twig(w)
    B.first(w, "real eye", "jaw", "spot", "whip", "hem", "face", "leg", "coat", "rib", "leaf", "twig")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 300, 1010).tolist(), "target": at(0, 60, 200).tolist(), "fov": 108},
    "back": {"pos": at(900, 560, -420).tolist(), "target": at(60, 60, -260).tolist(), "fov": 112},
    "whips": {"pos": at(-900, 520, 380).tolist(), "target": at(120, 420, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Ichneumon", "Charge"), ("Ladybird", "Time"), ("Moth", "Space"))]
HIVES = []

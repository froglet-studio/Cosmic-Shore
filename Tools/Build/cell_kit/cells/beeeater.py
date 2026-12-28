"""Four bee-eaters in a row on one twig on a cold morning, with the core in the middle of the row, and a fifth who wants to be let in.

They all want to be in the middle. The core has the middle.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beeeater"
SEED = 1195
NAME = "There Is Somebody in My Place"
DESCRIPTION = "It is early, and it is cold, and they have all lined up on one twig and leaned in. The warm place is the middle. The ones on the ends know this and are thinking about it. Now there is something in the middle that is not a bird, and nobody liked to say anything. The last one has been out for a bee and cannot get back in. Come along the front of the row, in between two of them, round behind the core and out over the top past the one with nowhere to sit."
PARTS = {"nucleus": "Buzzhesaid", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Hatchery", "even"), "sky": "Madamorderedthefish"}
ORIGIN = {
    "maker": "five living bee-eaters by the sandbank they nest in",
    "today": "a flock flies",
    "needs": "small bright creatures that keep warm by sitting in a row",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COAT, TWIG, THROAT = W.TEAMS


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


def bird(w, o, lean, look, k, streamer=True):
    """One bee-eater from the front: teal below, a bright throat and crown, and a dark line through the eye."""
    up = W.unit(Y + X * lean); s_ = W.unit(X - up * (X @ up)); f_ = np.cross(s_, up)
    P = [o + up * h * k for h in np.linspace(20, 560, 12)]
    r = [(0, 34 * k), (0.25, 84 * k), (0.48, 88 * k), (0.66, 58 * k), (0.84, 92 * k), (1, 34 * k)]
    b = B.Body(B.path(P), r, r, back=f_)

    def paint(s, f, i, q):
        if s < 0.56:
            return "coat", W.BLUE if i % 4 == 3 else COAT
        if s < 0.62:
            return "collar", W.BLUE
        return "throat" if s < 0.80 else "crown", THROAT
    skin(w, b, 15, 34 * k + 4, 21, paint)
    c = o + up * 462 * k
    d = W.unit(f_ + s_ * look)
    t_ = W.unit(np.cross(up, d))
    for m in (-1, 1):                                                      # the mask, and an eye in it
        for j in range(2):
            g = W.unit(d + t_ * m * (0.42 + 0.62 * j))
            w.part = "mask"
            w.plate(hold(c + g * 108 * k), g, up, (50 * k, 24, 26 * k), W.BLUE)
        g = W.unit(d + t_ * m * 0.95 + up * 0.1)
        w.part = "eye"
        w.plate(hold(c + g * 142 * k), g, up, (38 * k, 26, 32 * k), THROAT)
    w.part = "bill"
    w.rod([hold(c + d * (118 + 40 * j) * k - up * (4 + 3.2 * j * j) * k, 480, 1134) for j in range(7)], 40 * k, 38 * k, 38 * k, TWIG, taper=lambda t: 1.15 - 0.7 * t, normal=up)
    for m in (-1, 1):                                                      # folded wings, down the sides
        for j in range(1):
            w.part = "wing"
            w.rod([hold(o + up * (400 - 60 * i - 26 * j) * k + s_ * m * (122 - 5 * i) * k - f_ * (4 + 34 * j) * k) for i in range(6)], 38 * k, 24, 52 * k, lambda i, *_: W.BLUE if i == 5 else THROAT if i < 2 else COAT, normal=s_)
        w.part = "foot"
        w.rod([hold(o + s_ * m * 40 * k + f_ * 40 * k + up * h * k) for h in (24, -6, -36)], 40 * k, 34, 27, TWIG)
    if streamer:
        w.part = "tail"
        for j in (-1, 0, 1):
            w.rod([hold(o - up * (30 + 46 * i) * k + s_ * j * (34 + (0 if j else 0)) * k - f_ * 60 * k, 480, 1110) for i in range(9 if j == 0 else 6)], 30 * k, 22, 42 * k, lambda i, *_: W.BLUE if i % 3 == 2 else COAT, normal=f_)


def seat(x):
    return at(x, -500 + 0.00020 * x * x, 430 - 0.00022 * x * x)


def row(w):
    for m in (-1, 1):
        for j, (x, lean, look, k) in enumerate(((520, 0.03, -1.5, 1.08), (800, -0.08, 1.7, 1.0))):
            bird(w, seat(m * x) + Y * 52, m * lean, m * look, k)
    T = [seat(x) for x in range(-1060, 1061, 34)]
    T = [t for t in T if np.linalg.norm(t) < 1120]
    w.part = "twig"
    r = [(0, 30), (0.3, 42), (0.7, 48), (1, 34)]
    skin(w, B.Body(B.path(T), r, r, back=Y), len(T), 34, 24, lambda s, f, i, q: ("twig", W.BLUE if i % 6 == 5 else TWIG))
    for x, h, m in ((-300, -190, -1), (260, -230, 1), (-820, -210, -1), (860, 240, 1), (60, -200, 1)):
        a = seat(x)
        w.part = "twiglet"
        w.rod([hold(a + Y * h * t + X * m * 170 * t * t + Z * 60 * t) for t in np.linspace(0.22, 1.3, 8)], 30, 28, 32, lambda j, *_: W.BLUE if j == 7 else TWIG)


def late(w):
    """The fifth, over the top with its wings open and a bee in its bill."""
    c = at(130, 740, 250); g = W.unit(at(-0.80, -0.50, 0.10)); s_ = W.unit(Y * 0.9 + X * -0.5 - g * ((Y * 0.9 + X * -0.5) @ g)); u = np.cross(g, s_)
    if u @ Z < 0:
        u = -u
    P = [c - g * 230, c - g * 100, c, c + g * 110, c + g * 200, c + g * 270]
    r = [(0, 34), (0.35, 92), (0.6, 84), (0.82, 88), (1, 40)]
    skin(w, B.Body(B.path(P), r, r, back=u), 14, 36, 21, lambda s, f, i, q: ("late", W.BLUE if 0.60 < s < 0.66 else THROAT if s >= 0.66 else COAT))
    w.part = "bill"
    E = [hold(c + g * (285 + 36 * j) - u * 2.6 * j * j, 480, 1134) for j in range(6)]
    w.rod(E, 34, 32, 34, TWIG, taper=lambda t: 1.1 - 0.6 * t, normal=u)
    w.part = "bee"
    ball(w, E[-1] + g * 58, (s_, u, g), (30, 30, 46), 22, (22, 18, 22), THROAT)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + g * 205 + s_ * m * 92 + u * 20, 480, 1134), W.unit(s_ * m + u * 0.3), g, (34, 24, 34), THROAT)
        for q in range(11):                                                # one flat fan of feathers a side
            t = q / 10
            d = W.unit(s_ * m * (1.0 - 0.45 * t) - g * (-0.35 + 1.35 * t) + u * 0.32)
            root = c + s_ * m * 88 + g * (100 - 190 * t)
            L = int(13 - 6 * t - (2 if q == 0 else 0))
            w.part = "late wing"
            w.rod([hold(root + d * 36 * (i + 0.5), 480, 1110) for i in range(L)], 40, 20, 34, lambda i, *_, L=L: W.BLUE if i == L - 1 else THROAT if i < 3 else COAT, normal=u, taper=lambda s: 0.62 + 0.5 * s)
    for j in range(-3, 4):
        w.part = "late tail"
        w.rod([hold(c - g * (245 + 36 * i) + s_ * j * (10 + 5 * i), 480, 1110) for i in range(10 if j == 0 else 6)], 28, 20, 34, lambda i, *_: W.BLUE if i % 3 == 2 else COAT, normal=u)


def bank(w):
    for q, d in enumerate(W.fibonacci(2100)):
        if d @ Y > -0.87 + 0.04 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "bank"
        w.plate(d * (1108 - 22 * round(1.5 + 1.5 * math.sin(7 * (d @ X) + 2 * (d @ Z)))), Y, W.unit(np.cross(Y, d)), (62, 34, 62), W.BLUE if q % 6 == 0 else TWIG)


def build(w):
    row(w)
    late(w)
    bank(w)
    B.first(w, "eye", "mask", "bill", "bee", "collar", "throat", "crown", "coat", "late", "wing", "late wing", "foot", "twig", "tail", "late tail", "twiglet", "bank")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "row": {"pos": at(-330, 40, 1080).tolist(), "target": at(560, -120, 170).tolist(), "fov": 108},
    "late": {"pos": at(-520, 560, 820).tolist(), "target": at(60, 560, 200).tolist(), "fov": 108},
    "behind": {"pos": at(300, 300, -1080).tolist(), "target": at(0, -40, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lavender", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Mass"), ("Bee", "Charge"), ("Swallow", "Time"), ("Swift", "Space"))]
HIVES = []

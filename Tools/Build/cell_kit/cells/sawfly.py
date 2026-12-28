"""Fourteen sawfly grubs round the edge of one leaf, all with their tails in the air, and the core in the hole they have eaten.

Touch one of them and every one of them does it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sawfly"
SEED = 1182
NAME = "They All Do It at Once"
DESCRIPTION = "They were having their dinner. They sit in a row along the edge of the leaf and eat it from the outside in, and nobody pushes. Then something came too close, and up went all fourteen tails together, bent over like a row of coat hooks. They do not know what it was. They do not know what they are going to do next, either, but whatever it is they will all be doing it. Go round the leaf, in and out of the tails, and through the hole past the core."
PARTS = {"nucleus": "Magnifier", "membrane": "Antcity", "cytoplasm": ("Foragers", "clumps"), "sky": "Leafcarriers"}
ORIGIN = {
    "maker": "living sawfly grubs on a birch leaf",
    "today": "a creature decides for itself",
    "needs": "a creature that only ever does what the row does",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, TWIG, GRUB = W.TEAMS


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


A = W.unit(at(0.10, 0.22, 0.97))                                           # the leaf looks this way
U = W.unit(at(0.34, 0.94, 0) - A * (at(0.34, 0.94, 0) @ A)); S_ = np.cross(U, A)  # and its tip is up here
N = 14


def leaf(u, v):
    r = math.hypot(u, v)
    return S_ * u + U * v + A * (-70 + 90 * (r / 760) ** 2 - 40 * abs(u) / 760)


def edge(a):
    """How far the leaf still goes in this direction, after dinner."""
    k = (a / math.tau * N) % 1
    return 800 - 95 * math.sin(math.pi * k) ** 0.7 + 34 * math.cos(a) * (1 if math.cos(a) > 0 else 0)


def blade(w):
    st = 48
    for i in range(-18, 19):
        for j in range(-18, 19):
            u, v = i * st, j * st
            r = math.hypot(u, v); a = math.atan2(u, v)
            hole = 455 + 26 * math.sin(5 * a) + 18 * math.sin(11 * a + 1)
            if not hole < r < edge(a):
                continue
            p = leaf(u, v)
            n_ = W.unit(A - (S_ * u + U * v) / 760 * 0.22 + S_ * math.copysign(0.05, u))
            rib = i == 0
            vein = (v - 0.75 * abs(u)) % 200 < st * 0.95
            w.part = "rib" if rib else "vein" if vein else "blade"
            w.plate(p + n_ * (12 if rib else 0), n_, U, (44, 34 if rib else 30, 44), TWIG if rib else W.BLUE if vein else LEAF)


def grub(w, q):
    a = (q + 0.5) / N * math.tau
    o = S_ * math.sin(a) + U * math.cos(a); t_ = np.cross(A, o)
    e = edge(a)
    c = leaf(e * math.sin(a), e * math.cos(a))
    k = 1.0 + 0.05 * math.sin(q * 2.7)
    # it holds on at the front, goes out along the edge, and the back half stands up and hooks over
    T = curve([c - o * 40 + A * 58, c + o * 50 + A * 66, c + o * 155 + A * 90 - t_ * 14, c + o * 250 * k + A * 130 + t_ * 26, c + o * 292 * k + A * 160 + t_ * 128, c + o * 218 * k + A * 180 + t_ * 214], 480, 1105, 33)
    n = len(T)
    r = [(0, 46), (0.2, 56), (0.6, 50), (0.9, 38), (1, 26)]
    skin(w, B.Body(B.path(T), r, r, back=t_), n, 34, 13, lambda s, f, i, q_: ("grub", W.BLUE if i % 3 == 2 else GRUB))
    w.part = "head"
    h = T[0] - o * 34
    ball(w, h, (t_, A, -o), (46, 44, 40), 20, (30, 18, 30), TWIG)
    for m in (-1, 1):
        w.plate(hold(h + t_ * m * 40 + A * 34 - o * 14, 474, 1130), W.unit(t_ * m + A), o, (20, 26, 20), W.BLUE)
        for j in range(3):                                                 # three pairs of feet, round the edge of the leaf
            w.part = "foot"
            w.plate(T[1 + j] + t_ * m * 74 - A * 34, t_, A, (18, 20, 50), TWIG)


def twig(w):
    b0 = leaf(0, -800)
    T = curve([b0, b0 - U * 130 - A * 20, b0 - U * 230 - A * 160], 600, 1100, 32)
    w.part = "stalk"
    w.rod(list(T), 52, 48, 31, lambda j, *_: W.BLUE if j % 5 == 4 else TWIG)
    Q = curve([at(1000, -480, -120), at(600, -800, -200), at(120, -960, -260), at(-420, -930, -300), at(-880, -640, -260), at(-1040, -200, -300)], 700, 1090, 40)
    k = [(0, 88), (0.5, 72), (1, 40)]
    skin(w, B.Body(B.path(Q), k, k, back=Y), len(Q), 48, 24, lambda s, f, i, q: ("twig", W.BLUE if i % 6 == 5 else TWIG))
    for c, g in ((at(-880, -560, -120), at(-0.1, 0.9, 0.25)), (at(860, -600, -120), at(0.15, 0.9, 0.2)), (at(-300, -960, -120), at(-0.4, 0.2, 0.9))):  # leaves nobody has started on
        g = W.unit(g); n_ = W.unit(-W.unit(c) - g * (-W.unit(c) @ g)); s_ = np.cross(g, n_)
        for r in range(9):
            wd = 150 * math.sin(math.pi * (r + 0.9) / 10) ** 0.8
            for m in (-1, 1):
                for k_ in range(3):
                    p = c + g * (40 + 42 * r) + s_ * m * wd * (k_ + 0.5) / 3 + n_ * 14 * k_
                    if 560 < np.linalg.norm(p) < 1128:
                        w.part = "whole leaf"
                        w.plate(p, n_, g, (wd / 3 * 0.86, 14, 36), W.BLUE if k_ == 0 and r % 2 else LEAF)


def build(w):
    for q in range(N):
        grub(w, q)
    blade(w)
    twig(w)
    B.first(w, "head", "grub", "foot", "rib", "vein", "blade", "stalk", "twig", "whole leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "tails": {"pos": at(640, 420, 860).tolist(), "target": at(-200, 300, 120).tolist(), "fov": 108},
    "side": {"pos": at(760, -620, 520).tolist(), "target": at(0, 0, 60).tolist(), "fov": 112},
    "under": {"pos": at(-420, -300, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Shieldbug", "Mass"), ("Ichneumon", "Charge"), ("Ladybird", "Time"), ("Siskin", "Space"))]
HIVES = []

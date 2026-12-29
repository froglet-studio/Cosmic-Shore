"""An opossum going along a bough with all nine of her young on her back and the core in the crook of her tail.

They got too big for the pouch some time ago, and nobody has told them to walk.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "opossum"
SEED = 971
NAME = "Has Everybody Got a Seat"
DESCRIPTION = "An opossum carries the whole family on her back until they start falling off. There are nine of them up there, and the bough is not wide. Her tail is as good as a hand, and she has put it round the core so that she does not lose that as well. Fly along the bough under her chin, over the top past all nine, and down the tail in a spiral."
PARTS = {"nucleus": "Chameleon", "membrane": "Autumn", "cytoplasm": ("Tracks", "even"), "sky": "Sincethursday"}
ORIGIN = {
    "maker": "a living opossum and her nine young",
    "today": "a creature moves by itself, and its young find their own way",
    "needs": "a passenger: small creatures that ride on a big one of their own kind, hold on when it turns, and drop off one by one when they are grown",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOUGH, FUR, PALE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def way(t):
    return B.bezier([at(1040, -60, 420), at(840, 620, 420), at(120, 900, 330), at(-580, 760, 330), at(-960, 260, 200)], 200)[int(round(199 * t))]


def bough(w):
    P = [hold(way(t) * 0.86, 640, 960) for t in np.linspace(0, 1, 9)]
    tube(w, P, [(0, 74), (0.5, 62), (1, 40)], [(0, 74), (0.5, 62), (1, 40)], 42, 40, lambda s, f, i, q: ("bough", W.BLUE if (i * 2 + q) % 7 == 0 else BOUGH), lo=560, hi=1125)
    for i, (t, v) in enumerate(((0.10, at(0.5, -0.8, 0.5)), (0.20, at(0.7, 0.5, -0.5)), (0.84, at(-0.6, 0.6, 0.4)), (0.95, at(-0.2, -0.9, 0.3)))):
        r = way(t) * 0.86
        v = W.unit(v)
        w.part = "twig"
        w.rod(W.resample(np.array([hold(p, 560, 1110) for p in B.bezier([r + v * 50, r + v * 190, r + v * 330 + Y * 50], 12)]), 38), 26, 24, 36, BOUGH, normal=Z, taper=lambda x: 1.2 - 0.6 * x)
        for j in range(5):
            c = hold(r + v * (110 + 52 * j) + Y * 14, 560, 1090)
            d = W.unit(np.cross(v, Z) * (-1) ** j + v * 0.5)
            w.part = "leaf"
            for L, wd in ((40, 34), (76, 52), (112, 40), (142, 20)):
                w.plate(hold(c + d * L, 560, 1115), W.unit(Z + v * 0.3), d, (wd, 13, 33), BOUGH if L != 76 else W.BLUE)


def face(w, h, g, o, k):
    """A long pale face, a pink nose, and ears like petals."""
    g = W.unit(g)
    o = W.unit(o - g * (o @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (104 * k, 96 * k, 118 * k), int(110 * k ** 0.6), (42 * k ** 0.7, 17, 42 * k ** 0.7), lambda q, d: PALE if d @ g > -0.15 else FUR)
    P = [h + g * 80 * k, h + g * 170 * k - o * 14 * k, h + g * 260 * k - o * 30 * k]
    if k > 0.5:
        tube(w, P, [(0, 78 * k), (0.6, 46 * k), (1, 24 * k)], [(0, 70 * k), (0.6, 42 * k), (1, 24 * k)], 6, 32, lambda s, f, i, q: ("snout", PALE), back=o, lo=500, hi=1125)
    else:
        w.part = "snout"
        w.rod([h + g * L * k - o * 0.05 * L * k for L in (120, 180)], 60 * k, 56 * k, 52 * k, PALE, normal=o)
    w.part = "nose"
    ball(w, P[2] + g * 20 * k, (s_, o, g), (28 * k, 24 * k, 24 * k), max(6, int(16 * k)), (22 * k + 4, 13, 22 * k + 4), FUR)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + g * 92 * k + s_ * m * 62 * k + o * 42 * k, (s_, o, g), (26 * k, 26 * k, 26 * k), max(6, int(16 * k)), (20 * k + 4, 14, 20 * k + 4), BOUGH)
        w.part = "ear"
        e = W.unit(s_ * m * 0.75 + o * 0.75 - g * 0.15)
        for i in range(3):
            for j in range(-1, 2):
                if i == 2 and j:
                    continue
                w.plate(h + e * (112 + 32 * i) * k + np.cross(g, e) * j * 32 * k, g, e, (29 * k, 12, 29 * k), FUR if j or i == 2 else W.BLUE)
        if k > 0.5:
            w.part = "whisker"
            for i in range(3):
                q = W.unit(s_ * m + g * (0.3 - 0.3 * i) - o * 0.15 * i)
                w.rod([P[1] + q * L * k for L in (74, 112, 150)], 9, 9, 34, W.BLUE, normal=o)


def mother(w):
    P = [way(t) * 1.0 for t in (0.80, 0.66, 0.50, 0.36, 0.25)]
    P = [hold(p, 700, 940) for p in P]
    b = tube(w, P, [(0, 90), (0.25, 196), (0.6, 184), (0.85, 126), (1, 84)], [(0, 80), (0.25, 168), (0.6, 160), (0.85, 116), (1, 80)], 22, 46,
             lambda s, f, i, q: ("body", W.BLUE if (3 * i + q) % 13 == 0 else FUR), lo=560, hi=1130)
    h = hold(way(0.17) * 1.0 + Z * 70, 700, 930)
    face(w, h, at(-0.30, -0.72, 0.62), at(0.80, 0.50, 0.30), 1.55)
    # the tail: down the far end and twice round the core
    T = [b.path(0.02), hold(way(0.90), 700, 900)]
    for t in np.linspace(0, 1, 40):
        a = math.pi * 1.04 + 9.0 * t
        r = 700 - 185 * min(1, 2.2 * t)
        T.append(at(r * math.cos(a), 180 - 470 * t + 60 * math.sin(a), r * math.sin(a)))
    R = W.resample(np.array([hold(p, 520, 1000) for p in T]), 34)
    n = len(R)
    for i in range(1, n - 1):
        g = W.unit(R[i + 1] - R[i - 1])
        o = W.unit(R[i] - g * (R[i] @ g))
        s_ = np.cross(o, g)
        r = 56 - 36 * i / n
        w.part = "long tail"
        for f in (0.0, math.tau / 3, 2 * math.tau / 3):
            d = o * math.cos(f) + s_ * math.sin(f)
            w.plate(R[i] + d * r * 0.6, d, g, (r * 1.7, 13, 29), PALE if i % 5 else W.BLUE)
    for m in (-1, 1):                                                      # hands on the bough
        for s, n_ in ((0.84, 1), (0.22, -1)):
            r = b.at(s, m * 1.9, 0)
            c, z, o, s_ = b.frame(s)
            f = r - o * 120 + s_ * m * 14
            w.part = "leg"
            w.rod([r + (f - r) * x for x in (0.1, 0.4, 0.7, 1.0)], 62, 52, 40, FUR, normal=z)
            for j in range(4):
                d = W.unit(z * n_ * (0.8 - 0.4 * j) + s_ * m * (0.3 + 0.2 * j) - o * 0.4)
                w.part = "finger"
                w.rod([f + d * L for L in (28, 56, 80)], 15, 14, 26, PALE, normal=o)
    return b


def nine(w, b):
    """In no sort of order."""
    for i in range(9):
        s = 0.12 + 0.085 * i
        f = (0.0, 0.95, -0.9)[i % 3] + 0.12 * math.sin(i * 2.0)
        o = b.out(s, f)
        _c, z, _o, s_ = b.frame(s)
        k = 0.50 + 0.03 * math.sin(i * 1.9)
        p = b.at(s, f, 62)
        g = W.unit((z if i % 4 else -z) + s_ * 0.6 * math.sin(i * 2.3) + Z * 0.5)
        g = W.unit(g - o * (g @ o) * 0.8)
        if np.linalg.norm(p) > 1035:
            p = hold(p, 500, 1035)
        w.part = "young"
        ball(w, p - g * 34, (np.cross(o, g), o, g), (62, 58, 82), 40, (32, 15, 32), lambda q, d: W.BLUE if q % 7 == 0 else BOUGH)
        face(w, hold(p + g * 62 + o * 22, 500, 1035), g, o, k)
        w.part = "small tail"
        w.rod([hold(p - g * (112 + L) - o * 0.004 * L * L, 500, 1090) for L in (0, 30, 60, 90)], 14, 13, 28, PALE, normal=o)


def build(w):
    b = mother(w)
    nine(w, b)
    bough(w)
    B.first(w, "nose", "eye", "snout", "head", "ear", "finger", "young", "small tail", "leg", "long tail", "body", "whisker", "bough", "leaf", "twig")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 120, 1165).tolist(), "target": at(0, 90, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 260, 980).tolist(), "target": at(620, 480, 120).tolist(), "fov": 90},
    "nine": {"pos": at(-160, 1010, 520).tolist(), "target": at(80, 820, 0).tolist(), "fov": 100},
    "tail": {"pos": at(-820, -520, 640).tolist(), "target": at(0, 40, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Mouse", "Time"), ("Moth", "Space"), ("Firefly", "Charge"))]
HIVES = []

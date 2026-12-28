"""A stick insect as long as the cell, standing over the core and being a twig.

It has been a twig since Tuesday week. It is very good at it, apart from the eating.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stickinsect"
SEED = 1056
NAME = "Just a Twig, Thank You"
DESCRIPTION = "There are four twigs here and one of them has a face. It stands right over the core on six thin legs, and when the wind blows it sways a little, because that is what a twig would do. The leaf in front of it has a neat round bite out of it. Fly along its back, down a leg, and out past the leaf."
PARTS = {"nucleus": "Mummycase", "membrane": "Beetles", "cytoplasm": ("Antsforsupper", "layers"), "sky": "Verypatient"}
ORIGIN = {
    "maker": "a living stick insect and the bramble that it eats at night",
    "today": "whatever is alive looks alive",
    "needs": "a creature that is taken for a plant: it holds still among the stems while anybody is near, and only walks when nobody is looking",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STICK, TWIG, LEAF = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def beast(w):
    P = [at(-1010, 420, 60), at(-560, 540, 130), at(-60, 580, 160), at(330, 600, 180), at(720, 640, 200)]
    pts = B.path(P, 40)
    J = (0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.78)                         # the joints, like the joints of a stem

    def wide(s):
        return (26 + 44 * min(1, s / 0.25)) * (1.0 if s < 0.86 else 1.0 - 1.6 * (s - 0.86)) + 20 * max(0, 1 - min(abs(s - j) for j in J) / 0.018)
    b = B.Body(pts, wide, wide, back=Y)
    skin(w, b, 58, 36, 16, lambda s, f, i, q: ("joint", LEAF) if min(abs(s - j) for j in J) < 0.010 else ("stick", W.BLUE if (i + 3 * q) % 9 == 0 else STICK))
    # small thorns
    for i in range(16):
        s = 0.06 + 0.052 * i
        f = 0.9 * (-1) ** i
        c = b.at(s, f, 6)
        w.part = "thorn"
        w.plate(c + b.out(s, f) * 22, b.frame(s)[1], b.out(s, f), (18, 16, 40), LEAF)
    # head, eyes, and two feelers held out straight in front with the forelegs
    c, g, o, s_ = b.frame(1.0)
    h = c + g * 40
    w.part = "head"
    ball(w, h, (s_, o, g), (60, 56, 92), 60, (33, 18, 33), lambda q, d: W.BLUE if q % 9 == 0 else STICK, keep=lambda d: d[2] > -0.6)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + s_ * m * 58 + g * 40 + o * 18, (s_, o, g), (26, 26, 26), 16, (21, 18, 21), LEAF)
        d = W.unit(g * 1.0 + s_ * m * 0.42 + o * 0.35 * m)
        w.part = "feeler"
        w.rod([hold(h + d * L, 500, 1135) for L in range(110, 420, 40)], 20, 18, 36, W.BLUE, normal=o, taper=lambda t: 1.2 - 0.5 * t)
    legs = ((0.80, (720, 780, 330), (1010, -330, 330)), (0.60, (10, 930, 440), (-560, -700, 560)), (0.46, (-600, 830, 300), (-1000, -380, 330)),
            (0.80, (560, 900, -200), (640, -800, -360)), (0.60, (260, 980, -240), (300, -860, -560)), (0.46, (-480, 940, -160), (-700, -760, -360)))
    for n, (s, k, e) in enumerate(legs):
        r = b.path(s)
        m = 1 if n < 3 else -1
        k, e = at(*k), at(*e)
        r = r + W.unit(k - r) * 54
        w.part = "leg"
        for a, z_, w0 in ((r, k, 38), (k, e, 30)):
            Q = W.resample(np.array([hold(p, 500, 1130) for p in np.linspace(a, z_, 30)]), 48)
            w.rod(Q, w0, w0, 44, STICK, normal=Z, taper=lambda t: 1.15 - 0.3 * t)
        w.part = "knee"
        ball(w, hold(k, 500, 1110), (X, Y, Z), (32, 32, 32), 16, (24, 18, 24), LEAF)
        w.part = "foot"
        d = W.unit(e - k)
        for a in (-0.5, 0.5):
            v = W.unit(d + X * a)
            w.rod([hold(e + v * L, 500, 1130) for L in (26, 58, 86)], 22, 20, 28, LEAF, normal=Z)


def leaf(w, base, go, up, long, broad, bite=None):
    go = W.unit(go)
    up = W.unit(up - go * (up @ go))
    sd = np.cross(go, up)
    n = max(5, int(long / 48))
    for i in range(n):
        t = (i + 0.5) / n
        half = broad * math.sin(math.pi * t ** 0.8) ** 0.8 + 8
        k = max(1, int(half / 34))
        for m in (-1, 1):
            for q in range(k):
                u = (q + 0.5) / k * half
                p = base + go * t * long + sd * m * u + up * (0.20 * u - 90 * t * t)
                if bite is not None and np.hypot(t * long - bite[0], m * u - bite[1]) < bite[2]:
                    continue
                if not 500 < np.linalg.norm(p) < 1135:
                    continue
                w.part = "leaf"
                w.plate(p, W.unit(up - sd * m * 0.2), W.unit(go + sd * m * 0.10), (half / k * 0.84, 13, long / n * 0.86), LEAF)
        p = base + go * t * long + up * (8 - 90 * t * t)
        if 500 < np.linalg.norm(p) < 1135:
            w.part = "rib"
            w.plate(p, up, go, (14, 22, long / n * 0.9), W.BLUE)


def bramble(w):
    stems = (((-1040, -330, 200), (-420, -620, 420), (300, -600, 640), (980, -430, 300)),
             ((-900, -560, -380), (-300, -640, -640), (360, -560, -760), (900, -360, -520)),
             ((380, -860, 420), (800, -560, 480), (1010, -40, 420), (960, 330, 420)))
    for n, S in enumerate(stems):
        t = tube(w, [at(*p) for p in S], [(0, 52), (1, 40)], [(0, 52), (1, 40)], 30, 38, lambda s, f, i, q: ("twig", W.BLUE if (i * 3 + q) % 10 == 0 else TWIG), back=Y, lo=640, hi=1080, thick=18)
        for j in range(9):
            s = 0.08 + 0.105 * j
            f = 1.1 * (-1) ** j
            w.part = "prickle"
            w.plate(t.at(s, f, 26), t.frame(s)[1], W.unit(t.out(s, f) - t.frame(s)[1] * 0.5), (20, 18, 48), TWIG)
        for j, s in enumerate((0.20, 0.52, 0.84)):
            m = (-1) ** (j + n)
            c, z, o, sd = t.frame(s)
            d = W.unit(z * 0.4 + sd * m * 0.5 + W.unit(-c) * 0.10 + (Y if n < 2 else X * 0.0 + Z * 0.5) * 0.35)
            leaf(w, c + d * 50, d, W.unit(Y * 0.4 + Z), 340, 130)
    # the one that it is working on
    leaf(w, at(950, 330, 440), at(-0.32, 0.55, 0.0), Z, 420, 150, bite=(250, 130, 105))


def build(w):
    beast(w)
    bramble(w)
    B.first(w, "eye", "head", "knee", "foot", "leg", "feeler", "joint", "stick", "thorn", "twig", "prickle", "rib", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 60, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 560, 900).tolist(), "target": at(800, 700, 120).tolist(), "fov": 100},
    "under": {"pos": at(-320, -240, 960).tolist(), "target": at(120, 420, 0).tolist(), "fov": 114},
    "along": {"pos": at(-960, 560, 340).tolist(), "target": at(200, 560, 60).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("StickInsect", "Time"), ("LeafInsect", "Space"), ("Mantid", "Charge"), ("Weevil", "Mass"))]
HIVES = []

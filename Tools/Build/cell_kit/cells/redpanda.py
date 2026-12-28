"""A red panda draped along a bough over the core, with its tail hung down round it.

It had the name first. The other one was found forty-eight years later.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "redpanda"
SEED = 1145
NAME = "It Was Called That First"
DESCRIPTION = "There was a panda, and it was this one. Then somebody found a large bear that ate the same thing, and gave the bear the name, and the bear became very well known. It has never said anything about it. It has a good bough, and a tail with rings that goes over its nose when it is cold. The core is hanging on to the tail. Fly down the rings, one after another, round underneath the core, and come up in front of its face."
PARTS = {"nucleus": "Twolefttofind", "membrane": "Zoogarden", "cytoplasm": ("Sunworship", "even"), "sky": "Overgrown"}
ORIGIN = {
    "maker": "a living red panda in a mountain wood",
    "today": "a creature has its name to itself",
    "needs": "a creature that hangs itself over a bough like washing, and stays there",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FUR, BOUGH, RING = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def bough(w):
    P = [at(-1010, 330, -170), at(-560, 560, -60), at(0, 600, 0), at(520, 640, 10), at(990, 420, -80)]
    R = W.resample(np.array([hold(p, 560, 1080) for p in B.bezier(P, 90)]), 44)
    R = np.array([hold(p + Y * max(0, 560 - np.linalg.norm(p)), 560, 1080) for p in R])
    b = B.Body(B.path(R), [(0, 88), (0.5, 70), (1, 44)], [(0, 84), (0.5, 66), (1, 42)], back=Y)
    skin(w, b, len(R), 40, 30, lambda s, f, i, q: ("bough", W.BLUE if (i * 2 + q) % 7 == 0 else BOUGH))
    for k, (s, d, n) in enumerate(((0.10, at(-0.2, 0.7, 0.7), 5), (0.22, at(-0.2, -0.8, 0.6), 6), (0.86, at(0.5, 0.6, -0.7), 5), (0.94, at(0.5, -0.9, 0.3), 7), (0.78, at(0.4, -0.7, 0.7), 5), (0.03, at(-0.2, -1, -0.1), 7))):
        r = b.path(s); d = W.unit(d)
        w.part = "twig"
        Q = [hold(r + d * (70 + 46 * j) + Y * -3 * j * j, 500, 1120) for j in range(n)]
        w.rod(Q, 38, 34, 44, BOUGH, normal=Z)
        for j in range(1, n):                                              # bamboo leaf, or near enough
            for m in (-1, 1):
                g = W.unit(np.cross(d, Z) * m + d * 0.7 - Y * 0.25)
                w.part = "leaf"
                w.rod([hold(Q[j] + g * (30 + 44 * t), 480, 1134) for t in range(3)], 40, 24, 42, lambda i, *_: W.BLUE if i == 1 else BOUGH, normal=W.unit(np.cross(g, d)), taper=lambda t: 1.2 - 0.8 * t)
    return b


def panda(w):
    P = [at(-430, 740, 20), at(-180, 860, 40), at(120, 880, 60), at(390, 820, 110)]
    b = B.Body(B.path([hold(p, 690, 980) for p in B.bezier(P, 60)]), [(0, 104), (0.3, 178), (0.65, 176), (0.9, 128), (1, 108)], [(0, 92), (0.3, 142), (0.65, 142), (0.9, 116), (1, 98)], back=Y)
    skin(w, b, 21, 44, 17, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else FUR))
    h = at(520, 790, 230)
    F = W.unit(at(0.46, -0.30, 0.84)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (190, 158, 140), 170, (44, 24, 44), lambda q, d: W.BLUE if q % 8 == 0 else FUR)

    def face(u, v, lift=0.0):
        z = math.sqrt(max(0.05, 1 - (u / 196) ** 2 - (v / 164) ** 2))
        return h + S_ * u + V * v + F * (150 * z + lift), W.unit(S_ * u / 196 + V * v / 164 + F * z)
    for m in (-1, 1):
        for u, v, sz, dom in ((66, 34, (50, 26, 50), RING), (112, 74, (62, 26, 34), W.BLUE), (92, -4, (34, 26, 60), W.BLUE), (110, -62, (62, 26, 42), W.BLUE), (152, -14, (34, 26, 70), W.BLUE), (58, -66, (40, 26, 40), RING)):
            p, o = face(m * u, v, 16)
            w.part = "eye" if (u, v) == (66, 34) else "mask"
            w.plate(hold(p, 480, 1138), o, V, sz, dom)
            if w.part == "eye":
                w.plate(hold(p + o * 22, 480, 1140), o, V, (24, 18, 24), W.BLUE)
        r = h + S_ * m * 132 + V * 128 - F * 20                            # ears, white at the edge
        d = W.unit(V + S_ * m * 0.55)
        for j in range(3):
            wd = 128 - 36 * j
            w.part = "ear"
            w.plate(hold(r + d * (10 + 40 * j), 480, 1138), F, d, (wd, 34, 38), RING if j < 2 else W.BLUE)
            for e in (-1, 1):
                w.plate(hold(r + d * (10 + 40 * j) + np.cross(F, d) * e * (wd / 2 + 16), 480, 1138), F, d, (22, 38, 38), W.BLUE)
    for j in range(3):                                                     # a short nose
        w.part = "nose"
        w.plate(hold(h + F * (152 + 30 * j) - V * 34, 480, 1138), F, V, (92 - 14 * j, 28, 70 - 10 * j), W.BLUE if j < 2 else RING)
    for s, m, L, z in ((0.88, 1, 7, 120), (0.88, -1, 6, -110), (0.20, 1, 6, 120), (0.20, -1, 5, -120)):
        r = b.at(s, math.pi - m * 0.95, -10)                               # legs, left to hang
        pts = [hold(r + at(18 * math.sin(j), -38 * j, z * 0.10 * j), 500, 1130) for j in range(L)]
        w.part = "leg"
        w.rod(pts, 92, 84, 37, lambda i, *_: W.BLUE if i == 3 else RING, normal=Z, taper=lambda t: 1.15 - 0.25 * t)
        e = pts[-1]
        for j in range(4):
            w.part = "claw"
            w.plate(hold(e + at((j - 1.5) * 24, -40, 22), 480, 1138), Z, Y, (15, 22, 40), W.BLUE)
    return b


def brush(w, b):
    """The tail. Twelve rings, if you are counting."""
    P = [b.path(0.03), at(-700, 760, 80), at(-930, 420, 160), at(-960, 0, 200), at(-820, -430, 210), at(-470, -760, 210), at(0, -860, 200), at(420, -780, 190), at(700, -560, 170)]
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b_, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b_) + (c - a) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (3 * b_ - a - 3 * c + d) * t ** 3))
    R = W.resample(np.array([hold(p, 640, 980) for p in C]), 42)
    t_ = B.Body(B.path(R), [(0, 74), (0.12, 118), (0.5, 142), (0.85, 124), (1, 40)], [(0, 70), (0.12, 108), (0.5, 130), (0.85, 114), (1, 36)], back=Z)
    skin(w, t_, len(R), 44, 17, lambda s, f, i, q: ("tail", W.BLUE if i % 5 in (4,) else RING if (i // 5) % 2 else FUR))


def build(w):
    b = panda(w)
    brush(w, b)
    bough(w)
    B.first(w, "eye", "nose", "mask", "ear", "head", "claw", "leg", "body", "tail", "leaf", "twig", "bough")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 560, 960).tolist(), "target": at(480, 790, 200).tolist(), "fov": 88},
    "tail": {"pos": at(-900, -560, 860).tolist(), "target": at(-300, -300, 80).tolist(), "fov": 112},
    "back": {"pos": at(-520, 820, -820).tolist(), "target": at(0, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Bamboo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BeardLichen", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Panda", "Mass"), ("Butterfly", "Charge"), ("Moth", "Time"), ("Squirrel", "Space"))]
HIVES = []

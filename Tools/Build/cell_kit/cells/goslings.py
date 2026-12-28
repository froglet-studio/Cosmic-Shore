"""Goslings following a pair of wellington boots round the core, with everybody in step.

They saw him first, so that was that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goslings"
SEED = 1305
NAME = "It Was the Boots They Followed"
DESCRIPTION = "They come out of the egg and whatever is there is their mother. It takes about a day. He was there. So they went where he went, down the lane and into the river, and when he swam they swam, and if he got too far in front they cried. He slept with them outside his window. He found out in the end that it wasn't his face, it was the boots, and somebody else could put them on and off they'd go. They grew up and flew away and came back every spring to see the boots."
PARTS = {"nucleus": "Wheresthelastone", "membrane": "Fronds", "cytoplasm": ("Splashing", "even"), "sky": "Mindyourheads"}
ORIGIN = {
    "maker": "living goslings and somebody to walk behind",
    "today": "a creature that follows the first thing it sees",
    "needs": "something that others will follow anywhere",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, BOOTS, GOSLING = W.TEAMS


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


def ring(a, r=0.0):
    """A point on the lane, which goes round the core, and the way it is going, and up."""
    o = at(math.cos(a), math.sin(a), 0); return o * (634 + r), at(-math.sin(a), math.cos(a), 0), o


def boots(w):
    for q, (a, lift, tip) in enumerate(((2.02, 0, 0.0), (1.52, 60, -0.35))):
        p, g, u = ring(a, lift - 62); g, u = W.unit(g * math.cos(tip) + u * math.sin(tip)), W.unit(u * math.cos(tip) - g * math.sin(tip)); z = 95 * (1 if q else -1) + 60
        for h in range(9):                                                 # the leg of it
            c = p + u * (60 + 33 * h) + Z * z; r = 84 + 2.4 * h; k = 16
            if np.linalg.norm(c) > 1085:
                break
            for i in range(k):
                t = (i + 0.5 * (h % 2)) / k * math.tau; e = g * math.cos(t) + Z * math.sin(t); w.part = "boot"
                w.plate(hold(c + e * r, 480, 1140), e, u, (29, 24, 31), W.BLUE if h in (7, 8) or (h == 3 and i % 2) else BOOTS)
        for i in range(9):                                                 # and the foot
            c = p + g * (70 + 30 * i) + Z * z; H = 92 * math.cos(i / 9.5 * math.pi / 2) ** 0.5
            for j in range(9):
                t = j / 8 * math.pi; e = Z * math.cos(t) + u * math.sin(t); w.part = "foot"
                w.plate(hold(c + Z * math.cos(t) * 78 * min(1, H / 70) + u * (math.sin(t) * H - 6), 474, 1140), e, g, (28, 24, 28), W.BLUE if i == 8 else BOOTS)
        for i in range(-2, 11):
            for j in (-1, 0, 1):
                w.part = "sole"
                w.plate(hold(p + g * (30 * i) - u * 40 + Z * (z + 50 * j), 474, 1140), u, g, (46, 28, 28), W.BLUE if i % 2 else GRASS)


def gosling(w, a, k, q):
    p, g, u = ring(a, -22); wob = 0.16 * (1 if q % 2 else -1); g = W.unit(g + Z * wob); z = 70 + 30 * math.sin(q * 2.4); s = np.cross(u, g)
    def at_(x, y, zz):
        return p + (g * x + u * y + s * zz) * k + Z * z
    w.part = "down"
    ball(w, at_(0, 120, 0), (s, u, g), (84 * k, 74 * k, 112 * k), int(96 * k * k), (30, 22, 30), lambda i, d: W.BLUE if i % 9 == 0 or d[1] < -0.5 else GOSLING)
    N = W.resample(np.array([at_(84, 170, 0), at_(118, 232, 0), at_(132, 290, 0)]), 26); w.part = "neck"
    w.rod([hold(x, 480, 1120) for x in N], 50 * k, 46 * k, 26, lambda i, *_: GOSLING)
    c = at_(140, 336, 0); w.part = "head"; f = W.unit(g + u * (0.30 if q % 3 == 0 else 0.05))
    ball(w, c, (s, u, f), (54 * k, 52 * k, 62 * k), int(46 * k * k), (27, 22, 27), lambda i, d: GOSLING)
    for i in range(3):
        w.part = "bill"
        w.plate(hold(c + f * (72 * k + 21 * i) - u * (8 + 3 * i), 474, 1150), u, f, ((46 - 8 * i) * k, 26, 20), W.BLUE if i == 2 else BOOTS)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + s * m * 62 * k + f * 14 + u * 12, 474, 1150), s * m, f, (24, 22, 24), BOOTS)
        w.part = "wing"
        for i in range(4):
            w.plate(hold(at_(-52 + 34 * i, 140 + 4 * i, m * 104), 474, 1130), s * m, g, (44 - 7 * abs(i - 1.5), 20, 31), W.BLUE if i == 0 else GOSLING)
        st = 44 * m * (1 if q % 2 else -1); w.part = "leg"                 # left, right
        w.rod([hold(at_(st * j / 2 - 6, 40 - 26 * j, m * 36), 474, 1130) for j in range(3)], 20, 22, 25, BOOTS)
        for j in range(3):
            w.part = "web"
            w.plate(hold(at_(st + 24 + 22 * j, -26, m * 36), 474, 1130), u, g, ((26 + 11 * j) * k, 18, 20), W.BLUE if j == 2 else BOOTS)
    for i in range(3):
        w.part = "tail"
        w.plate(hold(at_(-120 - 22 * i, 142 + 12 * i, 0), 474, 1130), u, g, ((52 - 14 * i) * k, 20, 21), W.BLUE if i == 2 else GOSLING)


def lane(w):
    n = 78
    for i in range(n):                                                     # the lane, going all the way round, with grass on both sides
        a = i / n * math.tau; o = at(math.cos(a), math.sin(a), 0); T = at(-math.sin(a), math.cos(a), 0)
        for j in range(-4, 6):
            r = 528 - 0.9 * j * j + 6 * math.sin(i * 2.3 + j); w.part = "lane"; rut = abs(j) in (2, 3)
            w.plate(o * (r - (14 if rut else 0)) + Z * 47 * j, o, T, (43, 22, math.tau * 528 / n * 0.46 * 2 * 0.92 / 2 + 1), W.BLUE if rut and i % 2 else GRASS)
        for m in (-1,):
            for b_ in range(2):
                L = 2 + (i * 5 + b_ * 3 + m) % 4; e = W.unit(o + Z * m * (0.55 + 0.3 * b_) + T * 0.3 * math.sin(i * 1.7 + b_)); w.part = "blade"
                w.rod([hold(o * 520 + Z * m * (232 + 26 * b_) + T * 16 * b_ + e * (18 + 29 * h) + T * 3 * h * h, 490, 1130) for h in range(L)], 17, 15, 29, lambda h, *_, L=L: W.BLUE if h == L - 1 else GRASS, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    boots(w)
    for q in range(7):
        gosling(w, 0.86 - 0.64 * q - 0.02 * math.sin(q * 3), 1.17 + 0.05 * math.sin(q * 1.9), q)
    lane(w)
    B.first(w, "eye", "bill", "head", "neck", "wing", "tail", "web", "leg", "down", "sole", "foot", "boot", "lane", "blade")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 760, 1040).tolist(), "target": at(-60, 700, 60).tolist(), "fov": 84},
    "line": {"pos": at(1010, 300, 560).tolist(), "target": at(500, 200, 0).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Goose", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Dragonfly", "Space"))]
HIVES = []

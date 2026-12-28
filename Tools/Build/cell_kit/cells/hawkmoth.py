"""A hawk moth hanging in the air in front of a flower, with its tongue in it, and the core in the flower.

It has been told that it is a hummingbird. It has not had time to look into it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hawkmoth"
SEED = 1168
NAME = "People Keep Saying Hummingbird"
DESCRIPTION = "It beats its wings eighty times a second, so that there seem to be a good many of them, and it stands perfectly still in the air behind a tongue as long as it is. It has a hundred flowers to do before dark. People come up and say look, a hummingbird, and it has never once had the time to put them right. Follow the tongue from its face to the core, go out between the petals, and come back through the wings."
PARTS = {"nucleus": "Butterflybush", "membrane": "Bighat", "cytoplasm": ("Bulbfield", "layers"), "sky": "Countingonit"}
ORIGIN = {
    "maker": "a living hawk moth at a night flower",
    "today": "a moth sits down to eat",
    "needs": "a moth that stands still in the air and drinks from an arm's length",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PETAL, WING, MOTH = W.TEAMS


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


F = W.unit(at(0.66, -0.66, -0.12))                                          # from the moth to the flower
V = W.unit(at(0.10, 0.30, 1) - F * (at(0.10, 0.30, 1) @ F))
S_ = np.cross(V, F)
H = at(-360, 480, 330)


def moth(w):
    P = [H + F * 40, H - F * 60 + V * 10, H - F * 190 + V * 10, H - F * 330 - V * 6, H - F * 450 - V * 60]
    b = B.Body(B.path([hold(p, 520, 1080) for p in P]), [(0, 74), (0.14, 112), (0.34, 158), (0.5, 140), (0.75, 118), (0.93, 70), (1, 46)], back=V)
    skin(w, b, 15, 44, 20, lambda s, f, i, q: ("body", W.BLUE if i in (3, 8, 10, 12) and abs(f) > 0.5 else MOTH))
    e = b.path(1.0); g = W.unit(b.path(1.0) - b.path(0.93))
    for q in range(-4, 5):                                                 # the tail opens like a lobster's
        d = W.unit(g + S_ * 0.26 * q)
        w.part = "tail"
        w.rod([hold(e + d * (20 + 36 * j), 480, 1134) for j in range(5)], 36, 16, 35, lambda j, *_: W.BLUE if j == 4 else MOTH, normal=V)
    for m in (-1, 1):
        o = W.unit(S_ * m + F * 0.55 + V * 0.1)
        w.part = "eye"
        w.plate(H + F * 30 + o * 96, o, V, (76, 28, 76), PETAL)
        w.plate(H + F * 30 + o * 120, o, V, (30, 20, 30), W.BLUE)
        w.part = "feeler"
        A = [H + F * 40 + V * 50 + S_ * m * 40, H + F * 110 + V * 190 + S_ * m * 120, H + F * 110 + V * 330 + S_ * m * 230]
        w.rod(W.resample(np.array([hold(p, 480, 1134) for p in B.bezier(A, 20)]), 34), 26, 20, 32, lambda j, *_: W.BLUE if j % 4 == 3 else MOTH, normal=F, taper=lambda t: 0.7 + 0.7 * t)
        r0 = b.at(0.28, m * 0.9, 10)
        for beat, (lift, back) in enumerate(((0.80, 0.02), (0.10, 0.10), (-0.60, 0.02))):      # the same wing three times, it is that quick
            u = W.unit(S_ * m * math.cos(lift) + V * math.sin(lift) - F * back)
            k_ = W.unit(-F - u * (-F @ u)); nn = np.cross(u, k_)
            for j in range(12):
                R = 60 + 44 * j
                lo, hi = -0.16 + 0.10 * (j / 11) ** 2 * 3, 0.95 - 0.085 * max(0, j - 3)
                n = max(1, int(R * (hi - lo) / 46))
                for q in range(n):
                    a = lo + (hi - lo) * (q + 0.5) / n
                    d = u * math.cos(a) + k_ * math.sin(a)
                    p = r0 + d * R
                    if hi > lo + 0.05 and 482 < np.linalg.norm(p) < 1134:
                        w.part = "wing %d" % (beat + 1)
                        w.plate(p, nn, d, (R * (hi - lo) / n * 0.88, 24, 39), W.BLUE if q == 0 or j == 8 else WING)


def tongue(w):
    T = curve([H + F * 110, H + F * 190 + V * 80, at(-110, 330, 520), at(20, 230, 470), at(110, 120, 465)], 474, 1100, 26)
    w.part = "tongue"
    w.rod(T, 34, 30, 25, lambda j, *_: W.BLUE if j % 5 == 4 else MOTH, normal=V)


def flower(w):
    """Five petals and a long tube behind them."""
    ax = W.unit(at(-0.22, 0.26, 1)); u = W.unit(np.cross(Y, ax)); v = np.cross(ax, u)
    for p_ in range(5):
        a = math.pi / 2 + 0.36 + p_ * math.tau / 5
        d = u * math.cos(a) + v * math.sin(a); s_ = np.cross(ax, d)
        for r in range(12):
            t = r / 11
            wd = 640 * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.75
            c = d * (480 + 50 * r) + ax * (-130 + 170 * math.sin(t * 2.4) - 190 * t * t)
            n = max(1, int(wd / 58))
            for i in range(n):
                x = (i + 0.5) / n * 2 - 1
                notch = r == 11 and abs(x) < 0.3
                p = c + s_ * x * wd / 2 + ax * 46 * x * x
                if notch or not 474 < np.linalg.norm(p) < 1128:
                    continue
                w.part = "petal"
                w.plate(p, W.unit(ax - s_ * x * 0.35 + d * 0.25), d, (wd / n * 0.9, 11, 46), W.BLUE if (abs(x) < 0.12 and r < 10) or (r + int(6 * abs(x))) % 7 == 0 else PETAL)
    P = curve([-ax * 510 + v * 20, -ax * 640 - v * 60, -ax * 780 - v * 260, -ax * 700 - v * 560, at(120, -900, -300), at(-60, -1010, 60)], 560, 1050, 44)
    k = [(0, 190), (0.18, 120), (0.4, 76), (1, 44)]
    skin(w, B.Body(B.path(P), k, k), len(P), 42, 11, lambda s, f, i, q: ("tube", W.BLUE if q % 5 == 0 else PETAL))
    for i in range(6):                                                     # what it has come past to get in
        a = i / 6 * math.tau + 0.2
        d = u * math.cos(a) + v * math.sin(a)
        Q = [d * (440 - 0 * j) + ax * (150 + 46 * j) + d * 10 * j * j * 0.5 for j in range(8)]
        w.part = "stamen"
        w.rod([hold(p, 476, 1100) for p in Q], 18, 16, 42, W.BLUE, normal=d)
        w.plate(hold(Q[-1] + ax * 40, 476, 1100), ax, d, (30, 22, 58), MOTH)
    for q, (y, x, z) in enumerate(((-820, 560, 230), (-760, -600, 120), (560, 800, -260), (-420, -900, -260))):      # four more on the same plant
        c = hold(at(x, y, z), 480, 1010); o = -W.unit(c); s_ = W.unit(np.cross(Y, o)); v_ = np.cross(o, s_)
        for i in range(5):
            a = i / 5 * math.tau + q
            d = s_ * math.cos(a) + v_ * math.sin(a); e_ = np.cross(o, d)
            for r in range(4):
                w.part = "small petal"
                for m in (-1, 1):
                    wd = (40, 58, 64, 44)[r]
                    w.plate(hold(c + d * (46 + 42 * r) + e_ * m * wd * 0.5 + o * 16 * r, 480, 1130), W.unit(o - d * 0.3), d, (wd * 0.9, 16, 39), W.BLUE if r == 0 else PETAL)


def build(w):
    moth(w)
    tongue(w)
    flower(w)
    B.first(w, "eye", "tongue", "feeler", "body", "stamen", "tail", "wing 1", "wing 2", "wing 3", "petal", "small petal", "tube")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "moth": {"pos": at(160, 860, 800).tolist(), "target": at(-440, 560, 300).tolist(), "fov": 100},
    "side": {"pos": at(-1060, -120, 470).tolist(), "target": at(0, 160, 120).tolist(), "fov": 112},
    "behind": {"pos": at(760, 420, -760).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TorchLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lavender", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Hummingbird", "Charge"), ("Bee", "Time"), ("Moth", "Space"))]
HIVES = []

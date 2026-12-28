"""A phalarope going round and round on the top of the water, and the core in the hole that it has made.

Everything that was at the bottom is on its way up.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "phalarope"
SEED = 1288
NAME = "It Stirs It First"
DESCRIPTION = "Its dinner is at the bottom and it doesn't like diving. So it sits on the top and kicks with one foot and not so much with the other, and goes round, once every second, like the last pea in a bowl. The water has to go somewhere, so it goes out at the sides, and more comes up in the middle, and all the shrimps come up with it. It eats them one at a time, and doesn't stop. It isn't giddy. People have looked into it."
PARTS = {"nucleus": "Shipinabottle", "membrane": "Itisallintheneck", "cytoplasm": ("Drop", "streams"), "sky": "Aboutthemenu"}
ORIGIN = {
    "maker": "a living phalarope on a salt lake",
    "today": "a creature that makes a whirlpool to eat out of",
    "needs": "small shrimps that go where the water goes",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, SHRIMP, BIRD = W.TEAMS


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


def deep(r):
    """How far back the water has gone, at r from the middle."""
    return 70 - 560 * math.exp(-((r - 430) / 215.0)) if r > 430 else -490


def eddy(w):
    """Five arms of water, wound in."""
    for arm in range(5):
        for lane in range(7):
            pts = []
            for i in range(200):
                th = i * 0.035; r = 1060 - 24 * lane - 610 * (1 - math.exp(-th / 2.6)); a = arm / 5 * math.tau + th + 0.030 * lane
                if r < 470:
                    break
                pts.append(at(math.cos(a) * r, math.sin(a) * r, deep(r) + 26 * math.sin(lane / 6 * math.pi)))
            C = W.resample(np.array(pts), 36); w.part = "eddy"
            for i, p in enumerate(C):
                rr = math.hypot(p[0], p[1]); g = W.unit(C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]); sl = (deep(rr + 5) - deep(rr - 5)) / 10; n_ = W.unit(at(-sl * p[0] / rr, -sl * p[1] / rr, 1))
                if not 474 < np.linalg.norm(p) < 1140:
                    continue
                w.plate(p, n_, g, (24, 15, 35), W.BLUE if lane in (0, 6) else WATER)


def phalarope(w):
    A0 = 2.10; o = at(math.cos(A0), math.sin(A0), 0); g = at(-math.sin(A0), math.cos(A0), 0) * -1; R = 735; u = W.unit(Z * 0.80 + o * 0.45); g = W.unit(g - u * (g @ u)); s = np.cross(u, g); base = o * R + Z * (deep(R) + 118)
    P = curve([base - g * 270 + u * 70, base - g * 130 + u * 10, base + g * 70 + u * 6, base + g * 180 + u * 96, base + g * 200 + u * 210], 560, 1060, 25); n = len(P)
    b = B.Body(B.path(P), [(0, 36), (0.3, 122), (0.55, 126), (0.78, 66), (1, 56)], [(0, 34), (0.3, 104), (0.55, 108), (0.78, 60), (1, 54)], back=W.unit(u - g * 0.6))
    skin(w, b, n, 33, 34, lambda s_, f_, i, q: ("body", W.BLUE if (s_ > 0.72 and abs(f_) > 1.6) or (abs(f_) < 1.7 and (i + 2 * q) % 6 == 0) else BIRD))
    c = P[-1] + u * 62 + g * 26; f = W.unit(g * 0.72 + (at(0, 0, 100) - c) * 0.0009 - u * 0.25); hu = W.unit(u - f * (u @ f)); hs = np.cross(hu, f); w.part = "head"
    ball(w, c, (hs, hu, f), (88, 86, 96), 110, (31, 32, 31), lambda q, d: W.BLUE if d[1] < -0.35 else BIRD)
    w.part = "bill"
    w.rod([hold(c + f * (92 + 25 * i) - hu * 4, 474, 1150) for i in range(9)], 18, 20, 25, lambda i, *_: W.BLUE if i % 4 == 3 else SHRIMP)      # as thin as a needle
    for m in (-1, 1):
        n_ = W.unit(hs * m * 0.86 + f * 0.44 + hu * 0.18); w.part = "eye"
        ball(w, hold(c + n_ * 82, 474, 1140), (W.unit(np.cross(hu, n_)), hu, n_), (30, 30, 22), 12, (23, 19, 23), WATER)
        for row in range(3):
            for j in range(9 - row):
                s_ = 0.60 - 0.066 * j; f_ = m * (0.40 + 0.42 * row); p = b.at(max(0.02, s_), f_, 24 + 5 * (3 - row)); w.part = "wing"
                w.plate(hold(p, 474, 1130), b.out(max(0.02, s_), f_), W.unit(b.path(max(0, s_ - 0.04)) - b.path(max(0.04, s_))), (44, 26, 44), W.BLUE if row == 1 and j % 2 else BIRD)
        L = [base - u * 80 + s * m * 50 - g * 20 + (-u * 24 + (g if m > 0 else -g) * 24) * j for j in range(5)]; w.part = "leg"
        w.rod([hold(p, 474, 1130) for p in L], 18, 18, 28, SHRIMP)
        for d in (-0.5, 0, 0.5):                                           # with flaps on its toes
            for j in range(3):
                w.part = "toe"
                w.plate(hold(L[-1] + W.unit((g if m > 0 else -g) * 0.8 - u * 0.5 + s * d) * (20 + 27 * j), 474, 1130), u, g, (30, 16, 24), SHRIMP if j < 2 else W.BLUE)


def shrimps(w):
    """On the way up, and round."""
    for q in range(84):
        t = (q * 0.7549) % 1; a = q * 2.39996; r = 480 + 420 * t ** 1.3; z = deep(r) + 90 + 130 * ((q * 0.5698) % 1); p = at(math.cos(a) * r, math.sin(a) * r, z)
        if abs((a - 2.10 + math.pi) % math.tau - math.pi) < 0.55 and r > 600 or np.linalg.norm(p) < 500:
            continue
        g = W.unit(at(-math.sin(a), math.cos(a), 0.25)); o = at(math.cos(a), math.sin(a), 0); k = 5 + q % 3
        for i in range(k):                                                 # a shrimp is a comma
            c = 0.42 * (i - k / 2); w.part = "shrimp"
            w.plate(hold(p + g * 46 * math.sin(c) + o * 46 * (1 - math.cos(c)), 474, 1140), W.unit(o * math.cos(c) - g * math.sin(c)), W.unit(g * math.cos(c) + o * math.sin(c)), (27 - 3 * abs(i - 2), 24, 18), W.BLUE if i == 0 else SHRIMP)
        for m in (-1, 1):
            w.part = "feeler"
            w.rod([hold(p + g * (40 + 21 * j) + o * (20 - 9 * j) + Z * m * (8 + 6 * j), 474, 1140) for j in range(3)], 8, 10, 21, SHRIMP)


def lake(w):
    """Salt round the edge, in plates."""
    for q, d in enumerate(W.fibonacci(260)):
        if d @ Z > -0.15 or q % 2:
            continue
        w.part = "salt"; a_ = W.unit(np.cross(d, Y + X * 0.2)); b_ = np.cross(d, a_)
        for i in range(6):
            t = i / 6 * math.tau
            w.plate(d * 1110 + (a_ * math.cos(t) + b_ * math.sin(t)) * 58, -d, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (30, 22, 56), W.BLUE if i % 3 == 0 else SHRIMP)


def build(w):
    phalarope(w)
    eddy(w)
    shrimps(w)
    lake(w)
    B.first(w, "bill", "eye", "head", "wing", "body", "toe", "leg", "shrimp", "feeler", "eddy", "salt")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "bird": {"pos": at(-420, 860, 760).tolist(), "target": at(-380, 620, 120).tolist(), "fov": 84},
    "hole": {"pos": at(620, -360, 900).tolist(), "target": at(120, -60, -100).tolist(), "fov": 104},
    "side": {"pos": at(1060, 260, 420).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Krill", "Mass"), ("Copepod", "Time"), ("Midge", "Charge"), ("Tadpole", "Space"))]
HIVES = []

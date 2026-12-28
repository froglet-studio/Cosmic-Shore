"""A giant millipede walking once round the core, with a few hundred feet that all know when it is their turn.

It was the first of anybody to come up the beach.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "millipede"
SEED = 1281
NAME = "Mind My Feet, and Those, and Those"
DESCRIPTION = "There aren't a thousand. Somebody was guessing. There are three hundred and twelve on this one, two pairs to a ring, and they go in waves from the back to the front like wind over barley, so that there's always somebody's foot down. It has never been in a hurry. Four hundred million years ago there was nothing on the land but moss, and a small millipede came up out of the water to see. It has not found any reason to go back."
PARTS = {"nucleus": "Nowtherace", "membrane": "Antcity", "cytoplasm": ("Tadpole", "even"), "sky": "Burrow"}
ORIGIN = {
    "maker": "a living giant millipede on a mossy log",
    "today": "a creature that is mostly feet",
    "needs": "a slow walker that turns dead leaves into soil",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MOSS, LOG, SHELL = W.TEAMS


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


def way(t):
    """Once and a bit round the core, the tail passing under the head."""
    a = 2.05 - t * 7.35; R = 640 + 105 * math.sin(math.pi * t) + (150 * max(0, 0.16 - t) / 0.16)
    return at(math.cos(a) * R, math.sin(a) * R * 0.98, -190 + 430 * t + 40 * math.sin(3 * a))


def millipede(w):
    P = W.resample(np.array([way(t) for t in np.linspace(0, 1, 900)]), 47); n = len(P)
    for i, p in enumerate(P):
        t = i / (n - 1); g = W.unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); o = W.unit(np.array([p[0], p[1], 0.0])); o = W.unit(o - g * (o @ g)); s = np.cross(g, o); r = 92 * (1 - 0.45 * max(0, 0.12 - t) / 0.12)
        for q in range(12):                                                # every ring is a whole hoop, and shines
            a = (q + 0.5) / 12 * math.tau; e = o * math.cos(a) + s * math.sin(a); w.part = "ring"
            w.plate(hold(p + e * r, 474, 1140), W.unit(e + g * 0.18), g, (r * 0.50, 20, 34), SHELL)
            if q % 2 == 0:
                w.part = "seam"
                w.plate(hold(p + e * (r - 6) + g * 23, 474, 1140), e, g, (r * 0.88, 16, 10), W.BLUE)
        if i < 2 or i > n - 3:
            continue
        for m in (-1, 1):                                                  # feet, in waves
            for h in (-0.25, 0.25):
                ph = math.sin((i + h) * 0.62); d = W.unit(s * m * 0.86 - o * (0.50 + 0.16 * ph) + g * 0.52 * math.cos((i + h) * 0.62)); b0 = p + g * 47 * h + s * m * r * 0.72 - o * r * 0.62; w.part = "foot"
                w.rod([hold(b0 + d * (16 + 25 * j) - o * (3.2 + 2.0 * ph) * j * j, 430, 1140) for j in range(4)], 14, 15, 25, lambda j, *_: W.BLUE if j == 3 else SHELL)
    p, g = P[-1], W.unit(P[-1] - P[-3]); o = W.unit(np.array([p[0], p[1], 0.0])); o = W.unit(o - g * (o @ g)); s = np.cross(g, o); c = p + g * 78; w.part = "head"
    ball(w, c, (s, o, g), (98, 100, 84), 130, (34, 23, 34), lambda q, d: W.BLUE if q % 10 == 0 else SHELL)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.80 + g * 0.50 + o * 0.42); w.part = "eye"
        ball(w, hold(c + n_ * 96, 474, 1140), (W.unit(np.cross(o, n_)), o, n_), (32, 32, 24), 14, (24, 19, 24), MOSS)
        d = W.unit(g * 0.86 + s * m * 0.50 + o * 0.28); w.part = "feeler"
        w.rod([hold(c + d * (92 + 27 * j) - o * 3.0 * j * j, 474, 1145) for j in range(8)], 20, 22, 27, lambda j, *_: W.BLUE if j % 3 == 2 else SHELL, taper=lambda t: 0.8 + 0.5 * t)


def log(w):
    """A log with a good thick moss on it, some of it in fruit."""
    A = curve([at(-1000, -560, 120), at(-420, -900, 60), at(300, -930, -40), at(960, -620, -140)], 860, 1010, 34); n = len(A)
    b = B.Body(B.path(A), [(0, 150), (0.5, 200), (1, 140)], [(0, 150), (0.5, 200), (1, 140)], back=Y)
    for i in range(n):
        s = i / (n - 1)
        for q in range(26):
            f = (q + 0.5 * (i % 2)) / 26 * math.tau; p = b.at(s, f, 0); o = b.out(s, f); g = W.unit(b.path(min(1, s + 0.02)) - b.path(max(0, s - 0.02)))
            if np.linalg.norm(p) > 1130 or np.linalg.norm(p) < 640:
                continue
            up = o @ Y > 0.15; w.part = "moss" if up else "log"
            w.plate(p, o, g, (40, 24 if up else 18, 36), (W.BLUE if (i * 3 + q * 5) % 13 == 0 else MOSS) if up else W.BLUE if q % 6 == 0 else LOG)
            if up and (i * 7 + q * 3) % 6 == 0:
                k = 3 + (i * q) % 4; w.part = "stalk"
                for j in range(k):
                    w.plate(hold(p + (o * 0.6 + Y * 0.5) * (26 + 29 * j) + X * 1.6 * j * j, 700, 1135), W.unit(np.cross(o, X) + Z * 0.1), Y, (13, 13, 28) if j < k - 1 else (30, 26, 34), MOSS if j < k - 1 else W.BLUE)


def leaves(w):
    """Dead leaves, which it is going to see to."""
    for q in range(46):
        d = W.fibonacci(46)[q]
        if d @ Z > 0.60 or d @ Y < -0.72:
            continue
        o = d * (960 + 130 * ((q * 0.7549) % 1)); g = W.unit(np.cross(d, at(math.sin(q * 2.1), math.cos(q * 1.3), 0.3))); e = np.cross(d, g); L = 4 + q % 3; w.part = "leaf"
        for i in range(-L, L + 1):
            h = math.cos(i / (L + 0.6) * math.pi / 2) ** 0.8; bite = (q + i) % 7 == 0
            w.plate(hold(o + g * 32 * i, 660, 1140), -d, g, (22, 22, 31), W.BLUE)
            for m in (-1, 1):
                if bite and m > 0:
                    continue
                w.plate(hold(o + g * 32 * i + e * m * (18 + 40 * h) - d * 18 * h, 660, 1140), -W.unit(d + e * m * 0.4), g, (74 * h, 17, 30), LOG)


def build(w):
    millipede(w)
    log(w)
    leaves(w)
    B.first(w, "eye", "feeler", "head", "ring", "seam", "foot", "moss", "log", "stalk", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-120, 760, 980).tolist(), "target": at(-240, 480, 260).tolist(), "fov": 104},
    "feet": {"pos": at(760, -160, 860).tolist(), "target": at(420, -360, 60).tolist(), "fov": 96},
    "behind": {"pos": at(-480, 360, -1000).tolist(), "target": at(0, -40, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "LanternCap", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PixieCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("Tadpole", "Space"))]
HIVES = []

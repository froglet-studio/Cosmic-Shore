"""Swallows sitting along five telephone wires that go round the core, the night before they all go.

Somebody could play it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wireswallows"
SEED = 1389
NAME = "Is Everybody Here"
DESCRIPTION = "It's September. They've started coming down in the evenings and sitting on the wires, with the same gap between each of them, about one swallow wide. Some of them have never been anywhere. They came out of a mud cup in a cowshed in June, and they're going to Africa, and nobody has told them where that is, and it's all right, they know. They shuffle up. One flies off and they all go, and then they all come back again and sit down in a different order. There are five wires, and if you look at it with your head on one side it's music. A man did that once, he wrote them down and played it, and it was quite good. In the morning you'll look out and it'll be only wires."
SUBJECT = "Barn swallows lined up on telephone wires before they migrate."
PARTS = {"nucleus": "Birdhouses", "membrane": "Telegraph", "cytoplasm": ("Birdsong", "even"), "sky": "Pylons"}
ORIGIN = {
    "maker": "living swallows, and something thin for them to sit on",
    "today": "a crowd that's about to leave and doesn't know how it knows",
    "needs": "an evening that somebody could write down and play",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BREAST, POLE, SWALLOW = W.TEAMS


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


WIRES = [(-250, 1010), (30, 1050), (310, 1005), (580, 880), (820, 660)]


def wire(j, a):
    y, r = WIRES[j]; return at(r * math.sin(a), y - 46 * (1 - math.cos(4 * a)) * 0.5, r * math.cos(a))


def swallow(w, c, o, k=1.0, turn=0.0, up=False):
    """Upright on a wire: a dark back, a pale front, and the two long wires of its own."""
    f = W.unit(o * math.cos(turn) + np.cross(Y, o) * math.sin(turn)); s = np.cross(Y, f)
    for h, r in enumerate((26, 40, 45, 40, 29)):
        for q in range(6):
            t = q / 6 * math.tau; d = f * math.cos(t) + s * math.sin(t); w.part = "breast" if q in (0, 1, 5) else "swallow"
            w.plate(hold(c + (Y * (22 + 25 * h) + d * r - f * (14 - 5 * h)) * k, 500, 1140), d, Y, (r * 1.0 * k, 14, 23 * k), W.BLUE if h == 3 and q == 3 else BREAST if q in (0, 1, 5) else SWALLOW)
    q0 = c + (Y * 162 + f * 10) * k; w.part = "head"
    for d in W.fibonacci(16):
        w.plate(hold(q0 + d * 31 * k, 500, 1145), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (20 * k, 13, 20 * k), POLE if d @ f > 0.45 and d @ Y < 0.2 else SWALLOW)
    w.part = "bill"; w.plate(hold(q0 + f * 46 * k + Y * (8 if up else 0), 500, 1145), Y, f, (12, 12, 26), W.BLUE)
    for m in (-1, 1):
        w.part = "wing"; w.rod([hold(c + (Y * (112 - 25 * i) + s * m * (47 - 5 * i) - f * (16 + 8 * i)) * k, 500, 1140) for i in range(7)], 30, 13, 23, lambda i, *_: W.BLUE if i == 6 else SWALLOW, normal=s * m, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "tail"; w.rod([hold(c + (-Y * (16 + 25 * i) - f * (26 + 7 * i) + s * m * (8 + 5 * i)) * k, 500, 1140) for i in range(5)], 14, 12, 23, SWALLOW)


def wires(w):
    G = 0.62
    for j in range(5):
        n = int((math.tau - 2 * G) * WIRES[j][1] / 25); w.part = "wire"; w.rod([hold(wire(j, G + (math.tau - 2 * G) * i / n), 500, 1110) for i in range(n + 1)], 17, 17, 24, lambda i, *_: W.BLUE if i % 8 == 7 else POLE)
    for a in (G, 1.70, math.pi, math.tau - 1.70, math.tau - G):            # poles, with everybody's names on
        K = [wire(j, a) * [1, 1, 1] for j in range(5)]; Q = W.resample(np.array([hold(at(1010 * math.sin(a), -520, 1010 * math.cos(a)) * 0.93, 500, 1090)] + [hold(v * 1.02, 500, 1110) for v in K] + [hold(at(430 * math.sin(a), 960, 430 * math.cos(a)), 500, 1110)]), 25); w.part = "pole"; w.rod(Q, 46, 46, 24, lambda i, *_: W.BLUE if i % 6 == 5 else POLE)
        t = at(math.cos(a), 0, -math.sin(a))
        for j in range(5):
            w.part = "arm"; w.rod([hold(K[j] * 1.02 - Y * 14 + t * 24 * i, 500, 1112) for i in range(-2, 3)], 24, 24, 23, lambda i, *_: BREAST if i in (0, 4) else POLE)


def birds(w):
    gaps = {0: [0.95, 1.13, 1.45, 2.2, 2.4, 3.9, 4.25, 4.75, 5.0, 5.3], 1: [0.85, 1.02, 1.28, 1.95, 2.13, 2.6, 3.7, 4.05, 4.4, 4.95, 5.12, 5.42], 2: [0.92, 1.35, 2.0, 2.2, 2.42, 2.95, 3.35, 3.9, 4.1, 4.85, 5.2, 5.4], 3: [0.9, 1.15, 1.42, 2.1, 2.4, 2.9, 3.4, 3.75, 4.35, 4.85, 5.05, 5.32], 4: [1.0, 1.36, 2.1, 2.55, 3.0, 3.4, 3.85, 4.4, 4.92, 5.28]}
    for j, A in gaps.items():
        for q, a in enumerate(A):
            p = wire(j, a); o = -W.unit(p * [1, 0, 1]) if True else p; swallow(w, p * 0.975, o, 1.0, 0.5 * math.sin(2.7 * q + j), q % 4 == 0)
    for q, (a, r, y) in enumerate(((0.2, 660, 760), (-0.35, 620, 860), (2.6, 700, 600))):  # and one always has to go round again
        c = at(r * math.sin(a), y, r * math.cos(a) * 0.5); g = W.unit(at(math.cos(a), 0.15, -math.sin(a))); s = W.unit(np.cross(Y, g)); w.part = "flying"
        w.rod([hold(c + g * 24 * i, 500, 1140) for i in range(-2, 4)], 40, 32, 23, lambda i, *_: BREAST if i == 4 else SWALLOW, taper=lambda t: 0.6 + 1.1 * math.sin(math.pi * min(t, 0.8)))
        for m in (-1, 1):
            w.rod([hold(c + s * m * (26 + 24 * i) - g * 2.6 * i * i + Y * (5 * i), 500, 1140) for i in range(8)], 34, 13, 23, lambda i, *_: W.BLUE if i == 7 else SWALLOW, normal=Y, taper=lambda t: 1.25 - 0.75 * t); w.rod([hold(c - g * (62 + 24 * i) + s * m * (8 + 7 * i), 500, 1140) for i in range(4)], 14, 12, 23, SWALLOW, normal=Y)


def field(w):
    for i in range(-13, 14):                                               # stubble, in rows
        for j in range(-13, 14):
            x, z = 78 * i, 74 * j; p = at(x, -700 - 0.00016 * (x * x + z * z), z); w.part = "field"
            if 560 < np.linalg.norm(p) < 1112:
                w.plate(p, Y, Z, (44, 20, 66), W.BLUE if (i + 3 * j) % 9 == 0 else POLE if i % 2 else BREAST)


def build(w):
    birds(w)
    wires(w)
    field(w)
    B.first(w, "bill", "head", "breast", "swallow", "wing", "tail", "flying", "wire", "arm", "pole", "field")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 60, 0).tolist(), "fov": 120},
    "row": {"pos": at(-260, 420, 760).tolist(), "target": at(-900, 260, 100).tolist(), "fov": 84},
    "flying": {"pos": at(300, 500, 900).tolist(), "target": at(100, 780, 250).tolist(), "fov": 88},
    "behind": {"pos": at(-300, 260, -560).tolist(), "target": at(-300, 200, -1100).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Hobby", "Charge"), ("Mayfly", "Space"))]
HIVES = []

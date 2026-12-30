"""The geese who heard somebody climbing up, all round the core and all shouting.

The dogs had slept through it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "romegeese"
SEED = 1354
NAME = "The Dogs Didn't Say Anything"
DESCRIPTION = "There was an army all round the bottom of the hill, and nobody had had much to eat, and somebody had pointed out that there were some geese. But they belonged to a goddess. So nobody ate them, though it was talked about. Then one night when there was hardly a moon the army came up the cliff, one at a time, very quietly, handing up each other's swords. The guards were asleep. The dogs were awake and thought that it was probably all right. The geese didn't. Every year after that they carried a goose through the streets of Rome on a purple cushion, and I am sorry to say that they carried a dog as well."
SUBJECT = "The sacred geese of Juno on the Capitoline Hill in Rome, which woke the guards when the Gauls climbed up in 390 BC."
PARTS = {"nucleus": "Gorillatower", "membrane": "Marshdawn", "cytoplasm": ("Coronation", "even"), "sky": "Domes"}
ORIGIN = {
    "maker": "living geese, that mind what's going on",
    "today": "a creature that wakes everybody up if anything comes near",
    "needs": "a high place with somebody creeping up it in the dark",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HELMET, STONE, GOOSE = W.TEAMS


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


def goose(w, d, r, z, k, q):
    a = math.radians(d); o = at(math.cos(a), math.sin(a), 0); g = at(-math.sin(a), math.cos(a), 0) * (1 if q % 2 else -1); c = o * r + Z * z; u = -o
    def p(x, y, s): return c + (g * x + u * y + Z * s) * k
    w.part = "goose"; ball(w, p(0, 78, 0), (u, Z, W.unit(g - u * 0.12)), (50 * k, 46 * k, 84 * k), int(56 * k), (30, 17, 30), lambda i, d_: W.BLUE if i % 9 == 0 else GOOSE)
    N = [p(62, 104, 0), p(86, 138, 0), p(88, 176, 0), p(94, 210, 0)]
    for i, v in enumerate(W.resample(np.array(N), 23)):                     # a neck, straight up
        for t in range(6):
            b = t / 6 * math.tau; e = g * math.cos(b) + Z * math.sin(b); w.part = "neck"; R = (30 - 1.6 * i) * k * 0.8
            w.plate(v + e * R, e, u, (math.tau * R / 6 * 0.9, 14, 21), W.BLUE if i == 3 else GOOSE)
    h = p(104, 226, 0); w.part = "head"; ball(w, h, (u, Z, g), (25 * k, 22 * k, 32 * k), 22, (20, 17, 20), lambda i, d_: GOOSE)
    for s_ in (1, -1):                                                     # and all of them saying the same thing
        f = W.unit(g + u * (0.42 * s_ + 0.10)); w.part = "bill"; w.rod([h + f * (34 + 17 * i) * k for i in range(3)], 25 * k, 14, 18 * k, lambda i, *_: W.BLUE if i == 2 else HELMET, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        w.part = "eye"; w.plate(h + Z * m * 24 * k, Z * m, g, (13, 17, 13), HELMET)
        w.part = "leg"; w.rod([p(-4, 30 - 21 * i, 20 * m) for i in range(2)], 15, 15, 20 * k, HELMET); w.plate(p(14, 2, 24 * m), u, g, (36 * k, 13, 40 * k), HELMET)
        for row in range(3):                                               # wings up, to look bigger
            e = W.unit(-g * (0.9 - 0.45 * row) + u * (0.5 + 0.35 * row) + Z * m * 0.75); w.part = "wing"
            w.rod([p(-6 - 14 * row, 104, 30 * m) + e * (14 + 23 * i) * k for i in range(6 - row // 2)], 28 * k, 13, 23 * k, lambda i, *_: W.BLUE if i > 3 else GOOSE, normal=W.unit(np.cross(e, u) + Z * 0.2 * m))


def soldier(w, d, z, q):
    """Somebody coming up over the edge, on tiptoe. All you see is the hat."""
    a = math.radians(d); o = at(math.cos(a), math.sin(a), 0); g = at(-math.sin(a), math.cos(a), 0); c = o * 960 + Z * z; f = W.unit(Z * -1 - o * 0.3)
    w.part = "helmet"
    for ring_ in range(4):
        r = [58, 52, 40, 20][ring_]; n = [11, 10, 8, 4][ring_]
        for i in range(n):
            t = i / n * math.tau; e = -o * math.cos(t) + g * math.sin(t); v = c + e * r + Z * 24 * ring_
            if np.linalg.norm(v) < 1125:
                w.plate(v, W.unit(e + Z * 0.5 * ring_), Z, (math.tau * r / n * 0.88, 30, 25), W.BLUE if ring_ == 0 else HELMET)
    for m in (-1, 1):                                                      # wings on it, or horns, it was dark
        w.rod([hold(c + g * m * (58 + 18 * i) + Z * (28 + 6 * i) - o * 11 * i, 474, 1125) for i in range(5)], 34, 26, 22, lambda i, *_: W.BLUE if i == 4 else HELMET, taper=lambda t: 1.2 - 0.8 * t)
        w.part = "hand"; w.rod([hold(c + g * m * 92 - Z * 40 - o * (8 + 21 * i), 474, 1125) for i in range(3)], 32, 24, 20, HELMET); w.part = "helmet"
    w.part = "sword"; w.rod([hold(c + g * (120 if q % 2 else -120) + Z * 10 - o * (10 + 25 * i), 474, 1125) for i in range(6)], 22, 13, 24, lambda i, *_: W.BLUE if i == 5 else HELMET)


def hill(w):
    for j in range(8):                                                     # the wall, in blocks, and gaps along the top
        z = 250 - 88 * j; n = 34
        for i in range(n):
            t = (i + 0.5 * (j % 2)) / n * math.tau; o = at(math.cos(t), math.sin(t), 0); g = at(-math.sin(t), math.cos(t), 0); r = 985 - (16 if (i * 7 + j * 5) % 4 == 0 else 0)
            if j == 0 and i % 2 or np.linalg.norm(o * r + Z * z) > 1110:
                continue
            w.part = "stone"; w.plate(o * r + Z * z, o, g, (80, 6, math.tau * r / n * 0.93), W.BLUE if (i * 5 + j * 7) % 11 == 0 else STONE)


def build(w):
    for q in range(11):
        goose(w, 90 + 360 * q / 11, 955, 40 if q % 2 else -110, 1.42 if q % 3 else 1.56, q)
    for q in range(7):
        soldier(w, 72 + 360 * q / 7 + 9, 330, q)
    hill(w)
    B.first(w, "eye", "bill", "head", "neck", "leg", "wing", "goose", "hand", "sword", "helmet", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "goose": {"pos": at(160, 260, 700).tolist(), "target": at(60, -700, 0).tolist(), "fov": 84},
    "hats": {"pos": at(-500, 300, 1060).tolist(), "target": at(-700, 560, 200).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Earwig", "Charge"), ("Egret", "Space"))]
HIVES = []

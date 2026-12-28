"""A chiton that has been picked off its rock and is rolling itself up round the core.

The small lights along its back are eyes. Each has a lens in it, and the lens is stone.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "chiton"
SEED = 1177
NAME = "The Eyes Are Made of Stone"
DESCRIPTION = "It has eight plates, one after another, and a skirt of scales all the way round, and it lived on one rock and scraped it. Then somebody picked it up. It has no head to speak of, but there are hundreds of eyes in its back, set right into the shell, and every one is a little stone that it made itself. They can see you about as well as you can see through a pebble. Go in where it has not quite closed, round under the plates, and out again along the skirt."
PARTS = {"nucleus": "Youarefeelingsleepy", "membrane": "Starfish", "cytoplasm": ("Seabed", "even"), "sky": "River"}
ORIGIN = {
    "maker": "a living chiton, just off its rock",
    "today": "eyes are soft, and there are two of them",
    "needs": "a creature that sees with its armour",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLESH, SKIRT, SHELL = W.TEAMS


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


AX = W.unit(at(0.46, -0.47, 0.75))                                         # what it curls about
E1 = W.unit(X - AX * (X @ AX)); E2 = np.cross(AX, E1)


def around(a, r, z=0.0):
    return (E1 * math.cos(a) + E2 * math.sin(a)) * r + AX * z


A0, A1 = -0.62, 3.95                                                       # tail to front, not quite closed
RAD = 760


def valve(w, k):
    """One plate of the eight. It is a saddle with a beak at the back, and it tucks under the next."""
    a0 = A0 + (A1 - A0) * (k + 0.08) / 8; da = (A1 - A0) / 8 * 1.08
    end = k in (0, 7)
    half = 400 * (0.74 if end else 0.92 if k in (1, 6) else 1.0)
    for i in range(7):
        t = i / 6
        a = a0 + da * t
        lift = RAD + 88 - 96 * t
        for q in range(-6, 7):
            f = q / 6
            if end and abs(f) > math.sqrt(max(0, 1.05 - ((1 - t) if k == 0 else t) ** 2 * 0.9)):
                continue
            z = f * half
            r = lift - 150 * abs(f) ** 1.5
            p = around(a + 0.05 * (1 - abs(f)), r, z)
            slope = math.copysign(225 * abs(f) ** 0.5 / half, f)
            n = W.unit(around(a, 1.0) + AX * slope)
            g = around(a + math.pi / 2, 1.0)
            seam = q == 0 or i == 0
            w.part = "valve"
            w.plate(hold(p, 480, 1130), n, g, (half / 6 * 0.90, 20, RAD * da / 6 * 0.86), W.BLUE if seam or abs(abs(f) - t * 0.9) < 0.04 else SHELL)
            if (q * 3 + i * 5 + k) % 4 == 0 and not seam:
                w.part = "stone eye"
                w.plate(hold(p + n * 34, 480, 1134), n, g, (38, 26, 38), FLESH)


def skirt(w):
    N = 92
    for i in range(N):
        a = A0 - 0.10 + (A1 - A0 + 0.20) * i / (N - 1)
        s = i / (N - 1); squeeze = 1 - 0.30 * abs(2 * s - 1) ** 5
        for m in (-1, 1):
            for k in range(3):
                z = m * (410 + 44 * k) * squeeze; r = RAD - 96 - 34 * k
                p = around(a + 0.012 * (k % 2), r, z)
                if np.linalg.norm(p) > 1128:
                    continue
                n = W.unit(around(a, 0.75) + AX * m * 0.7)
                w.part = "skirt"
                w.plate(p, n, around(a + math.pi / 2, 1.0), (40, 34, 30), W.BLUE if (i + k) % 5 == 0 else SKIRT)
            if i % 2 == 0:
                w.part = "bristle"
                q0 = around(a, RAD - 215, m * 540 * squeeze); d = W.unit(around(a, -0.25) + AX * m)
                for j in range(2):
                    p = q0 + d * (18 + 40 * j)
                    if np.linalg.norm(p) < 1128:
                        w.plate(p, around(a, 1.0), d, (16 - 5 * j, 14, 38), W.BLUE if j else SKIRT)
    for a, sg in ((A0 - 0.16, -1), (A1 + 0.16, 1)):                         # and round the two ends
        for q in range(-9, 10):
            f = q / 9
            for k in range(3):
                w.part = "skirt"
                w.plate(hold(around(a + sg * (0.10 * math.sqrt(1 - f * f * 0.98) + 0.052 * k), RAD - 80 - 26 * k, f * 330), 480, 1130), W.unit(around(a, 1.0)), AX, (34, 22, 36), W.BLUE if (q + k) % 5 == 0 else SKIRT)


def foot(w):
    """The side it holds on with, and the gills in a row down each edge of it."""
    for i in range(44):
        a = A0 + 0.10 + (A1 - A0 - 0.20) * i / 43
        for q in range(-3, 4):
            w.part = "foot"
            w.plate(around(a, 566 + 14 * math.cos(i * 0.8) - 6 * abs(q), q * 62), -around(a, 1.0), AX, (56, 20, 56), W.BLUE if i % 4 == 0 else FLESH)
        for m in (-1, 1):
            w.part = "gill"
            for j in range(2):
                w.plate(around(a, 560 + 38 * j, m * (262 + 26 * j)), around(a + math.pi / 2, 1.0), AX, (44, 14, 30), FLESH)


def rock(w):
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y > -0.74:
            continue
        w.part = "rock"
        w.plate(d * (1100 + 22 * math.sin(q * 1.7)), -d, W.unit(np.cross(d, X)), (78, 24, 78), W.BLUE if q % 4 == 0 else FLESH)


def build(w):
    for k in range(8):
        valve(w, k)
    skirt(w)
    foot(w)
    rock(w)
    B.first(w, "stone eye", "valve", "skirt", "bristle", "foot", "gill", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "back": {"pos": at(-560, 1000, 120).tolist(), "target": at(-60, 0, 40).tolist(), "fov": 112},
    "under": {"pos": at(-160, -560, 980).tolist(), "target": at(120, 120, -60).tolist(), "fov": 112},
    "side": {"pos": at(1060, 200, 420).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Charge"), ("Starfish", "Time"), ("Gull", "Space"))]
HIVES = []

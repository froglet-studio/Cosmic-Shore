"""The tip of a growing nerve, feeling its way: a flat hand with the core in its palm, fingers out in front, and the cable paying out behind.

It is looking for one other cell, which may be a metre off. It goes by touch and by smell, and it changes its mind.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "roundhere"
SEED = 1543
NAME = "It Must Be Round Here Somewhere"
DESCRIPTION = "This is a nerve that has not got there yet. It set out from your back some time ago, and it is looking for your left big toe. It has no map. It has a hand with too many fingers, and it pats the ground in front, and where the ground feels right it leans that way and the rest of it follows. Now and then it finds somebody else's toe and has to come back. Fly out along a finger to the very tip, touch what it is touching, and follow the cable home."
ORIGIN = {
    "maker": "a nerve with somewhere to be",
    "today": "it has felt something on the left and is making up its mind",
    "needs": "a creature that is all fingertip, and lays a road behind it",
}
GROUND, HAND, BONE = W.TEAMS
UP = W.unit([0.0, 1.0, 0.30])
F = np.array([0.55, 0.0, 0.84])
F = W.unit(F - UP * float(F @ UP))                                           # forward
S = np.cross(UP, F)


def at(f, y, s):
    return F * f + UP * y + S * s


def floor_y(f, s):
    return -math.sqrt(max(0.0, 1010 ** 2 - 0.86 * (f * f + s * s)))


FINGERS = [(-1.62, 560, 0.1), (-1.30, 720, -0.1), (-1.02, 640, 0.15), (-0.76, 860, 0.0), (-0.50, 700, -0.12), (-0.25, 900, 0.1), (0.0, 760, -0.05),
           (0.24, 930, 0.08), (0.50, 720, 0.1), (0.75, 880, -0.1), (1.00, 660, 0.1), (1.28, 760, -0.05), (1.60, 560, 0.0)]


def finger(k):
    """One finger from the palm out and down to the ground, or up in the air if it is still deciding."""
    a, long, wag = FINGERS[k]
    d = F * math.cos(a) + S * math.sin(a)
    side = np.cross(UP, d)
    up = k % 4 == 1
    r1 = 500 + long * 0.50
    P = [d * 500 - UP * 60, d * (500 + long * 0.22) + UP * 40 + side * 60 * wag, d * r1 + UP * (150 if up else -70) + side * 300 * wag,
         d * (500 + long * 0.66) + UP * (330 if up else -330) + side * 420 * wag]
    return bend([p if np.linalg.norm(p) < 1100 else W.unit(p) * 1100 for p in P], 10)


def hand(w):
    curves = []
    for k in range(len(FINGERS)):
        P = finger(k)
        curves.append(W.resample(np.array(P), 48))
        limb(w, P, (52, 40, 32, 27, 36), 7, 44, 9, "finger", HAND, band=6)
        w.part = "bundle"                                                    # what stiffens it, running back into the palm
        ball(w, P[-1], ((W.unit(P[-1] - P[-3]), 1.0), (S, 1.0), (UP, 1.0)), 50, 18, "tip", BONE, lambda q: False, 20)
        for q in range(3):
            w.part = "whisk"
            u, v = W.tangent_pair(W.unit(P[-1] - P[-3]))
            o = u * math.cos(2.1 * q + k) + v * math.sin(2.1 * q + k)
            e = P[-1] + W.unit(P[-1] - P[-3]) * 66 + o * 56
            if np.linalg.norm(e) < 1140:
                w.rod([P[-1] + o * 34, e], 8, 8, 40, W.BLUE)
    for A, B in zip(curves, curves[1:]):                                     # the web between the fingers, thin enough to see through
        n = min(len(A), len(B), 7)
        for i in range(n - 1):
            gap = np.linalg.norm(B[i] - A[i])
            m = max(1, int((gap - 90) / 58))
            for j in range(m):
                t = (45 + (gap - 90) * (j + 0.5) / m) / gap
                sag = -26 * math.sin(math.pi * t)
                p = (A[i] + A[i + 1]) / 2 * (1 - t) + (B[i] + B[i + 1]) / 2 * t + UP * sag
                if np.linalg.norm(p) < 450 or gap < 100:
                    continue
                c, g = W.unit(B[i] - A[i]), W.unit(A[i + 1] - A[i])
                w.part = "web"
                w.plate(p, W.unit(np.cross(c, g)), g, ((gap - 90) / m * 0.88, 9, 42), W.BLUE if i == n - 2 else HAND)
    for row in range(3):                                                     # the back of the hand, a collar round the core
        R = 478 + 40 * row
        n = 44
        for j in range(n):
            a = math.tau * j / n
            d = F * math.cos(a) + S * math.sin(a)
            if d @ F > 0.10 and row:
                continue
            w.part = "palm"
            w.plate(d * R - UP * (40 + 74 * row * row * 0.5), W.unit(UP + d * 0.7 * row), np.cross(UP, d), (60, 13, math.tau * R / n * 0.88), W.BLUE if row == 0 else HAND)


def cable(w):
    """Behind: the cable, open along the top, with its rails showing and parcels on them."""
    P = bend([-F * 500 - UP * 60, -F * 720 + UP * 60 + S * 60, -F * 900 + UP * 330 - S * 60, -F * 760 + UP * 760 - S * 260])
    L = W.resample(np.array(P), 46)
    n = len(L) - 1
    for i in range(n):
        g = W.unit(L[i + 1] - L[i])
        x = W.unit(np.cross(g, S))
        y = np.cross(g, x)
        for j in range(16):
            a = math.tau * (j + 0.5 * (i % 2)) / 16
            o = x * math.cos(a) + y * math.sin(a)
            if o @ W.unit(F + UP * 0.2) > 0.55:
                continue
            c = L[i] + o * 150
            if np.linalg.norm(c) < 1130:
                w.part = "cable"
                w.plate(c, o, g, (52, 13, 42), W.BLUE if i % 6 == 5 else HAND)
        for j in range(5):
            a = math.tau * j / 5
            w.part = "rail"
            w.plate(L[i] + (x * math.cos(a) + y * math.sin(a)) * 74, x, g, (25, 25, 42), BONE)
        if i % 4 == 2:
            w.part = "parcel"
            c = L[i] - x * 20 + y * 10
            for q in W.fibonacci(9):
                w.plate(c + q * 32, q, W.tangent_pair(q)[0], (28, 15, 28), BONE)


def ground(w):
    """What it is patting: a floor of cobbles, in a street that bends to the left."""
    for i in range(-15, 16):
        for j in range(-15, 16):
            f, s = (i + 0.5 * (j % 2)) * 70, j * 62
            if 0.86 * (f * f + s * s) > 900 ** 2:
                continue
            p = at(f, floor_y(f, s), s)
            if np.linalg.norm(p) > 1130:
                continue
            street = abs(s - 0.00050 * (f + 700) ** 2 + 330) < 290
            n = -W.unit(at(0.86 * f, floor_y(f, s), 0.86 * s))
            h = 12 * math.sin(i * 1.7) * math.cos(j * 2.3)
            w.part = "street" if street else "ground"
            w.plate(p + n * (h + (44 if street else 0)), n, F, (52, 22 if street else 11, 56), GROUND if street else W.BLUE)


def build(w):
    hand(w)
    cable(w)
    ground(w)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, W.unit(F + UP * 0.5), 300)
    for k, p in enumerate(e.places(56, 34, 100, low=470)):                   # the smell of a toe, stronger on the left
        w.part = "scent"
        n = W.unit(rng.normal(size=3))
        big = 1.0 if p @ S > 0 else 0.6
        w.plate(p, n, W.tangent_pair(n)[0], (34 * big, 34 * big, 34 * big), GROUND if k % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 900), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tip", "finger", "rail", "cable", "street", "palm", "web", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(900, 660, 120), at(0, -60, 0), 112),
    "over": eye(at(-160, 1110, -100), at(140, 0, 0), 108, up=F),
    "tip": eye(at(760, -240, 640), at(200, -120, -200), 104),
    "home": eye(at(-240, 420, 860), at(-560, 200, -100), 104),
}
PARTS = {"nucleus": "Telephones", "membrane": "Neurons", "cytoplasm": ("Solution", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "RootCurtain", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Sundew", "element": "Charge", "count": 4, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Isopod", "Mass", 3), ("StickInsect", "Space", 3), ("Firefly", "Charge", 6), ("Starfish", "Time", 3))]
HIVES = []

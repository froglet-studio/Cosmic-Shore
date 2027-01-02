"""A storm petrel walking on the sea with its wings up, and the core between its feet.

It weighs about as much as a letter. It has been out there since October.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stormpetrel"
SEED = 1273
NAME = "Everybody Else Has Gone In"
DESCRIPTION = "The ships have gone in, and the big birds, and the forecast is not something that you would read out to children. This one weighs as much as a letter with one stamp on it. It puts its wings up and lets its feet down and patters along the front of a wave as if the floor were hot, picking up bits. It only goes near land to lay an egg, and then only when it's dark."
PARTS = {"nucleus": "Isthistheone", "membrane": "Breakers", "cytoplasm": ("Thunderstorm", "streams"), "sky": "Comeforsomebody"}
ORIGIN = {
    "maker": "a living storm petrel in a gale",
    "today": "a creature that lives out at sea",
    "needs": "a creature small enough to hide from the wind between two waves",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, FOAM, BIRD = W.TEAMS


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


def bird(w):
    P = curve([at(60, 640, -420), at(40, 660, -160), at(0, 590, 110), at(-20, 600, 250)], 610, 1000, 27); n = len(P)
    b = B.Body(B.path(P), [(0, 70), (0.4, 158), (0.75, 164), (1, 110)], [(0, 60), (0.4, 128), (0.75, 138), (1, 104)], back=Y)
    skin(w, b, n, 36, 12, lambda s, f, i, q: ("body", W.BLUE if s < 0.22 or (3 * i + 5 * q) % 13 == 0 else BIRD))         # a white rump, which is how you know it
    c = at(-40, 640, 350); f = W.unit(at(-0.25, -0.42, 0.87)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (118, 112, 124), 150, (36, 26, 36), lambda q, d: W.BLUE if q % 13 == 0 else BIRD)
    for i in range(6):                                                     # the bill, with a pipe along the top of it for the salt
        w.part = "bill"; o = c + f * (122 + 22 * i) - u * (3 + 0.9 * i * i); r = 1 - 0.12 * i
        w.plate(hold(o - u * 14 * r, 474, 1140), W.unit(-u), f, (40 * r, 24 * r, 21), FOAM)
        w.plate(hold(o + u * 12 * r, 474, 1140), u, f, (30 * r, 22 * r, 21), W.BLUE if i == 3 else FOAM)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.80 + f * 0.52 + u * 0.22); w.part = "eye"
        ball(w, hold(c + n_ * 112, 474, 1140), (W.unit(np.cross(u, n_)), u, n_), (36, 36, 24), 18, (25, 20, 25), W.BLUE)
        A = curve([at(m * 120, 650, -60), at(m * 360, 830, -40), at(m * 610, 900, -20), at(m * 900, 620, 0)], 700, 1090, 28); k = len(A)       # up, and back at the wrist
        skin(w, B.Body(B.path(A), [(0, 74), (0.6, 46), (1, 18)], [(0, 60), (1, 18)], back=Z), k, 30, 19, lambda s_, f_, i, q: ("arm", W.BLUE if i % 6 == 5 else BIRD))
        for j in range(27):
            t = j / 26; p = A[int(t * (k - 1))]; g = W.unit(at(m * (0.24 + 0.85 * t * t), -0.75 + 0.35 * t, -0.42 + 0.2 * t)); L = int(6 + 5 * math.sin(math.pi * min(1, 0.12 + t * 0.95))); w.part = "wing"
            w.rod([hold(p + g * (32 + 32 * i) + Z * 13 * (j % 2), 520, 1135) for i in range(L)], 36, 17, 32, lambda i, *_, L=L: W.BLUE if i == 1 or i == L - 1 else BIRD, normal=W.unit(at(0, 0.3, 1)), taper=lambda t: 1.1 - 0.45 * t)
        L_ = curve([at(m * 110, 560, 60), at(m * 430, 380, 90), at(m * 560, 60, 110 + 60 * m), at(m * 520, -330, 160 + 130 * m), at(m * (470 + 30 * m), -560 + 60 * m, 230 + 150 * m)], 500, 1000, 28); k = len(L_)      # long black legs, let down
        skin(w, B.Body(B.path(L_), [(0, 54), (0.3, 30), (0.45, 38), (1, 24)], [(0, 54), (0.3, 30), (0.45, 38), (1, 24)], back=Z), k, 22, 18, lambda s_, f_, i, q: ("leg", W.BLUE if i % 5 == 4 else BIRD))
        for d in range(7):                                                 # and yellow webs
            a = (d - 3) * 0.21; g = W.unit(at(math.sin(a), -0.18, math.cos(a))); w.part = "web"
            w.rod([hold(L_[-1] + g * (20 + 25 * j), 480, 1130) for j in range(5)], 14 + (d % 2 == 0) * 6, 20, 25, lambda j, *_, d=d: W.BLUE if j == 4 else BIRD if d % 2 == 0 else FOAM, normal=Y, taper=lambda t: 0.8 + 0.7 * t)
    for j in range(9):
        a = (j - 4) * 0.17; g = W.unit(at(math.sin(a), 0.12, -math.cos(a))); w.part = "tail"
        w.rod([hold(P[0] + g * (20 + 30 * i), 560, 1130) for i in range(8 - abs(abs(j - 4) - 3) // 2)], 30, 16, 30, lambda i, *_: W.BLUE if i == 0 else BIRD, normal=Y)


def sea(w):
    """One big wave going by underneath and another one coming, both with their tops off."""
    H = lambda x, z: -610 + 150 * math.sin(0.0062 * (z + 0.35 * x) + 0.6) + 46 * math.sin(0.013 * x + 0.009 * z)
    for i in range(-21, 22):
        for j in range(-21, 22):
            x, z = 52 * (i + 0.5 * (j % 2)), 52 * j; y = H(x, z); p = at(x, y, z); r = np.linalg.norm(p)
            if not 560 < r < 1120:
                continue
            n_ = W.unit(at(-(H(x + 8, z) - H(x - 8, z)) / 16, 1, -(H(x, z + 8) - H(x, z - 8)) / 16)); hi = y > -500; w.part = "sea"
            w.plate(p, n_, W.unit(X - n_ * (X @ n_)), (47, 30 if hi else 13, 47), (FOAM if (i + j) % 3 else W.BLUE) if hi else W.BLUE if (2 * i + 3 * j) % 9 == 0 else SEA)
            if hi and (i + 2 * j) % 3 == 0:                                # blown off
                w.part = "spray"
                w.rod([hold(p + Y * (34 + 9 * q) + at(-1, 0.25, 0.25) * 27 * q, 560, 1135) for q in range(3 + (i * j) % 5)], 24, 26, 26, lambda q, *_: W.BLUE if q % 3 == 2 else FOAM)
    for q, d in enumerate(W.fibonacci(2700)):                              # and what is under it
        if d @ Y > -0.70:
            continue
        w.part = "deep"
        w.plate(d * 1146, -d, W.unit(np.cross(d, Z)), (54, 8, 54), W.BLUE if q % 8 == 0 else SEA)
    for q in range(110):                                                   # rain, sideways
        d = W.fibonacci(110)[q]
        if d @ Y < 0.0:
            continue
        w.part = "rain"
        w.rod([hold(d * 1080 + at(-0.86, -0.5, 0) * 30 * j, 700, 1140) for j in range(4)], 10, 12, 28, lambda j, *_: W.BLUE if j == 3 else FOAM)


def build(w):
    bird(w)
    sea(w)
    B.first(w, "eye", "bill", "head", "web", "leg", "arm", "wing", "tail", "body", "sea", "spray", "deep", "rain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 520, 1100).tolist(), "target": at(-40, 620, 340).tolist(), "fov": 94},
    "feet": {"pos": at(420, -260, 1080).tolist(), "target": at(120, -480, 280).tolist(), "fov": 100},
    "behind": {"pos": at(-520, 420, -960).tolist(), "target": at(0, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Albatross", "Mass"), ("Flyingfish", "Charge"), ("Tern", "Time"), ("Whale", "Space"))]
HIVES = []

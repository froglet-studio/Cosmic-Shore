"""A hooded seal blowing up a balloon out of his own nose, with the core inside it.

It is the lining of his nostril. He has only the one idea.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hoodedseal"
SEED = 1205
NAME = "Please Do Not Pop It"
DESCRIPTION = "He can blow the top of his head up like a cushion, and that would be enough for most people, but he can also shut one nostril and blow the inside of his nose out of the other one, until it is a red balloon as big as his head. Then he shakes it, and it pings. She is over there, on the ice, looking at something else. Go in between the seams of the balloon, round the core, out along the neck to his nose, over the top of his head, and across the ice to see what she thinks."
PARTS = {"nucleus": "Biplanes", "membrane": "Icebergtall", "cytoplasm": ("Coastguard", "even"), "sky": "Icecave"}
ORIGIN = {
    "maker": "two living hooded seals on the pack ice",
    "today": "a display is something you wear",
    "needs": "a creature that turns part of itself inside out to be admired",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ICE, SEAL, BALLOON = W.TEAMS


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


N_ = W.unit(at(-0.74, 0.60, 0.30))                                         # toward his nostril


def balloon(w):
    s_ = W.unit(np.cross(N_, Z)); u = np.cross(s_, N_)
    for g_ in range(14):                                                   # fourteen seams, and a gap between every two
        a = g_ / 14 * math.tau
        for i in range(27):
            t = 0.20 + (math.pi - 0.26) * i / 26
            R = 560 * (1 + 0.05 * math.cos(2 * t))
            o = N_ * math.cos(t) + (s_ * math.cos(a) + u * math.sin(a)) * math.sin(t)
            tt = -N_ * math.sin(t) + (s_ * math.cos(a) + u * math.sin(a)) * math.cos(t)
            side = np.cross(o, tt)
            wd = 2 * math.pi * R * math.sin(t) / 14 * 0.62
            k = max(1, int(wd / 58))
            for q in range(k):
                f = (q + 0.5) / k - 0.5
                w.part = "balloon"
                w.plate(o * R + side * f * wd, o, tt, (wd / k * 0.92, 21, 58), W.BLUE if i % 6 == 5 else BALLOON)
    P = [N_ * x for x in np.linspace(560, 700, 5)]
    r = [(0, 122), (1, 52)]
    skin(w, B.Body(B.path(P), r, r, back=Z), 5, 34, 24, lambda s, f, i, q: ("neck", W.BLUE if i == 4 else BALLOON))


def him(w):
    c = at(-690, 560, 60)
    A = W.unit(at(0.35, -0.12, 0.93)); S = W.unit(np.cross(Y, A)); V = np.cross(A, S)
    keep = lambda rad, o: lambda d: 560 < np.linalg.norm(o + S * d[0] * rad[0] + V * d[1] * rad[1] + A * d[2] * rad[2]) < 1128
    w.part = "head"
    ball(w, c, (S, V, A), (190, 170, 225), 240, (44, 24, 44), lambda q, d: W.BLUE if q % 9 == 0 else SEAL, keep=keep((190, 170, 225), c))
    h = c + V * 150 + A * 40
    w.part = "hood"
    ball(w, h, (S, V, A), (150, 130, 190), 150, (42, 24, 42), lambda q, d: W.BLUE if abs(d[0]) < 0.12 else SEAL, keep=keep((150, 130, 190), h))
    for m in (-1, 1):
        n_ = W.unit(S * m * 0.8 + A * 0.55 + V * 0.15); e = c + S * m * 160 + A * 130 + V * 30
        w.part = "eye"
        w.plate(hold(e + n_ * 26, 500, 1134), n_, V, (84, 30, 84), BALLOON)
        w.plate(hold(e + n_ * 56, 500, 1134), n_, V, (46, 26, 46), W.BLUE)
        for j in range(4):
            g = W.unit(S * m + A * 0.5 - V * (0.1 + 0.2 * j))
            w.part = "whisker"
            w.rod([hold(c + A * 200 + S * m * 70 - V * 50 + g * 38 * i, 500, 1134) for i in range(1, 6)], 15, 15, 36, W.BLUE)
    P = curve([at(-760, 470, -40), at(-880, 220, -200), at(-880, -150, -300), at(-740, -480, -350), at(-440, -720, -420), at(-60, -800, -520), at(280, -760, -620)], 640, 960, 38)
    r = [(0, 160), (0.3, 215), (0.6, 210), (0.88, 110), (1, 60)]
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 52, 18, lambda s, f, i, q: ("body", W.BLUE if (3 * i + 5 * q) % 13 < 2 else SEAL))
    flips(w, P[-1], W.unit(P[-1] - P[-3]), 1.0)
    for z in (1, -1):
        g = W.unit(at(0.10, -0.75, 0.65 * z)); o = at(-840, -190, -250 + 190 * z)
        for j in range(6):
            wd = (80, 104, 112, 100, 76, 40)[j]
            w.part = "flipper"
            w.plate(hold(o + g * (30 + 38 * j), 520, 1125), W.unit(np.cross(g, X)), g, (wd, 24, 36), W.BLUE if j == 5 else SEAL)


def flips(w, t, g, k):
    s_ = W.unit(np.cross(g, Y))
    for m in (-1, 1):
        d = W.unit(g + s_ * m * 0.55)
        for j in range(5):
            w.part = "hind flipper"
            w.plate(hold(t + d * (40 + 36 * j) * k, 520, 1125), Y, d, ((46, 66, 84, 92, 70)[j] * k, 24, 34 * k), W.BLUE if j == 4 else SEAL)


def her(w):
    """Looking the other way."""
    P = curve([at(430, -800, 80), at(620, -660, 240), at(790, -450, 330), at(850, -230, 330), at(880, -60, 300)], 640, 950, 34)
    r = [(0, 60), (0.35, 142), (0.75, 118), (1, 84)]
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 44, 20, lambda s, f, i, q: ("her", W.BLUE if (3 * i + 5 * q) % 13 < 2 else SEAL))
    c = at(890, 40, 330); A = W.unit(at(0.45, 0.30, 0.84)); S = W.unit(np.cross(Y, A)); V = np.cross(A, S)
    w.part = "her head"
    ball(w, c, (S, V, A), (112, 104, 142), 100, (38, 24, 38), SEAL)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + S * m * 104 + A * 78 + V * 34, 500, 1134), W.unit(S * m + A * 0.7), V, (50, 26, 50), BALLOON)
    flips(w, P[0], W.unit(P[0] - P[2]), 0.8)


def ice(w):
    for q, d in enumerate(W.fibonacci(1700)):
        if d @ Y > -0.70:
            continue
        cell = math.sin(8 * (d @ X) + 2) * math.cos(9 * (d @ Z))
        if abs(cell) < 0.10:
            continue
        w.part = "ice"
        w.plate(d * (1104 - (40 if cell > 0 else 0)), Y, W.unit(np.cross(Y, d)), (66, 44, 66), W.BLUE if q % 8 == 0 else ICE)
    for q in range(16):                                                    # a ridge where two floes met
        a = 2.3 + 1.7 * (q / 15); d = W.unit(at(math.sin(a) * 0.78, -0.80, math.cos(a) * 0.78)); g = W.unit(at(0.5 * math.sin(q * 2.1), 1, 0.5 * math.cos(q * 1.7)))
        for j in range(3 + q % 3):
            w.part = "ridge"
            w.plate(d * 1040 + g * 48 * j, W.unit(np.cross(g, X)), g, (92 - 14 * j, 46, 46), W.BLUE if j == 0 else ICE)


def build(w):
    balloon(w)
    him(w)
    her(w)
    ice(w)
    B.first(w, "eye", "neck", "whisker", "balloon", "head", "hood", "her head", "her", "body", "flipper", "hind flipper", "ice", "ridge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "nose": {"pos": at(-420, 620, 960).tolist(), "target": at(-420, 400, 100).tolist(), "fov": 104},
    "her": {"pos": at(560, 120, 1040).tolist(), "target": at(560, -120, 120).tolist(), "fov": 112},
    "inside": {"pos": at(60, -470, 860).tolist(), "target": at(-60, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FrostFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Seal", "Mass"), ("Krill", "Charge"), ("Gull", "Time"), ("Orca", "Space"))]
HIVES = []

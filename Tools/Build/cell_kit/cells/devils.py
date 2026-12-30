"""Two Tasmanian devils with their mouths open at each other, and the core in between them, which is dinner.

It is about who sits where.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "devils"
SEED = 1375
NAME = "They Always Say Grace First"
DESCRIPTION = "You're asleep in a tent in Tasmania and somebody is being murdered. It isn't one scream, it's a lot of different ones, and growling, and something that sounds like a very old door. In the morning there's nothing there, not a bone. It was supper. They're about as big as a corgi and they turn up one by one, from miles round, and every single one of them has to stand there and open its mouth as wide as it goes, and shout, and be shouted at, with its ears gone red. It's how they settle who sits where. Hardly anybody gets hurt. Then they all put their heads down and it goes quiet, except for the crunching. They eat the lot, hair and buttons and all. They're good about washing up."
SUBJECT = "Two Tasmanian devils gaping and screaming at each other over a carcass."
PARTS = {"nucleus": "Burger", "membrane": "Guestsfordinner", "cytoplasm": ("Feeding", "even"), "sky": "Wideopen"}
ORIGIN = {
    "maker": "living devils, and something lying about that nobody wanted",
    "today": "a creature that makes a great deal of noise about its manners",
    "needs": "a dark wood where dinner is not private",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TEETH, GUMS, DEVIL = W.TEAMS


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


def devil(w, m):
    """Side on, coming in from one side, with a mouth like a suitcase."""
    P = curve([at(m * 900, -560, -260), at(m * 950, -330, -140), at(m * 900, -60, -20), at(m * 820, 130, 60)], 700, 1050, 27); n = len(P); W_ = [(0, 120), (0.5, 158), (1, 140)]
    b = B.Body(B.path(P), W_, W_, back=X * m); skin(w, b, n, 38, 12, lambda t, f, i, q: ("body", W.BLUE if i % 6 == 5 else TEETH if 0.55 < t < 0.75 else DEVIL))
    J = at(m * 790, 190, 110)
    for up, K, V in ((1, [J, J + at(-m * 130, 190, 30), J + at(-m * 330, 320, 60), J + at(-m * 500, 370, 70)], [(0, 138), (0.4, 150), (0.8, 104), (1, 80)]), (-1, [J + at(0, -90, 0), J + at(-m * 90, -270, 40), J + at(-m * 200, -500, 80), J + at(-m * 310, -650, 90)], [(0, 104), (0.5, 88), (1, 58)])):
        Q = curve(K, 540, 1060, 25); k = len(Q); a = B.Body(B.path(Q), V, V, back=Y * up); skin(w, a, k, 32, 14, lambda t, f, i, q: ("jaw", GUMS if abs(f) > 2.05 else W.BLUE if i % 6 == 5 else DEVIL)); g = W.unit(Q[-1] - Q[-3]); inn = W.unit(-Y * up * 0.8 - X * m * 0.6 * (1 if up < 0 else -0.35)); inn = W.unit(inn - g * (inn @ g))
        if up > 0:
            w.part = "nose"; ball(w, Q[-1] + g * 40, (Z, np.cross(Z, g), g), (62, 56, 50), 40, (27, 22, 27), lambda i, d: W.BLUE if i % 7 == 0 else GUMS)
        for j in range(int(k * 0.26), k, 2):                               # teeth, and there are two long ones
            t = j / (k - 1); L = 7 if j >= k - 3 else 3 + (j % 4 == 0); r = np.interp(t, [v[0] for v in V], [v[1] for v in V])
            for dz in (-1, 1):
                q0 = Q[j] + inn * (r + 14) + Z * dz * r * 0.55; w.part = "tooth"; w.rod([hold(q0 + inn * 21 * i, 474, 1130) for i in range(L)], 44, 44, 20, lambda i, *_, L=L: W.BLUE if i == 0 else TEETH, taper=lambda t: 1.2 - 0.8 * t)
    for i in range(12):                                                    # the back of the throat
        for j in range(-3, 4):
            a = -1.05 + 2.2 * i / 11; w.part = "throat"; w.plate(hold(J + at(m * -(78 + 18 * math.cos(a)), -40 + 185 * math.sin(a), 0) + Z * 31 * j, 474, 1130), W.unit(at(-m, -0.4 * math.sin(a), 0.1 * j)), Z, (32, 10, 28), W.BLUE if i % 5 == 2 else GUMS)
    c = J + at(-m * 180, 330, 130)
    for r, z, C in ((0, 40, W.BLUE), (28, 30, TEETH), (52, 14, TEETH)):    # small eyes
        k = max(1, int(math.tau * r / 27))
        for q in range(k):
            t = q / k * math.tau; w.part = "eye"; w.plate(hold(c + at(r * math.cos(t), r * math.sin(t), z), 474, 1140), W.unit(Z + Y * 0.2), X, (25, 24, 25), C)
    for dz in (-90, 80):                                                   # ears, gone red
        c = J + at(m * 60, 330, dz)
        for r in (0, 31, 62, 92):
            k = max(1, int(math.tau * r / 33))
            for q in range(k):
                t = q / k * math.tau; w.part = "ear"; w.plate(hold(c + at(r * math.cos(t) * 0.8, r * 1.15 * math.sin(t), 0), 474, 1130), Z, X, (30, 18, 30), W.BLUE if r == 92 and q % 3 == 0 else GUMS)
    for j in range(7):
        d = W.unit(at(-m * 0.2, 0.3 - 0.12 * j, 0.8)); w.part = "whisker"; w.rod([hold(J + at(-m * 360, 320, 150) + d * (18 + 25 * i), 474, 1130) for i in range(6)], 11, 11, 24, lambda i, *_: W.BLUE if i % 3 == 2 else TEETH)
    for x, z in ((700, 170), (800, -40)):                                  # and its feet, on the table
        Q = curve([at(m * 880, -110, z * 0.5), at(m * (x + 60), -430, z), at(m * x, -700, z + 30)], 560, 1060, 26); U = [(0, 92), (0.6, 62), (1, 58)]; a = B.Body(B.path(Q), U, U, back=Z); skin(w, a, len(Q), 29, 14, lambda t, f, i, q: ("leg", W.BLUE if i % 5 == 4 else DEVIL))
        for j in range(-2, 3):
            w.part = "claw"; w.rod([hold(Q[-1] + W.unit(at(-m, -0.35, 0.28 * j)) * (34 + 23 * i), 474, 1130) for i in range(5)], 20, 18, 22, lambda i, *_: W.BLUE if i == 4 else TEETH)


def wood(w):
    for i in range(-14, 15):
        for j in range(-11, 12):
            p = at(76 * i, -900 + 22 * math.sin(1.3 * i + j), 76 * j); w.part = "ground"
            if np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(at(0.2 * math.sin(i * 1.9), 1, 0.2 * math.cos(j * 1.4))), X, (67, 16, 67), W.BLUE if (i * 2 + j) % 5 == 0 else TEETH)
    for q in range(9):                                                     # trunks, with somebody else's eyes between them
        a = math.pi * (1.10 + 0.80 * q / 8); x, z = 960 * math.cos(a), 960 * math.sin(a) * 0.85
        for h in range(23):
            for j in range(6):
                t = (j + 0.5 * (h % 2)) / 6 * math.tau; o = at(math.cos(t), 0, math.sin(t)); p = at(x * 0.78, -820 + 72 * h, z) + o * 46; w.part = "trunk"
                if 520 < np.linalg.norm(p) < 1115:
                    w.plate(p, o, Y, (42, 11, 64), W.BLUE if (h + j) % 6 == 0 else GUMS)
        if q % 2:
            for m in (-1, 1):
                w.part = "eye"; w.plate(hold(at(x * 0.92 + 40 * m, -640 + 90 * (q % 3), z + 40), 500, 1110), W.unit(-at(x, 0, z)), Y, (34, 26, 34), TEETH)


def build(w):
    for m in (-1, 1):
        devil(w, m)
    wood(w)
    B.first(w, "eye", "tooth", "nose", "ear", "throat", "claw", "jaw", "whisker", "leg", "body", "trunk", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 420, 1080).tolist(), "target": at(640, 300, 120).tolist(), "fov": 82},
    "mouth": {"pos": at(-420, 160, 900).tolist(), "target": at(-760, 160, 100).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []

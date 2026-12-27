"""A wombat that has made a great many square things, and one round one.

It is the only animal that can do squares. Nobody taught it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wombat"
SEED = 1108
NAME = "That One Is Not Square"
DESCRIPTION = "A wombat leaves its messages in cubes, so that they stay where it put them and do not roll off the rock. It does a hundred a night. It stacks them where they will be noticed. It has never once had a round one, and it has come back to have another look at it. The core is the round one. Fly in over the stack, go round behind, and mind the wombat, which is made of bone at that end."
PARTS = {"nucleus": "Golfgreen", "membrane": "Tussock", "cytoplasm": ("Tracks", "clumps"), "sky": "Moonrise"}
ORIGIN = {
    "maker": "a living wombat on its own rock, in its own time",
    "today": "a creature leaves a round world as round as it found it",
    "needs": "a creature that builds in squares, one at a time, and leaves a wall behind it that others can read",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WOMBAT, ROCK, CUBE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


C = at(-700, -230, 60)
F = W.unit(at(0.50, 0.02, 0.86))
U = W.unit(Y - F * (Y @ F))
S = np.cross(U, F)
FLOOR = -640.0


def wombat(w):
    def fur(q, d):
        return W.BLUE if q % 12 == 0 else WOMBAT
    w.part = "fur"
    ball(w, C, (S, U, F), (235, 225, 310), 400, (50, 18, 50), fur)
    h = C + F * 335 + U * 70
    G = W.unit(at(0.86, -0.12, 0.50)); V = W.unit(Y - G * (Y @ G)); H = np.cross(V, G)          # it has turned to look
    w.part = "head"
    ball(w, h, (H, V, G), (178, 160, 190), 240, (39, 14, 39), fur)
    w.part = "nose"
    ball(w, h + G * 186 - V * 6, (H, V, G), (76, 56, 40), 44, (29, 18, 29), lambda q, d: W.BLUE if q % 7 == 0 else ROCK)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + G * 128 + H * m * 104 + V * 66, (H, V, G), (38, 38, 38), 28, (23, 17, 23), lambda q, d: W.BLUE if d[2] > 0.6 else CUBE)
        w.part = "ear"
        ball(w, h + H * m * 128 + V * 156 - G * 10, (H, V, G), (52, 70, 28), 38, (28, 15, 28), lambda q, d: CUBE if d[2] > 0.2 else WOMBAT)
        for j in range(3):
            r = h + G * 170 + H * m * 74 - V * (20 + 14 * j)
            d = W.unit(H * m + G * 0.5 + V * (0.2 - 0.2 * j))
            w.part = "whisker"
            w.rod([hold(r + d * q, 480, 1138) for q in np.arange(20, 160, 40)], 12, 12, 38, W.BLUE, normal=V)
        for f in (190, -170):                                              # short legs, with a digger on each
            r = C + F * f + S * m * 140 - U * 150
            ft = r * 1.0; ft = ft - Y * ((ft @ Y) - (FLOOR + 40)) + F * 40
            R = W.resample(np.array([hold(p, 480, 1105) for p in (r, (r + ft) / 2 + F * 14, ft)]), 38)
            b = B.Body(B.path(R), [(0, 98), (1, 72)], None)
            skin(w, b, len(R), 40, 15, lambda s, f_, i, q: ("leg", W.BLUE if i % 4 == 2 else WOMBAT))
            for j in range(4):
                d = W.unit(F + S * (j - 1.5) * 0.35 - U * 0.15)
                w.part = "claw"
                w.rod([hold(ft + S * (j - 1.5) * 34 + d * q, 480, 1138) for q in (80, 112, 144)], 20, 18, 30, CUBE, normal=U, taper=lambda t: 1.2 - 0.6 * t)


def cube(w, c, size, turn, k):
    """Six faces of four, and its edges left open."""
    a, b = X * math.cos(turn) + Z * math.sin(turn), -X * math.sin(turn) + Z * math.cos(turn)
    for n, u, v in ((a, b, Y), (-a, b, Y), (b, a, Y), (-b, a, Y), (Y, a, b), (-Y, a, b)):
        for i in (-1, 1):
            for j in (-1, 1):
                w.part = "cube"
                w.plate(hold(c + n * (size / 2 - 10) + u * i * size * 0.23 + v * j * size * 0.23, 470, 1140), n, v, (size * 0.42, 18, size * 0.42), W.BLUE if (i, j) == (1, 1) and k % 2 else CUBE)


def stack(w):
    s, k = 132, 0
    for row, n in enumerate((4, 3, 2, 1)):                              # noticed from everywhere
        for i in range(n):
            x = 690 + (i - (n - 1) / 2) * (s + 14)
            z = 150.0
            cube(w, at(x - 20 * row, FLOOR + 40 + s / 2 + (s + 6) * row, z), s, 0.10 * math.sin(k * 2.3), k)
            k += 1
    for x, z, t in ((330, 520, 0.3), (120, 690, 1.1), (-110, 560, 0.7), (470, 760, 0.2), (300, -560, 0.6), (-60, -700, 0.2), (0, 60, 0.5), (-260, 780, 0.9)):
        cube(w, at(x, FLOOR + 40 + s / 2 - (40 if (x, z) == (0, 60) else 0), z), s, t, k)
        k += 1


def rock(w):
    for i in range(-17, 18):
        for j in range(-17, 18):
            x, z = 60 * i + 30 * (j % 2), 60 * j
            r = math.hypot(x, z)
            y = FLOOR + 8 * math.sin(x / 130) * math.cos(z / 110) - 0.00030 * max(0, r - 620) ** 2
            p = at(x, y, z)
            if np.linalg.norm(p) > 1120 or r > 850 + 40 * math.sin(5 * math.atan2(z, x)):
                continue
            w.part = "rock"
            w.plate(p, Y, X, (54, 11, 54), W.BLUE if (i * 5 + j * 3) % 13 == 0 else ROCK)
    for k in range(60):                                                    # and what is under it
        a = k * 2.39996
        t = (k * 0.7549) % 1
        r = (880 - 420 * t)
        w.part = "under"
        w.plate(hold(at(r * math.cos(a), FLOOR - 90 - 330 * t, r * math.sin(a)), 480, 1125), W.unit(at(math.cos(a), -0.5, math.sin(a))), Y, (90, 24, 90), ROCK)


def bough(w):
    P = [at(1010, 300, -260), at(760, 760, -120), at(260, 960, 40), at(-330, 900, 60)]
    R = W.resample(np.array([hold(p, 700, 1085) for p in B.bezier(P, 60)]), 42)
    w.part = "bough"
    w.rod(R, 46, 42, 42, ROCK, normal=Z, taper=lambda t: 1.4 - 0.9 * t)
    for i in range(3, len(R)):
        for q in range(3):
            a = i * 2.4 + q * 2.1
            d = W.unit(at(0.5 * math.cos(a), -1, 0.7 * math.sin(a)))
            w.part = "gum leaf"
            L = [R[i] + d * u + X * 0.0016 * u * u * math.cos(a) for u in (40, 78, 116, 154)]
            w.rod([hold(p, 520, 1138) for p in L], 34, 13, 37, W.BLUE if q == 0 and i % 3 == 0 else WOMBAT, normal=W.unit(np.cross(d, Y + X * 0.3)), taper=lambda t: 0.6 + 1.6 * t * (1 - t) * 1.4)


def build(w):
    wombat(w)
    stack(w)
    rock(w)
    bough(w)
    B.first(w, "nose", "eye", "ear", "whisker", "claw", "head", "leg", "fur", "cube", "bough", "gum leaf", "rock", "under")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "wombat": {"pos": at(-60, 20, 1090).tolist(), "target": at(-560, -200, 200).tolist(), "fov": 95},
    "stack": {"pos": at(1010, 120, 560).tolist(), "target": at(200, -220, 0).tolist(), "fov": 108},
    "behind": {"pos": at(300, 420, -1000).tolist(), "target": at(0, -180, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koala", "Mass"), ("Echidna", "Charge"), ("Lyrebird", "Time"), ("Kangaroo", "Space"))]
HIVES = []

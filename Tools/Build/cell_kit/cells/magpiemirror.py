"""A magpie on one side of the core and the same magpie on the other, with a yellow spot on its chin that it has only just noticed.

There is a mirror.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "magpiemirror"
SEED = 1380
NAME = "It Has Got Something on Its Chin"
DESCRIPTION = "Somebody stuck a yellow spot on it, on the black bit under its beak, where it couldn't see. Then they put a mirror in. A robin would have a fight with it. A cat would look round the back. The magpie went up to it, and tipped its head, and the other one did as well. It went left and so did that. It walked up and down a bit. Then it looked at that bird's chin, and it stopped, and it put its foot up and scratched its own. It got the spot off, and looked at it, and looked again in the mirror to make sure. There are some apes who can do it, and elephants, and dolphins, and people from about a year and a half. Everybody was very surprised. It did its hair while it was there."
SUBJECT = "A magpie passing the mirror test, seeing the yellow mark on its own throat in its reflection."
PARTS = {"nucleus": "Neutralexpression", "membrane": "Doublewindsor", "cytoplasm": ("Pockets", "even"), "sky": "Shehasbeenreadysincesix"}
ORIGIN = {
    "maker": "living magpies, and somewhere to look at themselves",
    "today": "a creature that knows who it's looking at",
    "needs": "a pane with the same thing on both sides of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPOT, BLACK, WHITE = W.TEAMS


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


def magpie(w, m):
    """Side on, looking across at itself, one foot up to its chin."""
    P = curve([at(m * 960, -130, -30), at(m * 860, 60, 0), at(m * 740, 270, 30), at(m * 640, 470, 60)], 620, 1030, 25); n = len(P); W_ = [(0, 72), (0.3, 142), (0.65, 156), (1, 92)]
    b = B.Body(B.path(P), W_, W_, back=X * m); skin(w, b, n, 34, 14, lambda t, f, i, q: ("body", W.BLUE if i % 6 == 5 else BLACK if t > 0.68 or t < 0.12 else WHITE))
    c = at(m * 580, 600, 110); f = W.unit(at(-m * 0.93, -0.16, 0.33)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"
    ball(w, c, (s, u, f), (104, 106, 116), 96, (31, 18, 31), lambda i, d: W.BLUE if i % 10 == 0 else BLACK)
    w.part = "bill"; w.rod([hold(c + f * (112 + 24 * i) - u * 1.6 * i * i, 474, 1140) for i in range(7)], 56, 46, 23, lambda i, *_: W.BLUE if i == 6 else BLACK, taper=lambda t: 1.2 - 0.85 * t)
    e = c + W.unit(Z * 0.9 + f * 0.35 + u * 0.3) * 108; w.part = "eye"
    for r, z, C in ((0, 28, W.BLUE), (28, 16, WHITE)):
        k = max(1, int(math.tau * r / 27))
        for q in range(k):
            t = q / k * math.tau; w.plate(hold(e + (X * math.cos(t) + Y * math.sin(t)) * r + Z * z, 474, 1140), Z, X, (25, 23, 25), C)
    d0 = c + f * 74 - u * 96 + Z * 62                                       # there
    for r in (0, 30, 56):
        k = max(1, int(math.tau * r / 29))
        for q in range(k):
            t = q / k * math.tau; w.part = "spot"; w.plate(hold(d0 + at(r * math.cos(t), r * math.sin(t), 30 - 0.2 * r), 478, 1145), Z, X, (27, 40, 27), SPOT)
    Q = curve([at(m * 760, 110, 170), at(m * 610, 20, 260), at(m * 560, 210, 300), at(m * 500, 390, 280)], 520, 1080, 23); w.part = "foot"; w.rod(Q, 38, 38, 22, lambda i, *_: W.BLUE if i % 5 == 4 else BLACK)
    for j in range(-1, 2):
        w.rod([hold(Q[-1] + W.unit(at(-m * 0.3 + 0.35 * j, 0.9, 0.1)) * (16 + 22 * i), 474, 1130) for i in range(3)], 17, 17, 21, BLACK)
    Q = W.resample(np.array([at(m * 850, -60, 90), at(m * 800, -330, 130), at(m * 830, -600, 120)]), 24); w.part = "foot"; w.rod([hold(v, 520, 1110) for v in Q], 40, 40, 23, lambda i, *_: W.BLUE if i % 6 == 5 else BLACK)
    for a in (-0.6, 0, 0.6, 3.1):
        w.rod([hold(Q[-1] + at(-m * math.cos(a), -0.1, math.sin(a)) * (18 + 23 * i), 474, 1120) for i in range(5 if a < 2 else 3)], 22, 22, 22, BLACK)
    for j in range(-4, 5):                                                 # a tail as long as the rest of it
        g = W.unit(at(m * 0.20, -0.97, -0.10) + at(0.045 * j, 0, 0.02 * j)); q0 = P[0] + at(13 * j, -30, 9 * j); L = 24 - 2 * abs(j); w.part = "tail"
        w.rod([hold(q0 + g * 26 * i, 474, 1122) for i in range(L)], 25, 14, 25, lambda i, *_: W.BLUE if i % 5 == 4 else SPOT if abs(j) < 2 and i > 9 else BLACK, normal=Z)
    for row in range(3):                                                   # wing: white at the shoulder, blue-black behind
        for j in range(7 - row):
            q0 = b.at(0.80 - 0.09 * j, -0.2 * m, 26) + Z * (30 - 20 * row) + at(m * 30 * row, -10 * row, 0); g = W.unit(at(m * 0.45, -0.88, -0.05 * j)); w.part = "wing"; w.rod([hold(q0 + g * (4 + 25 * i), 474, 1130) for i in range(8 - row)], 27, 13, 24, lambda i, *_, row=row: WHITE if row == 0 and i < 4 else W.BLUE if i == 5 else BLACK, normal=Z)


def mirror(w):
    """Edge on, down the middle: you can see that there's a way round it."""
    for q in range(84):                                                    # a gilt frame round the core
        t = q / 84 * math.tau; y, z = math.sin(t), math.cos(t); p = at(0, 700 * y + 60, 640 * z - 60)
        for x in (-1, 1):
            if 480 < np.linalg.norm(p) < 1118 and not (z > 0.55 and abs(y) < 0.75):
                w.part = "frame"; w.plate(p + X * 22 * x, W.unit(at(x, y * 0.6, z * 0.6)), at(0, z, -y), (46, 24, 48), W.BLUE if q % 7 == 0 else SPOT)
        if q % 7 == 3 and not (z > 0.55 and abs(y) < 0.75):
            for h in range(3):
                w.plate(hold(p + at(0, y, z) * (36 + 24 * h), 480, 1125), X, at(0, y, z), (44 - 12 * h, 26, 23), SPOT)
    for i in range(-13, 14):                                               # a floor in squares, the same both sides
        for j in range(-11, 12):
            p = at(82 * i, -735, 82 * j); w.part = "floor"
            if np.linalg.norm(p) < 1118:
                w.plate(p, Y, X, (75, 16, 75), W.BLUE if (abs(i) + j) % 2 else SPOT if (abs(i) + 2 * j) % 6 == 0 else WHITE)


def build(w):
    for m in (-1, 1):
        magpie(w, m)
    mirror(w)
    B.first(w, "eye", "spot", "bill", "head", "foot", "body", "wing", "tail", "frame", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "chin": {"pos": at(-140, 700, 1100).tolist(), "target": at(-520, 520, 150).tolist(), "fov": 76},
    "mirror": {"pos": at(620, 240, 960).tolist(), "target": at(0, 300, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Swallow", "Space"))]
HIVES = []

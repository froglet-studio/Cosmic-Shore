"""A turaco having a bath in the rain, with its red wings round the core and the red coming off.

It will grow some more.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "turaco"
SEED = 1337
NAME = "It Comes Off on Your Hands"
DESCRIPTION = "Nearly every bird that is red or green isn't really. It's a trick of the feather, or else it is something that it ate. This one is really red. It makes the colour itself, out of copper, which it gets from fruit, and it takes about a year to save up enough. It is a very good red. It isn't quite fixed, though. If you wash the bird the water goes pink. They told somebody at a museum that, a long time ago, and he said that it was nonsense, and then he had to go and find another shirt. It does like a bath. It doesn't look at the water afterwards."
SUBJECT = "A turaco bathing, whose red copper pigment turacin washes out of its wing feathers and dyes the water."
PARTS = {"nucleus": "Bathtime", "membrane": "Rainclouds", "cytoplasm": ("Downpour", "even"), "sky": "Woodland"}
ORIGIN = {
    "maker": "living turacos and somewhere to have a bath",
    "today": "a creature whose colour washes out of it into the water",
    "needs": "water that takes on the colour of whoever was in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, GREEN, RED = W.TEAMS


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
    Q = curve([at(0, 505, 120), at(0, 590, 170), at(0, 700, 190), at(0, 810, 170), at(0, 880, 160)], 500, 1090, 27); n = len(Q); W_ = [(0, 74), (0.3, 142), (0.6, 138), (0.85, 84), (1, 66)]
    b = B.Body(B.path(Q), W_, [(s, 0.8 * v) for s, v in W_], back=-Z); skin(w, b, n, 34, 16, lambda s, f, i, q: ("body", W.BLUE if (i + 2 * q) % 8 == 0 else GREEN))
    c = at(-14, 930, 190); f = W.unit(at(-0.86, -0.04, 0.5)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"       # its head to the side, and a crest like a helmet
    ball(w, c, (s, u, f), (76, 78, 88), 90, (29, 20, 29), lambda i, d: W.BLUE if i % 9 == 0 else GREEN)
    for j in range(7):
        a = -0.75 + 0.27 * j; e = W.unit(u * math.cos(a) - f * math.sin(a)); w.part = "crest"
        w.rod([hold(c + e * (74 + 23 * i), 474, 1160) for i in range(5 - abs(j - 3) // 2)], 26, 18, 23, lambda i, *_: W.BLUE if i == 1 else GREEN, normal=s)
    for i in range(4):
        w.part = "bill"
        w.plate(hold(c + f * (92 + 19 * i) - u * (6 + 9 * i), 474, 1150), W.unit(u + f * 0.4), f, (38 - 8 * i, 34 - 5 * i, 23), RED)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + s * m * 80 + f * 24 + u * 10, 474, 1150), s * m, f, (26, 23, 26), W.BLUE)
        for q in range(8):
            t = q / 8 * math.tau
            w.plate(hold(c + s * m * 76 + f * (24 + 32 * math.cos(t)) + u * (10 + 32 * math.sin(t)), 474, 1150), s * m, -f * math.sin(t) + u * math.cos(t), (15, 21, 22), RED)
        A = curve([at(m * 110, 800, 170), at(m * 360, 860, 190), at(m * 640, 760, 180), at(m * 830, 540, 150)], 560, 1110, 27); k = len(A); w.part = "arm"
        w.rod(A, 58, 36, 27, lambda i, *_: W.BLUE if i % 6 == 5 else GREEN, normal=Z)
        for i in range(1, k + 9):                                          # and the red ones, all round
            j = min(i, k - 1); t = i / (k + 8); d = math.radians(-92 + 135 * max(0, t - 0.55) - 6 * (1 - t)); e = W.unit(at(m * (math.cos(d) if i >= k * 0.6 else 0.12 * t), math.sin(d), -0.05)); L = int(6 + 15 * math.sin(math.pi * min(1, t * 0.72 + 0.1)) ** 1.4)
            for h in range(L):
                p = A[j] + e * (38 + 30 * h) + at(-m * 0.32 * h * h, 0, 0); r = math.hypot(p @ X, p @ Y)
                if not 462 < r < 1120 or np.linalg.norm(p) > 1130:
                    continue
                w.part = "quill"
                w.plate(p, Z, e, (25, 13, 29), (GREEN if t < 0.9 else W.BLUE) if h < 2 else W.BLUE if h == L - 1 else RED)
        w.part = "leg"
        w.rod([hold(at(m * 66, 560 - 24 * i, 180 - 3 * i), 446, 1130) for i in range(5)], 24, 24, 24, lambda i, *_: W.BLUE if i == 3 else LEAF)


def drips(w):
    for q in range(150):                                                   # pink, all the way down
        a = q * W.GOLDEN; t = (q * 0.7549) % 1; x = (1 if q % 2 else -1) * (480 + 390 * ((q * 0.5698) % 1)); y = 120 - 800 * t; z = 150 * math.sin(a * 3); w.part = "drip"
        for h in range(2):
            p = at(x, y - 25 * h, z)
            if 474 < np.linalg.norm(p) < 1120:
                w.plate(p, Z, Y, ((20, 29)[h], (19, 26)[h], 22), W.BLUE if h == 0 else RED)
    for c, k, C in ((at(0, -800, 60), 10, RED), (at(-560, -800, -200), 4, LEAF), (at(520, -800, -260), 4, LEAF)):      # what it did to the water
        for i in range(k):
            r = 60 + 62 * i; m = int(math.tau * r / 44)
            for q in range(m):
                t = q / m * math.tau; p = c + at(math.cos(t), 0, math.sin(t)) * r + Y * (6 * math.cos(i * 1.5) + 0.0001 * r * r); w.part = "bath"
                if np.linalg.norm(p) < 1115:
                    w.plate(p, W.unit(Y + at(math.cos(t), 0, math.sin(t)) * 0.2 * (1 if i % 2 else -1)), at(-math.sin(t), 0, math.cos(t)), (40, 14, 40), W.BLUE if i % 3 == 2 else C if i < k * 0.62 else LEAF)
    for q in range(20):                                                    # big leaves round the edge
        a = q / 20 * math.tau; o = at(math.cos(a), 0, math.sin(a)); s = at(-math.sin(a), 0, math.cos(a)); L = 9 + q % 3
        for i in range(L):
            hw = int(3.2 * math.sin(math.pi * (i + 0.6) / (L + 0.4)) + 0.2); p0 = o * (640 + 34 * i - 1.4 * i * i) + Y * (-790 + 25 * i - 0.4 * i * i)
            for j in range(-hw, hw + 1):
                p = p0 + s * 29 * j + Y * 5 * abs(j); w.part = "leaf"
                if np.linalg.norm(p) < 1115 and not (abs(p @ X) < 330 and p @ Z > 500):
                    w.plate(p, W.unit(Y - o * 0.6 + s * 0.12 * j), W.unit(o + Y * 0.6), (27, 20, 33), W.BLUE if j == 0 else LEAF)


def build(w):
    bird(w)
    drips(w)
    B.first(w, "eye", "bill", "crest", "head", "body", "leg", "arm", "quill", "drip", "bath", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-300, 900, 1000).tolist(), "target": at(0, 800, 180).tolist(), "fov": 80},
    "bath": {"pos": at(420, -460, 1000).tolist(), "target": at(0, -760, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("TreeFrog", "Charge"), ("Dragonfly", "Space"))]
HIVES = []

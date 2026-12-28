"""A geoduck that doesn't fit in its own shell, with its neck going all the way round the core.

It is about a hundred and forty.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "geoduck"
SEED = 1333
NAME = "It Has Not Been Able to Shut the Door Since It Was Three"
DESCRIPTION = "It is a clam. It has a perfectly good shell, with two halves and a hinge, and it hasn't been able to get into it since it was very small. It gave up. It lives at the bottom of a hole a yard deep, and the rest of it goes up to the top to see what there is. It can't come out and it can't go in. It has sat there since before there was electricity, breathing in at one side and out at the other, and that is honestly all it's done, and it has done it for a hundred and forty years. You are supposed to say it like gooey duck."
SUBJECT = "A geoduck clam, Panopea generosa, whose siphon is far too long for its shell, buried in the sand."
PARTS = {"nucleus": "Mindthestep", "membrane": "Divingboat", "cytoplasm": ("Seabed", "streams"), "sky": "Dockside"}
ORIGIN = {
    "maker": "living geoducks, a yard down",
    "today": "a creature that is far too big for its house and stays in it",
    "needs": "a neck that comes up out of the floor and goes down again if you tread near it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, SHELL, NECK = W.TEAMS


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


def polar(d, r, z=0):
    """Round the core by degrees, a little nearer to whoever is looking."""
    return at(r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), z + 120)


def neck(w):
    P = curve([polar(-112 + 29 * i, [800, 770, 755, 750, 750, 755, 765, 780, 800, 830][i]) for i in range(10)], 590, 1110, 29); n = len(P)
    W_ = [(0, 158), (0.10, 142), (0.35, 118), (0.75, 98), (0.94, 92), (1, 104)]
    b = B.Body(B.path(P), W_, W_, back=Z)
    skin(w, b, n, 36, 12, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 0 or abs(abs(f) - math.pi / 2) < 0.10 else NECK))
    f = W.unit(P[-1] - P[-3]); o = W.unit(Z - f * (Z @ f)); s = np.cross(o, f); c = P[-1]
    for m in (-1, 1):                                                      # two holes in the end, one for in and one for out
        for r, d in ((50, 26), (42, 52)):
            k = int(math.tau * r / 27)
            for q in range(k):
                t = q / k * math.tau; e = o * math.cos(t) + s * math.sin(t); w.part = "rim"
                w.plate(hold(c + f * d + s * m * 52 + e * r, 474, 1140), W.unit(e + f * 0.4), f, (math.tau * r / k * 0.86, 24, 25), SHELL if d > 30 else W.BLUE)
        for i in range(11):
            g = W.unit(f + s * m * 0.5); w.part = "breath"
            p = c + f * 80 + s * m * 52 + g * (30 + 30 * i) + o * 14 * math.sin(i * 1.4)
            if 474 < np.linalg.norm(p) < 1130:
                w.plate(p, W.unit(np.cross(g, o)), g, (20 + 3 * i % 17, 17, 21), W.BLUE if i % 2 else SAND)


def shell(w):
    c = polar(-122, 830) + at(0, -10, -40); ax = W.unit(at(0.72, 0.30, 0.15))      # both halves, and what doesn't go in
    for m in (-1, 1):
        up = W.unit(Z * m * 0.80 + Y * 0.30); fw = W.unit(ax - up * (ax @ up)); sd = np.cross(up, fw)
        for i in range(10):
            r = 34 + 29 * i; k = max(6, int(math.tau * r / 40)); lift = 150 - 0.0014 * r * r * 1.1
            for q in range(k):
                t = (q + 0.5 * (i % 2)) / k * math.tau; e = fw * math.cos(t) * 1.18 + sd * math.sin(t) * 0.86; p = c + up * lift + e * r; w.part = "shell"
                if 500 < np.linalg.norm(p) < 1130:
                    w.plate(p, W.unit(up + e * 0.0030 * r), W.unit(np.cross(up, e)), (27, 20, math.tau * r / k * 0.88), W.BLUE if i % 3 == 0 else SHELL)
    for i in range(6):
        w.part = "hinge"
        w.plate(hold(c - ax * 60 + at(0, -200, 0) + Z * 30 * (i - 2.5), 500, 1130), -Y, Z, (52, 30, 27), W.BLUE if i % 2 else SHELL)


def sand(w):
    """A yard of it, cut open, with other people's shells in it, and the top where the sea starts."""
    for ring_ in range(5):
        R = 946 + 42 * ring_
        for q in range(int(math.pi * 1.42 * R / 62)):
            a = -math.pi * 1.21 + (q + 0.5 * (ring_ % 2)) / int(math.pi * 1.42 * R / 62) * math.pi * 1.42; p = at(math.cos(a) * R, math.sin(a) * R, 40 - 70 * ring_); w.part = "sand"
            if np.linalg.norm(p) < 1125 and np.linalg.norm(p - polar(-122, 830)) > 330:
                w.plate(p, W.unit(at(-math.cos(a) * 0.6, -math.sin(a) * 0.6, 1)), at(-math.sin(a), math.cos(a), 0), (34, 22, 56), W.BLUE if ring_ == 2 or (q + ring_) % 8 == 0 else SAND)
    for q in range(22):
        a = -math.pi * (0.02 + 0.96 * ((q * 0.618) % 1)); r = 960 + 90 * ((q * 0.7549) % 1); c = at(math.cos(a) * r, math.sin(a) * r, 60); g = at(math.cos(q * 2.2), math.sin(q * 2.2), 0); w.part = "bits"
        for i in range(4):
            v = c + g * 23 * (i - 1.5)
            if np.linalg.norm(v) < 1130 and np.linalg.norm(v - polar(-122, 830)) > 330:
                w.plate(v, Z, np.cross(Z, g), (20, 20, [28, 46, 52, 34][i]), W.BLUE if i == 2 else SHELL)
    for i in range(-12, 13):                                               # the top
        for j in range(-6, 7):
            x, z = 64 * i, 66 * j - 330; p = at(x, 640 + 20 * math.sin(i * 0.7) + 0.0002 * z * z, z); w.part = "top"
            if 650 < np.linalg.norm(p) < 1110 and z < -60:
                w.plate(p, W.unit(at(-0.2 * math.cos(i * 0.7), 1, 0)), X, (57, 18, 58), W.BLUE if i % 3 == 0 else SAND)


def build(w):
    neck(w)
    shell(w)
    sand(w)
    B.first(w, "rim", "breath", "neck", "shell", "hinge", "bits", "sand", "top")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 560, 1000).tolist(), "target": at(480, 560, 140).tolist(), "fov": 88},
    "shell": {"pos": at(-300, -620, 980).tolist(), "target": at(-420, -640, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Isopod", "Space"))]
HIVES = []

"""Thirteen macaws hanging on a clay cliff round the core, eating the cliff.

There's a queue.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "claylick"
SEED = 1424
NAME = "It Tastes of Coins"
DESCRIPTION = "It's half past six and they've all come to eat the cliff. They've been going past it for an hour pretending that they weren't going to. Then one of them went, and now there's everybody, red ones and blue ones and a lot of small green ones shouting, all holding on sideways and scraping off a bit of the same wall. Not that bit. This bit. There's a perfectly good cliff next door that nobody's ever touched. It might be for the salt, or because they've been eating green fruit with poison in it and this is what you have after. If a hawk goes over they'll all let go at once, and it'll look as if the wall's exploded, and there'll be nobody, and after ten minutes there'll be one. It's got clay on its beak. It'll do this tomorrow."
SUBJECT = "Macaws and parrots eating clay at a clay lick (colpa) in the Amazon."
PARTS = {"nucleus": "Ropebridge", "membrane": "Butterflies", "cytoplasm": ("Orchard", "even"), "sky": "Comeforsomebody"}
ORIGIN = {
    "maker": "living macaws, and a wall that tastes of something",
    "today": "a breakfast that a whole forest has agreed on",
    "needs": "a river bank with bites out of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WING, CLAY, MACAW = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def macaw(w, c, up, k, spread, q):
    """Its back to you, holding on."""
    n = W.unit(Z * 0.94 + W.unit(c) * -0.10); u = W.unit(up - n * (up @ n)); s = np.cross(u, n); w.part = "macaw"
    for i in range(7):
        r = (26, 40, 46, 46, 42, 34, 24)[i] * k; p = c + u * (84 - 27 * i) * k
        for j in range(7):
            a = -1.4 + 2.8 * j / 6; o = n * math.cos(a) * 0.85 + s * math.sin(a); w.plate(hold(p + o * r, 474, 1125), W.unit(o), u, (r * 0.52, 15, 25 * k), W.BLUE if i == 4 and j % 2 else MACAW)
    h = c + u * 128 * k + n * 14 * k; ball(w, h, (s, u, n), (40 * k, 42 * k, 40 * k), 26, (25 * k, 16, 25 * k), lambda i, d: MACAW); w.part = "beak"; side = 1 if q % 2 else -1; w.rod([hold(h + s * side * (44 + 14 * i) * k - u * (2 + 5 * i * i) * k, 474, 1125) for i in range(3)], 28 * k, 26 * k, 16 * k, lambda i, *_: W.BLUE if i == 2 else WING, normal=u, taper=lambda t: 1.2 - 0.6 * t); w.part = "eye"; w.plate(hold(h + s * side * 26 * k + n * 40 * k, 474, 1130), n, u, (17, 16, 17), WING)
    for m in (-1, 1):
        for j in range(4):                                                 # wings, half open for balance
            a = spread * (0.34 + 0.34 * j); d = W.unit(s * m * math.sin(a) - u * math.cos(a)); q0 = c + s * m * (50 + 3 * j) * k + u * (34 + 14 * j) * k; L = (6, 7, 7, 6)[j]; w.part = "wing"; w.rod([hold(q0 + d * (22 + 25 * i) * k, 474, 1125) for i in range(L)], 27 * k, 13, 25 * k, lambda i, *_, L=L, j=j: W.BLUE if i == L - 1 else WING if i > 1 else MACAW, normal=n)
    for j in (-1, 0, 1):
        w.part = "tail"; w.rod([hold(c - u * (100 + 26 * i) * k + s * j * (13 + 1.5 * i) * k + n * 6, 474, 1120) for i in range(9 - 2 * abs(j))], 23 * k, 13, 26 * k, lambda i, *_: W.BLUE if i % 4 == 3 else MACAW, normal=n)


def cliff(w):
    for k in range(13):                                                    # beds of clay, with bites out
        y = -900 + 145 * k * 0.98
        for q in range(34):
            a = -1.62 + 3.24 * q / 33; r = 930 + 46 * math.sin(3 * a + 1.3 * k) + 34 * (k % 2); p = at(r * math.sin(a), y, -r * 0.72 * math.cos(a) - 60); bite = math.sin(5.1 * a + 2 * k) * math.cos(1.9 * k + a) > 0.62; w.part = "cliff"
            if 640 < np.linalg.norm(p) < 1110 and not bite:
                w.plate(p, W.unit(-at(p @ X, 0, p @ Z)), Y, (94, 11, 126), W.BLUE if (q + 3 * k) % 11 == 0 else WING if k == 7 else CLAY)


def river(w):
    for i in range(170):
        a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 170); p = at(r * math.cos(a), -800 - 0.00020 * r * r, r * math.sin(a)); w.part = "river"
        if np.linalg.norm(p) < 1105:
            w.plate(p, Y, X, (96, 15, 40), W.BLUE if i % 5 == 0 else CLAY if i % 4 else WING)


def build(w):
    for q in range(8):
        a = 0.30 + q * math.tau / 8; r = 770 + 34 * (q % 2); macaw(w, at(r * math.cos(a), r * math.sin(a) * 0.95, -40 - 40 * (q % 3)), W.unit(at(0.22 * math.sin(3 * q), 1, 0)), 1.42, (1.0, 0.55, 0.85)[q % 3], q)
    for q, (x, y, z) in enumerate(((600, 240, 560), (-620, 190, 540), (430, -560, 500), (-470, -540, 500), (30, 690, 420))):
        macaw(w, at(x, y, z), W.unit(at(0.5 * (-1) ** q, 0.8, 0.2)), 0.88, 1.25, q)
    cliff(w)
    river(w)
    B.first(w, "eye", "beak", "macaw", "wing", "tail", "cliff", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(560, 420, 700).tolist(), "target": at(640, 460, -140).tolist(), "fov": 78},
    "below": {"pos": at(-160, -500, 1040).tolist(), "target": at(-200, -200, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Hobby", "Charge"), ("TreeFrog", "Space"))]
HIVES = []

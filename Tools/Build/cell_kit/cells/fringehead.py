"""Two sarcastic fringeheads with their mouths open at each other and the core in between.

Nobody is going to be bitten. They are only comparing.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "fringehead"
SEED = 1157
NAME = "They Are Only Comparing"
DESCRIPTION = "It is a small cross fish that lives in a shell, and there is another one that would like the shell. So they come out, and face each other, and open their mouths, and go on opening them, a good deal further than you would think, until each has a mouth like an umbrella. Then they push them together to see. Whoever has the smaller one goes home. It has been a draw since this morning, because of the core. Go through the gap between the two lips, round the core, and down one throat a little way, and out by the gills."
PARTS = {"nucleus": "Knifewheel", "membrane": "Biggerfish", "cytoplasm": ("Ring", "funnel"), "sky": "River"}
ORIGIN = {
    "maker": "two living fringeheads and one shell",
    "today": "a fight is settled by who is hurt",
    "needs": "a creature that has it out by opening its mouth, and minds only whose is wider",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HERS, SHELL, HIS = W.TEAMS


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


def fish(w, m, col, phase):
    """One of them. `m` is the side it is on."""
    def gape(a, s):
        """Its mouth: square at the lips, and round where it goes in. `a` goes round it, `s` goes back."""
        c, y = math.cos(a), math.sin(a)
        r = (800 + 60 * math.cos(4 * a)) * (1 - s) + 250 * s ** 0.8
        flare = 1 - 0.10 * abs(c) * (1 - s)
        x = m * (330 + 640 * s ** 0.75 + 110 * y * y * (1 - s))
        return at(x, r * y * flare + 60 * s, r * c * 0.98)
    rows, cols = 9, 40
    for j in range(rows):
        s = (j + 0.5) / rows * 0.86
        n = cols
        for i in range(n):
            a = (i + 0.5) / n * math.tau
            p = gape(a, s)
            if not 500 < np.linalg.norm(p) < 1118:
                continue
            da = gape(a + math.pi / n, s) - gape(a - math.pi / n, s); ds = gape(a, s + 0.045) - gape(a, max(0, s - 0.045))
            nn = W.unit(np.cross(da, ds))
            rib = i % 5 == 0
            w.part = "gape"
            w.plate(p, nn, W.unit(ds), (np.linalg.norm(da) * 0.86, 20, np.linalg.norm(ds) * 0.90), W.BLUE if rib else SHELL if j in (3, 4) else col)
    n = 62
    for i in range(n):                                                     # the lip, and small teeth all round it
        a = i / n * math.tau
        p = gape(a, 0); g = W.unit(gape(a + 0.03, 0) - p); r = W.unit(at(0, p[1], p[2]))
        L = np.linalg.norm(gape(a + math.pi / n, 0) - gape(a - math.pi / n, 0))
        w.part = "lip"
        w.plate(hold(p, 480, 1130), r, g, (44, 32, L * 0.88), W.BLUE if i % 6 == 0 else col)
        w.part = "tooth"
        if i % 2:
            w.plate(hold(p - r * 40 - X * m * 26, 480, 1130), g, W.unit(-r - X * m * 0.6), (16, 18, 46), W.BLUE)
    h = gape(math.pi / 2, 0.10) + at(m * 30, 30, 0)
    for z in (-1, 1):                                                      # eyes, on top, looking across
        c = hold(h + at(0, 40, 190 * z), 480, 1010); o = W.unit(at(-m * 0.42, 0.15, 0.90 * z))
        s_ = W.unit(np.cross(Y, o)); v = np.cross(o, s_)
        w.part = "eye"
        ball(w, c, (s_, v, o), (116, 116, 80), 80, (36, 24, 36), lambda q, d: W.BLUE if d[2] < 0.7 else SHELL, keep=lambda d: d[2] > -0.3)
        w.plate(hold(c + o * 100, 480, 1136), o, v, (54, 18, 54), W.BLUE)
        for k in range(5):                                                 # the fringe
            d = W.unit(at(m * 0.9, 0.42, (k - 2) * 0.35))
            w.part = "fringe"
            w.rod([hold(c + at(m * 124, 30, (k - 2) * 46) + d * 32 * j, 480, 1134) for j in range(4 - (k == 4))], 30, 16, 31, lambda j, *_: W.BLUE if j == 1 else col, normal=Z, taper=lambda t: 1.2 - 0.7 * t)
    T = curve([at(m * 900, 60, -40), at(m * 1000, 40, -230), at(m * 900, 20, -500), at(m * 640, 0, -740), at(m * 320, -40, -880)], 700, 1080)
    b = B.Body(B.path(T), [(0, 200), (0.3, 175), (0.7, 100), (1, 40)], [(0, 230), (0.3, 200), (0.7, 120), (1, 50)], back=Y)
    skin(w, b, len(T), 50, 20, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else SHELL if (i % 5 == 1 and abs(f) < 1.2) else col))
    for i in range(2, len(T)):
        s = i / (len(T) - 1)
        for e, L in ((0.0, 5), (math.pi, 3)):
            o = b.out(s, e); g = W.unit(T[i] - T[i - 1])
            w.part = "fin"
            w.rod([hold(b.at(s, e, 16) + W.unit(o + g * 0.35) * 32 * j, 480, 1134) for j in range(L)], 32, 13, 31, lambda j, *_: W.BLUE if i % 2 else col, normal=np.cross(o, g), taper=lambda t: 1.1 - 0.4 * t)


def shell(w):
    """What it is about: one whelk, empty, with a good front door."""
    c0 = at(0, -800, 60)
    for k in range(150):
        t = k / 149
        a = t * 5.2 * math.tau
        r = 210 * (1 - t) ** 1.1 + 16; tube = 120 * (1 - t) ** 1.05 + 12
        c = c0 + at(-300 + 620 * t, 10 + r * math.sin(a) * 0.62, r * math.cos(a) * 0.62)
        o = W.unit(at(0, math.sin(a), math.cos(a)))
        w.part = "whelk"
        for q in range(2):
            d = W.unit(o + X * (q - 0.5) * 1.1)
            w.plate(hold(c + d * tube * 0.6, 480, 1125), d, W.unit(np.cross(X, o)), (tube * 0.62, 20, max(22, r * 0.21)), W.BLUE if k % 6 == 0 else SHELL)
    for i in range(330):
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 330)
        p = at(r * math.cos(a), -940 + 26 * math.sin(r * 0.02), r * math.sin(a) * 0.9)
        if np.linalg.norm(p) < 1122:
            w.part = "sand"
            w.plate(p, W.unit(Y + 0.2 * at(math.sin(i), 0, math.cos(i))), Z, (58, 14, 58), W.BLUE if i % 4 == 0 else SHELL)


def build(w):
    fish(w, 1, HIS, 0)
    fish(w, -1, HERS, 1)
    shell(w)
    B.first(w, "eye", "tooth", "lip", "fringe", "gape", "body", "fin", "whelk", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "into": {"pos": at(-300, 160, 1090).tolist(), "target": at(420, 20, 0).tolist(), "fov": 108},
    "over": {"pos": at(0, 1040, 520).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
    "shell": {"pos": at(520, -520, 900).tolist(), "target": at(-60, -520, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeWorm", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Cuttlefish", "Charge"), ("Minnow", "Time"), ("Octopus", "Space"))]
HIVES = []

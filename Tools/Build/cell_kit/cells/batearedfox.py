"""A bat-eared fox standing over the core with its head on one side, listening to the floor.

It can hear a termite change its mind.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "batearedfox"
SEED = 1241
NAME = "There Is One Under Your Left Foot"
DESCRIPTION = "It is a small fox under two enormous ears. It does not chase anything. It walks about at night with its head down and its ears pointed at the ground, and when it hears somebody chewing it digs there. It has eight more teeth than any other fox and shuts its mouth five times a second, and it eats a million termites a year, one after another. Come in between its front feet, round the core, up its chest, into one ear and out of the other, and then go down and see who has been making all that noise."
PARTS = {"nucleus": "Probablysour", "membrane": "Onetallgentleman", "cytoplasm": ("Midnight", "even"), "sky": "Hebroughtflowers"}
ORIGIN = {
    "maker": "a living bat-eared fox on dry grassland at night",
    "today": "a creature goes to look for its dinner",
    "needs": "a creature that listens for it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EARTH, TERMITE, FOX = W.TEAMS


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


HEAD = at(0, 550, 450)


def face(w):
    f = W.unit(at(0.62, -0.40, 1)); u = W.unit(Y * 0.985 + X * 0.17 - f * ((Y * 0.985 + X * 0.17) @ f)); s = np.cross(u, f); c = HEAD
    w.part = "head"
    ball(w, c, (s, u, f), (190, 158, 160), 250, (37, 22, 37), lambda q, d: W.BLUE if d[2] > 0.35 and 0.18 < abs(d[0]) < 0.66 and -0.12 < d[1] < 0.42 else FOX, keep=lambda d: d[2] > -0.6)
    P = curve([c + f * 120 - u * 40, c + f * 200 - u * 72, c + f * 262 - u * 92], 480, 1130, 26)
    skin(w, B.Body(B.path(P), [(0, 96), (1, 40)], [(0, 74), (1, 32)], back=u), len(P), 28, 26, lambda s_, f_, i, q: ("muzzle", W.BLUE if i == len(P) - 2 else FOX))
    w.part = "nose"
    w.plate(hold(c + f * 282 - u * 86, 470, 1130), f, s, (30, 32, 40), W.BLUE)
    for m in (-1, 1):
        n_ = W.unit(f * 0.86 + s * m * 0.50 + u * 0.16); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); e = c + n_ * 168; w.part = "eye"
        w.plate(hold(e + n_ * 12, 470, 1130), n_, b_, (36, 30, 36), W.BLUE)
        for q in range(11):
            t = q / 11 * math.tau; g = a_ * math.cos(t) * 1.25 + b_ * math.sin(t); w.part = "eye ring"
            w.plate(hold(e + n_ * 6 + g * 46, 470, 1130), n_, W.unit(g), (28, 32, 24), TERMITE)
        # an ear: a tall dish, dark at the rim and pale inside, turned to the front and a little down
        o = c + s * m * 128 + u * 96 - f * 10; g = W.unit(u * 0.80 + s * m * 0.62); fn = W.unit(f * 0.95 + s * m * 0.10 - g * ((f * 0.95 + s * m * 0.10) @ g)); r = np.cross(fn, g); L = 450; N = 13
        for j in range(N):
            t = (j + 0.5) / N; wd = 196 * math.sin(math.pi * (0.20 + 0.77 * t)) ** 0.72; k = max(3, int(2 * wd / 42))
            for q in range(k):
                x = (q + 0.5) / k * 2 - 1; p = o + g * L * t + r * x * wd - fn * 92 * (1 - x * x) * math.sin(math.pi * min(1, t + 0.12)); edge = q in (0, k - 1) or j == N - 1
                if not 480 < np.linalg.norm(p) < 1128:
                    continue
                w.part = "ear rim" if edge else "ear"
                w.plate(p, W.unit(fn + r * x * 0.9), g, (2 * wd / k * 0.86, 24 if edge else 30, L / N * 0.86), FOX if edge else W.BLUE if q % 3 == 1 and j % 4 else TERMITE)


def body(w):
    P = curve([HEAD + at(0, -60, -90), at(0, 540, 160), at(0, 520, -160), at(0, 470, -520), at(0, 330, -780)], 560, 1060, 34); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 120), (0.3, 210), (0.7, 220), (1, 120)], [(0, 100), (0.3, 130), (0.7, 140), (1, 90)], back=Y), n, 42, 9, lambda s, f, i, q: ("back", W.BLUE if i % 5 == 4 else FOX))
    for m in (-1, 1):
        for T, th in (([at(m * 230, 460, 260), at(m * 500, 160, 420), at(m * 490, -240, 470), at(m * 380, -660, 480), at(m * 380, -690, 580)], 74), ([at(m * 190, 380, -620), at(m * 560, 60, -560), at(m * 640, -260, -420), at(m * 560, -640, -340), at(m * 560, -690, -230)], 82)):
            Q = curve(T, 500, 1080, 32); k = len(Q)
            skin(w, B.Body(B.path(Q), [(0, th * 1.35), (0.4, th * 0.86), (0.85, th * 0.62), (1, th * 0.84)], [(0, th * 1.35), (0.4, th * 0.86), (0.85, th * 0.62), (1, th * 0.7)], back=X), k, 33, 9, lambda s, f, i, q: ("leg", W.BLUE if i > k - 9 and i % 2 or i % 7 == 6 else FOX))
    T = curve([P[-1], at(0, 60, -960), at(120, -260, -1000), at(330, -520, -880)], 600, 1090, 32); k = len(T)
    skin(w, B.Body(B.path(T), [(0, 56), (0.5, 116), (1, 30)], [(0, 56), (0.5, 116), (1, 30)], back=X), k, 38, 9, lambda s, f, i, q: ("tail", W.BLUE if i > k * 0.7 else FOX))


def under(w):
    """The ground cut open: a crust, and the roads underneath, and everybody on them."""
    for q, d in enumerate(W.fibonacci(3400)):
        r = 1050
        x, z = d @ X * 1070, d @ Z * 1070
        if d @ Y > -0.02 or x * x + z * z > 815 ** 2 or (z > 120 and abs(x) < 250) or x * x + z * z < 180 ** 2:
            continue
        w.part = "crust"
        w.plate(at(x, -742 + 12 * math.sin(0.012 * x) * math.cos(0.014 * z), z), Y, X, (44, 12, 44), W.BLUE if q % 11 == 0 else EARTH)
    for k in range(7):
        a = k * 0.9; T = [at((820 - 90 * (k % 2)) * math.sin(a + 0.16 * j) * (1 - 0.05 * j), -800 - 24 * j + 16 * math.sin(j + k), (820 - 90 * (k % 2)) * math.cos(a + 0.16 * j) * (1 - 0.05 * j)) for j in range(12)]
        Q = curve([hold(p, 700, 1090) for p in T], 700, 1092, 46)
        for i, (p, q) in enumerate(zip(Q, Q[1:])):                         # a road is a gutter, open on top
            g = W.unit(q - p); s = W.unit(np.cross(Y, g)); v = np.cross(g, s)
            for e in (-1.0, 0, 1.0):
                w.part = "road"
                w.plate(hold(p + s * 50 * math.sin(e) - v * 44 * math.cos(e), 600, 1140), W.unit(s * math.sin(e) - v * math.cos(e)), g, (38, 9, 42), W.BLUE if i % 6 == 0 else EARTH)
            if i % 3 == 1:                                                 # and a termite on it, chewing
                for j, R in enumerate((17, 14, 26)):
                    w.part = "termite"
                    c = hold(p + v * 6 + g * (30 - 34 * j), 600, 1130)
                    w.plate(c, v, g, (R * 2.1, R * 2.0, 32), W.BLUE if j == 0 else TERMITE)
    for q in range(76):
        a = q * W.GOLDEN; r = 560 + 250 * ((q * 0.7549) % 1); x, z = r * math.sin(a), r * math.cos(a)
        if z > 300 and abs(x) < 330:
            continue
        w.part = "grass"
        w.rod([hold(at(x + 5 * j * j * math.sin(q) * 0.6, -712 + 36 * j, z + 4 * j * j * math.cos(q) * 0.5), 600, 1125) for j in range(4 + q % 5)], 17, 15, 34, lambda j, *_: W.BLUE if j == 3 else EARTH)


def build(w):
    face(w)
    body(w)
    under(w)
    B.first(w, "eye", "nose", "eye ring", "muzzle", "ear rim", "ear", "head", "termite", "leg", "back", "tail", "road", "grass", "crust")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(130, 560, 1130).tolist(), "target": at(0, 680, 420).tolist(), "fov": 92},
    "under": {"pos": at(560, -960, 620).tolist(), "target": at(80, -700, 200).tolist(), "fov": 100},
    "side": {"pos": at(1040, 160, 420).tolist(), "target": at(80, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fennec", "Mass"), ("Ant", "Charge"), ("Orycteropus", "Time"), ("Deathstalker", "Space"))]
HIVES = []

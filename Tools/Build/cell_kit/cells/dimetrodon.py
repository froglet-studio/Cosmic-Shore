"""A dimetrodon standing side on to the core with its sail up, getting warm.

It is not a dinosaur. It is a good deal nearer to being us.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dimetrodon"
SEED = 1098
NAME = "It Will Be Ready in a Minute"
DESCRIPTION = "It woke up stiff. So it has climbed on to its rock, turned its side to the sun and put up its sail, which is as high as a door and full of blood, and it is waiting to be warm enough to be dangerous. The core is the sun. Everybody else is getting an early start. Fly up one of the spines and along the top of the sail, and be gone before it blinks."
PARTS = {"nucleus": "Itsabottletop", "membrane": "Wheat", "cytoplasm": ("Longago", "swell"), "sky": "Rightout"}
ORIGIN = {
    "maker": "a living dimetrodon and the swamp it woke up in",
    "today": "a creature is as quick at one time as at another",
    "needs": "a creature that has to be warmed by the core before it can do anything, and is slow until it is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BEAST, SAIL, SWAMP = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def line():
    P = [at(-1010, -260, 160), at(-860, -620, 60), at(-430, -720, -60), at(60, -680, -90), at(500, -680, -40), at(800, -520, 200)]
    return np.array([hold(p, 640, 1060) for p in B.bezier(P, 110)])


LINE = line()


def beast(w):
    b = B.Body(B.path(LINE), [(0, 12), (0.2, 44), (0.38, 92), (0.55, 146), (0.72, 138), (0.86, 92), (1, 96)], [(0, 12), (0.2, 44), (0.38, 96), (0.55, 150), (0.72, 146), (0.86, 100), (1, 104)], back=Y)
    skin(w, b, 48, 44, 18, lambda s, f, i, q: ("beast", W.BLUE if (i * 3 + q * 5) % 17 == 0 else BEAST))
    for s, L, lean in ((0.44, 1.0, -1), (0.78, 1.0, 1)):                   # four legs, elbows out
        c, z, o, s_ = b.frame(s)
        for m in (-1, 1):
            root = c + Z * m * 110 - Y * 30
            P = [root, root + Z * m * 170 + Y * 10 + X * 60 * lean, root + Z * m * 210 - Y * 190 + X * 40 * lean, root + Z * m * 200 - Y * 250 + X * (90 + 40 * m) * 1]
            R = W.resample(np.array([hold(p, 520, 1125) for p in B.bezier(P, 30)]), 38)
            bb = B.Body(B.path(R), [(0, 74), (0.5, 52), (1, 40)], None)
            skin(w, bb, max(6, len(R)), 36, 17, lambda t, f, i, q: ("leg", W.BLUE if i % 5 == 0 else BEAST))
            for j in range(5):
                a = (j - 2) * 0.36
                d = W.unit(X * math.cos(a) + Z * math.sin(a) - Y * 0.1)
                w.part = "toe"
                w.rod([hold(R[-1] + d * q, 520, 1138) for q in (24, 58, 92)], 24, 18, 32, SWAMP, normal=Y, taper=lambda t: 1.2 - 0.7 * t)
    return b


def head(w, b):
    c = LINE[-1]
    F = W.unit(at(0.72, 0.22, 0.66))
    U = W.unit(Y - F * (Y @ F))
    S_ = np.cross(U, F)
    for jaw in (1, -1):
        for i in range(8):
            t = i / 7
            wd = (146 - 72 * t) * (1 if jaw > 0 else 0.84)
            hgt = (156 - 72 * t) if jaw > 0 else 62
            p = c + F * (30 + 44 * i) + U * (jaw * (22 + (0.20 if jaw < 0 else 0.05) * 40 * i))
            m = 9
            for q in range(m):
                f = math.pi * (q + 0.5) / m
                o = S_ * math.cos(f) + U * jaw * math.sin(f)
                r = S_ * math.cos(f) * wd + U * jaw * math.sin(f) * hgt
                w.part = "head"
                w.plate(hold(p + r, 480, 1138), o, F, (math.pi * 0.5 * (wd + hgt) / m * 0.9, 18, 37), W.BLUE if i == 7 else BEAST)
        for i in range(9):
            for m in (-1, 1):
                L = 66 if i in (2, 5) else 40
                w.part = "tooth"
                w.plate(hold(c + F * (70 + 30 * i) + S_ * m * (126 - 7.6 * i) + U * (jaw * (22 + (0.20 if jaw < 0 else 0.05) * 30 * i) - jaw * L * 0.4), 480, 1138), F, -U * jaw, (15, 15, L), SWAMP)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + F * 74 + S_ * m * 126 + U * 136, (X, Y, Z), (62, 62, 62), 40, (25, 17, 25), lambda q, d: W.BLUE if d @ W.unit(at(0.2, 0, 1)) > 0.70 else SAIL)


def sail(w, b):
    """The spines come up behind the core, and the web between them is what the sun shines through."""
    N = 27
    s0, s1 = 0.36, 0.86
    top = []
    cols = []
    for k in range(N):
        t = k / (N - 1)
        c, z, o, s_ = b.frame(s0 + (s1 - s0) * t)
        root = c + Y * 120
        a = math.radians(166 - 152 * t)
        R = 1075 * (0.80 + 0.20 * math.sin(math.pi * t) ** 0.6) + 14 * (-1) ** k
        zz = -330 + 250 * abs(2 * t - 1) ** 1.5
        tip = at(math.cos(a) * math.sqrt(R * R - zz * zz), math.sin(a) * math.sqrt(R * R - zz * zz), zz)
        mid = (root + tip) / 2
        mid = mid - Z * ((560 - 330 * abs(2 * t - 1) ** 1.5) + (mid @ Z))
        cols.append(np.array([hold(p, 470, 1110) for p in B.bezier([root, root * 0.7 + mid * 0.3 - Z * 60, mid, tip], 40)]))
    for k, C in enumerate(cols):
        w.part = "spine"
        w.rod(W.resample(C, 48), 18, 24, 46, W.BLUE, normal=Z, taper=lambda t: 1.3 - 0.7 * t)
    for k in range(N - 1):
        A, B_ = cols[k], cols[k + 1]
        rows = 22
        for q in range(rows):
            u = (q + 0.5) / rows * 0.95
            i = u * 39
            i0 = int(i); fr = i - i0
            p0 = A[i0] * (1 - fr) + A[min(39, i0 + 1)] * fr
            p1 = B_[i0] * (1 - fr) + B_[min(39, i0 + 1)] * fr
            e = p1 - p0
            wd = np.linalg.norm(e)
            j0, j1 = max(0, i0 - 1), min(39, i0 + 2)
            up = W.unit(A[j1] - A[j0])
            n = W.unit(np.cross(e, up))
            H = np.linalg.norm(A[-1] - A[0]) / rows
            band = math.sin(9.0 * u + 0.45 * math.sin(k * 0.9)) > 0.35
            w.part = "sail"
            w.plate(hold((p0 + p1) / 2, 462, 1138), n, up, (max(12, wd - 22) * 0.94, 22, H * 0.92), SWAMP if band else SAIL)


def swamp(w):
    rng = np.random.default_rng(1098)
    for i in range(-19, 20):                                               # its rock
        for j in range(-12, 13):
            x, z = 56 * i, 56 * j + 28 * (i % 2)
            y = -985 + 40 * math.cos(x / 300) + 14 * math.sin(x / 60 + z / 90)
            p = at(x, y, z)
            if np.linalg.norm(p) > 1118 or abs(z) > 560 - 0.2 * abs(x):
                continue
            w.part = "rock"
            w.plate(p, W.unit(at(0.12 * math.sin(x / 300), 1, -0.1 * math.cos(x / 60 + z / 90))), X, (49, 16, 50), W.BLUE if (i * 7 + j * 5) % 13 == 0 else SWAMP)
    for x, z, L in ((-900, -340, 640), (930, -330, 700), (-560, -760, 700)):   # and horsetails
        root = W.unit(at(x, -480, z)) * 1090
        P = [hold(root + Y * L * t - W.unit(root) * 60 * t, 520, 1120) for t in np.linspace(0, 1, 20)]
        R = W.resample(np.array(P), 46)
        for i, p in enumerate(R):
            w.part = "stem"
            w.ring(p, Y, 20, 26, 14, 6, W.BLUE if i % 2 == 0 else SWAMP)
            if i % 2 == 0 and i > 1:
                for q in range(9):
                    f = q / 9 * math.tau
                    d = W.unit(at(math.cos(f), 0.75, math.sin(f)))
                    l = 120 * (1 - i / (len(R) + 2))
                    w.part = "whorl"
                    w.plate(hold(p + d * (34 + l / 2), 480, 1138), W.unit(np.cross(d, Y)), d, (11, 11, l), SWAMP)


def build(w):
    b = beast(w)
    head(w, b)
    sail(w, b)
    swamp(w)
    B.first(w, "eye", "tooth", "head", "toe", "leg", "spine", "sail", "beast", "stem", "whorl", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(560, -260, 1040).tolist(), "target": at(560, -480, 160).tolist(), "fov": 100},
    "along": {"pos": at(-1040, 260, 420).tolist(), "target": at(100, 0, -160).tolist(), "fov": 112},
    "behind": {"pos": at(330, 260, -1080).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Horsetail", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cycad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clubmoss", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "TreeFern", "element": "Charge", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Diplocaulus", "Time"), ("Dragonfly", "Space"), ("Centipede", "Charge"), ("Turtle", "Mass"))]
HIVES = []

"""A warthog looking out of its front door, with the core between its tusks.

It is somebody else's front door. They have not asked for it back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "warthog"
SEED = 1232
NAME = "He Always Reverses In"
DESCRIPTION = "An aardvark dug it and an aardvark left it, and a warthog lives in it, and he goes in backwards. That way anything that follows him down has to start with the tusks. He eats kneeling. He runs with his tail straight up in the air like an aerial so that the children can see where he is over the grass. Come in low through the grass, between the tusks, round the core, up over the bumps on his face, through his hair, and back out past the ears, and he will let you, as long as you were leaving."
PARTS = {"nucleus": "Safarijeep", "membrane": "Tussock", "cytoplasm": ("Grain", "even"), "sky": "Tuskers"}
ORIGIN = {
    "maker": "a living warthog in an old burrow",
    "today": "a creature digs its own hole",
    "needs": "a creature that comes home backwards",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, TUSK, HIDE = W.TEAMS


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


def face(w):
    """A long flat shovel of a face, standing behind the core and leaning out over it."""
    for i in range(37):
        t = (i + 0.5) / 37; y = 930 - 1430 * t; wide = np.interp(t, [0, 0.12, 0.3, 0.5, 0.68, 0.85, 1], [190, 330, 560, 620, 520, 340, 250])
        n = max(6, int(2 * wide / 47))
        for q in range(n):
            x = (q + 0.5) / n * 2 - 1; r2 = (x * wide) ** 2 + y * y
            if r2 < 425 ** 2:                                              # the core is in the way, and nobody can see
                continue
            z = 190 - 330 * x * x if r2 > 505 ** 2 else min(190 - 330 * x * x, -math.sqrt(max(0, 505 ** 2 - r2)))
            p = at(x * wide, y, z)
            if not 486 < np.linalg.norm(p) < 1122:
                continue
            w.part = "face"
            w.plate(p, W.unit(at(0.85 * x, 0.10, 1)), Y, (2 * wide / n * 0.88, 13, 36), W.BLUE if i % 6 == 5 or q in (n // 2 - 1, n // 2) and i % 2 else HIDE)
    for m in (-1, 1):
        for (x, y, z, r, L) in ((500, 470, 130, 92, 5), (560, 120, 80, 112, 6), (330, 660, 190, 56, 3)):   # the warts
            b = at(m * x, y, z); o = W.unit(at(m * 0.55, 0.05, 0.85))
            for j in range(L):
                for q in range(6):
                    a = q / 6 * math.tau + 0.5 * j; g = W.unit(np.cross(o, Y)) * math.cos(a) + Y * math.sin(a); rr = r * (1 - (j / L) ** 1.6) * 0.62
                    w.part = "wart"
                    w.plate(hold(b + o * (10 + 27 * j) + g * rr, 480, 1132), W.unit(g + o * 0.3), o, (rr * 0.95 + 4, 26, 25), W.BLUE if j == L - 1 else HIDE)
        e = at(m * 268, 790, 190); n_ = W.unit(at(m * 0.45, 0.25, 0.9)); w.part = "eye"
        w.plate(hold(e + n_ * 24, 480, 1132), n_, Y, (74, 32, 64), W.BLUE)
        for q in range(12):
            a = q / 12 * math.tau; g = W.unit(np.cross(Y, n_)) * math.cos(a) + Y * math.sin(a)
            w.plate(hold(e + n_ * 14 + g * 74, 480, 1132), n_, g, (37, 40, 38), TUSK)
        T = curve([at(m * 250, -330, 330), at(m * 470, -400, 520), at(m * 660, -250, 650), at(m * 690, 0, 700), at(m * 560, 220, 740), at(m * 400, 330, 760)], 500, 1090, 32)   # the tusks, up and over
        skin(w, B.Body(B.path(T), [(0, 72), (0.5, 58), (1, 15)], [(0, 72), (0.5, 58), (1, 15)], back=Y), len(T), 32, 34, lambda s, f, i, q: ("tusk", W.BLUE if i % 6 == 5 else TUSK))
        T = curve([at(m * 235, -455, 330), at(m * 390, -560, 480), at(m * 480, -500, 620), at(m * 470, -370, 700)], 500, 1090, 30)
        skin(w, B.Body(B.path(T), [(0, 44), (1, 12)], [(0, 44), (1, 12)], back=Y), len(T), 28, 28, lambda s, f, i, q: ("small tusk", W.BLUE if i % 6 == 5 else TUSK))
        b = at(m * 350, 830, 40); g = W.unit(at(m * 0.75, 0.60, 0.05)); n2 = W.unit(at(-m * 0.15, 0.1, 1) - g * (at(-m * 0.15, 0.1, 1) @ g)); s2 = np.cross(n2, g)
        for j in range(6):
            h = (44, 74, 88, 78, 52, 22)[j]
            for k in (-1, 1):
                w.part = "ear"
                w.plate(hold(b + g * (28 + 38 * j) + s2 * k * h * 0.56, 480, 1130), W.unit(n2 - s2 * k * 0.4), g, (h, 22, 35), W.BLUE if j == 5 else HIDE)
    R = 210                                                                # the plate on the end of his nose, under the core
    c = at(0, -520, 420); F_ = W.unit(at(0, -0.10, 1)); u = X; v = np.cross(F_, u)
    for k in range(5):
        r = 30 + 40 * k; n = max(5, int(math.tau * r / 40))
        for q in range(n):
            a = q / n * math.tau; g = u * math.cos(a) * 1.25 + v * math.sin(a) * 0.8
            if min(np.linalg.norm(g * r - u * m * 105) for m in (-1, 1)) < 52:
                continue
            w.part = "nose"
            w.plate(hold(c + g * r, 480, 1130), F_, W.unit(g), (34, 30, 34), HIDE if k < 4 else W.BLUE)
    for m in (-1, 1):
        w.part = "nostril"
        for q in range(9):
            a = q / 9 * math.tau; g = u * math.cos(a) + v * math.sin(a)
            w.plate(hold(c + u * m * 105 + g * 40 + F_ * 12, 480, 1130), g, F_, (24, 18, 40), TUSK)
    for q in range(44):                                                    # hair, falling both ways from the top of his head
        t = q / 43; m = 1 if q % 2 else -1; b = at(m * 24, 900 + 30 * math.sin(math.pi * t), 130 - 420 * t)
        w.part = "hair"
        w.rod([hold(b + at(m * (30 + 38 * j), 30 + 26 * j - 8 * j * j, 26 * math.sin(q) + (6 - 3 * t) * j), 480, 1126) for j in range(7)], 25, 20, 36, lambda j, *_: W.BLUE if j == 6 else TUSK, taper=lambda s: 1.1 - 0.5 * s)


def door(w):
    """The hole he lives in, and the grass outside."""
    for q, d in enumerate(W.fibonacci(2900)):
        x, y, z = d @ X, d @ Y, d @ Z
        if y > -0.66 + 0.06 * math.sin(5 * math.atan2(x, z)) and not (-0.42 < z < -0.20 + 0.06 * math.sin(7 * math.atan2(y, x)) and y > -0.7):
            continue
        k = math.sin(8 * x + 2 * math.sin(5 * y)); w.part = "earth"
        w.plate(d * (1112 + 12 * k), -d, W.unit(np.cross(d, X)), (58, 11, 58), W.BLUE if q % 7 == 0 else GRASS)
    for q in range(64):
        a = -1.5 + 3.0 * ((q * 0.618) % 1); r = 640 + 330 * ((q * 0.7549) % 1); x, z = r * math.sin(a), r * math.cos(a); h = 4 + int(5 * ((q * 0.5698) % 1)) + int(5 * abs(math.sin(a)))
        y0 = -math.sqrt(max(0, 1095 ** 2 - r * r)); g = W.unit(at(0.25 * math.sin(2.1 * q), 1, 0.2 * math.cos(1.3 * q))); w.part = "grass"
        w.rod([hold(at(x, y0, z) + g * 38 * j + at(3 * j * j * math.sin(q), 0, 0), 600, 1125) for j in range(h)], 27, 18, 36, lambda j, *_: W.BLUE if j == h - 2 else GRASS)


def build(w):
    face(w)
    door(w)
    B.first(w, "eye", "nostril", "nose", "tusk", "small tusk", "wart", "ear", "hair", "face", "grass", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "tusk": {"pos": at(-620, -260, 960).tolist(), "target": at(260, 60, 420).tolist(), "fov": 100},
    "eyes": {"pos": at(180, 760, 1060).tolist(), "target": at(0, 640, 160).tolist(), "fov": 96},
    "nose": {"pos": at(-160, -760, 900).tolist(), "target": at(0, -200, 240).tolist(), "fov": 108},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Warthog", "Mass"), ("Dungbeetle", "Charge"), ("Orycteropus", "Time"), ("Lion", "Space"))]
HIVES = []

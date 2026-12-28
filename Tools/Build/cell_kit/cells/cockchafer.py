"""A may bug in the middle of taking off, coming at you with both its fans open and the core between them.

There are seven leaves in each fan, and it can smell a tree with them from the other side of a village.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cockchafer"
SEED = 1189
NAME = "It Is Sorry About Your Window"
DESCRIPTION = "It was under the ground for four years, eating roots and thinking about this. Now it is out, it is May, and it is flying, and nobody has shown it how you steer. It will hit the window, and then it will hit the lamp, and then it will fall in the soup and lie on its back and buzz. It is having a lovely time. Come in between the two fans, past the core, over its head, and out under one of the wing cases while it is still up."
PARTS = {"nucleus": "Beetleball", "membrane": "Beetles", "cytoplasm": ("Lawn", "even"), "sky": "Somewhereelse"}
ORIGIN = {
    "maker": "a living may bug on a warm night",
    "today": "a flying creature knows where it is going",
    "needs": "a creature with a fan on each side of its face, that it can open",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WING, SHELL, FAN = W.TEAMS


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


def body(w):
    P = curve([at(0, -560, 480), at(0, -630, 330), at(0, -700, 120), at(0, -800, -220), at(0, -780, -560), at(0, -640, -800)], 640, 1050, 40)
    n = len(P)
    k = [(0, 120), (0.10, 170), (0.24, 235), (0.5, 265), (0.8, 180), (1, 40)]
    b = B.Body(B.path(P), k, [(s, r * 0.80) for s, r in k], back=Y)
    skin(w, b, n, 58, 12, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else SHELL))
    H = P[0]; g = W.unit(at(0, 0.10, 0.99)); u = W.unit(Y - g * (Y @ g))
    for i in range(5):                                                     # a square sort of face, with a lip like a spade
        for q in range(-2, 3):
            w.part = "face"
            w.plate(hold(H + g * (34 + 22 * i - 6 * q * q) + u * (56 - 34 * i) + X * q * 42, 480, 1130), W.unit(g + u * (0.5 - 0.2 * i) + X * q * 0.2), X, (38, 26, 32), W.BLUE if i in (0, 4) else SHELL)
    for m in (-1, 1):
        o = W.unit(X * m * 0.85 + g * 0.6 + u * 0.1)
        w.part = "eye"
        ball(w, H + X * m * 118 + g * 46, (np.cross(u, o), u, o), (52, 56, 44), 30, (30, 22, 30), W.BLUE, keep=lambda d: d[2] > -0.2)
    legs = ((130, -560, 420, (470, -640, 620), (560, -860, 520), (440, -960, 420)), (190, -700, 120, (640, -640, 180), (780, -780, 60), (700, -880, -60)), (190, -760, -180, (600, -720, -360), (700, -720, -580), (560, -740, -720)))
    for x, y, z, a, b_, c in legs:
        for m in (-1, 1):
            Q = curve([at(m * x, y, z), at(m * a[0], a[1], a[2]), at(m * b_[0], b_[1], b_[2]), at(m * c[0], c[1], c[2])], 560, 1095, 34)
            w.part = "leg"
            w.rod(list(Q), 40, 34, 31, lambda j, *_: W.BLUE if j % 6 == 5 else WING, taper=lambda t: 1.2 - 0.6 * t)
            for e in (-1, 1):
                w.plate(hold(Q[-1] + X * e * 22 - Y * 24, 480, 1130), Z, W.unit(X * e * 0.6 - Y), (14, 18, 44), WING)


def fans(w):
    for m in (-1, 1):
        J = at(m * 140, -520, 560); K = at(m * 330, -390, 560)
        w.part = "stalk"
        w.rod([J + (K - J) * t for t in np.linspace(0, 1, 6)], 40, 40, 33, lambda j, *_: W.BLUE if j == 3 else FAN)
        for q in range(7):
            th = math.radians(2 + 14.5 * q)
            L = 15 + round(2.4 * math.sin(math.pi * (q + 1) / 8))
            d = X * m * math.cos(th) + Y * math.sin(th)
            s_ = -X * m * math.sin(th) + Y * math.cos(th)
            for j in range(L):
                t = j / (L - 1); r = 34 + 42 * j
                p = K + d * r - Z * (0.0005 * r * r) * (0.75 + 0.05 * q) + s_ * 30 * math.sin(math.pi * t)
                if not 478 < np.linalg.norm(p) < 1128:
                    continue
                g = W.unit(d - Z * 0.0010 * r * 0.8); n_ = W.unit(np.cross(s_, g))
                wd = 26 + 54 * math.sin(math.pi * min(1, 0.12 + 0.80 * t))
                w.part = "fan"
                for e in (-1, 1):
                    w.plate(p + s_ * e * wd * 0.25 + n_ * 8 * abs(e), W.unit(n_ + s_ * e * 0.25), g, (wd * 0.46, 26, 38), W.BLUE if j == L - 1 or j % 6 == 5 else FAN)


def wings(w):
    for m in (-1, 1):
        S = at(m * 170, -590, 40)                                          # the case, held up out of the way
        g = W.unit(at(m * 0.86, 0.46, -0.32)); n_ = W.unit(at(m * -0.34, 0.80, 0.45)); n_ = W.unit(n_ - g * (n_ @ g)); s_ = np.cross(g, n_)
        for i in range(17):
            t = i / 16
            wd = 300 * math.sin(math.pi * (0.16 + 0.76 * t)) ** 0.6
            k = max(3, int(wd / 50))
            for q in range(k):
                f = (q + 0.5) / k * 2 - 1
                p = S + g * (44 * i) + s_ * f * wd / 2 - n_ * 46 * f * f - n_ * 60 * t * t
                if 480 < np.linalg.norm(p) < 1125:
                    w.part = "case"
                    w.plate(p, W.unit(n_ + s_ * f * 0.7), g, (wd / k * 0.9, 24, 40), W.BLUE if q % 2 and i % 8 != 7 and k > 4 else SHELL)
        S = at(m * 150, -560, -80)                                         # and the wing itself, unfolded
        for q in range(9):
            th = math.radians(34 + 10.5 * q)
            d = W.unit(X * m * math.cos(th) + Y * math.sin(th) - Z * 0.30)
            nn = W.unit(Z + X * m * 0.2)
            L = int(24 - 0.35 * (q - 3) ** 2)
            for j in range(2, L):
                p = S + d * 42 * j
                if not 490 < np.linalg.norm(p) < 1122:
                    continue
                w.part = "vein"
                w.plate(p, nn, d, (20, 20, 39), W.BLUE)
                if q < 8 and (j + q) % 3:
                    e = W.unit(X * m * math.cos(th + 0.092) + Y * math.sin(th + 0.092) - Z * 0.30)
                    p2 = S + e * 42 * j
                    if 490 < np.linalg.norm(p2) < 1122:
                        w.part = "wing"
                        w.plate(p2, nn, e, (42 * j * 0.183 - 26, 22, 39), WING)


def lawn(w):
    for q in range(60):
        a = q * W.GOLDEN; r = 0.15 + 0.55 * ((q * 0.7549) % 1)
        c = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r) * 1112
        o = at(math.cos(a * 3), 0, math.sin(a * 3))
        w.part = "grass"
        w.rod([hold(c + Y * 34 * j + o * 3 * j * j, 560, 1122) for j in range(3 + q % 3)], 18, 14, 32, lambda j, *_: W.BLUE if j > 2 else WING, normal=np.cross(Y, o))


def build(w):
    fans(w)
    body(w)
    wings(w)
    lawn(w)
    B.first(w, "eye", "face", "stalk", "fan", "body", "leg", "case", "vein", "wing", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "fan": {"pos": at(-760, 300, 800).tolist(), "target": at(120, -160, 420).tolist(), "fov": 108},
    "under": {"pos": at(240, -420, 1040).tolist(), "target": at(0, -300, 0).tolist(), "fov": 112},
    "behind": {"pos": at(-460, 520, -940).tolist(), "target": at(0, -100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Chestnut", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Firefly", "Charge"), ("Moth", "Time"), ("Nightjar", "Space"))]
HIVES = []

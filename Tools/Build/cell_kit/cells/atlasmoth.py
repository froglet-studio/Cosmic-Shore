"""An atlas moth an hour out of its cocoon, hanging above the core with its wings let down on each side like curtains.

There is a snake on each corner. They are painted on. Nobody has gone close enough to check.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "atlasmoth"
SEED = 1220
NAME = "There Is a Snake on Each Corner"
DESCRIPTION = "It has the biggest wings of anybody and it has only just been given them. They came out folded up as small as a handkerchief, and it has been hanging here pumping them up since four in the morning, and they are nearly dry. On the corner of each one there is a snake's head, with an eye and a mouth, and when it is worried it drops to the ground and lets the snakes writhe. Come in between the curtains, round the core, out through one of the little windows, along the edge to see the snake properly, and up to the empty cocoon."
PARTS = {"nucleus": "Chrysalis", "membrane": "Whereistherestofme", "cytoplasm": ("Nibbling", "even"), "sky": "Allintogether"}
ORIGIN = {
    "maker": "a living atlas moth in a forest at dawn",
    "today": "a creature looks like what it is",
    "needs": "a creature that has somebody frightening painted on its edges",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, BAND, WING = W.TEAMS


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


def pt(m, u, v):
    """A place on a wing. u runs from the shoulder to the outside, v from the top edge round to the bottom."""
    a = math.radians(22 - 98 * v); L = np.interp(v, [0, 0.10, 0.28, 0.46, 0.56, 0.78, 1], [640, 730, 830, 790, 900, 1130, 900])
    x, y = 90 + math.cos(a) * L * u, 560 + math.sin(a) * L * u * 1.18 + 70 * math.sin(math.pi * u) * (1 - v)
    return at(m * x, y, 300 - 330 * u + 130 * v * u)


def wings(w):
    for m in (-1, 1):
        for i in range(26):
            u = 0.10 + 0.90 * (i + 0.5) / 26
            arc = [pt(m, u, v) for v in np.linspace(0, 1, 60)]; n = max(4, int(sum(np.linalg.norm(b - a) for a, b in zip(arc, arc[1:])) / 47))
            for q in range(n):
                v = (q + 0.5) / n; p = pt(m, u, v)
                if not 482 < np.linalg.norm(p) < 1124 or min(np.hypot((u - 0.52) * 2.6, v - x) for x in (0.20, 0.72)) < 0.095:   # the little windows
                    continue
                g = W.unit(pt(m, u + 0.01, v) - pt(m, u - 0.01, v)); e = W.unit(pt(m, u, min(1, v + 0.01)) - pt(m, u, max(0, v - 0.01))); nn = W.unit(np.cross(g, e)); e = np.cross(nn, g)
                rim = min(np.hypot((u - 0.52) * 2.6, v - x) for x in (0.20, 0.72)) < 0.17
                zig = 0.76 + 0.035 * abs(math.sin(9 * v * math.pi)); near = 0.27 + 0.03 * math.sin(5 * v * math.pi)
                dom = BAND if v < 0.20 and u > 0.70 else W.BLUE if abs(u - zig) < 0.022 or abs(u - near) < 0.020 else BAND if rim or u > 0.90 or u < near else WING
                step = np.linalg.norm(pt(m, u, v + 0.5 / n) - pt(m, u, v - 0.5 / n)); long_ = np.linalg.norm(pt(m, u + 0.45 / 26, v) - pt(m, u - 0.45 / 26, v))
                w.part = "wing"
                w.plate(p, nn, g, (step * 0.88, 16, long_ * 0.90), dom)
        snake(w, m)


def snake(w, m):
    """The corner of the top wing: a hooked head, an eye, and a mouth that is only a line."""
    c = hold(pt(m, 0.86, 0.09), 500, 1040); F = W.unit(at(m * 0.72, 0.62, 0.30)); U = W.unit(at(-m * 0.62, 0.74, 0)); U = W.unit(U - F * (U @ F)); S = np.cross(U, F)
    rad = (66, 112, 172); w.part = "snake"
    o = hold(c + F * 20 + Z * 84, 500, 1020)
    ball(w, o, (S, U, F), rad, 130, (36, 24, 36), lambda q, d: W.BLUE if abs(d[1] + 0.25) < 0.10 and d[2] > 0 else W.BLUE if q % 9 == 0 else WING, keep=lambda d: np.linalg.norm(o + S * d[0] * 66 + U * d[1] * 112 + F * d[2] * 172) < 1130)
    for z in (-1, 1):
        w.part = "snake eye"
        w.plate(hold(o + S * z * 78 + U * 40 + F * 60, 500, 1134), S * z, F, (74, 30, 74), BAND)
        w.plate(hold(o + S * z * 108 + U * 40 + F * 60, 500, 1134), S * z, F, (34, 24, 34), W.BLUE)


def moth(w):
    P = curve([at(0, 850, 200), at(0, 720, 330), at(0, 560, 400), at(0, 400, 430)], 540, 1000, 34)
    r = [(0, 92), (0.3, 142), (0.6, 124), (1, 62)]
    skin(w, B.Body(B.path(P), r, r, back=Z), len(P), 38, 24, lambda s, f, i, q: ("body", W.BLUE if i % 3 == 2 else BAND))
    c = at(0, 905, 150); w.part = "head"
    ball(w, c, (X, Y, Z), (92, 76, 88), 60, (34, 24, 34), lambda q, d: W.BLUE if q % 7 == 0 else BAND)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + at(m * 88, 6, 46), (X, Y, Z), (38, 44, 38), 20, (28, 24, 28), WING)
        for j in range(9):                                                 # antennae like two ferns
            t = c + at(m * (60 + 38 * j), 58 + 24 * j - 2.4 * j * j, 40); w.part = "feather"
            w.plate(hold(t, 500, 1130), Z, W.unit(at(m, 0.5 - 0.12 * j, 0)), (17, 20, 34), W.BLUE)
            for z in (-1, 1):
                L = 62 * math.sin(math.pi * (j + 1) / 10); g = W.unit(at(m * 0.3, z, 0.1))
                w.plate(hold(t + g * (16 + L / 2), 500, 1130), Z, g, (17, 18, L), WING)
        for k in range(3):                                                 # feet on the twig
            Q = curve([at(m * 90, 800 - 40 * k, 250), at(m * (190 + 34 * k), 890 - 40 * k, 190), at(m * (150 + 60 * k), 990 - 16 * k, 60)], 520, 1100, 32); w.part = "leg"
            w.rod(Q, 28, 26, 28, lambda j, *_: W.BLUE if j % 4 == 3 else BAND)


def twig(w):
    P = curve([at(-860, 660, -60), at(-440, 930, 10), at(0, 1035, 30), at(440, 990, 0), at(800, 740, -120)], 900, 1075, 38)
    skin(w, B.Body(B.path(P), [(0, 52), (1, 32)], [(0, 52), (1, 32)], back=Y), len(P), 36, 26, lambda s, f, i, q: ("twig", W.BLUE if i % 5 == 4 else LEAF))
    c = at(-560, 560, 420); w.part = "cocoon"                               # with a hole in the end
    ball(w, c, (X, Y, Z), (96, 170, 92), 190, (34, 22, 38), lambda q, d: W.BLUE if q % 8 == 0 else LEAF, keep=lambda d: d[1] < 0.80)
    for q in range(22):
        s = (q + 0.5) / 22; b = P[int(s * (len(P) - 1))]; g = W.unit(at(0.5 * math.sin(q * 2.1), 0.25 - 0.9 * (q % 2), -0.7 - 0.3 * math.cos(q))); n = W.unit(np.cross(g, X)); w.part = "leaf"
        for j in range(6):
            p = b + g * (60 + 42 * j) - Y * 3 * j * j
            if 500 < np.linalg.norm(p) < 1130:
                w.plate(p, n, g, ((30, 66, 86, 84, 58, 26)[j], 24, 38), W.BLUE if j == 0 else LEAF)


def forest(w):
    for q, d in enumerate(W.fibonacci(2200)):
        if d @ Y > -0.80 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1108 + 9 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (60, 34, 60), W.BLUE if q % 6 == 0 else LEAF)


def build(w):
    moth(w)
    wings(w)
    twig(w)
    forest(w)
    B.first(w, "snake eye", "eye", "feather", "head", "snake", "leg", "body", "cocoon", "wing", "twig", "leaf", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "snake": {"pos": at(420, 520, 960).tolist(), "target": at(860, 720, 60).tolist(), "fov": 88},
    "window": {"pos": at(-240, -420, 940).tolist(), "target": at(-520, 120, 40).tolist(), "fov": 112},
    "behind": {"pos": at(420, 120, -960).tolist(), "target": at(0, 120, 0).tolist(), "fov": 116},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MoonMoth", "Mass"), ("Ladybird", "Charge"), ("Owl", "Time"), ("Flittermouse", "Space"))]
HIVES = []

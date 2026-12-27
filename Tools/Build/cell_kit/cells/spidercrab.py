"""A Japanese spider crab standing over the core on its long legs, on the floor of a deep bay.

It is as wide as a car is long, and there is hardly anything to it but the legs.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "spidercrab"
SEED = 1199
NAME = "Go Under, It Will Not Notice"
DESCRIPTION = "It is the widest thing with a joint in it that there has ever been, and it is about a hundred years old, and it is standing still. It has not stopped for you. It is only that with this many legs it takes a while to decide which one is next. The part that is actually the crab is a lump on the top about as big as a cushion. Go in between two of the legs, round the core underneath, out between two more, up over a knee and look it in the face."
PARTS = {"nucleus": "Sushibelt", "membrane": "Starfish", "cytoplasm": ("Rockpool", "even"), "sky": "Lookouts"}
ORIGIN = {
    "maker": "a living spider crab in deep cold water",
    "today": "a big creature has a big body",
    "needs": "a creature that is a very small roof on a very large set of pillars",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOOR, SHELL, LEG = W.TEAMS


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


def legs(w):
    k = 0
    for m in (-1, 1):
        for j, a in enumerate((0.62, 0.22, -0.18, -0.60)):
            d = at(m * math.cos(a), 0, math.sin(a))
            hip = at(0, 690, 0) + d * 200
            T = [hip, at(0, 850, 0) + d * 470, at(0, 640 - 30 * j, 0) + d * (800 + 16 * (j % 2)), at(0, 90, 0) + d * (905 - 30 * j), at(0, -420, 0) + d * (760 + 40 * (j % 2)), at(0, -870, 0) + d * (540 + 70 * (j % 2))]
            P = curve(T, 560, 1085, 34)
            n = len(P)
            r = [(0, 58), (0.3, 54), (0.62, 44), (0.88, 34), (1, 14)]
            joint = {int(n * 0.30), int(n * 0.62), int(n * 0.85)}
            skin(w, B.Body(B.path(P), r, r, back=W.unit(np.cross(d, Y))), n, 42, 24, lambda s, f, i, q: ("leg", W.BLUE if i % 5 == 4 or i in joint else LEG))
            for i in joint:
                w.part = "knee"
                ball(w, P[i], (X, Y, Z), (74, 74, 74), 34, (40, 26, 40), SHELL)
    for m in (-1, 1):                                                      # the two in front, with small neat claws
        T = [at(m * 90, 690, 190), at(m * 330, 730, 480), at(m * 560, 470, 640), at(m * 560, 60, 690), at(m * 400, -260, 690)]
        P = curve(T, 560, 1060, 34); n = len(P)
        r = [(0, 48), (0.6, 40), (1, 52)]
        skin(w, B.Body(B.path(P), r, r, back=Z), n, 38, 22, lambda s, f, i, q: ("arm", W.BLUE if i % 5 == 4 else LEG))
        g = W.unit(P[-1] - P[-3]); s_ = W.unit(X - g * (X @ g))
        for e in (-1, 1):
            w.part = "claw"
            w.rod([hold(P[-1] + g * (40 + 38 * t) + s_ * e * (46 + 14 * math.sin(t * 0.8) * 2 - 6 * t), 480, 1120) for t in range(5)], 40, 38, 34, SHELL, taper=lambda t: 1.1 - 0.6 * t)


def shell(w):
    c = at(0, 760, 20)
    w.part = "shell"
    ball(w, c, (X, Y, Z), (235, 150, 270), 290, (50, 28, 50), lambda q, d: W.BLUE if q % 8 == 0 else SHELL)
    for q, d in enumerate(W.fibonacci(70)):                                # bumps and thorns all over the top
        if d @ Y < 0.05:
            continue
        p = c + at(d[0] * 235, d[1] * 150, d[2] * 270); o = W.unit(at(d[0] / 235, d[1] / 150, d[2] / 270))
        w.part = "thorn"
        w.rod([hold(p + o * (32 + 30 * j), 480, 1125) for j in range(3)], 32, 30, 28, SHELL, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        w.part = "horn"
        w.rod([hold(c + at(m * (36 + 15 * j), 26 + 5 * j, 292 + 32 * j), 480, 1130) for j in range(7)], 38, 36, 31, lambda j, *_: W.BLUE if j == 6 else LEG, taper=lambda t: 1.15 - 0.6 * t)
        e = c + at(m * 120, 10, 292)
        w.part = "eye"
        ball(w, e, (X, Y, Z), (52, 52, 52), 32, (30, 24, 30), LEG)
        w.plate(hold(e + Z * 66, 480, 1130), Z, X, (36, 24, 36), W.BLUE)


def floor(w):
    for q, d in enumerate(W.fibonacci(2200)):
        if d @ Y > -0.76 + 0.03 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1104 + 14 * math.sin(7 * (d @ X) + 4 * (d @ Z))), -d, W.unit(np.cross(d, X)), (62, 26, 62), W.BLUE if q % 7 == 0 else FLOOR)
    for q in range(15):                                                    # tall thin sponges, like vases
        a = q * W.GOLDEN; r = 0.10 + 0.50 * ((q * 0.7549) % 1)
        d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r); g = W.unit(-d + Y * 0.8); s_ = W.unit(np.cross(g, X)); u = np.cross(g, s_)
        for j in range(4 + q % 4):
            R = 30 + 9 * j
            for i in range(6):
                b_ = i / 6 * math.tau; o = s_ * math.cos(b_) + u * math.sin(b_)
                w.part = "sponge"
                w.plate(hold(d * 1075 + g * 36 * j + o * R, 560, 1130), o, g, (math.tau * R / 6 * 0.85, 21, 34), W.BLUE if j == 3 + q % 4 else FLOOR)


def build(w):
    legs(w)
    shell(w)
    floor(w)
    B.first(w, "eye", "horn", "claw", "knee", "leg", "arm", "shell", "thorn", "floor", "sponge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, 560, 1060).tolist(), "target": at(0, 720, 200).tolist(), "fov": 104},
    "between": {"pos": at(820, -240, 700).tolist(), "target": at(0, 60, 0).tolist(), "fov": 114},
    "under": {"pos": at(-420, -640, 700).tolist(), "target": at(0, 200, 0).tolist(), "fov": 116},
}
FLORA = [
    {"species": "SeaPen", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SpiderCrab", "Mass"), ("Brittlestar", "Charge"), ("Isopod", "Time"), ("Octopus", "Space"))]
HIVES = []

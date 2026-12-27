"""A woodlouse most of the way to being a ball, with the core shut up inside it and fourteen legs folded in.

It is not an insect. It is nearer to a lobster, and has to keep its gills damp.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "woodlouse"
SEED = 1051
NAME = "Go Away I Am a Ball"
DESCRIPTION = "Turn over a stone and there is one of these, and before you have looked at it properly it is round. Eleven plates slide over each other, the head tucks in, the legs fold away, and there is nothing left to get hold of. This one has the core inside and has not quite shut. Fly in at the gap past its face, among the legs, and round under the plates."
PARTS = {"nucleus": "Accordion", "membrane": "Wicker", "cytoplasm": ("Foragers", "clumps"), "sky": "Somewhereelse"}
ORIGIN = {
    "maker": "a living woodlouse under a living log",
    "today": "a creature that is struck loses what was struck",
    "needs": "a ball: a creature that closes up when something big comes near, shows only its hard side, and rolls",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PLATE, LEG, LOG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


AX = W.unit(at(0.10, 0.0, 1.0) * 0 + at(0.16, 0.06, 1.0))
E1 = W.unit(X - AX * (X @ AX))
E2 = np.cross(AX, E1)


def arc(a, r, z=0.0):
    return (E1 * math.cos(a) + E2 * math.sin(a)) * r + AX * z


def shell(w):
    """Eleven plates from the head over the back to the tail, each one tucked under the next."""
    n = 11
    a0, a1 = math.radians(196), math.radians(-108)                         # head low at the left, tail low at the right
    for i in range(n):
        t = i / (n - 1)
        big = math.sin(math.pi * (0.16 + 0.70 * t)) ** 0.5
        half = 1.13 * big                                                  # how far round the side it comes
        for row in range(4):                                               # front to back, each plate rising to its hind edge
            a = a0 + (a1 - a0) * (i + (row + 0.5) / 4 * 0.98) / n
            R = 830 + 11 * row + 26 * big
            k = max(7, int(2 * half * R * 0.92 / 78))
            for q in range(k):
                u = -half + 2 * half * (q + 0.5) / k
                rr = R * math.cos(u * 0.92)
                z = R * math.sin(u * 0.92)
                p = arc(a, rr, z)
                if not 520 < np.linalg.norm(p) < 1130:
                    continue
                d = W.unit(p)
                g = W.unit(arc(a - 0.02, rr, z) - p)
                edge = row == 3
                w.part = "edge" if edge else "plate"
                w.plate(p, W.unit(d - g * 0.10), g, (2 * half * R * 0.92 / k * 0.88, 44 if edge else 8, abs(a1 - a0) / n / 4 * max(300, rr) * 0.84), W.BLUE if edge and q % 2 else LOG if edge else W.BLUE if (q * 5 + i * 3 + row) % 19 == 0 else PLATE)
        if 1 <= i <= 7:                                                    # legs, a pair to a plate, folded in at the core
            a = a0 + (a1 - a0) * (i + 0.45) / n
            for m in (-1, 1):
                P = [arc(a, 690, m * 330), arc(a - 0.05, 600, m * 420), arc(a + 0.02, 520, m * 330), arc(a + 0.12, 478, m * 170)]
                w.part = "leg"
                w.rod(W.resample(np.array([hold(p, 470, 900) for p in B.bezier(P, 24)]), 42), 62, 54, 37, LEG, normal=arc(a, 1.0), taper=lambda t: 1.25 - 0.7 * t)
    # its face, looking out of the gap
    a = a0 + 0.24
    h = arc(a, 740)
    g = W.unit(arc(a + 0.03, 740) - h)
    o = W.unit(h)
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (240, 110, 96), 130, (50, 22, 50), lambda q, d: W.BLUE if q % 11 == 0 else PLATE)
    for m in (-1, 1):
        w.part = "eye"
        e = h + s_ * m * 190 + g * 52 + o * 40
        ball(w, e, (s_, o, g), (50, 50, 50), 26, (29, 22, 29), lambda q, d: LOG)
        F = [h + s_ * m * 96 + g * 96, h + s_ * m * 200 + g * 230 + o * 40, h + s_ * m * 330 + g * 250 + o * 130, h + s_ * m * 370 + g * 380 + o * 150]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 490, 1130) for p in B.bezier(F, 30)]), 42), 42, 46, 37, LEG, normal=o, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "mouth"
        w.rod([h + s_ * m * (20 + 26 * j) + g * 108 - o * 30 for j in range(3)], 40, 30, 24, LEG, normal=g)
        T = arc(a1 - 0.06, 850, m * 90)                                    # two short tails
        v = W.unit(arc(a1 - 0.3, 860, m * 150) - T)
        w.part = "tail"
        w.rod([hold(T + v * L, 520, 1130) for L in (30, 72, 114, 150)], 48, 32, 38, LEG, normal=W.unit(T), taper=lambda t: 1.2 - 0.6 * t)


def log(w):
    """The damp side of a log, just below: rings of bark, and toadstools."""
    for i in range(7):
        x = -780 + 260 * i
        c = at(x, -950 + 0.00034 * x * x, 260)
        for m in range(13):
            a = -0.2 + 3.55 * m / 12
            p = c + at(0, math.sin(a) * 92 - 30, math.cos(a) * 260)
            if 930 < np.linalg.norm(p) < 1060:
                w.part = "bark"
                w.plate(p, W.unit(at(0, math.sin(a), math.cos(a) * 0.4)), X, (58, 16, 200), LOG if (i + m) % 5 else W.BLUE)


def build(w):
    shell(w)
    log(w)
    B.first(w, "eye", "mouth", "feeler", "head", "leg", "tail", "edge", "plate", "bark")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-640, -640, 720).tolist(), "target": at(-420, -180, 60).tolist(), "fov": 104},
    "inside": {"pos": at(-60, -560, 330).tolist(), "target": at(40, 300, -60).tolist(), "fov": 116},
    "back": {"pos": at(560, 900, 420).tolist(), "target": at(0, 160, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Morel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PixieCup", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silverfish", "Time"), ("Centipede", "Charge"), ("Beetle", "Mass"), ("Harvestman", "Space"))]
HIVES = []

"""A ring of swifts asleep on the wing, two miles up, over a town.

They only come down for one thing.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "swifts"
SEED = 1350
NAME = "It Hasn't Sat Down Since August"
DESCRIPTION = "It left the nest one morning by falling out of it, and it hasn't touched anything since. That was two years ago. It eats up there, and drinks the rain, and it gets its feathers for the nest up there as well, out of the wind. At night they all go up together, screaming, round and round, until they are too high to hear, and then they stop flapping, and they go to sleep. One half at a time. They drift. In the morning they are somewhere else. If one of them did land on the ground it couldn't get up again, because its legs are too short, and it has never needed to find that out."
SUBJECT = "A flock of common swifts sleeping on the wing at night, high over a town."
PARTS = {"nucleus": "Hummingtop", "membrane": "CityLights", "cytoplasm": ("Feather", "streams"), "sky": "Nothingtoday"}
ORIGIN = {
    "maker": "living swifts, going up at dusk",
    "today": "a creature that never lands, and sleeps in turns with itself",
    "needs": "a height that you only get to by going round and round",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROOF, LAMP, SWIFT = W.TEAMS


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


def swift(w, c, f, u, k, bank):
    """An anchor: two long curved wings and hardly anything in the middle."""
    s = np.cross(u, f); s, u = s * math.cos(bank) + u * math.sin(bank), u * math.cos(bank) - s * math.sin(bank)
    for i in range(11):                                                    # body
        x = 96 - 23 * i; r = [18, 32, 41, 46, 47, 45, 40, 33, 26, 19, 13][i]; n = max(6, int(math.tau * r * k / 27))
        for q in range(n):
            t = q / n * math.tau; o = u * math.cos(t) * 0.8 + s * math.sin(t); w.part = "bird"
            w.plate(c + (f * x + o * r) * k, W.unit(o), f, (math.tau * r * k / n * 0.86, 15, 21 * k), LAMP if i == 1 and o @ u < 0 else W.BLUE if i == 5 else SWIFT)
    for m in (-1, 1):
        for row in range(3):                                               # each wing is one long curve, three feathers deep
            Q = [c + (f * (44 - 26 * row - 0.00155 * y * y * (1 + 0.13 * row)) + s * m * y + u * (0.00035 * y * y)) * k for y in np.arange(46, [322, 262, 186][row], 25)]; w.part = "wing"
            w.rod(Q, 25 * k, 14, 25 * k, lambda i, *_, row=row: W.BLUE if row == 1 and i % 3 == 2 else SWIFT, normal=u, taper=lambda t: 1.1 - 0.55 * t)
        w.part = "tail"; w.rod([c + (f * (-150 - 24 * i) + s * m * (9 + 9 * i)) * k for i in range(4)], 18 * k, 14, 23 * k, SWIFT, normal=u)
        w.part = "eye"; w.plate(c + (f * 74 + s * m * 34 + u * 12) * k, s * m, f, (17, 17, 19), LAMP)


def flock(w):
    for q in range(13):                                                    # going up in a spiral, the top ones asleep already
        a = -1.9 + q * 0.50; r = 740 - 58 * (q % 3); o = at(math.cos(a), math.sin(a), 0); g = at(-math.sin(a), math.cos(a), 0)
        swift(w, o * r + Z * (330 - 50 * q), W.unit(g - o * 0.10 + Z * 0.08), W.unit(Z - o * 0.25), 1.06 if q % 3 else 1.18, 0.30 * math.sin(1.9 * q))


def town(w):
    """A very long way down: roofs, and lamps along the streets."""
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, y = 108 * i, 108 * j; z = -math.sqrt(max(0, 1040 ** 2 - x * x - y * y)); r = math.hypot(x, y); h = (i * 7 + j * 11) % 5
            if r > 880 or r < 60:
                continue
            if i % 3 == 0 or j % 4 == 0:                                   # a street
                w.part = "lamp"; w.plate(hold(at(x, y, z + 26), 474, 1120), Z, X, (22, 22, 22), LAMP if (i + j) % 2 else W.BLUE); continue
            for m in (-1, 1):
                w.part = "roof"; p = at(x + 24 * m, y, z + 40 + 11 * h)
                w.plate(hold(p, 474, 1120), W.unit(at(0.75 * m, 0, 1)), Y, (56, 17, 82), W.BLUE if h == 2 else ROOF)
            for k_ in range(2):
                w.part = "wall"; w.plate(hold(at(x + 48 * (k_ * 2 - 1), y, z + 6 * h), 474, 1125), X, Y, (30 + 4 * h, 32, 78), W.BLUE if h % 2 else LAMP)
    for h in range(9):                                                     # and the church where they'll nest
        r = [54, 54, 54, 54, 46, 36, 26, 16, 8][h]
        for q in range(8 if h < 6 else 4):
            n = 8 if h < 6 else 4; t = q / n * math.tau; o = at(math.cos(t), math.sin(t), 0); w.part = "church"
            w.plate(hold(at(-430, -330, -850 + 34 * h) + o * r, 474, 1125), o, Z, (math.tau * r / n * 0.85, 15, 31), LAMP if h == 3 else W.BLUE if h == 4 else ROOF)


def build(w):
    flock(w)
    town(w)
    B.first(w, "eye", "wing", "tail", "bird", "church", "lamp", "roof", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "near": {"pos": at(120, -900, 700).tolist(), "target": at(60, -700, 300).tolist(), "fov": 84},
    "line": {"pos": at(960, 200, 620).tolist(), "target": at(560, 560, 0).tolist(), "fov": 92},
    "above": {"pos": at(-300, 300, 1090).tolist(), "target": at(-200, -100, -700).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Mayfly", "Time"), ("Moth", "Charge"), ("Hobby", "Space"))]
HIVES = []

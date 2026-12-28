"""A crowd of harvestmen hanging up together over the core, all holding on to one another by the knees.

They are not spiders. They would like that written down somewhere.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "harvestman"
SEED = 1229
NAME = "If You Come In They All Bounce"
DESCRIPTION = "In the day they hang up together in the dark corner under the bank, two or three hundred of them, with their legs hooked through each other's legs until nobody could say whose is whose. If anything touches one of them, that one starts to bounce, and then the next one does, and in a moment the whole crowd is going up and down like one large animal that nobody would care to eat. Come up through the feet into the middle, round the core, and out through a gap in the knees. You will set them off."
PARTS = {"nucleus": "Oneatatime", "membrane": "Bazaar", "cytoplasm": ("Nonet", "even"), "sky": "Scarecrows"}
ORIGIN = {
    "maker": "a crowd of living harvestmen under a bank",
    "today": "a creature looks after itself",
    "needs": "a crowd that turns into one big animal when it is touched",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
KNEE, BANK, BODY = W.TEAMS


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


def one(w, c, f, k, big):
    """A bead with eight hairs, held by the knees."""
    o = W.unit(c); f = W.unit(f - o * (f @ o)); s = np.cross(o, f); part = "big" if big else "bead"
    w.part = part
    rad = (74 * k, 62 * k, 96 * k)
    ball(w, c, (s, o, f), rad, max(16, int(46 * k)), (32 * min(1.4, k), 24, 32 * min(1.4, k)), lambda q, d: W.BLUE if abs(d[0]) < 0.16 else BODY, keep=lambda d: 470 < np.linalg.norm(c) < 1120)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c - o * 74 * k + f * 40 * k + s * m * 22 * k, 470, 1130), o, f, (24 * k, 24, 24 * k), W.BLUE)
        for q in range(4):
            a = math.radians(66 - 42 * q); g = f * math.sin(a) + s * m * math.cos(a); L = (1.0, 1.35, 1.1, 1.25)[q] * k
            pts = [c + g * 70 * k, c + g * 230 * L + o * 120 * k, c + g * 330 * L + o * 30 * k, c + g * 400 * L - o * 170 * k, c + g * 470 * L - o * 250 * k]
            Q = curve(pts, 470, 1108, 36 if not big else 32); w.part = "big leg" if big else "leg"
            w.rod(Q, 24 if not big else 32, 22 if not big else 28, 33 if not big else 29, lambda j, *_: BODY if j < 2 else W.BLUE if j == len(Q) // 2 - 1 else KNEE)


def bank(w):
    """The underside of the bank that they are hanging from, and roots."""
    for q, d in enumerate(W.fibonacci(2400)):
        a = math.atan2(d @ X, d @ Z)
        if d @ Y < 0.52 + 0.10 * math.sin(3 * a) + 0.22 * max(0, d @ Z):
            continue
        k = math.sin(7 * (d @ X)) * math.cos(6 * (d @ Z) + 1); w.part = "bank"
        w.plate(d * (1112 + 14 * k), -d, W.unit(np.cross(d, X)), (60, 13, 60), W.BLUE if abs(k) < 0.05 else BANK)
    for q in range(15):
        a = q * W.GOLDEN; h = 0.30 + 0.3 * ((q * 0.7549) % 1); b = at(math.sin(a) * h, 1, math.cos(a) * h) * 1000
        Q = curve([hold(b, 600, 1085), b * 0.86 + at(60 * math.sin(3 * q), -60, 60 * math.cos(2 * q)), b * 0.74 + at(130 * math.sin(a), -130, 130 * math.cos(a))], 560, 1090, 36); w.part = "root"
        w.rod(Q, 34, 30, 32, lambda j, *_: W.BLUE if j % 5 == 4 else BANK, taper=lambda t: 1.1 - 0.7 * t)


def below(w):
    for q, d in enumerate(W.fibonacci(2400)):
        if d @ Y > -0.84 + 0.04 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1106 + 9 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (60, 13, 60), W.BLUE if q % 6 == 0 else BANK)


def build(w):
    one(w, at(250, 660, 350), at(0.7, -0.2, 0.3), 1.12, True)
    n = 0
    for q, d in enumerate(W.fibonacci(50)):
        y, z = d @ Y, d @ Z
        if y < -0.30 or (z > 0.50 and y < 0.72) or np.linalg.norm(d * 800 - at(250, 660, 350)) < 300:
            continue
        r = 760 + 90 * math.sin(2.4 * q)
        one(w, d * r, np.array([math.sin(q * 2.4), 0.3, math.cos(q * 2.4)]), 0.82 + 0.10 * math.sin(1.7 * q), False); n += 1
    bank(w)
    below(w)
    B.first(w, "eye", "big", "bead", "big leg", "leg", "root", "bank", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "big": {"pos": at(-120, 420, 1080).tolist(), "target": at(200, 560, 320).tolist(), "fov": 92},
    "inside": {"pos": at(60, -620, 420).tolist(), "target": at(-120, 500, -60).tolist(), "fov": 116},
    "side": {"pos": at(980, -260, 520).tolist(), "target": at(0, 260, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Harvestman", "Mass"), ("Moth", "Charge"), ("Beetle", "Time"), ("Mouse", "Space"))]
HIVES = []

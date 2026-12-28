"""A puffin with the core in its bill. It carried it all the way home, and now somebody has asked it a question.

It can hold ten fish crosswise and still catch another. This is not a fish.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "puffin"
SEED = 509
NAME = "Mouth Full"
DESCRIPTION = "A puffin is standing at the door of its burrow with the core in its bill, so it cannot tell you about it. Fly in at the hinge of the bill, right round the core between the two halves, out over the painted ridge, and down the grass to the other doors."
PARTS = {"nucleus": "Pelicanpost", "membrane": "Fishofthedayagain", "cytoplasm": ("Goodcatch", "even"), "sky": "Lighthouses"}
ORIGIN = {
    "maker": "a living puffin, on its way home",
    "today": "a creature that finds something eats it there and then",
    "needs": "a carrier: a creature that takes what it finds back to a burrow in its bill, that can be made to drop it, and that will not drop it for a small reason",
}
Y = W.unit(np.array([0.10, 0.99, 0.02]))
Z = W.unit(np.array([0.55, 0.0, 0.83]) - Y * (np.array([0.55, 0.0, 0.83]) @ Y))
X = np.cross(Y, Z)
COAT, BILL, TURF = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def polar(a, r, z=0.0):
    return X * math.cos(a) * r + Y * math.sin(a) * r + Z * z


def half(w, way, a0, a1, h0, inner):
    """One half of the bill, `way` 1 over the core and -1 under it: two tall sides that meet in a ridge."""
    rows = int((a1 - a0) * 560 / 40)
    for i in range(rows):
        t = (i + 0.5) / rows
        a = way * (a0 + (a1 - a0) * t)
        h = h0 * (1 - t) ** 1.05 + 38
        th = 128 * (1 - t) ** 0.6 + 26
        g = polar(a, 1) @ np.eye(3)
        along = W.unit(polar(a + way * 0.01, 1) - polar(a, 1))
        band = 0 if t < 0.17 else 1 if t < 0.23 else 2 if t < 0.30 else 3
        team = (COAT, W.BLUE, BILL, BILL)[band]
        if band == 3 and i % 6 == 0:                                         # the grooves, one for each year
            team = W.BLUE
        m = max(1, int(round(h / 44)))
        for side in (-1, 1):
            for q in range(m):
                e = (q + 0.5) / m
                r = inner + h * e
                z = side * th * (1 - 0.62 * e ** 2)
                w.part = "bill"
                w.plate(polar(a, r, z), W.unit(Z * side + g * 0.8 * e), along, (h / m * 0.90, 17, (a1 - a0) * r / rows * 0.90), team)
        w.part = "ridge"
        w.plate(polar(a, inner + h + 16), g, along, (max(26, th * 0.62), 20, (a1 - a0) * (inner + h) / rows * 0.92), W.BLUE if team == W.BLUE else team if band == 0 else BILL)
        w.part = "edge"
        w.plate(polar(a, inner - 6), -g, along, (th * 1.5, 13, (a1 - a0) * inner / rows * 0.9), W.BLUE if i % 2 else BILL)


def bird(w):
    half(w, 1, 0.60, 3.10, 350, 486)
    half(w, -1, 0.02, 2.98, 205, 486)
    c = at(700, 410, 0)
    look = -X
    for m in (-1, 1):
        o = W.unit(Z * m * 0.95 - X * 0.12 + Y * 0.10)
        e = c + o * 238 + Y * 50 - X * 20
        w.part = "eye"
        w.plate(e + o * 34, o, Y, (44, 14, 44), COAT)
        w.ring(e + o * 24, o, 52, 30, 17, 11, BILL, face="axis")
        for i in range(3):                                                  # the painted triangle, point up
            for q in range(3 - i):
                w.plate(e + o * 14 + Y * (84 + 28 * i) + X * (q - (2 - i) / 2) * 32, o, Y, (27, 14, 25), W.BLUE)
        for j in range(5):                                                  # and the line running back from it
            w.plate(e + o * (10 - 7 * j) + X * (66 + 34 * j) - Y * (8 + 9 * j), W.unit(o + X * 0.16 * j), X, (13, 14, 30), COAT)
        w.part = "rosette"
        r = at(455, 260, m * 176)
        for i, rr in enumerate((16, 40)):
            w.ring(r, W.unit(Z * m - X * 0.3), rr, 20, 16, (5, 11)[i], BILL, face="axis")
    for i, d in enumerate(W.fibonacci(520)):
        p = c + X * (d @ X) * 292 + Y * (d @ Y) * 286 + Z * (d @ Z) * 236
        if np.linalg.norm(p) < 500 or (d @ X < -0.72):
            continue
        cap = d @ Y > 0.50 - 0.15 * (d @ X) or (abs(d @ Z) < 0.30 and d @ X > -0.1)
        g = W.unit(X + Y * 0.2 - d * ((X + Y * 0.2) @ d))
        w.part = "cap" if cap else "cheek"
        w.plate(p, W.unit(d - g * 0.2), g, (38, 14, 54), COAT if cap else TURF)
    trunk = B.Body(B.path(B.bezier([at(800, 330, 0), at(960, 100, 0), at(930, -260, 0), at(770, -560, 0)], 50)), [(0, 190), (0.35, 220), (0.7, 214), (1, 120)], [(0, 170), (0.35, 196), (0.7, 200), (1, 110)], back=X)
    w.part = "coat"
    B.tufts(w, trunk, 20, 40, lambda s, f, i, q: TURF if math.cos(f) < -0.10 and s > 0.16 else COAT, along=1, out=0.10, long=1.5, thick=15, seed=2)
    for m in (-1, 1):                                                       # wings, shut
        w.part = "wing"
        for lay in range(3):
            for j in range(5):
                P = []
                for t in np.linspace(0, 1, 7):
                    s = 0.20 + 0.17 * lay + 0.40 * t
                    P.append(hold(trunk.at(min(1, s), m * (1.30 - 0.22 * j + 0.3 * t), 26 + 12 * (2 - lay)), 500, 1150))
                w.rod(P, 34, 12, np.linalg.norm(P[1] - P[0]) * 0.95, W.BLUE if lay == 2 and j == 2 else COAT, normal=lambda p, m=m: W.unit(p - at(840, -150, 0)), taper=lambda u: 1.05 - 0.35 * u)
        w.part = "leg"
        k = at(720, -700, m * 110)
        w.rod([k + Y * e for e in (90, 52, 14)], 34, 34, 34, BILL, normal=Z)
        for j in range(3):                                                  # webbed feet
            b = (j - 1) * 0.44
            d = W.unit(-X * math.cos(b) + Z * math.sin(b) - Y * 0.10)
            w.part = "foot"
            w.rod([hold(k - Y * 14 + d * e, 500, 1130) for e in (8, 50, 92, 134)], 40, 14, 38, BILL, normal=Y, taper=lambda u: 0.7 + 0.35 * u)
    w.sow(at(700, 800, 0), Y, W.LEDGE)


def turf(w):
    """The cliff top: tussocks, all combed one way by the wind, and everybody's front doors."""
    rm = D.Room(w)
    doors = [W.unit(-Y * 0.9 + X * a + Z * b) for a, b in ((-0.10, 0.55), (-0.75, 0.10), (-0.35, -0.55), (0.62, 0.62), (0.45, -0.62), (-0.95, 0.75))]
    wind = W.unit(-X * 0.8 + Z * 0.5)
    for d in doors:
        c = d * 1096
        for i, (r, z) in enumerate(((58, 0), (84, -22))):
            w.part = "door"
            w.ring(c + d * z, -d, r, 34, 18, (10, 14)[i], (W.BLUE, TURF)[i], face="axis")
    n = 0
    for i, d in enumerate(W.fibonacci(2900)):
        if d @ Y > -0.40 + 0.07 * math.sin(3 * math.atan2(d @ X, d @ Z)):
            continue
        if any(d @ q > math.cos(0.105) for q in doors):
            continue
        p = d * (1118 - 16 * math.sin(9 * d @ X) - 12 * math.cos(8 * d @ Z))
        if not rm.free(p - d * 30, 30, 3):
            continue
        g = W.unit(wind - d * (wind @ d))
        s_ = np.cross(d, g)
        w.part = "grass"
        lean = 0.55 + 0.25 * math.sin(6 * d @ X + 4 * d @ Z)
        q = W.unit(-d + g * lean + s_ * 0.25 * math.sin(i))
        L = 74 + 26 * math.sin(i * 1.7)
        w.rod([p + q * L * t + g * 22 * t * t for t in (0.02, 0.5, 1)], 27, 12, L * 0.47, W.BLUE if i % 9 == 0 else TURF, normal=W.unit(np.cross(q, s_)), taper=lambda u: 1.15 - 0.65 * u)
        if n % 70 == 0:
            w.sow(p - d * 110, -d, W.CLIMB)
        n += 1


def build(w):
    bird(w)
    turf(w)
    B.first(w, "eye", "rosette", "ridge", "bill", "edge", "leg", "foot", "cheek", "cap", "wing", "coat")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 60, 1150).tolist(), "target": at(60, 30, 0).tolist(), "fov": 108},
    "face": {"pos": at(130, 520, 960).tolist(), "target": at(400, 330, 0).tolist(), "fov": 92},
    "bill": {"pos": at(-900, 560, 420).tolist(), "target": at(80, 60, 0).tolist(), "fov": 100},
    "doors": {"pos": at(-520, -420, 900).tolist(), "target": at(160, -420, -60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "MossCampion", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "MapLichen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Iris", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Puffin", "Mass"), ("Skua", "Time"), ("Minnow", "Space"), ("Gull", "Charge"))]
HIVES = []

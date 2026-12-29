"""It worked when I put it in the car.
"""
import math

import numpy as np

import land
import world as W

KEY = "fiveforthelot"
SEED = 2441
NAME = "Five for the Lot"
DESCRIPTION = "Cars are parked in rings right round the core with their boots open, and everything that was in the loft is out on tables behind them. There are lamps and clocks and a rocking horse, a pile of chairs, boxes of books nobody has read, and three of the same bread machine. Great bunches of balloons are tied up here and there so you can find your way back. Everybody is walking round slowly with their hands behind them. Go down an aisle, and do not look interested."
ORIGIN = {
    "maker": "people who had a look in the loft",
    "today": "things here are grown or eaten, and nothing has ever been kept in case it came in useful",
    "needs": "a field, a car boot, and small change",
}
G0 = 456.0
H = W.frame([0.20, 0.78, 0.60], [0.94, -0.30, 0.08])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
RINGS = ((0.78, 9), (0.16, 13), (-0.46, 11), (-1.05, 6))         # how far up, and how many cars


def spot(b, q):
    """(up, on round the ring, up the field)"""
    d = Y * math.sin(b) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(b)
    f = Z * math.cos(q) - X * math.sin(q)
    return d, f, W.unit(np.cross(f, d)) * (1 if np.cross(f, d) @ Y > 0 else -1)


def field(w):
    w.part = "field"
    m = 34
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(5, round(math.tau * r / 52))
        aisle = any(-0.36 < lat - b < -0.20 for b, _ in RINGS)
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d, f, v = spot(lat, q)
            w.plate(d * (G0 - 14), d, f, (math.pi * G0 / m * 0.94, 9, math.tau * r / n * 0.94), A if aisle and i % 3 else W.BLUE)
            if (3 * i + 5 * j) % 14 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def car(w, d, back, hue, K):
    """Nose up the field, boot open."""
    w.part = "car"
    v = -back
    s = np.cross(v, d)
    c = d * (G0 - 6)
    P = lambda a, b, h: c + (s * a + v * b + d * h) * K
    for z in (-1, 1):
        w.plate(P(z * 27, 0, 23), s * z, v, (24 * K, 6 * K, 118 * K), hue)
        w.plate(P(z * 22, 2, 45), W.unit(s * z + d * 0.35), v, (21 * K, 5 * K, 56 * K), W.BLUE)
        for y in (-37, 37):
            for i in range(6):
                a = math.tau * i / 6
                g = v * math.cos(a) + d * math.sin(a)
                w.plate(P(z * 38, y, 12) + g * 10 * K, g, np.cross(s, g), (9 * K, 6 * K, 9 * K), W.BLUE)
    w.plate(P(0, 60, 23), v, s, (24 * K, 6 * K, 48 * K), hue)
    w.plate(P(0, 44, 36), d, s, (31 * K, 5 * K, 48 * K), hue)
    w.plate(P(0, 2, 57), d, v, (38 * K, 6 * K, 46 * K), hue)
    w.plate(P(0, 27, 47), W.unit(v + d * 0.9), s, (24 * K, 5 * K, 42 * K), W.BLUE)
    w.plate(P(0, -44, 13), d, s, (28 * K, 5 * K, 48 * K), W.BLUE)
    w.plate(P(0, -40, 72), W.unit(-v * 0.8 + d * 0.45), s, (46 * K, 6 * K, 50 * K), hue)       # the lid


def thing(w, kind, c, u, f, hue, other):
    s = np.cross(u, f)
    P = lambda a, b, h: c + s * a + f * b + u * h
    if kind == 0:                                                # a lamp
        w.plate(P(0, 0, 4), u, f, (26, 7, 26), hue)
        w.plate(P(0, 0, 30), f, u, (7, 7, 46), hue)
        for i in range(6):
            a = math.tau * i / 6
            g = s * math.cos(a) + f * math.sin(a)
            w.plate(P(0, 0, 62) + g * 19, W.unit(g + u * 0.45), np.cross(u, g), (27, 5, 19), other)
    elif kind == 1:                                              # a clock
        w.plate(P(0, 0, 28), f, u, (44, 20, 54), hue)
        w.plate(P(0, 12, 36), f, u, (29, 6, 29), W.BLUE)
        w.plate(P(0, 17, 41), f, u, (5, 5, 14), other)
        w.plate(P(5, 17, 34), f, s, (5, 5, 12), other)
    elif kind == 2:                                              # books
        for i in range(5):
            w.plate(P(3 * math.sin(2 * i), 0, 6 + 11 * i), u, W.unit(f + s * 0.3 * math.sin(3 * i)), (36 - 2 * i, 9, 48 - 3 * i), (hue, W.BLUE, other)[i % 3])
    elif kind == 3:                                              # a bread machine
        w.plate(P(0, 0, 20), f, u, (46, 36, 38), hue)
        w.plate(P(0, 0, 43), u, f, (40, 7, 30), W.BLUE)
        w.plate(P(12, 20, 28), f, u, (12, 5, 12), other)
    else:                                                        # a vase
        for j, r in enumerate((10, 17, 19, 11, 14)):
            for i in range(6):
                a = math.tau * i / 6
                g = s * math.cos(a) + f * math.sin(a)
                w.plate(P(0, 0, 8 + 13 * j) + g * r, g, np.cross(u, g), (12, 5, math.tau * r / 6 * 0.9), hue if j % 2 else other)


def rows(w):
    rng = np.random.default_rng(SEED)
    count = 0
    for k, (b, n) in enumerate(RINGS):
        for i in range(n):
            q = math.tau * (i + 0.31 * k) / n
            d, f, v = spot(b, q)
            hue = W.TEAMS[(i + k) % 3]
            other = W.TEAMS[(i + k + 1) % 3]
            car(w, d, -v, hue, 1.18)
            e, g, v2 = spot(b - 0.235, q)
            w.part = "table"
            c = e * (G0 - 8)
            w.plate(c + e * 44, e, g, (48, 8, 150), W.BLUE)
            for z in (-1, 1):
                w.plate(c + e * 20 + g * z * 62, g, e, (36, 8, 40), W.BLUE)
            w.part = "thing"
            for j in range(3):
                kind = 3 if (k, i) == (1, 4) else int(rng.integers(0, 5))
                thing(w, kind, c + e * 49 + g * (j - 1) * 52, e, -v2, W.TEAMS[(i + j) % 3] if kind != 3 else C, W.TEAMS[(i + j + 1) % 3] if kind != 3 else A)
            count += 1
            w.part = "people"
            if i % 2 == 0:                                       # selling
                p = spot(b - 0.165, q + 0.09 / math.cos(b))[0]
                person(w, p * (G0 - 8), p, -v, other, hue, (0.4, 1.2), 1.05)
            p, g2, v3 = spot(b - 0.345, q + 0.5 * math.tau / n * (i % 2))
            person(w, p * (G0 - 8), p, W.unit(v3 + g2 * rng.uniform(-0.8, 0.8)), hue, W.BLUE, (-0.7, -0.7), 1.1)


def big_things(w):
    """What would not go on a table."""
    w.part = "horse"
    d, f, v = spot(1.42, 0.4)
    c = d * (G0 - 6)
    K = 1.7
    P = lambda a, b, h: c + (v * a + f * b + d * h) * K
    for z in (-1, 1):
        for i in range(9):                                       # rockers
            a = (i - 4) / 4 * 0.85
            w.plate(P(z * 20, 92 * math.sin(a), 96 - 92 * math.cos(a)), d * math.cos(a) - f * math.sin(a), f * math.cos(a) + d * math.sin(a), (9 * K, 8 * K, 19 * K), A)
        for y in (-1, 1):
            w.plate(P(z * 17, y * 36, 38), v, W.unit(d - f * y * 0.35), (12 * K, 12 * K, 60 * K), C)
        w.plate(P(z * 13, 0, 78), v * z, f, (34 * K, 8 * K, 84 * K), C)
    w.plate(P(0, 0, 98), d, f, (26 * K, 9 * K, 84 * K), B)
    w.plate(P(0, 52, 112), W.unit(f - d * 0.6), W.unit(d + f * 0.6), (22 * K, 24 * K, 58 * K), C)
    w.plate(P(0, 87, 147), W.unit(d + f * 0.45), W.unit(f - d * 0.45), (22 * K, 20 * K, 54 * K), C)
    for z in (-1, 1):
        w.plate(P(z * 7, 66, 166), f, W.unit(d - f * 0.2), (8 * K, 6 * K, 17 * K), C)
    for i in range(4):
        w.plate(P(0, 38 + 9 * i, 114 + 14 * i), v, W.unit(d + f * 0.6), (18 * K, 6 * K, 16 * K), B)
    for i in range(3):
        w.plate(P(0, -52 - 6 * i, 86 - 20 * i), f, d, (12 * K, 9 * K, 19 * K), B)
    w.part = "chairs"                                            # and every chair there was
    for t in range(3):
        d, f, v = spot(-1.42 + 0.02 * t, 2.1 * t)
        c = d * (G0 - 6) + f * 74
        for j in range(6):
            a = 0.5 * j + t
            s = f * math.cos(a) + v * math.sin(a)
            g = np.cross(d, s)
            h = 46 * j
            hue = W.TEAMS[(j + t) % 3]
            for x in (-1, 1):
                for y in (-1, 1):
                    w.plate(c + s * x * 25 + g * y * 25 + d * (h + 19), s, d, (7, 7, 34), hue)
            w.plate(c + d * (h + 40), d, s, (58, 7, 58), hue)
            w.plate(c + g * 27 + d * (h + 68), g, s, (26, 7, 54), hue) if j == 5 else None


def balloons(w):
    spots = [(0.47, 0.5), (0.47, 3.4), (-0.15, 1.9), (-0.15, 4.9), (-0.78, 0.2), (-0.78, 3.1)]
    for k, (b, q) in enumerate(spots):
        d, f, v = spot(b, q)
        w.part = "string"
        knot = d * (G0 + 250)
        w.plate(d * (G0 + 118), f, d, (6, 6, 250), W.BLUE)
        top = d * (G0 + 400)
        pts = [np.zeros(3)] + [f * math.cos(math.tau * i / 6) * 86 + v * math.sin(math.tau * i / 6) * 86 + d * (-14 if i % 2 else 26) for i in range(6)] + [d * 92]
        for i, o in enumerate(pts):
            c = top + o
            w.part = "string"
            u = W.unit(c - knot)
            L = np.linalg.norm(c - knot) - 46
            w.plate(knot + u * L / 2, W.tangent_pair(u)[0], u, (4, 4, L * 0.92), W.BLUE)
            w.part = "balloon"
            hue = W.TEAMS[(i + k) % 3]
            s, g = W.tangent_pair(u)
            for j in range(6):
                a = math.pi * (j + 0.5) / 6
                r = 41 * math.sin(a)
                m = max(4, round(math.tau * r / 24))
                for n in range(m):
                    t = math.tau * (n + 0.5 * (j % 2)) / m
                    e = s * math.cos(t) + g * math.sin(t)
                    w.plate(c - u * 47 * math.cos(a) + e * r, W.unit(e * math.sin(a) - u * math.cos(a)), np.cross(u, e), (22, 6, math.tau * r / m * 0.92), hue)


def build(w):
    rows(w)
    big_things(w)
    balloons(w)
    field(w)
    land.first(w, "horse", "thing", "people", "chairs", "balloon", "car", "table", "string", "field")


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




def on(b, q, h, b2, q2, h2, fov=90):
    p, e = spot(b, q)[0], spot(b2, q2)[0]
    return look(p * (G0 + h), e * (G0 + h2), fov, p)


SHOTS = {
    "whole": look(Y * 640 + X * 760, np.zeros(3), 94, Y),
    "aisle": on(-0.02, 1.0, 215, -0.06, 1.75, 40, 92),
    "horse": on(1.05, 0.9, 210, 1.42, 0.4, 130, 86),
    "tables": on(-0.40, 2.62, 190, -0.04, 2.95, 40, 86),
    "balloons": on(0.10, 2.9, 420, 0.47, 3.4, 400, 92),
    "chairs": on(-1.05, 1.2, 250, -1.45, 1.6, 140, 90),
}
PARTS = {"nucleus": "Luggage", "membrane": "Scrapyard", "cytoplasm": ("Leaf", "streams"), "sky": "Barrel"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Hare", "Time", 3), ("Firefly", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []

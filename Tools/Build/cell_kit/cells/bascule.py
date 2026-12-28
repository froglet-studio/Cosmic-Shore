"""Everybody is late, and it is nobody's fault.
"""
import math

import numpy as np

import land
import world as W

KEY = "bascule"
SEED = 2281
NAME = "The Bridge Is Up Again"
DESCRIPTION = "A road runs right round the core on ten drawbridges, and tall ships keep wanting to go through. So the bridges open one after another, all the way round, the first ones flat, the next ones lifting, the last ones standing straight up with a ship between them. The traffic is waiting at the barriers. One car did not wait, and it is in the air. Fly between the raised halves, as the ships do."
ORIGIN = {
    "maker": "a harbour master, a road, and no agreement between them",
    "today": "roads and ships have never had to share here",
    "needs": "hinges, heavy weights, and patience",
}
G0 = 456.0
H = W.frame([0.62, 0.30, 0.72], [0.24, 0.80, -0.55])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is the axle: the ships sail along it, the road goes round it
A, B, C = W.TEAMS                                                # ironwork, sails and cars, things that light up
N = 10
R = 676.0
HALF = math.tau / N / 2
PIER = 0.098                                                     # half the width of a pier, round the hoop
LEAF = (HALF - PIER) * R - 3
BROAD = 128.0


def at(e, r, y=0.0):
    """(place, up, on along the road, across it)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * y, g, Z * math.cos(e) - X * math.sin(e), Y


def lift(k):
    """How far bridge k is open: nought is flat and 1.36 is as far as they go."""
    return 1.36 * (0.5 + 0.5 * math.cos(math.tau * k / N)) ** 0.8


def leaf(w, k, side):
    e = math.tau * k / N + side * (HALF - PIER)
    p, u, f, s = at(e, R)
    t = -side * f
    a = lift(k)
    v = t * math.cos(a) + u * math.sin(a)
    n = u * math.cos(a) - t * math.sin(a)
    P = lambda l, y, h: p + v * l + s * y + n * h
    w.part = "leaf"
    for i in range(4):
        for j in range(4):
            w.plate(P(LEAF * (i + 0.5) / 4, (j - 1.5) * 31, 0), n, v, (29, 9, LEAF / 4 * 0.95), W.BLUE if j in (1, 2) else A)
    for y in (-1, 1):
        w.plate(P(LEAF * 0.5, y * 68, 20), s, v, (12, 8, LEAF * 0.97), A)
        w.plate(P(LEAF * 0.5, y * 68, -26), s, v, (12, 8, LEAF * 0.97), A)
        for i in range(4):
            d = W.unit(v * LEAF / 4 + n * (40 if i % 2 else -40))
            w.plate(P(LEAF * (i + 0.5) / 4, y * 68, -3), s, d, (7, 6, 46), A)
    for i in range(3):
        w.plate(P(LEAF - 5, (i - 1) * 42, 8), v, s, (9, 7, 38), C)
    w.part = "weight"                                            # what makes it easy
    for y in (-1, 1):
        w.plate(p - v * 34 + s * y * 84 - n * 4, s, v, (40, 22, 62), B)


def pier(w, k):
    e = math.tau * (k + 0.5) / N
    p, u, f, s = at(e, R)
    half = PIER * R
    P = lambda a, y, h: p + f * a + s * y + u * h
    w.part = "pier"
    for i in range(2):
        for j in range(4):
            w.plate(P((i - 0.5) * half, (j - 1.5) * 31, 0), u, f, (29, 9, half * 0.94), W.BLUE)
    for j in range(5):                                           # down into the water
        h = 456 + 42 * (j + 0.5) - R
        for a in (-1, 1):
            w.plate(P(a * (half - 12), 0, h), f, s, (39, 10, 150 + 6 * (4 - j)), W.BLUE if j % 2 else C)
        for y in (-1, 1):
            w.plate(P(0, y * (70 + 3 * (4 - j)), h), s, f, (39, 10, half * 2 - 44), W.BLUE if j % 2 else C)
    w.part = "tower"
    for y in (-1, 1):
        for j in range(6):
            h = 26 + 36 * j
            q = 17 if j < 4 else 27
            for m in range(4):
                a = math.tau * m / 4
                g = f * math.cos(a) + s * math.sin(a)
                w.plate(P(0, y * 104, h) + g * q, g, np.cross(u, g), (33, 8, 2 * q - 11), C if j == 4 else W.BLUE)
        for m in range(4):
            a = math.tau * m / 4
            g = f * math.cos(a) + s * math.sin(a)
            w.plate(P(0, y * 104, 246) + g * 18, W.unit(g + u * 0.75), np.cross(u, g), (46, 7, 44), B)
        w.plate(P(0, y * 104, 292), f, u, (7, 7, 48), A)
    for a in (-1, 1):                                            # barriers, down if the bridge is not
        shut = lift(k if a < 0 else k + 1) > 0.12
        c = P(a * (half - 16), -58, 32)
        v = s if shut else W.unit(u + s * 0.15)
        w.part = "bar"
        for i in range(4):
            w.plate(c + v * (14 + 28 * i), u if shut else s, v, (9, 9, 26), B if i % 2 else C)


def car(w, c, n, v, hue, K=1.0):
    s = np.cross(n, v)
    P = lambda x, y, z: c + (s * x + v * y + n * z) * K
    w.plate(P(0, 0, 19), n, v, (30 * K, 15 * K, 66 * K), hue)
    w.plate(P(0, -4, 35), n, v, (25 * K, 14 * K, 34 * K), W.BLUE)
    for x in (-1, 1):
        w.plate(P(x * 9, 37, 19), v, s, (8 * K, 5 * K, 9 * K), C)
        for y in (-20, 20):
            w.plate(P(x * 12, y, 6), s, v, (9 * K, 6 * K, 13 * K), W.BLUE)


def traffic(w):
    w.part = "car"
    for k in range(N):
        flat = lift(k) < 0.12
        for a in range(3 if flat else 0):
            for side in (-1, 1):
                p, u, f, s = at(math.tau * (k + (a - 1) * 0.25 + 0.05 * side) / N, R + 6, side * 31)
                car(w, p, u, f * side, W.TEAMS[(k + a + (side > 0)) % 3], 1.05)
        if not flat or lift(k + 1) >= 0.12:
            p, u, f, s = at(math.tau * (k + 0.5) / N, R + 6, 31)
            car(w, p, u, f, W.TEAMS[k % 3], 1.0)
            p, u, f, s = at(math.tau * (k + 0.5) / N, R + 6, -31)
            car(w, p, u, -f, W.TEAMS[(k + 2) % 3], 1.0)
    w.part = "jump"                                              # over bridge three
    p, u, f, s = at(math.tau * 3 / N + 0.05, R + 178, 24)
    car(w, p, W.unit(u - f * 0.22), W.unit(f + u * 0.22), B, 1.45)
    for i in range(7):
        q = at(math.tau * 3 / N - 0.30 + 0.043 * i, R + 60 + 108 * math.sin(0.23 * (i + 0.6)), 24)
        w.plate(q[0], q[1], q[2], (16 + i, 4, 24), C)


def ship(w, k, y0, K=1.0):
    """A tall one, three masts, square sails."""
    e = math.tau * k / N
    p, u, f, s = at(e, 0)
    c = W.unit(u * 470 + Y * y0) * 470
    up = W.unit(c)
    fwd = W.unit(Y - up * (Y @ up))
    t = np.cross(up, fwd)
    P = lambda a, b, h: c + (t * a + fwd * b + up * h) * K
    w.part = "hull"
    m = 9
    for j in range(3):
        for i in range(m):
            q = (i + 0.5) / m * 2 - 1
            wide = (20 + 9 * j) * (1 - abs(q) ** 3.2) + 3
            slope = -(20 + 9 * j) * 3.2 * abs(q) ** 2.2 * math.copysign(1, q) / 122
            for x in (-1, 1):
                w.plate(P(x * wide, q * 122, 12 + 19 * j + 9 * abs(q) ** 3), W.unit(t * x - up * 0.4), W.unit(fwd + t * x * slope), (18 * K, 6 * K, 244 / m * K * 0.97), C if j == 1 else W.BLUE)
    w.part = "sail"
    for b, tall in ((-70, 250), (0, 300), (66, 262)):
        w.plate(P(0, b, 40 + tall / 2), fwd, up, (8 * K, 8 * K, tall * K), W.BLUE)
        for j in range(4):
            h = 86 + (tall - 80) * j / 4
            wide = 92 - 15 * j
            for x in (-1, 0, 1):
                w.plate(P(x * wide / 3, b + 17 - 7 * abs(x), h), W.unit(fwd + t * x * 0.38), t, ((tall - 80) / 4 * 0.86 * K, 5 * K, wide / 3 * 0.96 * K), B)
    w.plate(P(0, 150, 74), up, W.unit(fwd + up * 0.35), (7 * K, 7 * K, 74 * K), C)


def water(w):
    """A canal goes under every bridge, and there are quays between."""
    w.part = "water"
    m = 30
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(5, round(math.tau * r / 66))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            off = abs(math.remainder(q, math.tau / N)) * r
            quay = off > 104 and abs(lat) < 1.0
            h = 8 * math.sin(j * 0.9 + 3 * q)
            w.plate(d * (G0 - 18 + (13 if quay else h - 5)), d, t, (math.pi * G0 / m * 0.93, 9, math.tau * r / n * 0.94), W.BLUE if quay else (A if (i + 2 * j) % 5 < 2 else W.BLUE))
            if quay and (3 * i + 5 * j) % 4 == 0 and abs(lat) > 0.22:
                w.sow(d * (G0 + 2), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def waiting(w):
    w.part = "people"
    for k in range(N):
        for m in range(3):
            e = math.tau * (k + 0.5) / N + 0.07 * (m - 1)
            lat = 0.36 * (1 if (k + m) % 2 else -1)
            d = at(e, 1)[1] * math.cos(lat) + Y * math.sin(lat)
            to = at(math.tau * (k if m == 0 else k + 1) / N, 1)[1] * 400 - d * 456
            person(w, d * (G0 + 1), d, to, W.TEAMS[(k + m) % 3], W.BLUE, (2.6, 0.3) if m == 1 else (0.3, 0.3), 1.1)


def build(w):
    for k in range(N):
        leaf(w, k, -1)
        leaf(w, k, 1)
        pier(w, k)
    traffic(w)
    ship(w, 0, 20, 1.25)
    ship(w, 1, -330, 1.15)
    ship(w, 9, 340, 1.15)
    ship(w, 0, 560, 1.0)
    water(w)
    waiting(w)
    land.first(w, "jump", "car", "bar", "leaf", "weight", "sail", "hull", "tower", "pier", "people", "water")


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


SHOTS = {
    "whole": look(Y * 960 + at(0, 420)[0], at(0, 160)[0], 92, at(0, 1)[1]),
    "ship": look(at(0.20, 900, 470)[0], at(-0.02, 660, 0)[0], 84, at(0.1, 1)[1]),
    "jump": look(at(math.tau * 3 / N - 0.02, 900, 260)[0], at(math.tau * 3 / N + 0.0, 800, 0)[0], 90, at(math.tau * 3 / N, 1)[1]),
    "road": look(at(math.tau * 5.5 / N, 770, -20)[0], at(math.tau * 4.0 / N, 720, 0)[0], 88, at(math.tau * 5 / N, 1)[1]),
    "between": look(at(math.tau * 1 / N, 800, 420)[0], at(math.tau * 1 / N, 740, -80)[0], 92, at(math.tau * 1 / N, 1)[1]),
    "rising": look(at(math.tau * 2.4 / N, 940, 640)[0], at(math.tau * 2.0 / N, 690, 0)[0], 84, at(math.tau * 2.3 / N, 1)[1]),
}
PARTS = {"nucleus": "Meander", "membrane": "Nobodysneeze", "cytoplasm": ("Key", "streams"), "sky": "Itwilltakethetuba"}
FLORA = [
    {"species": "Cattail", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Lotus", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Firefly", "Charge", 5), ("Crane", "Time", 2), ("Beetle", "Mass", 3))]
HIVES = []

"""It was the last one on, so it ought to be the first one off.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "notthatone"
SEED = 2939
NAME = "It Is Not That One Either"
DESCRIPTION = "Everybody has got off, and everybody is standing much too close to the belt. The belt goes right round the core, and the bags come up out of a hole with rubber strips over it and go by, and by, and by. They are nearly all the same bag. Somebody is running along beside theirs and not quite catching it. One has burst and is leaving a trail of socks. There is a cello, and a pushchair, and one very small bag that has now been round forty times and has nobody. A child has got on. Fly along the belt with the bags, and out through the strips."
ORIGIN = {
    "maker": "two hundred people who all bought the sensible one",
    "today": "whatever goes round the core here is not waiting to be picked up by anybody",
    "needs": "a belt, a hole in the wall, and patience",
}
G0 = 456.0
R0 = 860.0
H = W.frame([0.42, 0.30, 0.86], [-0.10, 0.96, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def bed(a):
    """The inside of a hoop round the core. (place, up, along, to the right)."""
    q = X * math.cos(a) + Z * math.sin(a)
    v = Z * math.cos(a) - X * math.sin(a)
    return q * R0, -q, v, Y


HOLES = (0.0, math.pi)


def belt(w):
    n = 104
    w.part = "belt"
    for i in range(n):
        c, u, v, s = bed(math.tau * i / n)
        for z in (-1, 0, 1):
            w.plate(c + s * z * 57 - v * abs(z) * 14, u, W.unit(v + s * z * 0.25), (52, 9, math.tau * R0 / n * 0.90), W.BLUE if (i + z) % 6 else A)
        for z in (-1, 1):
            w.plate(c + s * z * 101 + u * 9, W.unit(u + s * z * 0.7), v, (27, 9, math.tau * R0 / n * 0.95), C)
            w.plate(c + s * z * 116 - u * 24, s, v, (42, 9, math.tau * R0 / n * 0.95), B)


def holes(w):
    """Where they come out, with the strips."""
    for a in HOLES:
        c, u, v, s = bed(a)
        w.part = "hole"
        for i in range(4):
            for z in (-1, 1):
                w.plate(c + s * z * 150 + u * (20 + 48 * i), v, u, (52, 26, 46), B)
        for i in range(8):
            w.plate(c + s * (i - 3.5) * 44 + u * 218, v, u, (42, 26, 44), B)
        for i in range(5):                                          # an arrow over it
            w.plate(c + s * (i - 2) * 26 + u * (258 - 17 * abs(i - 2)), v, W.unit(s + u * 0.6 * (1 if i < 2 else -1 if i > 2 else 0)), (15, 10, 26), C)
        w.part = "strip"
        for i in range(9):
            for j in range(3):
                kick = 0.16 * j * (1 + math.sin(2.1 * i))
                w.plate(c + s * (i - 4) * 25 + u * (172 - 50 * j) + v * 44 * kick, W.unit(v + u * kick), W.unit(u - v * kick), (21, 5, 47), W.BLUE if i % 2 else A)


def case(w, c, u, v, s, size, hue, stripe):
    x, y, z = size
    for q in (-1, 1):
        for i in range(2):
            w.plate(c + u * (z / 2 + q * z / 2) + v * (i - 0.5) * x / 2, u * q, v, (y * 0.92, 7, x * 0.47), hue)
            w.plate(c + u * z / 2 + s * q * y / 2 + v * (i - 0.5) * x / 2, s * q, v, (z * 0.86, 7, x * 0.47), hue)
        w.plate(c + u * z / 2 + v * q * x / 2, v * q, s, (z * 0.86, 7, y * 0.92), hue)
    if stripe is not None:
        w.plate(c + u * (z + 7), u, s, (15, 5, y), stripe)
    h = c + u * z / 2 + s * (y / 2 + 13)
    w.plate(h, u, v, (7, 7, x * 0.30), W.BLUE)


def bags(w):
    for k in range(30):
        a = math.tau * (k + 0.5) / 30 + 0.02 * math.sin(3 * k)
        if min(abs((a - h + math.pi) % math.tau - math.pi) for h in HOLES) < 0.08:
            continue
        c, u, v, s = bed(a)
        t = 0.30 * math.sin(2.7 * k)
        f = W.unit(v * math.cos(t) + s * math.sin(t))
        r = np.cross(u, f)
        c = c + u * 12 + s * 16 * math.sin(1.7 * k)
        w.part = "bag"
        if k == 7:                                                 # a cello
            for i, (x, h) in enumerate(((-58, 47), (-30, 40), (0, 27), (28, 36), (50, 28))):
                for q in (-1, 1):
                    w.plate(c + f * x + r * q * h * 0.52 + u * 20, W.unit(u + r * q * 0.5), f, (h, 10, 27), C)
            for i in range(3):
                w.plate(c + f * (80 + 27 * i) + u * 22, u, f, (17, 14, 26), C)
            w.plate(c + f * 158 + u * 22, u, r, (15, 12, 30), B)
        elif k == 19:                                              # a pushchair, folded, more or less
            for q in (-1, 1):
                for i in range(2):
                    w.plate(c + r * q * 27 + u * 42, r, W.unit(f * (1 if i else -1) + u * 0.8), (7, 7, 112), A)
                for g in (-1, 1):
                    for j in range(6):
                        b = math.tau * j / 6
                        e = f * math.cos(b) + u * math.sin(b)
                        w.plate(c + r * q * 32 + f * g * 46 + u * 20 + e * 15, e, np.cross(r, e), (8, 6, 15), B)
            w.plate(c + u * 62, W.unit(u + f * 0.5), r, (48, 7, 52), C)
        elif k == 24:                                              # the small one
            case(w, c, u, f, r, (36, 24, 17), A, C)
        elif k == 12:                                              # open, and leaving socks
            case(w, c, u, f, r, (112, 72, 22), C, None)
            w.plate(c + u * 66 - r * 52, W.unit(r - u * 0.35), f, (70, 8, 108), C)
            w.part = "sock"
            for j in range(16):
                c2, u2, v2, s2 = bed(a - 0.05 - 0.028 * j)
                b = 2.2 * j
                g = W.unit(v2 * math.cos(b) + s2 * math.sin(b))
                p = c2 + u2 * 14 + s2 * 44 * math.sin(1.9 * j)
                w.plate(p, u2, g, (12, 6, 28), (B, A, C)[j % 3])
                w.plate(p + g * 17 + np.cross(u2, g) * 8, u2, np.cross(u2, g), (12, 6, 18), (B, A, C)[j % 3])
        else:
            case(w, c, u, f, r, (108, 68, 38 + 10 * (k % 2)), B if k % 5 else A, C if k % 7 == 3 else None)
            if k == 16:
                w.part = "people"
                person(w, c + u * 60, u, f, C, A, (2.8, 2.8), 0.85)


def waiting(w):
    """Both sides, much too close."""
    for z in (-1, 1):
        for k in range(17):
            a = math.tau * (k + 0.5 * (z > 0)) / 17 + 0.05 * math.sin(4 * k)
            if min(abs((a - h + math.pi) % math.tau - math.pi) for h in HOLES) < 0.17:
                continue
            c, u, v, s = bed(a)
            run = z > 0 and k == 5
            c = c + s * z * (196 + 26 * (k % 3 == 1)) - u * 44
            w.part = "people"
            look_at = W.unit(-s * z + v * (-0.7 if k % 3 else 0.3)) if not run else W.unit(v - s * z * 0.4)
            arms = (2.0, 0.6) if run else ((0.3, 0.3), (1.6, 0.3), (0.3, 2.6), (0.9, 0.9))[k % 4]
            person(w, c, u, look_at, (A, C, B)[(k + (z > 0)) % 3], (C, W.BLUE, A)[k % 3], arms, 1.05)
    w.part = "floor"
    n = 76
    for i in range(n):
        c, u, v, s = bed(math.tau * i / n)
        for z in (-1, 1):
            w.plate(c + s * z * 206 - u * 56, u, v, (126, 9, math.tau * R0 / n * 0.93), W.BLUE if i % 4 else B)


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def core(w):
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    waiting(w)
    bags(w)
    holes(w)
    belt(w)
    core(w)
    land.first(w, "people", "bag", "sock", "strip", "hole", "belt", "floor", "core")
    room.open_starts(w)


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


def on(a, h, q=0.0):
    c, u, v, s = bed(a)
    return c + u * h + s * q


def at(k):
    return math.tau * (k + 0.5) / 30


SHOTS = {
    "whole": look(Y * 860 + X * 600, X * 60, 98, X),
    "hole": look(on(0.42, 190, 60), on(0.02, 100, 0), 92, bed(0.2)[1]),
    "socks": look(on(at(12) - 0.36, 170, -80), on(at(12), 30, 0), 90, bed(at(11))[1]),
    "cello": look(on(at(7) - 0.26, 190, 110), on(at(7), 20, 0), 86, bed(at(7))[1]),
    "child": look(on(at(16) + 0.30, 180, -60), on(at(16), 90, 0), 86, bed(at(16))[1]),
    "along": look(on(4.0, 110, 0), on(4.6, 30, 0), 100, bed(4.0)[1]),
}
PARTS = {"nucleus": "Signposts", "membrane": "Clockwork", "cytoplasm": ("Die", "layers"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 4), ("Beetle", "Mass", 3), ("Swallow", "Space", 4), ("Hare", "Time", 3))]
HIVES = []

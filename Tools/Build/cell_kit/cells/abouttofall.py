"""It has been about to fall for nine thousand years.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "abouttofall"
SEED = 2803
NAME = "Everybody Does the Photo"
DESCRIPTION = "The ice brought these boulders here and then it went, and it put each of them down, as it happened, on something much too small. They are as big as houses. They have been about to fall for nine thousand years. Everybody who comes does the same photograph. One person stands with both hands up and pretends to be holding it, and another goes back and back until it looks right. There is one that is a bit different. That one has moved, and the man under it is not pretending. Fly under them all, through the gap between the stone and the ground."
ORIGIN = {
    "maker": "a sheet of ice, which put everything down where it stood when it melted",
    "today": "everything here rests on its widest side",
    "needs": "boulders from somewhere else, small hard stones, and a camera",
}
G0 = 456.0
H = W.frame([-0.52, 0.40, 0.76], [0.44, 0.88, -0.18])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
SPOTS = [X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(9)]
#        round the middle, how tall, how high it stands, which rock, how far it leans
STONES = ((150, 0.80, 92, B, 0.10), (182, 0.62, 118, C, -0.14), (138, 1.18, 84, A, 0.12), (176, 0.86, 104, C, 0.42), (128, 0.92, 146, B, -0.10),
          (190, 0.58, 96, A, 0.16), (146, 1.10, 110, B, -0.18), (164, 0.74, 88, C, 0.08), (152, 0.96, 122, A, -0.12))
OOPS = 3


def seat(k):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    return d, s, f


def boulders(w):
    for k, (r, flat, stand, rock, lean) in enumerate(STONES):
        d, s, f = seat(k)
        up = W.unit(d + s * lean)
        a1 = W.unit(s - up * (s @ up))
        a2 = np.cross(up, a1)
        c = d * (G0 + stand + r * flat * 0.96) + s * lean * 60
        w.part = "boulder"
        rows = 11
        for i in range(rows):
            lat = -1.42 + 2.84 * (i + 0.5) / rows
            x = r * math.cos(lat)
            m = max(3, round(math.tau * x / 48))
            for j in range(m):
                a = math.tau * (j + 0.5 * (i % 2)) / m
                bump = 1 + 0.10 * math.sin(3 * a + 2 * lat + k) + 0.06 * math.sin(5 * a - 3 * lat)
                e = a1 * math.cos(a) + a2 * math.sin(a)
                p = (e * x + up * r * flat * math.sin(lat)) * bump
                n = W.unit(e * math.cos(lat) / 1.0 + up * math.sin(lat) / flat)
                t = np.cross(n, W.unit(np.cross(up, n)))
                vein = abs(math.sin(lat) + 0.42 * math.cos(a + k)) < 0.17      # one pale line right round it
                w.plate(c + p, n, t, (math.tau * x * bump / m * 0.90, 14, r * 2.84 / rows * (0.90 if flat > 0.9 else 0.80)), W.BLUE if vein else rock)
        w.part = "perch"                                         # what it is standing on
        if k == OOPS:
            continue
        for i in range(3):
            y = stand * (i + 0.5) / 3
            x = (46, 33, 25)[i]
            for j in range(6):
                a = math.tau * (j + 0.5 * i) / 6
                q = s * math.cos(a) + f * math.sin(a)
                w.plate(d * (G0 + y - 4) + q * x, q, d, (math.tau * x / 6 * 0.92, 12, stand / 3 * 0.88), (B, C, A)[k % 3] if rock != (B, C, A)[k % 3] else (C, A, B)[k % 3])


def oops(w):
    """This one went, about a minute ago."""
    d, s, f = seat(OOPS)
    w.part = "perch"
    for i in range(3):
        for j in range(6):
            a = math.tau * (j + 0.5 * i) / 6
            q = s * math.cos(a) + f * math.sin(a)
            w.plate(d * (G0 + 14 + 26 * i) - s * 74 + q * (46, 34, 26)[i], q, d, ((44, 33, 25)[i], 12, 23), A)
    w.part = "crumb"
    for j in range(16):
        a = 0.4 * j
        q = s * math.cos(a) * 1.0 + f * math.sin(a)
        n = W.unit(d + q * math.sin(3 * j))
        w.plate(d * (G0 + 20 + 26 * abs(math.sin(2.2 * j))) - s * 74 + q * (74 + 9 * (j % 4)), n, W.tangent_pair(n)[0], (17, 13, 22), A if j % 2 else W.BLUE)
    w.part = "people"
    c = W.unit(d * G0 + s * 196) 
    person(w, c * (G0 - 4), c, W.unit(-s + c * (s @ c)), C, B, (2.75, 2.75), 1.5)
    w.part = "sweat"
    for j in range(7):
        a = -1.2 + 0.4 * j
        v = W.unit(c * math.cos(a) + np.cross(c, s) * math.sin(a))
        w.plate(c * (G0 + 150) + v * 58 + s * 26, s, v, (8, 6, 25), W.BLUE)


def tourists(w):
    for k, (r, flat, stand, rock, lean) in enumerate(STONES):
        if k == OOPS:
            continue
        d, s, f = seat(k)
        w.part = "people"
        side = 1 if lean > 0 else -1
        u = W.unit(d * G0 + s * side * r * 0.62)
        person(w, u * (G0 - 4), u, W.unit(-s * side + u * (s @ u) * side), (A, B, C)[k % 3] if (A, B, C)[k % 3] != rock else (B, C, A)[k % 3], (C, A, B)[k % 3], (2.8, 2.8), 0.80 + 0.12 * (stand > 100))
        v = W.unit(d * G0 + f * 330 + s * side * 90)              # the one with the camera, going back a bit
        g = W.unit(d - v * (d @ v))
        person(w, v * (G0 - 4), v, g, (C, A, B)[k % 3], W.BLUE, (1.45, 1.45), 0.95)
        w.part = "camera"
        w.plate(v * (G0 + 78) + g * 44, g, v, (30, 14, 20), W.BLUE)
        w.plate(v * (G0 + 78) + g * 57, g, v, (12, 12, 12), C)


def ground(w):
    """The scratches the ice left, all one way, and the small stuff."""
    w.part = "scratch"
    for k, o in enumerate(W.fibonacci(230)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        g = W.unit(np.cross(d, W.unit(Y + X * 0.4)))
        w.plate(d * (G0 + 7), d, g, (9, 7, 46 + 26 * abs(math.sin(k))), A if k % 3 == 0 else W.BLUE)
    w.part = "stone"
    for k, o in enumerate(W.fibonacci(83)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        n = W.unit(d + W.tangent_pair(d)[k % 2] * 0.7 * math.sin(k))
        w.plate(d * (G0 + 14), n, W.tangent_pair(n)[0], (22 + 9 * math.sin(2 * k), 19, 29), (B, C, A)[k % 3])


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
    oops(w)
    tourists(w)
    boulders(w)
    ground(w)
    core(w)
    land.first(w, "people", "camera", "sweat", "perch", "crumb", "boulder", "stone", "scratch", "core")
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


def by(k, a, h, x, th, fov=96):
    d, s, f = seat(k)
    e = s * math.cos(a) + f * math.sin(a)
    return look(d * (G0 + h) + e * x, d * (G0 + th), fov, d)


SHOTS = {
    "whole": look(W.unit(SPOTS[OOPS] + W.tangent_pair(SPOTS[OOPS])[1] * 1.2) * 1100, X * 0, 92, SPOTS[OOPS]),
    "photo": by(1, 1.35, 150, 480, 120),
    "oops": by(OOPS, 0.9, 150, 440, 130),
    "under": by(5, 2.2, 52, 300, 90, 100),
    "row": by(6, 3.4, 300, 520, 90, 100),
    "tall": by(2, 0.8, 90, 400, 200, 98),
}
PARTS = {"nucleus": "Storm", "membrane": "Isthatyours", "cytoplasm": ("Confetti", "layers"), "sky": "Comingdown"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 4), ("Ram", "Mass", 3), ("Swallow", "Space", 5), ("Firefly", "Charge", 3))]
HIVES = []

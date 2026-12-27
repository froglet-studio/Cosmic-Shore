"""It does not stop. That is the whole idea of it.
"""
import math

import numpy as np

import land
import world as W

KEY = "overthetop"
SEED = 2477
NAME = "What Happens at the Top"
DESCRIPTION = "This lift never stops. It is a loop of open boxes on a chain, going up one side of the core and down the other, and you step on when one comes past and step off when it gets to your floor. People do it all day with cups of tea. What everybody wants to know is what happens to you if you stay on at the top, and there is somebody up there now finding out, holding on to both sides. Behind them is a person with a newspaper who has been round eleven times. Fly up with the boxes, over, and down again."
ORIGIN = {
    "maker": "an office that could not wait for a lift",
    "today": "everything here goes round for ever and nobody thinks it is odd",
    "needs": "a chain, twenty-two boxes, and a good sense of timing",
}
G0 = 456.0
H = W.frame([0.88, 0.10, 0.46], [-0.18, 0.96, 0.16])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]                              # Y is up, Z is out of the open side of a box
A, B, C = W.TEAMS
N = 22
SIDE, TURN = 330.0, 650.0                                        # half the straight part, and how wide the bend is
LONG = 4 * SIDE + math.tau * TURN
BW, BH, BD = 158.0, 196.0, 128.0                                 # a box


def way(t):
    """(place on the loop, the way along it) at t of the way round, starting half way up the going-up side."""
    d = (t % 1.0) * LONG
    if d < SIDE:
        return -X * TURN + Y * d, Y
    d -= SIDE
    if d < math.pi * TURN:
        a = d / TURN
        return Y * SIDE + (-X * math.cos(a) + Y * math.sin(a)) * TURN, X * math.sin(a) + Y * math.cos(a)
    d -= math.pi * TURN
    if d < 2 * SIDE:
        return X * TURN + Y * (SIDE - d), -Y
    d -= 2 * SIDE
    if d < math.pi * TURN:
        a = d / TURN
        return -Y * SIDE + (X * math.cos(a) - Y * math.sin(a)) * TURN, -X * math.sin(a) - Y * math.cos(a)
    d -= math.pi * TURN
    return -X * TURN + Y * (d - SIDE), Y


def box(w, c, hue):
    w.part = "box"
    for z in (-1, 1):
        w.plate(c + Y * z * (BH / 2), Y, X, (BD, 11, BW), hue)
        for j in range(3):
            w.plate(c + X * z * (BW / 2) + Y * BH * ((j + 0.5) / 3 - 0.5), X, Y, (BD, 9, BH / 3 * 0.9), hue)
    for i in range(3):
        for j in range(3):
            w.plate(c - Z * (BD / 2) + X * BW * ((i + 0.5) / 3 - 0.5) + Y * BH * ((j + 0.5) / 3 - 0.5), Z, Y, (BW / 3 * 0.9, 7, BH / 3 * 0.9), W.BLUE)
    w.part = "light"
    w.plate(c + Y * (BH / 2 - 15), Y, X, (34, 12, 60), C if hue != C else A)


def boxes(w):
    K = 1.5
    for k in range(N):
        t = (k + 0.42) / N
        c, v = way(t)
        hue = (A, B, C)[k % 3]
        box(w, c, hue)
        w.part = "people"
        floor = c - Y * (BH / 2 - 7)
        one, two = (B, C, A)[k % 3], (C, A, B)[k % 3]
        top = c @ Y > SIDE + TURN * 0.93
        if top and abs(c @ X) < 130:                             # finding out
            person(w, floor, Y, Z, one, two, (0.0, 0.0), K)
            for z in (-1, 1):
                w.plate(floor + Y * 108 + X * z * 47 + Z * 10, Z, X, (13, 13, 46), one)
        elif top:                                                # eleven times
            person(w, floor, Y, Z, one, two, (1.4, 1.4), K)
            for z in (-1, 1):
                w.plate(floor + Y * 104 + Z * 62 + X * z * 25, W.unit(Z + X * z * 0.4), Y, (47, 5, 62), W.BLUE)
        elif k % 4 != 3:
            person(w, floor + X * (18 if k % 2 else -18), Y, Z if k % 3 else W.unit(Z + X * 0.7), one, two, ((1.4, 0.2), (0.3, 0.3), (0.2, 2.2))[k % 3], K)
            if k % 3 == 0:                                       # tea
                w.plate(floor + X * (18 if k % 2 else -18) + Y * 92 + Z * 52, Z, Y, (18, 18, 20), two)


def chain(w):
    w.part = "chain"
    m = 132
    for z in (-1, 1):
        for i in range(m):
            p, v = way((i + 0.5) / m)
            side = np.cross(v, Z)
            w.plate(p - Z * (92 if z < 0 else 118) , Z if i % 2 else side, v, (26, 9, LONG / m * 1.02), (W.BLUE if z > 0 else (A, B, C)[i // 6 % 3]))


def floors(w):
    """Landings in front of the shafts, a number to each, and people deciding."""
    K = 1.5
    for sx in (-1, 1):
        for j, h in enumerate((-420, -140, 140, 420)):
            c = X * sx * TURN + Y * h + Z * 200
            w.part = "landing"
            for i in range(5):
                for d in range(3):
                    p = c + X * (-168 + 84 * i) + Z * (-68 + 62 * d)
                    w.plate(p, Y, X, (58, 13, 80), W.BLUE if d < 2 else (A, B, C)[j % 3])
            w.sow(c + X * sx * 150 + Z * 40 + Y * 8, Y, W.BED)
            w.sow(c - X * sx * 150 + Z * 40 - Y * 8, -Y, W.LEDGE)
            w.part = "rail"
            for i in range(2):
                w.plate(c + X * (-186 + 372 * i) + Y * 60, X, Z, (12, 10, 180), (B, C, A)[j % 3])
                for d in range(3):
                    w.plate(c + X * (-186 + 372 * i) + Y * 32 + Z * (-70 + 70 * d), X, Y, (10, 10, 46), (B, C, A)[j % 3])
            w.part = "number"
            for i in range(j + 1):
                w.plate(c + X * sx * 226 + Y * (150 - 26 * i) + Z * 70, Z, X, (17, 9, 70), (C, A, B)[j % 3])
            w.part = "people"
            hue, hat = (A, B, C, A)[j], (C, A, B, B)[j]
            if (j + (sx > 0)) % 2 == 0:                          # one foot out
                p = c - Z * 52 + Y * 7
                person(w, p, Y, -Z, hue, hat, (1.0, 0.3), K)
                w.plate(p - Z * 34 + Y * 26 + X * 12, X, W.unit(-Z - Y * 0.5), (16, 16, 50), W.BLUE)
            else:
                person(w, c - X * 60 + Z * 20 + Y * 7, Y, -Z, hue, hat, (0.3, 1.2), K)
                person(w, c + X * 50 - Z * 5 + Y * 7, Y, W.unit(-X - Z * 0.4), hat, hue, (1.4, 0.3), K)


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


def lit(lat, q):
    row, col = int((lat + math.pi / 2) / math.pi * 30), int(q / math.tau * 36)
    if row % 3 != 1 or col % 3 == 0 or abs(lat) > 1.25:
        return W.BLUE, 0
    return ((C, 5), (A, 5), (B, 5))[(row // 3 * 5 + col // 3 * 3) % 7 % 3] if (row // 3 * 5 + col // 3 * 3) % 7 < 5 else (W.BLUE, 3)


def core(w):
    """The office, with some of the lights on."""
    ball(w, 30, 36, lit)


def build(w):
    boxes(w)
    floors(w)
    core(w)
    chain(w)
    land.first(w, "people", "light", "box", "number", "rail", "landing", "chain", "core")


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
    "whole": look(Z * 960 + Y * 260 - X * 200, Y * 60, 104),
    "top": look(Y * 1010 + Z * 330 - X * 330, Y * 960, 92),
    "floor": look(-X * 500 + Z * 470 + Y * 40, -X * 660 + Y * 150, 92),
    "down": look(X * 900 + Z * 380 + Y * 420, X * 640 + Y * 60, 92),
    "bottom": look(-Y * 940 + Z * 360 + X * 420, -Y * 900 - X * 100, 94),
    "window": look(-X * 350 + Z * 560 + Y * 330, -X * 640 + Y * 420, 94),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Twisters", "cytoplasm": ("Ring", "streams"), "sky": "Lattice"}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Silkmoth", "Time", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []

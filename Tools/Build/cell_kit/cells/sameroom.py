"""A cube with one more direction in it, drawn as six rooms round a seventh, inside an eighth.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sameroom"
SEED = 3119
NAME = "I Have Been in This Room Before"
DESCRIPTION = "This is a cube with one more direction than cubes usually have. It has eight rooms and every one of them is a perfect cube, though they had to be bent to fit here. The core is in one, six stand round it, and the eighth is everything outside. Go through any four doors in a line and you are back where you began. Every room has the same table, the same chair and the same lamp. Only one of them has a man under the table, and he is not coming out until somebody tells him which way is up."
ORIGIN = {
    "maker": "a builder who was asked for one more direction",
    "today": "four rooms in a line do not make a ring here",
    "needs": "corners where four walls meet instead of three",
}
G0 = 456.0
H = W.frame([0.34, 0.44, 0.83], [-0.26, 0.86, -0.44])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

IN, OUT = 610.0, 1070.0
AXES = (X, -X, Y, -Y, Z, -Z)


def facing(n):
    s = X if abs(n @ X) < 0.5 else Y
    return s, np.cross(n, s)


def on(n, a, b):
    """A direction on the face of a cube, blown out to a ball so that the squares stay even."""
    s, f = facing(n)
    return W.unit(n + s * math.tan(a * math.pi / 4) + f * math.tan(b * math.pi / 4))


def beam(w, p, q, r, t, hue, n):
    v = q - p
    d = W.unit(p + q)
    w.plate((p + q) / 2, d, v, (t, t, np.linalg.norm(v) * 0.97), hue)


def frame(w):
    """Its thirty-two edges: twelve round the small ball, twelve round the great one, and eight between."""
    w.part = "edge"
    for r, t, hue in ((IN, 26, A), (OUT, 40, B)):
        for i in range(3):
            a, b, c = (X, Y, Z)[i], (X, Y, Z)[(i + 1) % 3], (X, Y, Z)[(i + 2) % 3]
            for y in (-1, 1):
                for z in (-1, 1):
                    m = 12 if r == OUT else 9
                    pts = [W.unit(a * math.tan((2 * j / m - 1) * math.pi / 4) + b * y + c * z) * r for j in range(m + 1)]
                    for p, q in zip(pts, pts[1:]):
                        beam(w, p, q, r, t, hue, a)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                d = W.unit(X * x + Y * y + Z * z)
                e = W.unit(np.cross(d, Y))
                for j in range(9):
                    r = IN + 24 + (OUT - IN - 48) * (j + 0.5) / 9
                    w.plate(d * r, e, d, (34, 34, 43), C)
    w.part = "corner"
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                d = W.unit(X * x + Y * y + Z * z)
                for r, k in ((IN, 46), (OUT, 66)):
                    w.plate(d * r, d, np.cross(d, Y), (k, k, k), C)


def walls(w):
    """Twelve walls between the six rooms, with a door in every one."""
    for i in range(3):
        a, b, c = (X, Y, Z)[i], (X, Y, Z)[(i + 1) % 3], (X, Y, Z)[(i + 2) % 3]
        for y in (-1, 1):
            for z in (-1, 1):
                n = W.unit(b * y - c * z)
                w.part = "wall"
                for j in range(8):
                    t = (j + 0.5) / 4 - 1
                    d = W.unit(a * math.tan(t * math.pi / 4) + b * y + c * z)
                    for k in range(7):
                        r = IN + 36 + (OUT - IN - 76) * (k + 0.5) / 7
                        if 2 <= j <= 5 and k <= 4 and not (j in (2, 5) and k == 4):
                            continue                              # the door
                        g = W.unit(np.cross(n, d))
                        w.plate(d * r, n, g, ((OUT - IN - 76) / 7 * 0.92, 8, math.pi / 2 * r / 8 * 0.90), (A, B)[(y * z + 1) // 2] if (j + k) % 2 else W.BLUE)
                w.part = "door"
                for t in (-0.54, 0.54):
                    d = W.unit(a * math.tan(t * math.pi / 4) + b * y + c * z)
                    for k in range(5):
                        w.plate(d * (IN + 50 + 58 * k), n, d, (14, 22, 55), C)


def floors(w):
    """The ceiling of the middle room is the floor of six others."""
    w.part = "floor"
    for i, n in enumerate(AXES):
        hue = (A, A, B, B, C, C)[i]
        for a in range(10):
            for b in range(10):
                x, y = (a + 0.5) / 5 - 1, (b + 0.5) / 5 - 1
                if max(abs(x), abs(y)) < 0.35:
                    continue                                      # a hatch down to the core
                d = on(n, x, y)
                s, _ = facing(n)
                k = 1 / (1 + 0.45 * (x * x + y * y))
                size = math.pi / 2 * IN / 10 * 0.92
                w.plate(d * (IN - 4), d, s - d * (s @ d), (size, 9, size), hue if (a + b) % 2 else W.BLUE)


def furnish(w, i):
    n = AXES[i]
    s, f = facing(n)
    hue, trim = ((A, C), (B, C), (C, A))[i // 2] if i % 2 == 0 else ((B, A), (A, B), (C, B))[i // 2]
    d = on(n, 0.62, 0.05)
    c = d * IN
    u = d
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + s * x + f * y + u * z
    w.part = "table"
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(P(38 * x, 52 * y, 38), f, u, (12, 12, 70), trim)
    for y in (-1, 0, 1):
        w.plate(P(0, 44 * y, 80), u, f, (106, 12, 42), hue)
    w.part = "chair"
    q = P(-8, 118, 0) if i != 3 else P(-20, 135, 0)
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(q + s * 17 * x + f * 17 * y + u * 22, f, u, (7, 7, 38), W.BLUE)
    w.plate(q + u * 46, u, f, (44, 8, 44), trim)
    w.plate(q + u * 80 + f * 22, f, u, (44, 8, 60), trim)
    w.part = "lamp"                                               # hung from outside, which is the eighth room
    h = u * OUT
    for k in range(5):
        w.plate(u * (OUT - 30 - 38 * k), s, u, (7, 7, 35), W.BLUE)
    for k, r in enumerate((20, 38, 56)):
        m = (6, 10, 14)[k]
        for j in range(m):
            t = math.tau * j / m
            o = s * math.cos(t) + f * math.sin(t)
            w.plate(u * (OUT - 212 - 17 * k) + o * r, W.unit(u + o * 1.0), np.cross(u, o), (25, 7, math.tau * r / m * 0.9), hue)
    w.plate(u * (OUT - 262), s, u, (24, 24, 24), C)
    w.part = "people"
    if i == 3:                                                    # and here he is
        g = f
        w.plate(P(0, -8, 16), u, g, (28, 20, 42), C)
        w.plate(P(0, 24, 18), u, g, (18, 18, 18), W.BLUE)
        w.plate(P(0, 26, 31), u, g, (24, 7, 28), A)
        for x in (-1, 1):
            w.plate(P(13 * x, 34, 34), s, u, (8, 8, 34), C)
            w.plate(P(11 * x, -44, 9), u, g, (11, 11, 34), W.BLUE)
        for k in range(3):
            e = on(n, 0.25, (-0.6, 0.55, 0.85)[k])
            person(w, e * (IN + 2), e, d - e * (d @ e), (B, C, A)[k], (C, A, B)[k], ((1.4, 0.3), (0.3, 1.3), (2.4, 0.4))[k], 1.1)
    else:
        for k in range(2):
            e = on(n, (-0.62, 0.35)[k], (0.45, -0.62)[k])
            person(w, e * (IN + 2), e, s if k else f, (hue, trim)[k], (trim, hue)[k], ((1.5, 0.2), (0.4, 2.6))[(k + i) % 2], 1.1)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    ball(w, 30, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    for i in range(6):
        furnish(w, i)
    frame(w)
    walls(w)
    floors(w)
    core(w)
    land.first(w, "people", "table", "chair", "lamp", "corner", "edge", "door", "wall", "floor", "core")
    beds(w, G0 - 4)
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




SHOTS = {
    "whole": look(on(Z, 0.45, 0.35) * 1125, on(Z, -0.2, -0.1) * 300, 108, Y),
    "room": look(on(Y, -0.8, -0.72) * 800, on(Y, 0.55, 0.35) * 760, 104, Y),
    "doors": look(on(X, 0.0, -0.75) * 790, on(X, 0.0, 1.0) * 800, 104, X),
    "under": look(on(-Y, 0.05, 0.62) * 690, on(-Y, 0.62, 0.05) * 650, 92, -Y),
    "hatch": look(on(-X, 0.05, 0.02) * 1010 , on(-X, 0.1, 0.12) * 400, 106, Y),
    "middle": look(on(X, 0.9, 0.9) * 540, on(X, -0.6, -0.6) * 560, 112, X),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Puzzle", "cytoplasm": ("Dust", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.28},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.28},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.28},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Firefly", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []

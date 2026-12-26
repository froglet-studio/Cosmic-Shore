"""A Klein bottle with the core in it, as nearly as three dimensions allow.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "noinside"
SEED = 3116
NAME = "It Has No Inside and We Are In It"
DESCRIPTION = "This bottle has only one side. The neck comes out at the top, bends over, goes in through the bottle's own wall, runs down past the core and opens out as the hole in the bottom. So fly in at the bottom, keep to the pipe, and you will arrive in the bottle without ever having gone through the glass. Somebody has painted an orange line along the outside, and it has come back along the inside. A man has been trying to put the cork in since Tuesday."
ORIGIN = {
    "maker": "a glassblower who was asked for a bottle with one side",
    "today": "a wall here always has another side to be on",
    "needs": "a skin that passes through itself and does not mind",
}
G0 = 456.0
H = W.frame([0.28, 0.40, 0.87], [-0.20, 0.90, -0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

R = 668.0


def spline(pts, n):
    """An even walk along a smooth line through the points, with the pipe's width at each."""
    P = np.array(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for t in np.linspace(0, 1, 60, endpoint=False):
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2])
    out = np.array(out)
    g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out[:, :2], axis=0), axis=1))])
    at = np.linspace(0, g[-1], n)
    return np.stack([np.interp(at, g, out[:, k]) for k in range(3)], 1), g[-1]


# x, y, half the width: up out of the top, over, in through the side, down past the core to the bottom
LINE, LONG = spline([(0, 640, 250), (0, 730, 158), (22, 850, 112), (130, 965, 100), (330, 985, 98), (520, 880, 96), (624, 700, 92), (655, 480, 86),
                     (640, 260, 78), (580, 20, 73), (520, -215, 72), (395, -420, 74), (225, -555, 92), (75, -640, 138), (0, -690, 215)], 62)


def pipe(w):
    w.part = "neck"
    n = len(LINE)
    for i in range(n):
        x, y, r = LINE[i]
        a, b = LINE[max(0, i - 1)], LINE[min(n - 1, i + 1)]
        v = W.unit(X * (b[0] - a[0]) + Y * (b[1] - a[1]))
        c = X * x + Y * y
        e = np.cross(v, Z)
        m = max(8, round(math.tau * r / 46))
        for j in range(m):
            q = math.tau * (j + 0.5) / m
            o = e * math.cos(q) + Z * math.sin(q)
            if i % 2 and j % 2 and 5 < i < n - 5:
                continue                                          # glass: you can see who is in the pipe
            p = c + o * r
            if np.linalg.norm(p) < G0 + 6:
                continue
            hue = C if j in (0, m - 1) else B if i % 6 == 0 else A if i % 2 == 0 else W.BLUE
            w.plate(p, o, v, (math.tau * r / m * 0.9, 9, LONG / (n - 1) * 0.92), hue)


def bulb(w):
    """The bottle: courses with a window left out of every other one, and the hole its own neck goes in by."""
    w.part = "bottle"
    rows = 32
    hole = X * LINE[33][0] + Y * LINE[33][1]
    near = min(range(len(LINE)), key=lambda i: abs(math.hypot(LINE[i][0], LINE[i][1]) - R) if 14 < i < 45 else 9e9)
    hole = X * LINE[near][0] + Y * LINE[near][1]
    for j in range(1, rows - 1):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = R * math.cos(lat)
        if r < 225:
            continue
        m = 12 * max(2, round(math.tau * r / 66 / 12))
        for i in range(m):
            q = math.tau * (i + 0.5) / m
            o = X * math.cos(q) + Z * math.sin(q)
            d = Y * math.sin(lat) + o * math.cos(lat)
            if np.linalg.norm(d * R - hole) < 118:
                continue
            stripe = abs(((q + math.pi) % math.tau) - math.pi) < math.tau * 0.8 / m
            if not stripe and j % 3 == 1:
                continue
            if not stripe and j % 3 == 2 and i % 3 == 0:
                continue
            hue = C if stripe else W.BLUE if j % 3 == 2 else B if j % 6 == 0 else A
            w.plate(d * R, d, np.cross(d, Y), (math.pi * R / rows * 0.86, 9, math.tau * r / m * 0.9), hue)
    w.part = "seal"                                               # where it goes in through itself
    v = W.unit(X * (LINE[near + 1][0] - LINE[near - 1][0]) + Y * (LINE[near + 1][1] - LINE[near - 1][1]))
    e = np.cross(v, Z)
    for j in range(20):
        q = math.tau * (j + 0.5) / 20
        o = e * math.cos(q) + Z * math.sin(q)
        w.plate(hole + o * (LINE[near][2] + 24), v, np.cross(v, o), (24, 24, 32), C if j % 2 else B)


def cast(w):
    """Walkers on the line, which is all one side, and the man with the cork."""
    w.part = "people"
    for k, i in enumerate((8, 12, 16, 20)):
        x, y, r = LINE[i]
        a, b = LINE[i - 1], LINE[i + 1]
        v = W.unit(X * (b[0] - a[0]) + Y * (b[1] - a[1]))
        o = -np.cross(v, Z)
        p = X * x + Y * y
        u = o if o @ p > 0 else -o
        person(w, p + u * (r + 6), u, v, (B, A, C, B)[k], (C, B, A, C)[k], ((1.0, 0.4), (0.4, 1.2), (2.4, 0.5), (1.1, 0.2))[k], 0.95)
    for k, (lat, q) in enumerate(((0.45, 2.2), (0.2, 3.6), (0.62, 5.0), (-0.1, 1.2))):
        d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
        person(w, d * (R + 6), d, np.cross(d, Y), (A, C, B, A)[k], (B, A, C, C)[k], (1.2, 0.5), 1.0)
        person(w, d * (G0 + 2), d, -np.cross(d, Y), (B, A, C, B)[k], (C, C, A, A)[k], (2.7, 0.4), 1.1)
    u = -Y                                                        # at the bottom, with a cork that is no help at all
    w.part = "cork"
    c = -Y * 930
    for i in range(5):
        r = (62, 70, 78, 86, 94)[i]
        m = 10
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            o = X * math.cos(q) + Z * math.sin(q)
            w.plate(c + u * 26 * i + o * r, o, u, (math.tau * r / m * 0.92, 13, 25), C if i != 2 else B)
    for j in range(9):
        q = 2.39996 * j
        w.plate(c - u * 14 + (X * math.cos(q) + Z * math.sin(q)) * 17 * math.sqrt(j), u, X, (32, 9, 32), B)
    w.part = "people"
    for k in range(3):
        q = math.tau * k / 3 + 0.5
        o = X * math.cos(q) + Z * math.sin(q)
        person(w, c + o * 128 + u * 30, u, -o, (A, B, C)[k], (C, A, B)[k], (1.6, 1.6), 1.15)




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
    ball(w, 30, 12, lambda lat, q: (C if abs(math.sin(3 * lat + q)) < 0.10 else W.BLUE, 0))


def build(w):
    cast(w)
    pipe(w)
    bulb(w)
    core(w)
    land.first(w, "people", "cork", "seal", "neck", "bottle", "core")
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




def along(i, j, fov):
    p, q = LINE[i], LINE[j]
    return look(X * p[0] + Y * p[1], X * q[0] + Y * q[1], fov, Z)


SHOTS = {
    "whole": look(X * 330 + Y * 260 + Z * 1090, X * 90 + Y * 60, 104, Y),
    "bend": look(X * 640 + Y * 900 + Z * 520, X * 330 + Y * 760, 92, Y),
    "seal": look(X * 930 + Y * 640 + Z * 260, X * 610 + Y * 560, 88, Y),
    "inside": along(26, 32, 108),
    "gap": look(-X * 330 + Y * 80 + Z * 450, X * 330 - Y * 160 + Z * 440, 104, Y),
    "bottom": look(X * 330 - Y * 1000 + Z * 380, -Y * 760, 98, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Puzzle", "cytoplasm": ("Bubbles", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.3},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 4), ("Ray", "Mass", 3), ("Dragonfly", "Space", 4), ("Swallow", "Time", 4))]
HIVES = []

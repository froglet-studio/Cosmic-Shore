"""Stirring only makes it cross.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "doesitbyitself"
SEED = 3083
NAME = "The Soup Does That by Itself"
DESCRIPTION = "It has been left on very low. The bottom gets hot, and hot soup would sooner be at the top, and cold soup would sooner be at the bottom, and they cannot both use the same way through. So they take turns, and they are very fair about it. Everywhere on the core it comes up in the middle and spreads out and goes down round the edge, and rolls over, like a fat ring being turned inside out, and the rings push up against each other until they are all six-sided. Nobody has told it to. A crouton is going round one of them and will be going round it all night. Fly down the middle of a ring, and out underneath, and up again."
ORIGIN = {
    "maker": "a very low heat, and nobody in the kitchen",
    "today": "warm things here go up and cold things come down wherever they like",
    "needs": "a thin layer, warm below and cold above",
}
G0 = 456.0
H = W.frame([0.40, 0.42, 0.81], [-0.22, 0.90, -0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

CELLS = [np.array(q) for q in W.fibonacci(26)]
MID = 745.0


def ring(w, k):
    """A fat ring, rolling. Its tiles all point the way that it goes, and there are gaps to see in by."""
    d = W.unit(X * CELLS[k][0] + Y * CELLS[k][1] + Z * CELLS[k][2])
    s, f = W.tangent_pair(d)
    near = [W.unit(X * q[0] + Y * q[1] + Z * q[2]) for j, q in enumerate(CELLS) if j != k]
    near = [q for q in sorted(near, key=lambda q: -(q @ d))[:7]]
    w.part = "ring"
    n, m = 24, 11
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o = s * math.cos(a) + f * math.sin(a)
        reach = 400.0                                              # half way to whichever is next door on this side
        for q in near:
            g = q - d * (q @ d)
            lean = W.unit(g) @ o
            if lean > 0.2:
                reach = min(reach, 0.5 * math.acos(q @ d) * MID / lean)
        out = min(reach, 185) - 7
        hole = 34.0
        wide = (out - hole) / 2
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            r = hole + wide * (1 - math.cos(q))
            h = 118 * math.sin(q) * (1 + 0.05 * math.sin(5 * a + k))
            p = W.unit(d * MID + o * r) * (MID + h)
            t = W.unit(o * wide * math.sin(q) + d * 118 * math.cos(q))
            nn = np.cross(np.cross(d, o), t)
            rising = math.cos(q) > 0.25 and r < hole + wide
            sinking = r > hole + wide * 1.25
            if (i + k) % 6 == 0 and 0.3 < q < 2.9 and j % 2:
                continue
            long = math.hypot(wide * math.sin(q), 118 * math.cos(q)) * math.tau / m
            w.plate(p, nn, W.unit(t + np.cross(d, o) * 0.12), (math.tau * r / n * 0.88, 8, long * 0.90), C if r < hole + wide * 0.62 else (B if i % 3 else A) if r > hole + wide * 1.62 else W.BLUE if j % 2 else A)


def floats(w):
    for k in range(0, 26, 2):
        d = W.unit(X * CELLS[k][0] + Y * CELLS[k][1] + Z * CELLS[k][2])
        s, f = W.tangent_pair(d)
        a = 1.7 * k
        o = s * math.cos(a) + f * math.sin(a)
        c = W.unit(d * MID + o * 96) * (MID + 158)
        u = W.unit(c)
        g = W.unit(np.cross(u, o))
        t = np.cross(u, g)
        w.part = "bit"
        if k % 4 == 0:                                            # a crouton
            for n, x in ((u, g), (-u, g), (g, u), (-g, u), (t, u), (-t, u)):
                w.plate(c + n * 21, n, x, (37, 7, 37), C if n is u or n is g else W.BLUE)
        elif k % 4 == 2:                                          # a ring of leek
            for i in range(2):
                for j in range(9 - 3 * i):
                    b = math.tau * j / (9 - 3 * i)
                    q = g * math.cos(b) + t * math.sin(b)
                    w.plate(c + q * (34 - 14 * i), q, u, (22, 6, 24), A)
    # and a spoon, which somebody has left standing in it
    d = W.unit(X * CELLS[9][0] + Y * CELLS[9][1] + Z * CELLS[9][2])
    s, f = W.tangent_pair(d)
    g = W.unit(d + s * 0.35)
    w.part = "spoon"
    for i in range(6):
        w.plate(d * 700 + g * (60 + 56 * i), W.tangent_pair(g)[0], g, (17 + 3 * (i == 5), 9, 53), W.BLUE if i % 2 else B)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE if abs(math.sin(5 * lat) * math.cos(4 * q)) < 0.6 else C, 0))


def build(w):
    floats(w)
    for k in range(len(CELLS)):
        ring(w, k)
    core(w)
    land.first(w, "bit", "spoon", "ring", "core")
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


def cell(k):
    d = W.unit(X * CELLS[k][0] + Y * CELLS[k][1] + Z * CELLS[k][2])
    return d, *W.tangent_pair(d)


def shot(k, r, x, y, r2, fov):
    d, s, f = cell(k)
    return look(d * r + s * x + f * y, d * r2, fov, f if abs(x) + abs(y) < 60 else d)


SHOTS = {
    "whole": look(X * 700 + Y * 420 + Z * 740, X * 0, 98, Y),
    "down": shot(12, 1010, 20, 30, 560, 88),
    "edge": shot(14, 950, 230, 90, 800, 98),
    "below": shot(7, 520, 70, 40, 860, 116),
    "bit": shot(4, 1060, 150, -120, 860, 86),
    "spoon": shot(9, 1000, -240, 60, 850, 94),
}
PARTS = {"nucleus": "Storm", "membrane": "Steam", "cytoplasm": ("Kitchengarden", "funnel"), "sky": "Gauze"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 4), ("Firefly", "Charge", 4), ("Ray", "Mass", 3), ("Silkmoth", "Time", 4))]
HIVES = []

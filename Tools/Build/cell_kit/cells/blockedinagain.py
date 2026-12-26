"""It said a light dusting.
"""
import math

import numpy as np

import land
import world as W

KEY = "blockedinagain"
SEED = 2411
NAME = "I Had Just Cleared That"
DESCRIPTION = "Snow has come down over the whole of the core, so deep that the cars are only bumps, and three snow ploughs are cutting a road through it that winds all the way round. Every plough throws up a great curling wave of snow to one side, and it comes down exactly where people have finished digging. Most of them are leaning on their shovels to watch it. Fly along the bottom of the road between the walls, then under one of the waves."
ORIGIN = {
    "maker": "the weather, and then the council",
    "today": "everything loose here drifts, and none of it has ever been in anybody's way",
    "needs": "a great deal of snow, and shovels",
}
G0 = 452.0
DEEP = 92.0                                                      # how much came down
H = W.frame([0.40, 0.80, 0.44], [0.86, -0.50, 0.10])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
HALF = 0.115                                                     # half the road


def road(t):
    """The way it goes: twice round, up one side of the world and down the other."""
    a = math.tau * t
    b = 0.60 * math.sin(3 * a)
    return Y * math.sin(b) + (X * math.cos(a) + Z * math.sin(a)) * math.cos(b)


LINE = np.array([road(i / 720) for i in range(720)])


def way(t):
    d = road(t)
    v = road(t + 0.0005) - road(t - 0.0005)
    v = W.unit(v - d * (v @ d))
    return d, v, np.cross(v, d)                                  # place, along, out to the right


def off(d):
    return math.acos(max(-1, min(1, float((LINE @ d).max()))))


def top(d):
    return G0 + DEEP + 13 * math.sin(5 * (d @ X) + 3 * (d @ Y)) + 9 * math.sin(8 * (d @ Z) - 5 * (d @ X))


CARS = [(0.03, 0.27), (0.12, -0.28), (0.21, 0.27), (0.36, -0.27), (0.44, 0.28), (0.54, -0.27), (0.70, 0.27), (0.79, -0.28), (0.88, 0.27), (0.62, 0.28)]
PLOUGH = (0.075, 0.41, 0.745)


def beside(t, a):
    d, v, s = way(t)
    d = W.unit(d * math.cos(a) + s * math.sin(a))
    v = W.unit(v - d * (v @ d))
    return d, v, np.cross(v, d)


def snow(w):
    w.part = "snow"
    lumps = [beside(t, a)[0] for t, a in CARS]
    m = 46
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = (G0 + DEEP) * math.cos(lat)
        n = max(5, round(math.tau * r / 40))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            f = lambda b, s: (lambda d: d * top(d))(Y * math.sin(b) + (X * math.cos(s) + Z * math.sin(s)) * math.cos(b))
            c = f(lat, q)
            d = W.unit(c)
            if off(d) < HALF + 0.022 or any(d @ e > 0.9892 for e in lumps):
                continue
            a, b = f(lat + 0.02, q) - f(lat - 0.02, q), f(lat, q + 0.02) - f(lat, q - 0.02)
            u = W.unit(np.cross(a, b))
            w.plate(c, u if u @ c > 0 else -u, b, (math.pi * (G0 + DEEP) / m * 0.95, 9, math.tau * r / n * 0.95), W.BLUE)
            if (3 * i + 7 * j) % 23 == 0:
                w.sow(c, d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def cutting(w):
    """The road and its two walls."""
    n = 190
    for i in range(n):
        t = (i + 0.5) / n
        d, v, s = way(t)
        long = np.linalg.norm(road(t + 0.5 / n) - road(t - 0.5 / n))
        w.part = "road"
        for k in range(3):
            a = (k - 1) * HALF * 0.66
            g = d * math.cos(a) + s * math.sin(a)
            line = k == 1 and i % 3 == 0
            w.plate(g * (G0 - 8 + (2 if line else 0)), g, v, (HALF * 0.66 * G0 * 0.94, 9, long * G0 * 0.96), B if line else W.BLUE)
        w.part = "wall"
        for z in (-1, 1):
            for j in range(3):
                a = z * (HALF + 0.004 + 0.007 * j)
                g = d * math.cos(a) + s * math.sin(a)
                w.plate(g * (G0 + DEEP * (j + 0.5) / 3), W.unit(-s * z + g * 0.15), v, (DEEP / 3 * 0.94, 8, long * G0 * 1.02), A if j == 1 else W.BLUE)


def plough(w, t):
    d, v, s = way(t)
    K = 1.45
    c = d * G0
    P = lambda a, b, h: c + (s * a + v * b + d * h) * K
    w.part = "plough"
    for z in (-1, 1):                                            # the body, all in one colour
        w.plate(P(z * 25, -26, 30), s * z, v, (30 * K, 7 * K, 92 * K), C)
        w.plate(P(z * 22, 30, 38), s * z, v, (48 * K, 7 * K, 30 * K), C)
        for y in (-52, -14, 32):
            for i in range(8):
                a = math.tau * i / 8
                g = v * math.cos(a) + d * math.sin(a)
                w.plate(P(z * 31, y, 9) + g * 10 * K, g, np.cross(s, g), (10 * K, 6 * K, 8 * K), W.BLUE)
    w.plate(P(0, -26, 47), d, v, (46 * K, 7 * K, 92 * K), C)
    w.plate(P(0, 30, 65), d, v, (46 * K, 7 * K, 34 * K), C)
    w.plate(P(0, 47, 52), v, s, (18 * K, 5 * K, 40 * K), W.BLUE)
    w.plate(P(0, 48, 26), v, s, (26 * K, 6 * K, 46 * K), C)
    w.plate(P(0, 26, 74), d, s, (10 * K, 10 * K, 22 * K), B)
    w.part = "blade"                                             # set on a slant, curled over at the top
    e = W.unit(s * 0.86 - v * 0.50)
    n0 = np.cross(d, e)
    n0 = n0 if n0 @ v > 0 else -n0
    for j in range(5):
        a = -0.9 + 1.9 * j / 4
        for i in range(4):
            w.plate(P(0, 78, 28) + e * (i - 1.5) * 25 * K + (n0 * (-26 * math.cos(a) + 18) + d * 28 * math.sin(a)) * K, W.unit(n0 * math.cos(a) - d * math.sin(a)), e, (13 * K, 6 * K, 23.5 * K), B)
    w.part = "wave"                                              # and what it is doing with it
    n = 26
    for i in range(n):
        x = i / (n - 1)
        back = 86 - 330 * x                                      # along the road, behind the blade
        high = (150 + 95 * math.sin(math.pi * min(1, x * 1.25))) * (1 - 0.55 * x)
        g0 = W.unit(c + v * back * 1.0)
        v0 = W.unit(v - g0 * (v @ g0))
        s0 = np.cross(v0, g0)
        rows = 8
        for j in range(rows):
            if rows * x > j + 7:
                continue
            a0, a1 = 2.9 * j / rows, 2.9 * (j + 1) / rows
            f = lambda a: g0 * (G0 + DEEP * 0.72 + high * math.sin(a * 0.92)) + s0 * (46 + high * 0.80 * (1 - math.cos(a)))
            p, q = f(a0), f(a1)
            u = np.cross(q - p, v0)
            w.plate((p + q) / 2, u, q - p, (13.5, 8, np.linalg.norm(q - p) * (0.95 - 0.35 * x)), A if (i + j) % 4 else W.BLUE)


def cars(w):
    rng = np.random.default_rng(SEED)
    for k, (t, a) in enumerate(CARS):
        d, v, s = beside(t, a)
        c = d * (G0 + DEEP - 8)
        K = 1.25
        P = lambda x, y, h: c + (s * x + v * y + d * h) * K
        w.part = "car"
        hue = (C, A, B)[k % 3]
        for z in (-1, 1):
            w.plate(P(z * 27, 0, 5), s * z, v, (22 * K, 6 * K, 112 * K), hue)
            w.plate(P(z * 21, -4, 27), W.unit(s * z + d * 0.3), v, (19 * K, 5 * K, 50 * K), W.BLUE)
            w.plate(P(0, z * 57, 5), v * z, s, (22 * K, 6 * K, 48 * K), hue)
        w.plate(P(0, 40, 17), d, s, (31 * K, 5 * K, 48 * K), hue)
        w.plate(P(0, -42, 17), d, s, (26 * K, 5 * K, 48 * K), hue)
        w.part = "cap"                                           # and what is still on it
        for i in range(3):
            for j in range(2):
                w.plate(P((j - 0.5) * 21, -4 + (i - 1) * 17, 42 + 3 * (i == 1)), W.unit(d + s * (j - 0.5) * 0.5 + v * (i - 1) * 0.25), v, (22 * K, 11 * K, 17 * K), W.BLUE)
        w.part = "people"
        z = 1 if a > 0 else -1
        p = beside(t + 0.012, a - z * 0.012)[0]
        p = p * (top(p) + 2)
        to = W.unit(road(t) - d * (road(t) @ d))
        person(w, p, d, to, (B, C, A)[k % 3], (A, B, C)[k % 3], (0.7, 1.3), 1.25)
        w.part = "shovel"
        g = np.cross(d, to)
        q = p + to * 40 + g * 46
        w.plate(q + d * 76, to, d, (7, 7, 84), W.BLUE)
        w.plate(q + d * 17, to, d, (34, 8, 30), C)
        w.part = "heap"                                          # all of what they have moved so far
        h = beside(t - 0.020, a + z * 0.02)[0]
        for i in range(9):
            x, y = rng.normal(size=2) * 15
            u = W.unit(rng.normal(size=3) + d)
            w.plate(h * (top(h) + 12 + max(0, 34 - 1.3 * math.hypot(x, y))) + s * x + v * y, u, W.tangent_pair(u)[0], (21, 13, 21), W.BLUE)


def build(w):
    for t in PLOUGH:
        plough(w, t)
    cars(w)
    cutting(w)
    snow(w)
    land.first(w, "plough", "blade", "people", "shovel", "car", "wave", "cap", "road", "wall", "heap", "snow")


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




def on(t, h, a, t2, h2, a2=0.0, fov=92):
    p, q = beside(t, a)[0], beside(t2, a2)[0]
    return look(p * (G0 + h), q * (G0 + h2), fov, p)


SHOTS = {
    "whole": look(road(PLOUGH[0]) * 760 + way(PLOUGH[0])[2] * 620 + way(PLOUGH[0])[1] * 260, road(PLOUGH[0]) * 330, 92, road(PLOUGH[0])),
    "plough": on(PLOUGH[0] + 0.085, 120, 0.02, PLOUGH[0], 70, 0.04, 88),
    "wave": on(PLOUGH[1] - 0.010, 300, 0.62, PLOUGH[1] - 0.012, 170, 0.18, 92),
    "road": on(0.250, 56, 0.0, 0.310, 40, 0.0, 96),
    "digging": on(0.215, 190, 0.50, 0.212, 105, 0.22, 86),
    "behind": on(PLOUGH[2] - 0.075, 215, -0.05, PLOUGH[2], 120, 0.10, 92),
}
PARTS = {"nucleus": "Druse", "membrane": "Wicker", "cytoplasm": ("Snowflake", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Willow", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 3), ("Swallow", "Space", 5), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []

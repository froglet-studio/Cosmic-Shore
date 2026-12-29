"""Socks only, please.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "shoesoffplease"
SEED = 2503
NAME = "Shoes Off, Please"
DESCRIPTION = "The core is wearing a bouncy castle. It goes all the way round like a brim, all fat stripes and fat towers, and on the top of it a party of small people are bouncing. A very large one has just got on as well, against the rules, and the floor has gone down under it like a pudding and everybody else has gone up. Their shoes are standing in pairs along the edge. Underneath there is another one the other way up, where nobody large has been let on. Fly through the people while they are still in the air."
ORIGIN = {
    "maker": "a village fete with a very strong fan",
    "today": "nobody here has ever stood on the ground to begin with",
    "needs": "a pump, some rope, and a sign about shoes",
}
G0 = 456.0
H = W.frame([0.42, 0.80, 0.44], [-0.62, 0.60, -0.50])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
IN, OUT = 500.0, 1040.0
N = 28                                                           # tubes in the floor
DAD = 0.30                                                       # which way round the large one is


def at(e, r, h=0.0):
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * h, g, Z * math.cos(e) - X * math.sin(e)


def dip(p):
    """How far the floor has gone down, at a place on it."""
    c = at(DAD, 790)[0]
    d = np.linalg.norm(p - c)
    return -118 * math.exp(-(d / 150) ** 2) + 26 * math.exp(-((d - 300) / 90) ** 2)


def floor(w):
    w.part = "floor"
    for up in (1, -1):
        for k in range(N):
            hue = (A, W.BLUE, B, W.BLUE)[k % 4]
            for j in range(9):
                r = IN + (OUT - IN) * (j + 0.5) / 9
                wide = math.tau * r / N
                for i in range(3):                               # a tube is three strips over a curve
                    a = (i - 1) * 0.72
                    p, g, f = at(math.tau * (k + 0.5) / N + math.sin(a) * 0.46 * wide / r, r)
                    h = 34 + 26 * math.cos(a)
                    if up > 0:
                        q = dip(p)
                        slope = np.array([(dip(p + g * 8) - q) / 8, (dip(p + f * 8) - q) / 8])
                        n = W.unit(Y - g * slope[0] - f * slope[1] + f * math.sin(a) * 0.8)
                        w.plate(p + Y * (h + q), n, g + Y * slope[0], (wide * 0.36, 11, (OUT - IN) / 9 * 0.98), hue)
                    else:
                        w.plate(p - Y * h, W.unit(-Y + f * math.sin(a) * 0.8), g, (wide * 0.36, 11, (OUT - IN) / 9 * 0.98), hue)


def tower(w, e, r, up, hue, tip, K=1.0):
    c, g, f = at(e, r)
    u = Y * up
    m, rows = 12, 6
    w.part = "tower"
    for j in range(rows):
        h = 60 + 46 * K * (j + 0.5)
        q = (52 + 6 * math.sin(math.pi * (j + 0.5) / rows * 3) ** 2) * K
        for i in range(m):
            a = math.tau * i / m
            d = g * math.cos(a) + f * math.sin(a)
            w.plate(c + d * q + u * h, d, u, (math.tau * q / m * 0.94, 9, 44 * K), hue if j % 2 else W.BLUE)
    for j in range(5):
        q = (66 - 13 * j) * K
        n = (12, 10, 8, 6, 4)[j]
        for i in range(n):
            a = math.tau * i / n
            d = g * math.cos(a) + f * math.sin(a)
            w.plate(c + d * q + u * (60 + 46 * K * rows + (13 + 24 * j) * K), W.unit(d + u * 0.5), u - d * 0.5, (math.tau * max(q - 7, 5) / n * 0.9, 9, 25 * K), tip)
    w.sow(c + u * (60 + 46 * K * rows + 140 * K), u, W.LEDGE)


def walls(w):
    for up in (1, -1):
        for k in range(8):
            e = math.tau * (k + 0.5) / 8
            tower(w, e, OUT + 6, up, (A, B, C)[k % 3], (C, C, A)[k % 3], 1.0)
            w.part = "wall"
            for j in range(3):                                   # fat rolls between them, low enough to look over
                for i in range(8):
                    p, g, f = at(e + math.tau / 8 * (i + 1.5) / 10, OUT + 6)
                    w.plate(p + Y * up * (40 + 34 * j), g, f, (31, 26, math.tau * OUT / 80 * 0.95), (C, W.BLUE, C)[j])


def jumper(w, c, u, f, hue, hat, K, how):
    """In the air: 0 a star, 1 a ball, 2 on the way down head first."""
    if how == 2:
        u = W.unit(-u + f * 0.4)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda a, b, h: c + (s * a + f * b + u * h) * K
    w.plate(P(0, 0, 0), f, u, (29 * K, 17 * K, 34 * K), hue)
    w.plate(P(0, 0, 28), f, u, (19 * K, 19 * K, 19 * K), W.BLUE)
    w.plate(P(0, -1, 42), u, f, (24 * K, 8 * K, 26 * K), hat)
    for z in (-1, 1):
        arm = W.unit(s * z + u * (0.8 if how != 1 else -0.6) + f * (0.0 if how != 1 else 0.9))
        w.plate(P(z * 17, 0, 12) + arm * 17 * K, f if how != 1 else s, arm, (9 * K, 9 * K, 34 * K), hue)
        leg = W.unit(s * z * 0.8 - u) if how != 1 else W.unit(f + s * z * 0.2 + u * 0.2)
        w.plate(P(z * 8, 0, -17) + leg * 19 * K, f if how != 1 else s, leg, (12 * K, 12 * K, 38 * K), W.BLUE)


def people(w):
    w.part = "people"
    c, g, f = at(DAD, 790)
    person(w, c + Y * (60 + dip(c)), Y, g, C, B, (2.5, 2.5), 2.9)                    # the large one
    n = 0
    for ring, (q, h, m) in enumerate(((210, 330, 6), (330, 250, 9), (470, 180, 9))):
        for i in range(m):
            a = math.tau * (i + 0.5 * (ring % 2)) / m + 0.2
            p = c + (g * math.cos(a) + f * math.sin(a)) * q
            r = np.linalg.norm(p)
            if not 560 < r < 980:
                continue
            jumper(w, p + Y * (h + 40 * math.sin(3 * a)), Y, W.unit(c - p), (A, B)[n % 2], (B, C, A)[n % 3], 1.5, (0, 2, 1)[n % 3])
            n += 1
    for i in range(7):                                           # further off, and only bouncing
        e = DAD + 0.95 + 0.72 * i
        p, g2, f2 = at(e, 700 + 170 * (i % 2))
        jumper(w, p + Y * (170 + 60 * (i % 3)), Y, f2, (A, B, C)[i % 3], (C, A, B)[i % 3], 1.5, (0, 1)[i % 2])
    for i in range(11):                                          # and the other side
        e = math.tau * i / 11
        p, g2, f2 = at(e, 690 + 180 * (i % 2))
        jumper(w, p - Y * (150 + 55 * (i % 3)), -Y, f2, (B, C, A)[i % 3], (A, B, C)[i % 3], 1.5, (1, 0, 0)[i % 3])


def shoes(w):
    w.part = "shoe"
    for up in (1, -1):
        for i in range(24):
            e = math.tau * (i + 0.5) / 24
            for z in (-1, 1):
                p, g, f = at(e + z * 0.012, 1096, up * 12)
                w.plate(p, Y * up, g, (15, 12, 38), (A, B, C)[i % 3])
                w.plate(p - g * 11 + Y * up * 11, Y * up, g, (14, 12, 15), (A, B, C)[i % 3])
    w.part = "step"
    for i in range(72):
        p, g, f = at(math.tau * (i + 0.5) / 72, 1086)
        w.plate(p, Y, f, (58, 10, math.tau * 1086 / 72 * 0.95), W.BLUE)
        if i % 6 == 0:
            w.sow(p + Y * 6 - g * 16, Y, W.BED)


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
    ball(w, 28, 12, lambda lat, q: ((C, 5) if abs(lat) > 1.2 else ((A, B)[int(q / math.tau * 12) % 2], 0) if int(q / math.tau * 24) % 2 else (W.BLUE, 0)))
    for up in (1, -1):
        for k in range(4):
            tower(w, math.tau * k / 4 + 0.4, 190, up, (A, B)[k % 2], C, 0.8) if False else None
        w.part = "tower"
        tower_on_top(w, up)


def tower_on_top(w, up):
    u = Y * up
    for j in range(4):
        q, n = 96, 14
        for i in range(n):
            a = math.tau * i / n
            d = X * math.cos(a) + Z * math.sin(a)
            if j == 3 and i % 2:
                continue
            w.plate(d * q + u * (G0 + 8 + 44 * j), d, u, (math.tau * q / n * 0.94, 11, 42), C if j % 2 else W.BLUE)
    w.sow(u * (G0 + 6), u, W.CLIMB)


def build(w):
    people(w)
    core(w)
    shoes(w)
    walls(w)
    floor(w)
    land.first(w, "people", "shoe", "tower", "core", "floor", "wall", "step")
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
    "whole": look(Y * 800 + at(DAD + 0.6, 700)[0], at(DAD, 300)[0], 96),
    "large": look(at(DAD - 0.62, 900, 300)[0], at(DAD, 790, 100)[0], 92),
    "flight": look(at(DAD - 0.55, 760, 240)[0], at(DAD + 0.1, 790, 260)[0], 92),
    "shoes": look(at(DAD + 1.75, 1010, 250)[0], at(DAD + 2.1, 1096, 10)[0], 90),
    "under": look(at(3.6, 860, -430)[0], at(4.3, 780, -110)[0], 94, -Y),
    "towers": look(at(DAD + 3.2, 560, 480)[0], at(DAD + 3.9, 960, 200)[0], 92),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Lostproperty", "cytoplasm": ("Petal", "streams"), "sky": "Nursery"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Hare", "Time", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []

"""One wave, all the way round, and it has not finished falling over yet.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stayinthegreen"
SEED = 2953
NAME = "Everybody Get Low"
DESCRIPTION = "It is the wave that they have all been talking about since they were nine. It gets up out of nothing at one end, no higher than a sofa, and then it goes twice round the core getting bigger the whole way, and it falls over so slowly and so evenly that there is a long round room inside it with a window at the far end. Eleven people are in there. The first few have got it exactly right. The ones further on have not, and there is a board standing straight up in the air, and two feet. Fly in at the small end, keep low, keep going, and come out through the spray."
ORIGIN = {
    "maker": "a storm a very long way off, a week ago",
    "today": "waves here go round the core in one piece and never fall over",
    "needs": "a wave with a hollow inside it that keeps falling at the same speed that you can fly",
}
G0 = 456.0
R0 = 752.0
TURNS = 2.0
RISE = 940.0
H = W.frame([0.35, 0.40, 0.85], [-0.22, 0.92, -0.34])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def bed(t):
    """Along the wave, 0 to 1. (middle of the tube, up, along, across toward the wall, how big)."""
    a = math.tau * TURNS * t + 0.4
    q = X * math.cos(a) + Z * math.sin(a)
    v = W.unit((Z * math.cos(a) - X * math.sin(a)) * math.tau * TURNS * R0 + Y * RISE)
    s = W.unit(Y - v * (Y @ v))
    r = 56 + 124 * min(1.0, 1.25 * t) ** 0.8
    return q * (R0 + 40 - 0.25 * r) + Y * RISE * (t - 0.5), -q, v, s, r


def skin(t, q):
    """q from 0, out on the flat in front, up the wall and over to 1, the lip."""
    c, u, v, s, r = bed(t)
    a = -2.25 + 4.75 * q                                          # minus a half pi is the floor
    grow = 1 + 0.16 * max(0.0, 0.25 - q) * 4 + 0.05 * math.sin(9 * q + 34 * t)
    return c + (s * math.cos(a) * 1.06 + u * math.sin(a)) * r * grow


def wave(w):
    w.part = "wave"
    n, m = 150, 13
    for i in range(n):
        t = (i + 0.5) / n
        torn = t > 0.90
        for j in range(m):
            q = (j + 0.5) / m
            if torn and (i * 5 + j * 3) % 7 < 7 * (t - 0.88) / 0.14 * q:
                continue
            h = 0.002
            p = skin(t, q)
            e1, e2 = (skin(t + h, q) - skin(t - h, q)) / (2 * h), (skin(t, q + h) - skin(t, q - h)) / (2 * h)
            o = W.unit(np.cross(e1, e2))
            hue = A if (j + i // 5) % 2 else W.BLUE
            if j >= m - 2:
                hue = C
            elif j < 2:
                hue = B
            w.plate(p, o, W.unit(e1), (np.linalg.norm(e2) / m * 0.88, 8, np.linalg.norm(e1) / n * 0.93), hue)


def spray(w):
    w.part = "spray"
    for i in range(120):
        t = 0.10 + 0.88 * (i + 0.5) / 120
        c, u, v, s, r = bed(t)
        for z in range(2):
            b = 2.4 * i + 3 * z
            p = skin(t, 1.0) + (s * -0.55 - u * 0.75) * (0.12 + 0.30 * z) * r + v * 14 * math.sin(b)
            if z and i % 2:
                continue
            g = W.unit(v * math.cos(b) + s * math.sin(b))
            w.plate(p, u, W.unit(g - u * (g @ u)), (13, 7, 25), W.BLUE if z else C)
    for i in range(110):                                          # where it all ends
        t = 0.955 + 0.045 * ((i * 0.618) % 1)
        c, u, v, s, r = bed(t)
        b = 2.39996 * i
        x = r * (0.9 + 0.9 * ((i * 0.382) % 1))
        o = s * math.cos(b) + u * math.sin(b)
        p = c + o * x + v * (30 + 150 * ((i * 0.755) % 1))
        if 520 < np.linalg.norm(p) < 1090:
            w.plate(p, o, W.unit(v + o * 0.4), (21, 9, 38), (W.BLUE, A, W.BLUE, B)[i % 4])


def board(w, c, u, f, hue, stripe):
    s = np.cross(u, f)
    for i in range(5):
        x = (i - 2) / 2.5
        w.plate(c + f * x * 62 + u * 13 * x * x * (1 if i > 2 else 0.3), W.unit(u - f * 0.22 * max(0, x)), f, (31 * math.sqrt(1.03 - x * x), 7, 24), stripe if i == 2 else hue)
    w.plate(c - f * 44 - u * 14, s, u, (17, 5, 20), stripe)


def surfers(w):
    for k in range(11):
        t = 0.13 + 0.076 * k
        c, u, v, s, r = bed(t)
        fall = k in (7, 9, 10)
        a = -1.57 + 0.42 + 0.16 * math.sin(2 * k)                 # a little way up the wall
        o = s * math.cos(a) + u * math.sin(a)
        p = c + o * (r * 1.0 - 24)
        n = -o
        size = 0.62 + 0.45 * t
        if not fall:
            w.part = "board"
            board(w, p, n, v, (C, B, C)[k % 3], W.BLUE)
            w.part = "people"
            f = W.unit(np.cross(n, v))
            person(w, p + n * 9, W.unit(n + v * 0.28), W.unit(v * 0.75 + f * 0.65 - n * ((v * 0.75 + f * 0.65) @ n)), (B, C, B)[k % 3], (C, B, A)[k % 3], ((1.5, 1.7), (0.9, 2.4), (1.6, 1.3))[k % 3], size)
        elif k == 7:                                               # a board, and two feet
            w.part = "board"
            board(w, p + n * 66, v, n, C, B)
            w.part = "people"
            for z in (-1, 1):
                w.plate(p - v * 90 + s * z * 15 + n * 30, v, n, (13, 13, 58), B)
                w.plate(p - v * 82 + s * z * 15 + n * 63, n, v, (15, 9, 32), C)
        else:
            w.part = "board"
            g = W.unit(v * 0.5 + n)
            board(w, c + n * 20 + v * 70, W.unit(np.cross(g, s)), g, C, B)
            w.part = "people"
            person(w, c - v * 30, W.unit(s * 0.8 - n * 0.5), v, B, C, (2.7, 2.3), size)


def swell(w):
    """The sea it came out of, lying round the core in rings."""
    w.part = "core"
    m = 13
    for i in range(m):
        e = math.pi * (i + 0.5) / m - math.pi / 2
        n = max(5, round(math.tau * G0 * math.cos(e) / 86))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)
            t = W.unit(np.cross(Y, d))
            k = 0.22 * math.sin(4 * a + 1.7 * i)
            w.plate(d * (G0 - 8 + 10 * math.sin(4 * a + 1.7 * i)), W.unit(d + t * k), t, (math.pi * G0 / m * 0.9, 9, math.tau * G0 * math.cos(e) / n * 0.92), W.BLUE)


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    surfers(w)
    wave(w)
    spray(w)
    swell(w)
    land.first(w, "people", "board", "wave", "spray", "core")
    beds(w, G0 + 4)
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


def at(t, x=0.0, h=0.0):
    c, u, v, s, r = bed(t)
    return c + s * x * r + u * h * r


SHOTS = {
    "whole": look(Y * 1090 + X * 60, X * 0, 100, X),
    "in": look(at(0.30, -0.1, -0.1), at(0.40, 0.0, -0.1), 104, bed(0.35)[1]),
    "deep": look(at(0.62, -0.2, 0.0), at(0.70, 0.0, -0.1), 108, bed(0.65)[1]),
    "feet": look(at(0.622, -0.3, 0.0), at(0.665, 0.3, -0.6), 92, bed(0.66)[1]),
    "beside": look(at(0.50, -2.6, 0.6), at(0.55, 0.1, -0.1), 98, bed(0.5)[1]),
    "spray": look(at(0.90, -0.1, 0.0), at(0.98, 0.0, 0.0), 108, bed(0.92)[1]),
}
PARTS = {"nucleus": "Storm", "membrane": "Lightning", "cytoplasm": ("Surfsup", "streams"), "sky": "Inthecurl"}
FLORA = [
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "GiantKelp", "element": "Mass", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.95},
    {"species": "SeaPen", "element": "Space", "count": 3, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 4), ("Swallow", "Space", 5), ("Crane", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []

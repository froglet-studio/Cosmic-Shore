"""A canal that climbs, by a staircase of locks wound twice round the core.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "upstairsbyboat"
SEED = 3121
NAME = "You Can Go Upstairs by Boat"
DESCRIPTION = "Water will not go uphill, but a boat will, if it goes one step at a time. Shut the gate behind you, let the water in from the step above, wait until you have floated up to the next gate, and open that. There are twenty-two steps here in one long staircase twice round the core, with a painted boat in most of them. It takes all day. There is a queue at the bottom, there is a teapot on every roof, and one person has left both gates open."
ORIGIN = {
    "maker": "people with a boat, a hill and plenty of time",
    "today": "water here lies at one height all round",
    "needs": "gates that lean on each other, and water between them",
}
G0 = 456.0
H = W.frame([0.30, 0.42, 0.86], [-0.24, 0.88, -0.41])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

N = 22
TURN = math.tau * 2.1
LOW, HIGH = 560.0, 1010.0


def at(t, r=0.0, y=0.0):
    """t from 0 at the bottom to 1 at the top: twice round, always climbing, leaning over as it goes."""
    a = TURN * t
    base = LOW + (HIGH - LOW) * t
    d = W.unit(X * math.cos(a) + Z * math.sin(a) + Y * (1.05 - 2.1 * t) * 0.55)
    e = W.unit(np.cross(d, X * -math.sin(a) + Z * math.cos(a)))
    return d * (base + r) + e * y


def lie(t):
    d = W.unit(at(t))
    v = at(t + 0.004) - at(t - 0.004)
    v = W.unit(v - d * (v @ d))
    return d, v, np.cross(d, v)


def level(k):
    """How high step k holds its water."""
    return LOW + (HIGH - LOW) * (k + 0.5) / N


OPEN = 13


def lock(w, k):
    WIDE = 62
    a, b = k / N, (k + 1) / N
    m = 5
    for i in range(m):
        t = a + (b - a) * (i + 0.5) / m
        d, v, s = lie(t)
        size = np.linalg.norm(at(b) - at(a)) / m
        r = level(k)
        c = d * r
        w.part = "water"
        drop = 0 if k != OPEN else -24
        for z in (-1, 1):
            w.plate(c + s * z * WIDE * 0.5 + d * drop, d, v, (WIDE * 0.92, 8, size * 0.94), A)
        w.part = "side"
        for z in (-1, 1):
            w.plate(c + s * z * (WIDE + 10) - d * 12, s * z, v, (62, 14, size * 0.93), W.BLUE)
            w.plate(c + s * z * (WIDE + 21) + d * 24, d, v, (26, 10, size * 0.93), B)
    w.part = "gate"                                               # two leaves that lean on each other against the hill
    d, v, s = lie(b)
    r = level(k)
    for z in (-1, 1):
        o = W.unit(-s * z * 0.90 + v * 0.42) if k != OPEN and k != OPEN - 1 else W.unit(v * 0.96 - s * z * 0.2)
        h = d * (r + 4) + s * z * (WIDE + 2)
        n = W.unit(np.cross(o, d))
        for j in range(2):
            for g in range(2):
                w.plate(h + o * (17 + 34 * j) + d * (g * 36 - 14), n, o, (33, 11, 32), C)
        w.plate(h + d * 48 - o * 30, d, o, (13, 13, 124), C)      # the beam you push
    if k in (OPEN, OPEN - 1) or k % 4 == 0:
        w.part = "fall"                                           # and what gets past
        for j in range(5):
            w.plate(d * (r - 6 - 16 * j) + v * (-22 - 9 * j) + s * (22 * math.sin(2.1 * j)), W.unit(d - v), s, (30, 7, 58), A)


def boat(w, k, back=0.0):
    t = (k + 0.46 - back) / N
    d, v, s = lie(t)
    r = level(k) + (0 if k != OPEN else -24)
    c = d * (r + 8)
    hue, trim = ((C, B), (B, C), (C, A))[k % 3]
    P = lambda x, y, z: c + s * x + v * y + d * z
    w.part = "boat"
    L = 17
    for i in range(7):
        x = (15, 24, 27, 27, 27, 25, 17)[i]
        for z in (-1, 1):
            w.plate(P(z * x, (i - 3) * L * 1.15, 9), W.unit(s * z), v, (24, 8, L * 1.1), hue)
        w.plate(P(0, (i - 3) * L * 1.15, 20), d, v, (x * 1.8, 6, L * 1.1), W.BLUE)
    for i in range(4):
        for z in (-1, 1):
            w.plate(P(z * 18, (i - 2) * L * 1.15 + 6, 36), s * z, v, (26, 6, L * 1.1), trim if i % 2 else W.BLUE)
        w.plate(P(0, (i - 2) * L * 1.15 + 6, 52), d, v, (44, 7, L * 1.1), hue)
    w.plate(P(0, 26, 64), s, d, (10, 10, 22), trim)
    w.part = "teapot"
    w.plate(P(0, -14, 63), d, v, (16, 15, 16), C if hue != C else A)
    w.plate(P(0, -1, 65), d, v + d * 0.6, (5, 5, 14), C if hue != C else A)
    w.part = "people"
    person(w, P(0, -58, 22), d, v, (A, C, B)[k % 3], (C, B, A)[k % 3], ((0.3, 1.0), (2.6, 0.4), (0.5, 0.5))[k % 3], 0.62)


def cast(w):
    for k in range(N):
        if k % 5 != 3:
            boat(w, k)
        d, v, s = lie((k + 0.93) / N)
        w.part = "people"
        if k % 2 == 0:                                            # somebody has to push
            person(w, d * (level(k) + 30) + s * 112, d, v, (B, C, A)[k // 2 % 3], (C, A, B)[k // 2 % 3], (1.5, 1.5), 0.85)
    d, v, s = lie((OPEN + 0.5) / N)
    for j in range(3):
        person(w, d * (level(OPEN) + 30) + s * (-88) + v * (j - 1) * 44, d, s, (C, A, B)[j], (A, B, C)[j], ((2.8, 2.8), (0.3, 1.6), (2.6, 0.2))[j], 0.95)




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
    """Fields with hedges, and the river that all of it comes from."""
    def hue(lat, q):
        if abs(lat - 0.5 * math.sin(2 * q) - 0.12 * math.sin(5 * q)) < 0.085:
            return A, 4
        if (int((lat + 2) / 0.42) + int(q / 0.52)) % 3 == 0 and abs(lat) < 1.2:
            return B, 0
        return W.BLUE, 0
    ball(w, 34, 12, hue)


def build(w):
    cast(w)
    for k in range(N):
        lock(w, k)
    core(w)
    land.first(w, "teapot", "people", "boat", "gate", "water", "side", "fall", "core")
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




def go(k, up, side, k2, up2, fov):
    d, v, s = lie(k / N)
    e, _, _ = lie(k2 / N)
    return look(d * (LOW + (HIGH - LOW) * k / N + up) + s * side, e * (LOW + (HIGH - LOW) * k2 / N + up2), fov, d)


SHOTS = {
    "whole": look(Y * 330 + X * 740 + Z * 760, Y * 0, 108, Y),
    "climb": go(4.0, 110, 0, 6.4, 40, 104),
    "gates": go(9.6, 130, 90, 11.2, 20, 96),
    "open": go(OPEN - 0.8, 150, 70, OPEN + 0.7, 0, 96),
    "top": go(20.5, 90, -60, 17.2, 0, 104),
    "under": go(3.0, -30, 230, 5.4, 60, 100),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Impossiblestairs", "cytoplasm": ("Boat", "streams"), "sky": "Vigil"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.3},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Foxglove", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Time", 4), ("Swallow", "Space", 4), ("Crane", "Mass", 3), ("Firefly", "Charge", 4))]
HIVES = []

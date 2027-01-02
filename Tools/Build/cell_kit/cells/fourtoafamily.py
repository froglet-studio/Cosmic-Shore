"""A bowl of small salt ponds in steps, each one a different colour, with the core at the bottom.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fourtoafamily"
SEED = 3380
NAME = "Every Family Has Four"
DESCRIPTION = "There is one small warm spring at the top, and it is saltier than the sea, and nobody knows why, since the sea is nowhere near here. They let it run along a ditch, and out of the ditch into a pond about as big as a kitchen, and shut the hole with a stone, and wait. The sun does the rest. There are some hundreds of ponds, all the way round and all the way down, and every one is a colour of its own, because each of them was filled on a different day. Every family has four. Nobody has more than four. When somebody marries they are given one. Go in over the rim, and down the steps, with a pond on your left the whole way, to where the people are raking."
ORIGIN = {
    "maker": "one small spring that is saltier than the sea",
    "today": "ponds down to the bottom, and all of them on a different day",
    "needs": "three weeks without rain",
}
G0 = 456.0
H = W.frame([0.26, 0.93, 0.26], [0.94, -0.18, -0.29])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


STEPS = 12
IN, OUT = 560.0, 1004.0


def step(k):
    """How far out a step is, and how high."""
    f = k / (STEPS - 1)
    return IN + (OUT - IN) * f, -330 + 640 * f ** 1.25


def ditches():
    return [math.tau * (i + 0.5) / 5 for i in range(5)]


def ponds(w):
    rng = np.random.default_rng(3380)
    wide = (OUT - IN) / (STEPS - 1)
    last = None
    for k in range(STEPS):
        r, y = step(k)
        n = round(math.tau * r / 47)
        i, hue = 0, W.BLUE
        left = 0
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            o, t = frame(q)
            if min(abs((q - d + math.pi) % math.tau - math.pi) for d in ditches()) * r < 34:
                left = 0
                continue
            first = left == 0
            if first:                                             # a new pond, and its colour
                left = int(rng.integers(4, 9))
                hue = [h for h in (A, B, C, A, B, C, W.BLUE) if h != hue][int(rng.integers(0, 5))]
            left -= 1
            w.part = "pond"
            if first:
                w.plate(o * r + Y * (y + 5), Y, o, (13, 24, wide * 0.9), W.BLUE)   # the wall between two of them
                continue
            w.plate(o * r + Y * y, Y, t, (wide * 0.72, 10, math.tau * r / n * 0.96), hue)
            w.part = "wall"                                       # and the wall on the low side, with salt down the front
            w.plate(o * (r - wide * 0.44) + Y * (y - 13), o, t, (44, 10, math.tau * r / n * 0.96), W.BLUE)
            if (3 * i + k) % 41 == 0 and k < STEPS - 1:
                w.sow(o * (r + 4) + Y * (y + 8), Y, (W.BED, W.CLIMB, W.LEDGE)[k % 3])


def water(w):
    """Five ditches from the top to the bottom, and the spring that they all come from."""
    w.part = "ditch"
    for d in ditches():
        o, t = frame(d)
        for k in range(STEPS - 1):
            (r0, y0), (r1, y1) = step(k), step(k + 1)
            a, b = o * r0 + Y * y0, o * r1 + Y * y1
            for z in (-1, 0, 1):
                w.plate((a + b) / 2 + t * z * 18, np.cross(t, b - a), b - a, (15, 10 if z == 0 else 26, np.linalg.norm(b - a) * 0.97), A if z == 0 else W.BLUE)
    w.part = "rim"
    r, y = OUT + 40, step(STEPS - 1)[1] + 22
    n = 128
    for i in range(n):
        o, t = frame(math.tau * i / n)
        w.plate(o * r + Y * y, Y, t, (30, 12, math.tau * r / n * 0.95), A)


def folk(w):
    rng = np.random.default_rng(7)
    for i in range(14):
        k = int(rng.integers(0, STEPS - 1))
        q = ditches()[i % 5] + 0.2 + 0.85 * rng.random()
        r, y = step(k)
        o, t = frame(q)
        c = o * r + Y * (y + 7)
        if i % 2:                                                 # a heap of salt, that has been raked up
            w.part = "heap"
            for g in range(4):
                m = 6
                rr = (24, 17, 10, 4)[g]
                for j in range(m):
                    s = math.tau * (j + 0.5 * (g % 2)) / m
                    e = o * math.cos(s) + t * math.sin(s)
                    w.plate(c + e * rr * 0.8 + Y * (7 + 13 * g), W.unit(e + Y * 0.8), t * math.cos(s) - o * math.sin(s), (17, 7, math.tau * max(rr, 7) / m * 0.9), W.BLUE if g else C)
        else:
            w.part = "people"
            person(w, c, Y, (t, -t, -o)[i % 3], (B, A, C)[i // 2 % 3], C, ((1.4, 1.4), (0.3, 1.5), (0.3, 0.3))[i // 2 % 3], 0.95)
            if i % 3 != 2:
                f = (t, -t)[i % 3]
                w.plate(c + f * 62 + Y * 34, o, W.unit(f * 1.0 - Y * 0.55), (6, 6, 92), W.BLUE)
                w.plate(c + f * 104 + Y * 11, f, o, (12, 7, 40), C)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 1.6) * 10) % 5 else (C, 0))


def build(w):
    folk(w)
    water(w)
    ponds(w)
    core(w)
    air.fill(w, "bucket", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="parcel")
    land.first(w, "people", "heap", "ditch", "pond", "wall", "rim", "core")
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
    "whole": look(frame(0.4)[0] * 560 + Y * 1010, Y * -60, 106, frame(0.4)[0] * -1),
    "inside": look(frame(3.6)[0] * 560 + Y * 420, frame(0.4)[0] * 860 + Y * 40, 106, Y),
    "steps": look(frame(1.0)[0] * 760 + Y * 420, frame(1.75)[0] * 760 - Y * 60, 104, Y),
    "low": look(frame(2.2)[0] * 640 - Y * 120, frame(3.0)[0] * 880 + Y * 100, 104, Y),
    "under": look(frame(4.6)[0] * 800 - Y * 720, Y * -40, 106, Y),
    "ditch": look(frame(ditches()[2])[0] * 560 + Y * 20, frame(ditches()[2])[0] * 960 + Y * 160, 100, Y),
}
PARTS = {"nucleus": "Signposts", "membrane": "Welldeep", "cytoplasm": ("Waterside", "even"), "sky": "Croakers"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gerris", "Time", 4), ("Matamata", "Charge", 4), ("Catfish", "Mass", 4), ("Triturus", "Space", 4), ("WaterBug", "Space", 4))]
HIVES = []

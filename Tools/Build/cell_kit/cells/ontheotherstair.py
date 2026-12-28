"""Two staircases wound into each other round one tower, so that nobody meets anybody.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "ontheotherstair"
SEED = 3124
NAME = "She Must Be on the Other Stair"
DESCRIPTION = "There is a castle with two staircases in one tower. They wind round and round in the same space, one inside the turns of the other, and they never touch, so that somebody going up and somebody coming down can wave across the middle all the way and never once meet. It was a very clever idea. Two people arranged to meet on the stairs at noon. Fly up between one flight and the next, all the way round the core, and out between the columns and back in."
ORIGIN = {
    "maker": "a king with a great many visitors to keep apart",
    "today": "two ways up here always join somewhere",
    "needs": "two roads that share one turn and never cross",
}
G0 = 456.0
H = W.frame([0.28, 0.42, 0.86], [-0.22, 0.89, -0.40])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

IN, OUT = 506.0, 700.0
RISE = 1500.0
TURNS = 2.0
STEPS = 84


def place(a, r, y):
    return (X * math.cos(a) + Z * math.sin(a)) * r + Y * y


def stair(w, k):
    hue = (A, C)[k]
    for i in range(STEPS):
        t = (i + 0.5) / STEPS
        a = math.tau * TURNS * t + math.pi * k
        y = RISE * (t - 0.5)
        o, v = place(a, 1, 0), W.unit(place(a + 0.01, 1, 0) - place(a, 1, 0))
        turn = math.tau * TURNS / STEPS
        w.part = "step"
        for j in range(3):
            r = IN + (OUT - IN) * (j + 0.5) / 3
            w.plate(o * r + Y * y, Y, o, (turn * r * 0.93, 10, (OUT - IN) / 3 * 0.95), hue if (i + j) % 4 else W.BLUE)
        w.part = "riser"
        w.plate(o * (IN + OUT) / 2 - v * turn * 300 + Y * (y - 8), v, o, (9, 6, OUT - IN - 12), hue)
        if i % 2 == 0:                                            # a rail on the inside, and little posts
            w.part = "rail"
            slope = W.unit(v * turn * IN + Y * RISE / STEPS)
            w.plate(o * (IN - 4) + Y * (y + 48), o, slope, (9, 12, 2 * math.hypot(turn * IN, RISE / STEPS) * 0.95), hue)
            w.plate(o * (IN - 4) + Y * (y + 24), o, Y, (9, 9, 38), W.BLUE)
            slope = W.unit(v * turn * OUT + Y * RISE / STEPS)
            w.plate(o * (OUT + 4) + Y * (y + 30), o, slope, (54, 9, 2 * math.hypot(turn * OUT, RISE / STEPS) * 0.95), hue)


def tower(w):
    """Columns up the outside, all the way."""
    n = 16
    for j in range(n):
        a = math.tau * (j + 0.5) / n
        o = place(a, 1, 0)
        v = np.cross(Y, o)
        w.part = "column"
        m = 15
        for i in range(m):
            y = -RISE / 2 - 20 + (RISE + 40) * (i + 0.5) / m
            fat = 38 if i % 5 in (0,) else 26
            w.plate(o * (OUT + 26) + Y * y, o, Y, (fat, fat, (RISE + 40) / m * 0.95), B)
    w.part = "crown"                                              # a lantern on the roof, open at the top
    for s in (-1, 1):
        for i in range(48):
            a = math.tau * i / 48
            o = place(a, 1, 0)
            w.plate(o * (OUT + 22) + Y * s * (RISE / 2 + 38), Y, np.cross(Y, o), (74, 22, math.tau * (OUT + 22) / 48 * 0.95), B if i % 3 else W.BLUE)
            if i % 2 == 0:
                w.plate(o * (OUT + 40) + Y * s * (RISE / 2 + 68), o, Y, (36, 18, 38), B)
        for i in range(8):
            a = math.tau * i / 8 + 0.2
            for g in range(5):
                x = g / 4
                r, y = 690 - 500 * x ** 1.5, 58 + 196 * math.sin(x * 1.45)
                b = min(1.0, x + 0.12)
                q = place(a, 690 - 500 * b ** 1.5, 0) + Y * s * (RISE / 2 + 58 + 196 * math.sin(b * 1.45))
                p = place(a, r, 0) + Y * s * (RISE / 2 + y)
                if np.linalg.norm(p) > 1085:
                    continue
                w.plate(p, np.cross(place(a, 1, 0), Y), q - p, (15, 15, 100), C if s > 0 else A)


def cast(w):
    w.part = "people"
    for k in range(2):
        for i in range(17):
            t = (i + 0.5) / 17
            if k == 1 and i == 8 or k == 0 and i == 8:
                continue
            a = math.tau * TURNS * t + math.pi * k
            o = place(a, 1, 0)
            v = np.cross(o, Y)
            v = v if (place(a + 0.01, 1, 0) - place(a, 1, 0)) @ v > 0 else -v
            y = RISE * (t - 0.5) + 8
            way = v if k == 0 else -v
            r = IN + 60 + 74 * (i % 2)
            person(w, o * r + Y * y, Y, way, (C, A)[k] if i % 3 else B, B if i % 3 else (A, C)[k], ((1.2, 0.3), (0.3, 1.2), (2.7, 0.3))[i % 3], 1.0)
    w.part = "noon"                                               # the two of them, exactly opposite, both leaning out
    for k in range(2):
        a = math.tau * TURNS * 0.5 + math.pi * k
        o = place(a, 1, 0)
        person(w, o * (OUT - 30) + Y * 8, Y, o, (C, A)[k], B, ((2.2, 0.9), (0.9, 2.2))[k], 1.5)
        w.plate(o * (OUT - 6) + Y * 118 + np.cross(Y, o) * 36, o, Y, (30, 8, 30), B)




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
    """A tiled floor for a ball, and a clock that says noon on each pole."""
    def hue(lat, q):
        if abs(lat) > 1.12:
            return (C if abs(math.sin(6 * q)) < 0.26 and abs(lat) < 1.35 else W.BLUE), 0
        return W.BLUE, 0
    ball(w, 34, 12, hue)


def build(w):
    cast(w)
    for k in range(2):
        stair(w, k)
    tower(w)
    core(w)
    land.first(w, "noon", "people", "step", "rail", "column", "crown", "riser", "core")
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




def on(k, t, r, up, t2, r2, up2, fov, k2=None):
    a, b = math.tau * TURNS * t + math.pi * k, math.tau * TURNS * t2 + math.pi * (k if k2 is None else k2)
    return look(place(a, r, RISE * (t - 0.5) + up), place(b, r2, RISE * (t2 - 0.5) + up2), fov, Y)


SHOTS = {
    "whole": look(Z * 930 + X * 420 + Y * 330, X * 0, 112, Y),
    "climb": on(0, 0.30, 600, 90, 0.42, 600, 30, 106),
    "noon": look(place(math.tau * TURNS * 0.5 + 0.35, 960, 110), place(math.tau * TURNS * 0.5, 680, 60), 92, Y),
    "down": look(Y * 960 + X * 330, -Y * 100 + X * 420, 106, Z),
    "between": on(1, 0.52, 530, 60, 0.66, 640, 0, 108),
    "out": on(0, 0.70, 1010, 60, 0.62, 600, 0, 100),
}
PARTS = {"nucleus": "Helterskelter", "membrane": "Castlecut", "cytoplasm": ("Topofthestairs", "streams"), "sky": "Vigil"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.3},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Trumpet", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 4), ("Silkmoth", "Time", 4), ("Hummingbird", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []

"""Somebody wanted to see if there was an echo.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "smallshout"
SEED = 2917
NAME = "It Was Only a Small Shout"
DESCRIPTION = "There was a great deal of snow on the top of the core and it had been there all winter without any trouble. Then somebody at the bottom put both hands up and shouted hello, to see if there was an echo. The snow has cracked right across at the top, in blocks as big as houses, and all of it is on its way down, on every side at once, with a great rolling front as high as a church. Nine people on skis are going a good deal faster than they knew they could. There was an echo. Fly along the front of it, under the curl, and then up through the smoke to see where it broke."
ORIGIN = {
    "maker": "a whole winter of snow, and one hello",
    "today": "nothing here is ever piled up steeply enough to go",
    "needs": "steep ground, a weak layer, and somebody who could not resist it",
}
G0 = 456.0
H = W.frame([0.26, 0.44, 0.86], [-0.30, 0.88, -0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
FRONT = 0.02


def on(a, e):
    return (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)


def edge(a):
    """How far down it has got. It has gone faster in some places."""
    return FRONT + 0.10 * math.sin(3 * a + 0.5) + 0.05 * math.sin(7 * a)


def billow(a, q):
    """How far the cloud stands out from its own middle: boils on boils."""
    return 104 + 34 * abs(math.sin(4.5 * a + 1.1 * math.sin(2 * q))) * abs(math.cos(1.5 * q + 2 * a)) + 13 * math.sin(17 * a + 3 * q)


def front(w):
    """One rolling front, curled right over at the top, all the way round."""
    w.part = "front"
    n, m = 84, 15

    def skin(a, q):
        d = on(a, edge(a))
        down = W.unit(-Y + d * (Y @ d))
        r = billow(a, q)
        return d * (G0 + 128) + down * r * math.cos(q) * 0.92 + d * r * math.sin(q) * 1.16
    for i in range(n):
        for j in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            q = -1.15 + 4.25 * (j + 0.5) / m
            h = 0.004
            p = skin(a, q)
            e1, e2 = (skin(a + h, q) - skin(a - h, q)) / (2 * h), (skin(a, q + h) - skin(a, q - h)) / (2 * h)
            o = W.unit(np.cross(e1, e2))
            d = on(a, edge(a))
            if o @ (p - d * (G0 + 128)) < 0:
                o = -o
            r = billow(a, q)
            w.plate(p, o, W.unit(e2), (min(np.linalg.norm(e1), 640) * math.tau / n * 0.92, 11, np.linalg.norm(e2) * 4.25 / m * 0.90), W.BLUE if r > 128 else A if r > 108 else B)


def smoke(w):
    """What hangs behind it."""
    w.part = "smoke"
    for i in range(5):
        n = 26 - 4 * i
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            d = on(a, edge(a) + 0.16 + 0.15 * i)
            for z in range(3):
                b = 1.3 * j + 2 * z + i
                q = W.unit(d + W.tangent_pair(d)[0] * 0.7 * math.cos(b) + W.tangent_pair(d)[1] * 0.7 * math.sin(b))
                w.plate(d * (G0 + 290 + 70 * z + 22 * math.sin(b) - 30 * i), q, W.unit(np.cross(q, Y)), (22, 8, 44), W.BLUE if z else A)


def slab(w):
    """Where it broke: a step right round, and the blocks sliding away below it."""
    w.part = "slab"
    for i in range(4):
        e = 0.52 + 0.17 * i
        n = max(7, round(math.tau * G0 * math.cos(e) / 92))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n + 0.03 * i
            tip = (0.34 - 0.10 * i) * math.sin(2.3 * j + i)
            d = on(a, e + 0.03 * math.sin(4 * a))
            s = np.cross(Y, d) / max(1e-6, np.linalg.norm(np.cross(Y, d)))
            up = W.unit(d + s * tip + Y * 0.12 * math.cos(j))
            f = W.unit(np.cross(s, up))
            s = np.cross(up, f)
            c = d * (G0 + 30)
            w.plate(c + up * 22, up, s, (62, 10, 74), W.BLUE if (i + j) % 3 else A)
            for z in (-1, 1):
                w.plate(c + f * z * 33, f * z, s, (38, 9, 74), C if z * (f @ Y) < 0 else B)
                w.plate(c + s * z * 39, s * z, f, (38, 9, 56), B)
    w.part = "cliff"
    n = 34
    for j in range(n):
        a = math.tau * j / n
        e = 1.10 + 0.045 * math.sin(5 * a) + 0.03 * (j % 2)
        d = on(a, e)
        down = W.unit(-Y + d * (Y @ d))
        for h in range(2):
            w.plate(d * (G0 + 18 + 38 * h), down, d, (math.tau * G0 * math.cos(e) / n * 0.96, 11, 36), C if h else B)


def skiers(w):
    for k in range(9):
        a = math.tau * k / 9 + 0.2
        e = edge(a) - 0.40 - 0.09 * (k % 3)
        d = on(a, e)
        down = W.unit(-Y + d * (Y @ d))
        s = np.cross(d, down)
        go = W.unit(down + s * (0.45 if k % 2 else -0.45))
        t = np.cross(d, go)
        w.part = "people"
        lean = W.unit(d + go * 0.35)
        person(w, d * (G0 + 14), lean, W.unit(go - lean * (go @ lean)), (C, A, C, B)[k % 4], (A, C, B, C)[k % 4], ((0.9, 0.9), (1.9, 0.7), (2.7, 2.7))[k % 3], 1.25)
        w.part = "ski"
        for z in (-1, 1):
            for i in range(2):
                w.plate(d * (G0 + 8) + t * z * 15 + go * (i * 62 - 30), d, go, (11, 6, 60), C if z > 0 else A)
        w.part = "track"
        for z in (-1, 1):
            last = None
            for i in range(9):
                u = i / 8
                p = on(a + (0.10 if k % 2 else -0.10) * math.sin(5 * u) * u - (0.05 if k % 2 else -0.05) * u, e + 0.03 + 0.24 * u) * (G0 + 7) + t * z * 13
                if last is not None:
                    w.plate((p + last) / 2, W.unit(p), p - last, (6, 6, np.linalg.norm(p - last) * 0.9), W.BLUE)
                last = p


def hello(w):
    w.part = "people"
    d = on(0.7, -1.40)
    f = W.unit(on(0.7, 0) - d * (on(0.7, 0) @ d))
    person(w, d * (G0 - 4), d, f, C, B, (2.45, 2.45), 1.9)
    w.part = "word"                                              # going out from here, all the way round
    for i in range(4):
        e = -1.12 + 0.13 * i
        n = 14 + 8 * i
        for j in range(n):
            if j % 4 == 3:
                continue
            a = math.tau * j / n
            q = on(a, e)
            w.plate(q * (G0 + 40 + 22 * i), W.unit(q - Y * 0.5), W.unit(np.cross(Y, q)), (10, 6, math.tau * G0 * math.cos(e) / n * 0.80), C if i % 2 else A)
    w.part = "pine"
    for k in range(34):
        a, e = 2.39996 * k, -0.50 - 0.50 * ((k * 0.618) % 1)
        q = on(a, e)
        a1, a2 = W.tangent_pair(q)
        for i in range(3):
            x = (27, 19, 10)[i]
            for j in range(4):
                b = math.tau * (j + 0.5 * i) / 4
                o = a1 * math.cos(b) + a2 * math.sin(b)
                w.plate(q * (G0 + 24 + 30 * i) + o * x * 0.8, W.unit(o + q * 0.4), W.unit(q - o * 0.4), (x, 6, 31), B)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    hello(w)
    skiers(w)
    front(w)
    slab(w)
    smoke(w)
    core(w)
    land.first(w, "people", "ski", "cliff", "slab", "front", "word", "track", "pine", "smoke", "core")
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
    "whole": look(on(0.7, -0.30) * 1130, X * 0, 92, Y),
    "chase": look(on(0.9, -0.62) * 640, on(1.05, 0.0) * 640, 100, on(0.9, -0.5)),
    "under": look(on(2.2, -0.30) * 590, on(2.9, 0.0) * 690, 102, on(2.2, -0.3)),
    "broke": look(on(4.0, 0.85) * 860, on(3.4, 0.75) * 500, 94, Y),
    "hello": look(on(0.7, -1.05) * 640 + on(2.27, 0) * 170, on(0.7, -1.40) * 560, 90, on(0.7, -1.3)),
    "above": look(Y * 1120, X * 0, 90, X),
}
PARTS = {"nucleus": "Masks", "membrane": "Pawprints", "cytoplasm": ("Snowmen", "streams"), "sky": "Notfinished"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Space", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 4), ("Swallow", "Space", 5), ("Firefly", "Charge", 4), ("Ram", "Mass", 3))]
HIVES = []

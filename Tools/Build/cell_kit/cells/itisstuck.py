"""A very long ship that has got stuck across a canal, and everybody else in the queue.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisstuck"
SEED = 3640
NAME = "It Is Stuck"
DESCRIPTION = "It is four hundred metres long, and the canal is not that wide. There was some wind. Now the front of it is in one bank and the back of it is in the other, and it fits exactly, and nothing can go past. There are three hundred ships behind it. They have got sofas on, and sheep, and the thing that you ordered. The whole world has stopped to look. Somebody has sent a digger. It is quite a small digger. The man in the digger has been told to take his time, and he is the only person in the world who is having a good week. On the sixth day there will be a very big moon and the water will come up. Go down the queue, and see if you can find a way past."
ORIGIN = {
    "maker": "some wind",
    "today": "a very long ship, and a canal that is not that wide",
    "needs": "the moon",
}
G0 = 456.0
H = W.frame([0.26, 0.91, 0.32], [0.93, -0.18, -0.32])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


R = 668.0                         # the water, all round the world
HALF = 104.0
STUCK = 0.9                       # where it is, in radians round


def ways(q):
    """On the water: a place, up, the way on, and across. The canal does not go quite straight."""
    p = at(q, R, 0.16 * math.sin(2 * q + 0.4))
    p2 = at(q + 0.004, R, 0.16 * math.sin(2 * (q + 0.004) + 0.4))
    u = W.unit(p)
    f = W.unit(p2 - p)
    return p, u, f, np.cross(u, f)


def canal(w):
    n = 104
    for i in range(n):
        p, u, f, s = ways(math.tau * (i + 0.5) / n)
        L = math.tau * R / n * 1.0
        w.part = "water"
        for j in range(4):
            w.plate(p + s * HALF * (2 * (j + 0.5) / 4 - 1), u, f, (HALF / 2 * 0.94, 10, L), A)
        for z in (-1, 1):
            w.part = "bank"
            w.plate(p + s * z * (HALF + 22) + u * 18, W.unit(u - s * z * 0.9), f, (54, 11, L * 0.97), W.BLUE)
            w.part = "sand"
            for g in range(3):
                h = 40 + 13 * math.sin(0.55 * i + 1.7 * g + z) - 20 * g
                w.plate(p + s * z * (HALF + 74 + 66 * g) + u * h, W.unit(u + s * z * 0.22), f, (62, 10, L * 0.97), W.BLUE if g % 2 == 0 else C)
            if i % 10 == 4:
                w.sow(p + s * z * (HALF + 74) + u * 46, u, (W.BED, W.CLIMB, W.LEDGE)[i // 10 % 3])


def ship(w, p, u, f, s, long, wide, high, hue, stacks, part="ship"):
    """A box with a point on it, and boxes on that. All of one ship is one colour, and each heap of boxes is another."""
    w.part = part
    m = max(4, round(long / 52))
    for i in range(m):
        x = -long / 2 + long * (i + 0.5) / m
        near = max(0, (x / (long / 2) - 0.66) / 0.34)             # the front comes to a point
        b = wide / 2 * (1 - 0.92 * near ** 1.5)
        for z in (-1, 1):
            for h in range(2):
                w.plate(p + f * x + s * z * (b * (0.88 + 0.12 * h)) + u * (high * (h + 0.5) / 2 - 14), W.unit(s * z + f * 0.7 * near ** 0.5), f - s * z * 0.75 * near ** 0.5, (high / 2 * 0.95, 9, long / m * 1.0), hue if h else W.BLUE)
        w.plate(p + f * x + u * (high - 18), u, f, (max(12, 2 * b * 0.94), 8, long / m * 0.96), W.BLUE)
    w.plate(p - f * (long / 2) + u * (high / 2 - 14), f, s, (high, 9, wide * 0.94), hue)
    c = p - f * long * 0.30 + u * (high - 14)                     # where the captain is, not saying much
    for h in range(4):
        for d, e, a, b in ((f, s, 17, wide * 0.40), (-f, s, 17, wide * 0.40), (s, f, wide * 0.40, 17), (-s, f, wide * 0.40, 17)):
            w.plate(c + d * a + u * (14 + 27 * h), d, e, (25, 7, 2 * b), W.BLUE if h % 2 == 0 else hue)
    w.part = "box"
    for i, (x, tall, col) in enumerate(stacks):
        for h in range(tall):
            for j in range(3):
                w.plate(p + f * x * long + s * (j - 1) * wide * 0.30 + u * (high + 4 + 27 * h), u, f, (wide * 0.28, 24, 47), col if (h + j + i) % 5 else W.BLUE)


def stuck(w):
    p, u, f, s = ways(STUCK)
    a = 0.56                                                      # it is as long as this, and no longer
    d = f * math.cos(a) + s * math.sin(a)
    e = np.cross(u, d)
    ship(w, p + u * 10, u, d, e, 452, 84, 78, B, ((-0.42, 3, C), (-0.17, 6, A), (-0.05, 6, C), (0.07, 5, A), (0.19, 6, C), (0.31, 3, A)))
    nose = p + d * 236 + u * 26
    w.part = "heap"                                               # what it has pushed up with its nose
    for i in range(16):
        g = math.pi * (i + 0.5) / 16 - math.pi / 2
        v = d * math.cos(g) + e * math.sin(g)
        for h in range(2):
            w.plate(nose + v * (44 + 24 * h) + u * (16 - 13 * h), W.unit(v * 0.7 + u), np.cross(u, v), (30, 11, 21), C)
    w.part = "digger"                                             # it is quite a small digger
    c = nose + d * 100 - e * 46 + u * 14
    g = W.unit(nose - c - u * ((nose - c) @ u))
    r = np.cross(u, g)
    for z in (-1, 1):
        w.plate(c + r * z * 15 + u * 7, r, g, (14, 11, 46), W.BLUE)
    w.plate(c + u * 23 - g * 5, u, g, (32, 17, 32), B)
    w.plate(c + u * 43 + g * 1 + r * 6, u, g, (17, 21, 19), A)
    for x, y, v in ((20, 47, g + u * 0.9), (44, 50, g - u * 0.8), (57, 30, u * -1 + g * 0.2)):
        w.plate(c + g * x + u * y - r * 7, r, v, (9, 8, 31), B)
    w.plate(c + g * 58 + u * 13 - r * 7, g, r, (17, 13, 24), W.BLUE)


def queue(w):
    hues = (A, C, B)
    for i in range(9):
        q = STUCK - 0.68 - 0.40 * i if i < 6 else STUCK + 0.72 + 0.42 * (i - 6)
        p, u, f, s = ways(q)
        if i >= 6:
            f, s = -f, -s                                         # and the ones who were coming the other way
        kind = i % 3
        long, wide = (210, 60) if kind == 0 else (176, 54) if kind == 1 else (230, 64)
        a, b = hues[(i + 1) % 3], hues[(i + 2) % 3]
        ship(w, p + u * 9 + s * 12 * math.sin(2 * i), u, f, s, long, wide, 48, hues[(i + (kind > 0)) % 3] if hues[(i + (kind > 0)) % 3] != A else B, ((0.0, 3, a), (0.20, 2, b)) if kind != 1 else ((0.05, 1, W.BLUE),))
        if kind == 1:                                             # sheep
            w.part = "sheep"
            for j in range(6):
                c = p + u * 66 + f * (-24 + 26 * (j % 3)) + s * (15 * (1 if j < 3 else -1) + 12 * math.sin(2 * i))
                w.plate(c + u * 22, u, f, (13, 15, 20), W.BLUE)
                w.plate(c + u * 28 + f * 13, f, u, (8, 8, 10), B)


def folk(w):
    p, u, f, s = ways(STUCK)
    w.part = "people"
    for i, (x, z, arms) in enumerate(((-250, 1, (0.3, 2.8)), (-205, 1, (0.3, 0.3)), (-160, 1, (1.4, 1.4)), (185, -1, (0.3, 0.3)), (232, -1, (2.8, 2.8)))):
        p2, u2, f2, s2 = ways(STUCK + x / R)
        c = p2 + s2 * z * (HALF + 78) + u2 * 50
        person(w, c, u2, W.unit(p - c - u2 * ((p - c) @ u2)), (B, A, C)[i % 3] if i % 3 != 2 else W.BLUE, (A, B, W.BLUE)[i % 3], arms, 0.72)
    for i, (x, z) in enumerate(((330, 1), (392, 1), (-330, -1))): # camels, who have seen ships before
        p2, u2, f2, s2 = ways(STUCK + x / R)
        c = p2 + s2 * z * (HALF + 128) + u2 * 34
        w.part = "camel"
        g = -f2 if x > 0 else f2
        r = np.cross(u2, g)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + g * a * 21 + r * b * 9 + u2 * 23, r, u2, (9, 8, 46), B)
        w.plate(c + u2 * 56, u2, g, (24, 24, 62), B)
        w.plate(c + u2 * 78, u2, g, (17, 22, 24), B)
        w.plate(c + g * 40 + u2 * 72, r, W.unit(u2 + g * 0.6), (11, 11, 44), B)
        w.plate(c + g * 60 + u2 * 95, u2, g, (12, 13, 27), B)
    w.part = "moon"                                               # the moon, on its way
    c = ways(STUCK + 0.35)[0] * 1.0
    c = W.unit(c + Y * 420) * 1010
    v = W.unit(c)
    x, y = W.tangent_pair(v)
    for i, d in enumerate(W.fibonacci(64)):
        d = np.asarray(d, float)
        w.plate(c + d * 62, d, W.tangent_pair(d)[0], (28, 8, 28), W.BLUE if math.sin(3 * d[0] + 4 * d[1] + 1) < 0.5 else A)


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
    ball(w, 32, 12, lambda lat, q: (B, 0) if math.sin(7 * lat + 1.4 * math.sin(3 * q)) > 0.5 else (W.BLUE, 0))


def build(w):
    folk(w)
    stuck(w)
    queue(w)
    canal(w)
    core(w)
    air.fill(w, "parcel", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "people", "digger", "ship", "sheep", "camel", "box", "moon", "heap", "water", "bank", "sand", "core")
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




def over(q, up, side=0.0):
    p, u, f, s = ways(q)
    return p + u * up + s * side


SHOTS = {
    "whole": look(eye(-0.9, 640, 900), eye(-0.9, 200, 0), 106, Y),
    "stuck": look(over(STUCK - 0.52, 330, -60), over(STUCK, 40), 100, over(STUCK, 0)),
    "digger": look(over(STUCK + 0.62, 230, 60), over(STUCK + 0.30, 40, 120), 96, over(STUCK, 0)),
    "queue": look(over(STUCK - 2.0, 180, 70), over(STUCK - 1.3, 40), 104, over(STUCK - 1.6, 0)),
    "side": look(over(STUCK, 120, -420), over(STUCK, 90), 100, over(STUCK, 0)),
    "back": look(over(STUCK + 1.45, 210, -80), over(STUCK + 0.8, 40), 104, over(STUCK + 1, 0)),
}
PARTS = {"nucleus": "Chairs", "membrane": "Scrapyard", "cytoplasm": ("Fare", "streams"), "sky": "Slowcoaches"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Mass", 4), ("Fregata", "Space", 4), ("Balistoides", "Charge", 4), ("Calopteryx", "Time", 4), ("Catfish", "Mass", 4))]
HIVES = []

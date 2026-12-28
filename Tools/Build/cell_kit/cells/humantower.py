"""People standing on one another's shoulders nine storeys high, with a small child climbing to the top.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "humantower"
SEED = 3983
NAME = "Do Not Sneeze Down There"
DESCRIPTION = "Four hundred people hold up two hundred, who hold up sixteen, and so on for nine floors, and the top floor is six years old. It counts when a hand goes up."
ORIGIN = {
    "maker": "four hundred people, and somebody who is six",
    "today": "a tower with nothing in it but people",
    "needs": "nobody to sneeze",
}
G0 = 456.0
H = W.frame([0.95, 0.20, -0.24], [-0.18, 0.97, 0.15])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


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


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


def rise(d):
    return 467 + 2 * math.sin(5 * (d @ X)) + 2 * math.sin(6 * (d @ Y))


TALL = W.unit(Z * 0.96 + X * 0.24 - Y * 0.12)
OTHER = W.unit(-Z * 0.62 - X * 0.70 + Y * 0.36)


def stack(w, d, hue, hat, floors, K, lean):
    """Each of them is standing on somebody's shoulders, and thinking about that."""
    x, y = W.tangent_pair(d)
    up = W.unit(d + x * lean)
    c = d * (rise(d) + 5)
    top = c
    for h in range(floors):
        n = 4 if h < floors - 3 else (2, 1, 1)[h - floors + 3]
        q = c + up * 74 * K * h + x * lean * 9 * h * h * K
        R = (39 if n == 4 else 24 if n == 2 else 0) * K
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "tower"
            last = h == floors - 1
            person(w, q + e * R, up, -e if R else y, hue, hat, (0.4, 3.0) if last else (1.7, 1.7), K)
        top = q
    return top


def crowd(w, d, hue, hat, rings, K, gap):
    """And these are the ones who are holding that up. Nobody has ever taken a picture of them."""
    x, y = W.tangent_pair(d)
    for k in range(rings):
        t = (0.20 + 0.112 * k) * K
        n = max(6, round(math.tau * math.sin(t) * 470 / (47 * K)))
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n
            if gap and abs(math.remainder(a - gap, math.tau)) < 0.28:
                continue
            e = x * math.cos(a) + y * math.sin(a)
            p = W.unit(d * math.cos(t) + e * math.sin(t))
            v = turned(p, d - p)
            u = W.unit(p + v * 0.30)
            w.part = "crowd"
            person(w, p * (rise(p) + 4), u, turned(u, v), hue if (i + k) % 5 else W.BLUE, hat, (2.2 - 0.14 * k, 2.2 - 0.14 * k), K * 0.92)


def tall(w):
    stack(w, TALL, B, B, 9, 1.0, 0.03)


def other(w):
    """That one has one floor fewer, and it has begun to think."""
    stack(w, OTHER, C, C, 7, 0.90, -0.13)


def holding(w):
    crowd(w, TALL, B, C, 5, 1.0, 0)
    crowd(w, OTHER, C, A, 4, 0.95, 0)


def band(w):
    """The band has to play until everybody is down again. The tune is as long as it needs to be."""
    x, y = W.tangent_pair(TALL)
    for i in range(7):
        a = -0.72 + 0.12 * i + 0.4
        p = W.unit(TALL * math.cos(1.0) + (x * math.cos(a) + y * math.sin(a)) * math.sin(1.0))
        v = turned(p, TALL - p)
        s = np.cross(p, v)
        c = p * (rise(p) + 4)
        w.part = "band"
        person(w, c, p, v, A, W.BLUE, (1.9, 1.9), 1.05)
        if i % 3 == 1:
            w.part = "drum"
            for j in range(8):
                o = v * math.cos(math.tau * j / 8) + s * math.sin(math.tau * j / 8)
                w.plate(c + v * 52 + p * 44 + o * 25, o, p, (19, 7, 46), C if j % 2 else B)
        else:
            w.part = "pipe"
            for j in range(3):
                w.plate(c + v * (34 + 25 * j) + p * (72 - 10 * j), p, W.unit(v - p * 0.4), (8 + 5 * j, 8 + 5 * j, 24), C)


def hall(w):
    """The town hall goes all the way round. The mayor is on the balcony, pretending not to count floors."""
    n = 26
    for i in range(n):
        a = math.tau * i / n
        d = W.unit(np.cross(W.unit(np.cross(TALL, OTHER)), W.unit(TALL - OTHER)) * math.cos(a) + W.unit(np.cross(TALL, OTHER)) * math.sin(a))
        f = W.unit(TALL - OTHER)
        f = turned(d, f)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        W2 = 470 * math.tau / n / 2
        for z in (-1, 1):
            w.part = "arch"
            w.plate(c + s * z * (W2 - 11) + d * 36, f, d, (19, 44, 72), B if i % 2 else W.BLUE)
            w.plate(c + s * z * (W2 - 26) + d * 82, f, W.unit(d - s * z * 0.9), (17, 40, 36), C)
        w.part = "floor"
        w.plate(c + d * 101, d, s, (92, 10, W2 * 2.24), W.BLUE)
        for z in (-1, 1):
            w.part = "rail"
            w.plate(c + d * 117 + f * z * 44, f, s, (22, 7, W2 * 2.3), C if i % 2 else B)
            w.part = "wall"
            w.plate(c + d * 146 + s * z * W2 * 0.86, f, d, (26, 26, 78), B)
        w.plate(c + d * 196, f, s, (22, 26, W2 * 2.6), A if i % 2 else B)
        w.part = "roof"
        for z in (-1, 1):
            w.plate(c + d * 220 + f * z * 13, W.unit(d + f * z * 0.8), s, (38, 8, W2 * 2.7), C if i % 2 else B)
        if i % 2:
            z = 1 if i % 4 == 1 else -1
            w.part = "looking"
            person(w, c + d * 107 + f * z * 24, d, f * z, (B, C, W.BLUE)[i % 3], A, ((2.8, 2.8), (1.4, 1.4), (0.4, 2.9))[i % 3], 0.74)
        if i % 3 == 0:
            w.part = "flag"
            for j in range(4):
                w.plate(c + d * (318 - 15 * j * 0) + s * (16 + 24 * j) + f * 7 * math.sin(1.7 * j) + d * 0, W.unit(f + s * 0.4 * math.cos(1.7 * j)), s, (46, 5, 25), (C, B)[i // 3 % 2] if j % 2 else W.BLUE)
            w.part = "pole"
            w.plate(c + d * 285, f, d, (7, 7, 118), A)


def square(w):
    def paint(d, i, h):
        return ("square", A if (i + h) % 5 == 0 else (C if (i + h) % 5 == 2 else W.BLUE), (i * 5 + h * 3) % 23 == 0 and min(d @ TALL, d @ OTHER) < 0.6 and max(d @ TALL, d @ OTHER) < 0.72, 0)
    ground(w, rise, 28, paint, TALL)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    tall(w)
    other(w)
    band(w)
    holding(w)
    hall(w)
    square(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bell")
    land.first(w, "tower", "crowd", "band", "drum", "pipe", "looking", "rail", "wall", "arch", "floor", "roof", "flag", "pole", "square", "core")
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
    "whole": look(TALL * 760 + X * 560 - Y * 620, TALL * 560, 106, TALL),
    "up": look(TALL * 520 + W.tangent_pair(TALL)[0] * 210, TALL * 900, 110, TALL),
    "top": look(TALL * 1130 + W.tangent_pair(TALL)[0] * 150, TALL * 620, 100, W.tangent_pair(TALL)[1]),
    "other": look(OTHER * 760 + W.tangent_pair(OTHER)[0] * 430, OTHER * 640, 104, OTHER),
    "hall": look(W.unit(np.cross(TALL, OTHER)) * 760 + TALL * 330, W.unit(np.cross(TALL, OTHER)) * 560, 104, TALL),
    "far": look(-TALL * 200 + Y * 1000 + X * 300, TALL * 120, 108, TALL),
}
PARTS = {"nucleus": "Village", "membrane": "Bunting", "cytoplasm": ("Petal", "even"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dimetrodon", "Charge", 2), ("Diplodocus", "Time", 2), ("Protoceratops", "Space", 2), ("Leopard", "Mass", 1), ("Weta", "Time", 4))]
HIVES = []

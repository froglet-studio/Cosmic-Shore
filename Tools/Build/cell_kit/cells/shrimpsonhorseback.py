"""Fishermen in yellow coats catching shrimps in the sea, sitting on very large horses.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shrimpsonhorseback"
SEED = 4115
NAME = "The Horse Knows Where They Are"
DESCRIPTION = "Big horses walk up to their chests through the waves pulling a net behind them, with a basket on each side."
ORIGIN = {
    "maker": "the sea, at the place where it is up to a horse",
    "today": "a net with a horse at the front",
    "needs": "a bucket of tea, on the beach",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.27], [0.89, 0.04, 0.45])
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


UP = Y
F, S = X, Z                                                       # they are all walking towards F
R = 474.0


def at(a, b, r=1.0):
    return (UP * math.cos(a) + (F * math.cos(b) + S * math.sin(b)) * math.sin(a)) * r


def sea(d):
    """Rows of waves, all coming in from the F side."""
    t = math.atan2(d @ F, d @ UP)
    if d @ UP < -0.55:
        return R - 6
    v = (6.5 * t + 0.5 * math.sin(3 * (d @ S))) % math.tau / math.tau
    big = 0.45 + 0.55 * math.exp(-((t - 0.95) / 0.5) ** 2)
    return R - 18 + 74 * big * (v / 0.70 if v < 0.70 else (1 - v) / 0.30) ** 1.4 * math.sqrt(max(0.0, 1 - (d @ S) ** 2))


def spot(t, y):
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(y) + S * math.sin(y))
    f = turned(d, F * math.cos(t) - UP * math.sin(t))
    return d, f, np.cross(d, f)


def horse(w, t, y, k, K=2.15):
    d, f, s = spot(t, y)
    f = W.unit(f + s * 0.12 * math.sin(3 * k))
    s = np.cross(d, f)
    c = d * (R + 58 + 7 * math.sin(2 * k))
    col = B
    w.part = "horse"
    for i in range(3):
        w.plate(c + f * (i - 1) * 33 * K + d * (3 if i != 1 else 0), d, f, ((44, 40, 42)[i] * K, 44 * K, 31 * K), col)
    n = W.unit(f * 0.75 + d)
    for j in range(2):
        w.plate(c + f * 47 * K + d * 19 * K + n * (8 + 23 * j) * K, W.unit(f - d * 0.75), n, ((31 - 6 * j) * K, (33 - 6 * j) * K, 24 * K), col)
        w.plate(c + f * 34 * K + d * 30 * K + n * (8 + 23 * j) * K, s, n, (15 * K, 7 * K, 23 * K), W.BLUE if col is not W.BLUE else C)
    h = c + f * 47 * K + d * 19 * K + n * 54 * K
    w.plate(h + f * 19 * K - d * 5 * K, W.unit(d + f * 0.5), W.unit(f - d * 0.5), (21 * K, 23 * K, 50 * K), col)
    w.plate(h + f * 26 * K + d * 5 * K, W.unit(d + f * 0.5), W.unit(f - d * 0.5), (9 * K, 4 * K, 40 * K), W.BLUE if col is not W.BLUE else B)
    for m in (-1, 1):
        w.plate(h + d * 16 * K + s * m * 8 * K, f, d, (7 * K, 6 * K, 17 * K), col)
        w.part = "basket"
        for i in range(2):
            w.plate(c + s * m * 38 * K - f * (22 - 24 * i) * K + d * 8 * K, s, f, (40 * K, 20 * K, 22 * K), C if i else A)
        w.plate(c + s * m * 38 * K - f * 10 * K + d * 31 * K, d, f, (24 * K, 8 * K, 40 * K), W.BLUE)
        w.part = "horse"
    q = c + d * 27 * K                                            # and him, who has had the coat since 1961
    w.part = "coat"
    G = 1.8
    for m in (-1, 1):
        w.plate(q + s * m * 21 * G - d * 10 * G + f * 8 * G, s, W.unit(d + f * 0.4), (20 * G, 14 * G, 50 * G), C)
        w.plate(q + s * m * 25 * G + d * 40 * G + f * 14 * G, s, W.unit(f - d * 0.45), (13 * G, 12 * G, 44 * G), C)
    w.plate(q + d * 29 * G, f, d, (42 * G, 28 * G, 50 * G), C)
    w.plate(q + d * 66 * G, f, d, (23 * G, 23 * G, 22 * G), W.BLUE)
    w.plate(q + d * 79 * G - f * 4 * G, W.unit(d + f * 0.15), f, (40 * G, 8 * G, 46 * G), C)
    w.plate(q + d * 88 * G, d, f, (26 * G, 14 * G, 26 * G), C)
    net(w, t, y, k, K)
    for j in range(10):                                           # up to here in it
        g = math.tau * j / 10
        o = f * math.cos(g) * 1.75 + s * math.sin(g)
        w.part = "foam"
        w.plate(c - d * 24 + o * 41 * K, W.unit(d + o * 0.4), np.cross(d, W.unit(o)), (17, 9, 33), W.BLUE)


def net(w, t, y, k, K):
    for m in (-1, 1):
        for j in range(4):
            d, f, s = spot(t - 0.26 - 0.06 * j, y)
            w.part = "rope"
            w.plate(d * (R + 40 - 3 * j) + s * m * (46 + 16 * j), d, W.unit(f - s * m * 0.48), (7, 7, 32), C)
        d, f, s = spot(t - 0.50, y)
        w.part = "board"
        w.plate(d * (R + 32) + s * m * 106, W.unit(s + f * 0.3 * m), f, (52, 9, 40), A)
    for i in range(5):
        d, f, s = spot(t - 0.56 - 0.078 * i, y)
        r = 96 * (1 - 0.17 * i)
        n = 7
        for j in range(n):
            g = math.pi * (j + 0.5) / n
            o = s * math.cos(g) + d * math.sin(g) * 0.72
            w.part = "net"
            w.plate(d * (R + 14) + o * r, W.unit(o), turned(W.unit(o), s * -math.sin(g) + d * math.cos(g)), (7, 6, math.pi * r / n * 0.86), C if i % 2 else A)
            if j % 2 and i < 4:
                w.plate(d * (R + 14) + o * r * 0.93 - f * 19, W.unit(o), f, (6, 6, 32), C)
    for j in range(5):
        d, f, s = spot(t - 0.66 - 0.05 * j, y + 0.05 * math.sin(4 * j + k))
        shrimp(w, d * (R + 30 + 9 * (j % 3)), d, f, s, 0.9, j + k)


def shrimp(w, c, d, f, s, K, k):
    f = turned(d, f * math.cos(k) + s * math.sin(k))
    w.part = "shrimp"
    for i in range(4):
        g = 0.55 * (i - 1)
        v = f * math.cos(g) - d * math.sin(g)
        w.plate(c + f * (i - 1.5) * -11 * K + d * (4 - 3 * (i - 1.5) ** 2) * K, W.unit(np.cross(np.cross(f, d), v)), v, ((14 - 2 * i) * K, (12 - 1.5 * i) * K, 12 * K), C)
    for m in (-1, 1):
        w.plate(c + f * 34 * K + d * 9 * K, d, W.unit(f + np.cross(d, f) * m * 0.35 + d * 0.3), (2.6 * K, 2.6 * K, 32 * K), W.BLUE)


def fishing(w):
    k = 0
    for t, y in ((0.92, -0.42), (0.98, 0.42), (0.02, 0.0), (-0.12, -0.85), (-0.05, 0.85), (-1.0, 0.05)):
        horse(w, t, y, k)
        k += 1
    for k in range(34):                                           # the ones who heard them coming
        d, f, s = spot(1.45 + 0.6 * math.sin(1.9 * k), 0.95 * math.sin(2.7 * k + 1))
        shrimp(w, d * (sea(d) + 58 + 44 * (k % 3)), d, f, s, 1.35, 2.1 * k)
    for k in range(12):
        d, f, s = spot(-1.2 + 0.26 * k, 0.75 * math.sin(2.3 * k))
        c = d * (R + 300 + 60 * math.sin(3 * k))
        g = turned(d, f + s * math.sin(k))
        x = np.cross(d, g)
        w.part = "gull"
        w.plate(c, d, g, (14, 13, 40), W.BLUE)
        for m in (-1, 1):
            w.plate(c + x * m * 24 + d * 6, W.unit(d - x * m * 0.35), x, (18, 5, 36), W.BLUE)
            w.plate(c + x * m * 55 + d * 6, W.unit(d + x * m * 0.35), x, (12, 5, 30), B)


def beach(w):
    d0 = at(2.62, math.pi)                                        # tea
    for k in range(20):
        a = 0.14 + 0.055 * k
        g = 2.399963 * k
        d = W.unit(d0 + (S * math.cos(g) + turned(d0, UP) * math.sin(g)) * a * 0.62)
        f = turned(d, d0 - d + S * 0.01)
        s = np.cross(d, f)
        c = d * (R - 4)
        if k % 4 == 1:
            w.part = "hut"
            for m in (-1, 1):
                w.plate(c + s * m * 23 + d * 26, s, f, (50, 7, 58), (B, C, A)[k % 3])
                w.plate(c + f * m * 28 + d * 26, f, s, (50, 7, 42), W.BLUE)
                w.plate(c + s * m * 15 + d * 64, W.unit(d + s * m * 0.95), f, (44, 7, 68), (C, A, B)[k % 3])
        else:
            w.part = "person"
            person(w, c, d, f, (A, B, C)[k % 3], (C, W.BLUE, B)[k % 3], ((0.6, 1.5), (2.4, 0.6))[k % 2], 0.68)
    for j in range(6):
        g = math.tau * j / 6
        f = turned(d0, UP)
        o = f * math.cos(g) + np.cross(d0, f) * math.sin(g)
        w.part = "pot"
        w.plate(d0 * (R + 24) + o * 26, o, d0, (28, 8, 42), A)
        w.plate(d0 * (R - 1) + o * 24, d0, o, (9, 9, 36), C)

    def paint(d, i, h):
        if d @ UP < -0.55:
            return ("sand", W.BLUE if (i + h) % 3 else B, (i + 2 * h) % 2 == 0, 0)
        t = math.atan2(d @ F, d @ UP)
        v = (6.5 * t + 0.5 * math.sin(3 * (d @ S))) % math.tau / math.tau
        return ("sea", W.BLUE if v > 0.70 else A, abs(d @ S) > 0.55 and (i + 2 * h) % 4 == 0, 0)
    ground(w, sea, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    fishing(w)
    beach(w)
    core(w)
    air.fill(w, "crab", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "coat", "basket", "horse", "shrimp", "gull", "rope", "board", "net", "foam", "pot", "person", "hut", "sea", "sand", "core")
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
    "whole": look(W.unit(F * 0.62 + UP * 0.62 + S * 0.62) * 990, W.unit(UP + F * 0.45) * 560, 104, UP),
    "horse": look(spot(1.34, 0.02)[0] * 720, spot(0.92, 0.36)[0] * 610, 104, spot(1.2, 0.2)[0]),
    "net": look(spot(-0.50, 0.34)[0] * 640, spot(0.0, 0.0)[0] * 550, 104, spot(-0.3, 0.1)[0]),
    "beside": look(spot(0.62, -0.02)[0] * 690, spot(0.90, -0.42)[0] * 590, 104, spot(0.75, -0.2)[0]),
    "waves": look(spot(1.95, 0.42)[0] * 690, spot(1.35, 0.05)[0] * 510, 104, spot(1.6, 0)[0]),
    "far": look(-F * 820 + UP * 620 + S * 460, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Cattle", "membrane": "Holdthereins", "cytoplasm": ("Lobsterpot", "streams"), "sky": "Backintheday"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wobbegong", "Mass", 4), ("Megaptera", "Charge", 2), ("BoxJelly", "Space", 4), ("SpanishDancer", "Time", 4), ("Chimaera", "Space", 4))]
HIVES = []

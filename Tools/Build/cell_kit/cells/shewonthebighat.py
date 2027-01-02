"""Forty cows coming down from the mountain for the winter with crowns of flowers on their heads and enormous bells.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shewonthebighat"
SEED = 4097
NAME = "She Won the Big Hat Again"
DESCRIPTION = "A road with bends in it goes down through a village, and the whole herd is walking down it in one line. The one in front gave the most milk."
ORIGIN = {
    "maker": "a mountain with good grass on it until October",
    "today": "one road down, and everybody standing beside it",
    "needs": "the one who gave the most milk, in front",
}
G0 = 456.0
H = W.frame([0.23, 0.93, 0.29], [0.88, 0.02, 0.47])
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
S1, S2 = X, Z
R = 468.0


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def at(a, b, r=1.0):
    return (UP * math.cos(a) + around(b) * math.sin(a)) * r


TURNS = 2.6


def road(q):
    """q goes from 0 at the top to 1 at the bottom. The road does not go straight down, because nor do cows."""
    a = 0.13 + 2.35 * q ** 0.85
    b = 0.5 + math.tau * TURNS * q ** 0.72
    return at(a, b)


LANE = np.array([road(i / 600) for i in range(601)])


def hill(d):
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    b = math.atan2(d @ S2, d @ S1)
    z = 300 * max(0.0, 1 - a / 1.5) ** 1.25
    j = int(np.argmax(LANE @ d))
    q = math.acos(min(1.0, LANE[j] @ d))
    return R + z + 24 * math.sin(4 * b + 3 * a) * min(1.0, max(0.0, q - 0.11) * 7)


def way(q):
    d = road(q)
    f = turned(d, road(min(1, q + 0.004)) * hill(road(min(1, q + 0.004))) - road(max(0, q - 0.004)) * hill(road(max(0, q - 0.004))))
    return d * hill(d), d, f, np.cross(d, f)


def cow(w, q, k, K=1.0):
    p, u, f, s = way(q)
    p = p + u * 6
    col = (W.BLUE, B)[k % 2]
    w.part = "cow"
    for i in range(3):
        w.plate(p + u * 54 * K + f * (i - 1) * 32 * K, u, f, (46 * K, 42 * K, 30 * K), col if (i + k) % 3 else (B if col is W.BLUE else W.BLUE))
    for m in (-1, 1):
        for e in (-1, 1):
            x = 6 * math.sin(k + m * e)
            w.plate(p + s * m * 15 * K + f * (e * 34 + x) * K + u * 17 * K, f, W.unit(u - f * x * 0.03), (11 * K, 12 * K, 34 * K), W.BLUE if col is not W.BLUE else B)
    n = p + f * 60 * K + u * 74 * K
    w.plate(n, W.unit(u - f * 0.7), W.unit(f + u * 0.7), (24 * K, 26 * K, 34 * K), col)
    h = n + f * 26 * K + u * 12 * K
    w.plate(h + f * 8 * K, W.unit(f + u * 0.4), W.unit(u - f * 0.4), (26 * K, 22 * K, 38 * K), W.BLUE if col is not W.BLUE else col)
    w.plate(h + f * 22 * K - u * 14 * K, W.unit(f + u * 0.4), s, (15 * K, 13 * K, 21 * K), C)
    for m in (-1, 1):
        w.plate(h + s * m * 21 * K + u * 15 * K, u, W.unit(s * m + u * 0.4), (6 * K, 6 * K, 22 * K), W.BLUE)
    big = 1.75 if k == 0 else 0.75 + 0.35 * ((k * 0.618) % 1.0)
    for r in range(3):                                            # flowers, a mirror, some ribbon, and a small tree
        for j in range(3 - r + (1 if k == 0 else 0)):
            x = (j - (2 - r + (1 if k == 0 else 0)) / 2) * 17 * big
            w.part = "crown"
            w.plate(h + u * (32 + 17 * r * big) * K + s * x * K, f, W.unit(u + s * x * 0.01), (15 * big * K, 9 * K, 15 * big * K), (C, A, C, B)[(r + j + k) % 4])
    w.part = "bell"
    b = n - u * 30 * K + f * 6 * K
    r = (15 if k % 3 else 21) * K
    for j in range(5):
        g = math.tau * j / 5
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(b + o * r * 0.62, W.unit(o - u * 0.35), u, (r * 0.78, 4, r * 1.5), C)
    w.part = "cow"
    w.plate(p - f * 52 * K + u * 52 * K, f, W.unit(u + f * 0.2), (5 * K, 5 * K, 42 * K), B)


def herd(w):
    for k in range(34):
        cow(w, 0.90 - 0.0245 * k + 0.003 * math.sin(3 * k), k, 1.45 if k == 0 else 1.16)
    for k in range(9):                                            # somebody to every four cows, and they like it that way
        p, u, f, s = way(0.915 - 0.0980 * k)
        w.part = "person"
        person(w, p + u * 4 + s * (40 if k % 2 else -40), u, f, (C, A, B)[k % 3], (B, C, A)[k % 3], (0.7, 2.2), 0.74)
        w.part = "stick"
        w.plate(p + u * 60 + s * (70 if k % 2 else -70) + f * 8, s, W.unit(u + f * 0.2), (5, 5, 112), W.BLUE)


def village(w):
    done = []
    for k in range(120):
        q = 0.40 + 0.60 * ((k * 0.618) % 1.0)
        m = -1 if k % 2 else 1
        p, u, f, s = way(q)
        d = W.unit(p + s * m * 124)
        if np.max(LANE @ d) > math.cos(0.195) or any(d @ g > math.cos(0.235) for g in done):
            continue
        done.append(d)
        g = turned(d, p - d * np.linalg.norm(p))
        x = np.cross(d, g)
        c = d * (hill(d) - 4)
        n = len(done)
        for h in range(2):
            for e in (-1, 1):
                w.part = "house"
                w.plate(c + g * e * 32 + d * (20 + 38 * h), g, x, (36, 8, 84), (W.BLUE if h == 0 else (C, B, A)[n % 3]))
                w.plate(c + x * e * 42 + d * (20 + 38 * h), x, g, (36, 8, 58), W.BLUE if h == 0 else (C, B, A)[n % 3])
        w.part = "balcony"
        w.plate(c + g * 46 + d * 44, d, x, (22, 6, 86), B)
        for j in range(5):
            w.plate(c + g * 54 + x * (j - 2) * 17 + d * 53, g, x, (12, 10, 13), C if j % 2 else A)
        for e in (-1, 1):
            w.part = "roof"
            w.plate(c + x * e * 27 + d * 95, W.unit(d + x * e * 0.62), g, (68, 8, 100), (A, C, B)[n % 3])
        if n % 2:
            w.part = "person"
            person(w, c + g * 45 + d * 47, d, g, (B, A, C)[n % 3], (C, B, A)[n % 3], (2.7, 0.7), 0.44)
    for k in range(40):
        q = 0.42 + 0.56 * (k + 0.5) / 40
        m = -1 if k % 2 else 1
        p, u, f, s = way(q)
        d = W.unit(p + s * m * 72)
        if np.max(LANE @ d) > math.cos(0.125):
            continue
        w.part = "person"
        person(w, d * (hill(d) - 1), d, turned(d, -s * m), (A, C, B)[k % 3], (C, B, A)[(k // 2) % 3], ((2.7, 2.7), (0.6, 2.6), (1.5, 1.5))[k % 3], 0.66)


def mountain(w):
    for k in range(80):
        g = 2.399963 * k
        a = 0.25 + 2.4 * ((k * 0.618) % 1.0)
        d = at(a, g)
        if np.max(LANE @ d) > math.cos(0.17):
            continue
        f = turned(d, UP + S1 * 0.01)
        s = np.cross(d, f)
        c = d * (hill(d) - 5)
        w.part = "fir"
        for h in range(3):
            for j in range(4):
                t = math.tau * (j + 0.5 * (h % 2)) / 4
                o = f * math.cos(t) + s * math.sin(t)
                r = 21 - 6 * h
                w.plate(c + d * (26 + 27 * h) + o * r, W.unit(o + d * 0.7), W.unit(d - o * 0.7), (1.35 * r + 4, 6, 38 - 3 * h), A if (h + k) % 3 else B)
    n = 150
    for i in range(n):
        q = (i + 0.5) / n
        p, u, f, s = way(q)
        L = np.linalg.norm(way(min(1, q + 0.5 / n))[0] - way(max(0, q - 0.5 / n))[0])
        w.part = "road"
        w.plate(p + u * 1, u, f, (74, 8, L * 0.97), W.BLUE)
    d = UP                                                        # the hut they have been living in since May
    c = UP * (hill(UP) - 2)
    for h in range(2):
        for e in (-1, 1):
            w.part = "house"
            w.plate(c + S1 * e * 30 + UP * (16 + 30 * h), S1, S2, (28, 8, 78), B if h else W.BLUE)
            w.plate(c + S2 * e * 39 + UP * (16 + 30 * h), S2, S1, (28, 8, 54), B if h else W.BLUE)
    for e in (-1, 1):
        w.part = "roof"
        w.plate(c + S1 * e * 21 + UP * 76, W.unit(UP + S1 * e * 0.7), S2, (54, 8, 96), C)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if np.max(LANE @ d) > math.cos(0.055):
            return None
        return ("grass", (A, W.BLUE, A, B, A)[int(4 * a + 0.9 * math.sin(3 * math.atan2(d @ S2, d @ S1))) % 5], (i + 2 * h) % 5 == 0, 0)
    ground(w, lambda d: hill(d) - 6, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    herd(w)
    village(w)
    mountain(w)
    core(w)
    air.fill(w, "flower", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "stick", "person", "bell", "crown", "cow", "balcony", "roof", "house", "fir", "road", "grass", "core")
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
    "whole": look(at(1.15, way(0.62)[0] @ S1 * 0 + 0.6, 1080), UP * 420, 104, UP),
    "front": look(way(0.945)[0] + way(0.945)[1] * 78, way(0.885)[0] + way(0.885)[1] * 62, 104, way(0.91)[1]),
    "line": look(way(0.66)[0] + way(0.66)[1] * 120 + way(0.66)[3] * 30, way(0.55)[0] + way(0.55)[1] * 40, 104, way(0.6)[1]),
    "crowd": look(way(0.78)[0] + way(0.78)[3] * 104 + way(0.78)[1] * 90, way(0.80)[0] - way(0.80)[3] * 30 + way(0.80)[1] * 40, 104, way(0.79)[1]),
    "down": look(UP * 900 + S1 * 60, way(0.45)[0], 104, UP),
    "far": look(-UP * 420 - S1 * 900 + S2 * 420, UP * 80, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Snowdome", "cytoplasm": ("Luck", "streams"), "sky": "Upwelling"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "OakSprig", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Charge", 4), ("ViolinBeetle", "Mass", 4), ("Goose", "Time", 5), ("Elasmotherium", "Space", 2), ("Zebra", "Mass", 2))]
HIVES = []

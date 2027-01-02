"""Lorries in the night, with two thousand million bees asleep on the back, going to an orchard that comes out tomorrow.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twomillionbees"
SEED = 4238
NAME = "Do Not Stop for Petrol in the Daytime"
DESCRIPTION = "Lorries in the night, with two thousand million bees asleep on the back, going to an orchard that comes out tomorrow. The almond trees are in straight lines for forty miles, and all of them flower in the same ten days. There are not enough bees in the whole of that country, so they have to come from the other side of it. The boxes are put down in fours. In the morning somebody takes the lids off, and stands well back."
ORIGIN = {
    "maker": "forty miles of trees that all flower on the same Tuesday",
    "today": "lorries",
    "needs": "somebody else's bees",
}
G0 = 456.0
H = W.frame([0.94, 0.28, 0.20], [0.05, 0.30, 0.95])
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
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def L(t, q, h=0.0):
    # round the world at t, and q of the way over to one side
    return ((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)) * (R + h)


def along(t):
    return F * math.cos(t) - UP * math.sin(t)


def rise(d):
    return R - 1


def bee(w, c, d, f, k):
    s = np.cross(d, f)
    w.part = "bee"
    for j in range(4):
        z = (12, 18, 17, 10)[j]
        w.plate(c + f * (18 - 13 * j) * k, f, d, (z * k, 11 * k, z * k), C if j % 2 == 0 else B)
    w.part = "wing"
    for m in (-1, 1):
        w.plate(c + (f * 6 + s * m * 19 + d * 13) * k, W.unit(d - s * m * 0.4), W.unit(s * m + d * 0.4 - f * 0.3), (13 * k, 5, 28 * k), W.BLUE)


def lorry(w, t, first):
    # do not brake
    def at(x, z, h):
        g = t - x / R
        return L(g, z / R, h)
    for box in range(2):
        for x in range(4):
            q = 78 + 172 * box + 38 * x
            for h in range(4):
                for z in (-1, 1):
                    if first and box == 1 and (x > 1 or h > 2):
                        continue
                    w.part = "hive"
                    p = at(q, z * 21, 42 + 29 * h)
                    w.plate(p, W.unit(p), along(t - q / R), (39, 26, 35), C if (x + h) % 2 else W.BLUE)
        for z in (-1, 1):
            for x in range(3):
                w.part = "wheel"
                p = at(94 + 172 * box + 40 * x, z * 36, 13)
                w.plate(p, S, W.unit(p), (25, 11, 25), B)
        for x in range(2):
            w.part = "bed"
            p = at(97 + 172 * box + 76 * x, 0, 23)
            w.plate(p, W.unit(p), along(t - (97 + 172 * box + 76 * x) / R), (84, 9, 74), W.BLUE)
    w.part = "cab"
    for z in (-1, 1):
        p = at(22, z * 38, 62)
        w.plate(p, S, W.unit(p), (62, 9, 86), B)
        p = at(-8, z * 27, 32)
        w.plate(p, along(t), S, (20, 10, 22), C)
        w.part = "wheel"
        p = at(18, z * 40, 13)
        w.plate(p, S, W.unit(p), (26, 11, 26), B)
        w.part = "cab"
    for x, h, wide, tall, hue in ((-9, 58, 70, 28, B), (-7, 90, 70, 30, A)):
        p = at(x, 0, h)
        w.plate(p, along(t), S, (tall, 9, wide), hue)
    p = at(22, 0, 110)
    w.plate(p, W.unit(p), along(t), (84, 10, 66), B)
    w.part = "beam"                                               # it is four in the morning
    for z in (-1, 1):
        for j in range(3):
            p = at(-50 - 40 * j, z * (30 + 5 * j), 26 - 6 * j)
            w.plate(p, W.unit(p), along(t), (13 + 9 * j, 5, 32), C)


def night(w):
    for i, t in enumerate((0.28, 1.86, 3.12, 4.46)):
        lorry(w, t, i == 0)
    for i in range(15):                                           # stands well back
        m = 1 if i % 2 else -1
        t = -0.62 + 0.42 * i
        p = L(t, m * 0.235, 4)
        d = W.unit(p)
        person(w, p, d, turned(d, S * m + along(t) * 0.3), W.BLUE, W.BLUE, (1.5, 1.5) if i % 3 else (2.5, 2.5), 0.78)
        w.part = "veil"
        hoop(w, p + d * 68, d, along(t), 19, 6, 20, 5, (B,), 0.0)
        w.plate(p + d * 86, d, along(t), (42, 6, 42), B)
        q = L(t + 0.02, m * 0.31, 2)                              # put down in fours
        u = W.unit(q)
        a, b = turned(u, along(t)), S
        b = np.cross(u, a)
        for x in (-1, 1):
            for z in (-1, 1):
                for h in range(2):
                    w.part = "hive"
                    w.plate(q + a * x * 21 + b * z * 21 + u * (16 + 29 * h), u, a, (36, 26, 36), C)
        w.part = "lid"
        w.plate(q + a * 21 + b * 26 + u * 78, W.unit(u + b * 0.7), a, (38, 6, 38), W.BLUE)
        for j in range(5):
            o = q + u * (96 + 34 * j) + a * 34 * math.sin(1.3 * j + i) + b * 30 * math.cos(1.7 * j + i)
            bee(w, o, u, turned(u, a * math.cos(j + i) + b * math.sin(j + i)), 0.8)


ROWS = ((0.44, 30), (0.66, 27), (0.88, 22), (1.10, 16), (1.32, 9))


def orchard(w):
    for m in (-1, 1):
        for r, (q, n) in enumerate(ROWS):
            for i in range(n):
                t = math.tau * (i + 0.0) / n
                p = L(t, m * q, 0)
                d = W.unit(p)
                f = turned(d, along(t))
                s = np.cross(d, f)
                w.part = "trunk"
                w.plate(p + d * 22, f, d, (13, 13, 42), A)
                for j in range(3):
                    a = math.tau * j / 3 + i
                    o = f * math.cos(a) + s * math.sin(a)
                    stick(w, p + d * 40, p + d * 72 + o * 23, 8, 8, A)
                w.part = "blossom"
                hoop(w, p + d * 88, d, f, 32, 7, 33, 13, (B, W.BLUE), 0.15, 0.3 * i)
                hoop(w, p + d * 114, d, f, 19, 5, 30, 13, (B, W.BLUE, B, B, B), 0.7, 0.5 * i)
    for i in range(46):                                           # in the morning
        z = -0.96 + 1.92 * (i + 0.5) / 46
        a = 2.399963 * i
        d = S * z + (UP * math.cos(a) + F * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(z) < 0.30:
            continue
        bee(w, d * (R + 176 + 60 * ((i * 0.618) % 1.0)), d, turned(d, UP * math.cos(2 * i) + F * math.sin(2 * i) + S * 0.4), 1.5)


def floor(w):
    def paint(d, i, h):
        q = abs(math.asin(max(-1.0, min(1.0, d @ S))))
        if q < 0.115:
            t = math.atan2(d @ F, d @ UP)
            return ("road", B if q < 0.022 and int(t * 40) % 2 else W.BLUE, False, 0)
        near = min(abs(q - r) for r, _ in ROWS)
        if near < 0.055:
            return ("petals", W.BLUE, False, 0)
        return ("grass", A if (i + 2 * h) % 7 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 0.5, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    night(w)
    orchard(w)
    floor(w)
    core(w)
    air.fill(w, "flower", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "bee", "wing", "man", "veil", "lid", "hive", "cab", "beam", "wheel", "bed", "trunk", "blossom", "road", "petals", "grass", "core")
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
    "whole": look(S * 600 + UP * 860 + F * 300, UP * 500, 104, UP),
    "road": look(L(0.86, 0.0, 120), L(0.3, 0.0, 70), 104, W.unit(L(0.6, 0))),
    "rows": look(L(-0.5, 0.55, 74), L(0.2, 0.55, 80), 104, W.unit(L(-0.2, 0.55))),
    "lids": look(L(-0.75, 0.10, 150), L(-0.28, 0.28, 110), 104, W.unit(L(-0.5, 0.2))),
    "pole": look(S * 1080, S * 300, 104, UP),
    "far": look(-S * 860 - F * 520 + UP * 420, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Beehives", "membrane": "Beehivecut", "cytoplasm": ("Orchard", "streams"), "sky": "Pylons"}
FLORA = [
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tomopteris", "Charge", 4), ("BarnOwl", "Time", 4), ("Deinopis", "Space", 4), ("Carassius", "Mass", 4), ("VampireSquid", "Time", 4))]
HIVES = []

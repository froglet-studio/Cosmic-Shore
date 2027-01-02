"""Forty waiters racing down a street, each with a bottle and a full glass on a tray.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notadropspilled"
SEED = 4152
NAME = "Not Running, Walking Quickly"
DESCRIPTION = "You are not allowed to run. You have to wear the white shirt and the long apron, and you carry the tray on one hand, with a bottle on it, and a glass that is full, and you go two miles through the middle of the city as fast as you can walk. If you spill any you lose. If you use your other hand you lose. There is a lady of seventy who has won it nine times. The customers have been waiting since they left. Go down the street among the trays, over the tables, and do not touch anything."
ORIGIN = {
    "maker": "a street with a great many cafes in it",
    "today": "forty waiters, and forty very full glasses",
    "needs": "nobody getting up quickly from a table",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.02, 0.39])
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


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


LEAD = 0.6


def waiter(w, p, u, f, k, K=1.16):
    """not running. Walking quickly"""
    s = np.cross(u, f)
    e = 1 if k % 2 else -1
    lean = W.unit(u + f * 0.10)
    w.part = "waiter"
    for m in (-1, 1):
        a = 0.62 * m * e
        w.plate(p + s * m * 8 * K + f * m * e * 13 * K + u * 19 * K, s, W.unit(u - f * a), (12 * K, 13 * K, 40 * K), B)
        w.plate(p + s * m * 8 * K + f * (m * e * 25 + 5) * K + u * 4 * K, u, f, (12 * K, 8 * K, 24 * K), B)
    w.plate(p + u * 61 * K, f, lean, (30 * K, 20 * K, 41 * K), W.BLUE)
    w.plate(p + lean * 91 * K, f, u, (17 * K, 17 * K, 18 * K), C)
    w.plate(p + lean * 104 * K, u, f, (17 * K, 8 * K, 19 * K), B)
    w.part = "apron"
    w.plate(p + u * 31 * K + f * 15 * K, W.unit(f + u * 0.1 * e), u, (32 * K, 5 * K, 46 * K), C)
    w.part = "bow"
    w.plate(p + lean * 78 * K + f * 13 * K, f, s, (8 * K, 5 * K, 19 * K), C)
    m = 1 if k % 3 else -1                                        # one hand. The other one is not allowed
    w.part = "waiter"
    w.plate(p + s * m * 21 * K + u * 70 * K, f, W.unit(u + s * m * 0.6), (10 * K, 10 * K, 40 * K), W.BLUE)
    w.plate(p - s * m * 22 * K + u * 53 * K - f * 8 * K, s, W.unit(u + f * 0.6), (10 * K, 10 * K, 39 * K), W.BLUE)
    t = p + s * m * 33 * K + u * 95 * K + f * 6 * K
    w.part = "tray"
    w.plate(t, u, f, (50 * K, 5 * K, 50 * K), A)
    w.part = "bottle"
    w.plate(t + u * 21 * K - f * 9 * K, f, u, (14 * K, 14 * K, 34 * K), B)
    w.plate(t + u * 46 * K - f * 9 * K, f, u, (7 * K, 7 * K, 15 * K), B)
    w.part = "glass"
    w.plate(t + u * 9 * K + f * 13 * K, f, u, (4 * K, 4 * K, 13 * K), W.BLUE)
    w.plate(t + u * 25 * K + f * 13 * K, f, u, (15 * K, 15 * K, 17 * K), C)


def race(w):
    k = 0
    for i in range(14):
        for j in range(3):
            b = LEAD - 0.17 * i - 0.045 * j - 0.02 * math.sin(4 * i + j)
            y = (j - 1) * 0.125 + 0.02 * math.sin(3 * i)
            if i == 0 and j != 1:
                continue
            p, u, f, s = seat(b, y)
            waiter(w, p + u * 5, u, f, k)
            k += 1
    n = 84
    for i in range(n):
        for j in range(5):
            p, u, f, s = seat(math.tau * (i + 0.5 * (j % 2)) / n, (j - 2) * 0.092)
            w.part = "road"
            w.plate(p, u, f, (41, 8, math.tau * R / n * 0.94), W.BLUE)
    p, u, f, s = seat(LEAD + 0.42, 0.0)                           # she has got a stopwatch
    w.part = "banner"
    for m in (-1, 1):
        for h in range(5):
            w.plate(p + UP * m * 128 + u * (22 + 43 * h), f, u, (14, 14, 41), C if h % 2 else W.BLUE)
    for i in range(6):
        w.plate(p + UP * (i - 2.5) * 44 + u * 220, f, UP, (44, 8, 42), A if i % 2 else C)


def cafes(w):
    n = 30
    for i in range(n):
        for m in (-1, 1):
            b = math.tau * (i + 0.25 * m) / n
            p, u, f, s = seat(b, m * 0.315)                       # they have been waiting since they left
            w.part = "table"
            w.plate(p + u * 33, u, f, (36, 6, 36), W.BLUE if i % 2 else A)
            w.plate(p + u * 16, f, u, (7, 7, 29), B)
            for e in (-1, 1):
                w.part = "customer"
                q = p + f * e * 34
                col = (A, C, B, W.BLUE)[(i * 2 + e + m) % 4]
                w.plate(q + u * 36, f, u, (27, 17, 34), col)
                w.plate(q + u * 63, f, u, (16, 16, 17), W.BLUE if col is not W.BLUE else C)
                w.plate(q + u * 17 - f * e * 6, u, f, (25, 12, 27), col)
                if (i + e) % 3 == 0:
                    w.plate(q + u * 63 + UP * m * -21, f, W.unit(u - UP * m * 0.5), (8, 8, 44), col)
                w.part = "chair"
                w.plate(q + f * e * 14 + u * 28, f, u, (25, 4, 52), W.BLUE if col is not W.BLUE else B)
            p, u, f, s = seat(b, m * 0.40)
            w.part = "awning"
            col = (C, A, B)[i % 3]
            for j in range(4):
                w.plate(p + f * (j - 1.5) * 25 + u * 116, W.unit(u - UP * m * 0.45), UP * m, (24, 6, 62), col if j % 2 else W.BLUE)
    SEEN.clear()
    for i in range(n):
        for m in (-1, 1):
            b = math.tau * (i + 0.25 * m) / n
            d = W.unit(at(b, m * 0.51))
            f = turned(d, at(b + 0.1) - at(b))
            s = np.cross(d, f)
            s = s if s @ UP * m > 0 else -s
            H = 4 + (i * 7 + m) % 3
            col = (W.BLUE, B, W.BLUE, C)[(i + m) % 4]
            c = d * (R + 1)
            for h in range(H):
                w.part = "front"
                if h == 0:
                    for e in (-1, 1):
                        w.plate(c - s * 26 + f * e * 35 + d * 24, s, d, (19, 8, 46), col)
                else:
                    w.plate(c - s * 26 + d * (24 + 47 * h), s, f, (45, 8, 88), col)
                    for e in (-1, 1):
                        w.part = "pane"
                        w.plate(c - s * 33 + f * e * 22 + d * (24 + 47 * h), s, d, (17, 5, 29), A if (i + h + e) % 3 else C)
                w.part = "front"
                for e in (-1, 1):
                    w.plate(c + f * e * 41 + d * (24 + 47 * h) + s * 4, f, d, (50, 7, 45), col)
            w.part = "roof"
            w.plate(c - s * 9 + d * (47 * H + 16), W.unit(d - s * 1.2), f, (50, 7, 90), B if col is not B else C)


def city(w):
    for k in range(230):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(lat(e)) < 0.72 or any(e @ q > math.cos(0.22) for q in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        for j in range(8):
            g = 2.4 * j
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "tree"
            w.plate(c + e * (55 + 9 * j) + o * (31 - 2.7 * j), W.unit(o + e * 0.4), np.cross(e, o), (31, 8, 34), A if n % 2 else B)
        w.plate(c + e * 21, f, e, (14, 14, 40), W.BLUE)

    def paint(e, i, h):
        return ("square", (W.BLUE, B, C)[(i // 2 + h) % 3], abs(lat(e)) > 0.66 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    race(w)
    cafes(w)
    city(w)
    core(w)
    air.fill(w, "bottle", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "glass", "bottle", "bow", "tray", "apron", "waiter", "banner", "customer", "table", "chair", "awning", "pane", "roof", "front", "tree", "road", "square", "core")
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
    "whole": look(at(LEAD - 0.2, 0.85, 1130), at(LEAD - 0.3, 0.0, 520), 104, at(LEAD)),
    "coming": look(at(LEAD + 0.36, 0.01, 610), at(LEAD - 0.1, 0.0, 545), 104, at(LEAD)),
    "among": look(at(LEAD - 0.62, 0.062, 660), at(LEAD - 0.05, 0.0, 560), 104, at(LEAD - 0.3)),
    "trays": look(at(LEAD - 1.9, 0.0, 720), at(LEAD - 1.45, 0.0, 575), 104, at(LEAD - 1.6)),
    "table": look(at(LEAD - 0.95, 0.25, 535), at(LEAD - 0.6, 0.02, 550), 104, at(LEAD - 0.8)),
    "far": look(at(LEAD - 1.2, -0.62, 1150), at(LEAD - 1.0, 0.0, 480), 104, at(LEAD - 1.1)),
}
PARTS = {"nucleus": "Crockery", "membrane": "Popped", "cytoplasm": ("Uncorked", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "NestFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamydoselachus", "Time", 4), ("Hylobates", "Space", 4), ("Mouse", "Mass", 3), ("Anteater", "Charge", 4), ("Tapirus", "Time", 2))]
HIVES = []

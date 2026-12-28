"""Skiers coming down a steep snow slope between red and blue poles, and a crowd ringing cowbells.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "withthebells"
SEED = 4092
NAME = "He Has Got the Wrong Boots On"
DESCRIPTION = "A slalom course down a mountain, each skier leaning over at a gate, a start hut at the top and a big heap of nets at the bottom."
ORIGIN = {
    "maker": "a mountain with one side that is far too steep",
    "today": "a lot of poles, and a clock that starts by itself",
    "needs": "everybody's grandmother, with a bell",
}
G0 = 456.0
H = W.frame([0.22, 0.93, 0.30], [0.89, 0.03, -0.46])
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


UP = Y                                                            # the top. The course comes down over S1
S1, S2 = X, Z
R = 468.0


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def hill(d):
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    b = math.atan2(d @ S2, d @ S1)
    near = math.cos(b) if a < 1.2 else 1.0
    return R + 470 * max(0.0, 1 - a / 1.05) ** 1.35 + (26 * math.sin(5 * b + 4 * a) * min(1, 3 * a) * max(0.0, 0.75 - near) if a < 1.6 else 0)


def spot(z, x):
    """z of the way down the course, 0 to 1, and x units to the side of it."""
    a = 0.045 + 1.13 * z
    b = x / max(60.0, 470 * math.sin(a))
    d = UP * math.cos(a) + around(b) * math.sin(a)
    return d * hill(d)


def bend(z):
    return 60 * math.sin(math.tau * 5.5 * z) * min(1.0, 5 * z)


def way(z, off=0.0):
    p = spot(z, bend(z) + off)
    q = spot(min(1.0, z + 0.004), bend(min(1.0, z + 0.004)) + off)
    if z > 0.995:
        q = p + (p - spot(z - 0.004, bend(z - 0.004) + off))
    f = W.unit(q - p)
    side = W.unit(spot(z, bend(z) + 40) - spot(z, bend(z) - 40))
    u = W.unit(np.cross(f, side))
    u = u if u @ p > 0 else -u
    return p, u, f, np.cross(u, f)


def gates(w):
    for k in range(11):
        z = 0.045 + 0.0865 * k + 0.0
        m = 1 if k % 2 == 0 else -1
        z = (k + 0.5) / 11
        x = bend(z)
        for e, far in ((34, 0), (112, 1)):
            p = spot(z, x - m * e if False else x + (-m) * e)
            u = W.unit(p)
            col = C if k % 2 else A
            w.part = "gate"
            for h in range(3):
                w.plate(p + u * (16 + 30 * h), S2, u, (7, 7, 28), W.BLUE if h == 1 else col)
            f = W.unit(spot(min(1, z + 0.01), x) - spot(max(0, z - 0.01), x))
            w.plate(p + u * 76 + np.cross(u, f) * 0, f, u, (40, 5, 34), col)


def skier(w, z, off, col, trim, lean, K=1.0):
    p, u, f, s = way(z, off)
    p = p + u * 7
    v = W.unit(u + s * lean)                                      # leaning, as far as he can
    x = np.cross(v, f)
    for m in (-1, 1):
        w.part = "ski"
        w.plate(p + x * m * 12 * K + f * 7 * K, v, f, (9 * K, 4, 104 * K), C if col is not C else A)
        w.plate(p + x * m * 12 * K + f * 62 * K + v * 7 * K, W.unit(v - f), W.unit(f + v), (9 * K, 4, 18 * K), C if col is not C else A)
        w.part = "skier"
        w.plate(p + x * m * 11 * K + v * 15 * K + f * 4 * K, f, W.unit(v + f * 0.5), (13 * K, 12 * K, 30 * K), trim)
        w.plate(p + x * m * 11 * K + v * 38 * K + f * 1 * K, f, W.unit(v - f * 0.8), (15 * K, 13 * K, 32 * K), trim)
        w.plate(p + x * m * 24 * K + v * 58 * K + f * 24 * K, x, W.unit(f + x * m * 0.3), (10 * K, 10 * K, 34 * K), col)
        w.part = "stick"
        w.plate(p + x * m * 33 * K + v * 36 * K - f * 10 * K, x, W.unit(f * 0.9 + v * 0.55), (4, 4, 92 * K), W.BLUE)
    w.part = "skier"
    w.plate(p + v * 62 * K + f * 6 * K, f, W.unit(v + f * 0.9), (32 * K, 19 * K, 42 * K), col)
    w.plate(p + v * 84 * K + f * 28 * K, f, v, (20 * K, 21 * K, 21 * K), W.BLUE)
    w.plate(p + v * 86 * K + f * 39 * K, f, x, (8 * K, 5, 19 * K), trim)
    for j in range(13):                                           # and all of this comes off the edge
        g = 2.399963 * j
        o = W.unit(-x * lean * 0.9 - f * 0.5 + v * (0.35 + 0.5 * abs(math.sin(g))) + x * 0.4 * math.cos(g))
        w.part = "snow"
        w.plate(p + o * (28 + 7.5 * j) * K, np.cross(o, W.unit(f + v * 0.2)), o, (17, 11, 23), W.BLUE if j % 3 else A)


def race(w):
    T = ((0.115, A, C), (0.295, C, B), (0.475, B, A), (0.655, A, B), (0.840, C, A))
    for k, (z, col, trim) in enumerate(T):
        q = math.cos(math.tau * 5.5 * z)
        lean = -0.62 * (1 if math.sin(math.tau * 5.5 * z) > 0 else -1)
        skier(w, z, 0, col, trim, lean, 1.15)
    n = 96
    for i in range(n):                                            # the way that they all go
        z = 0.03 + 0.94 * (i + 0.5) / n
        p, u, f, s = way(z)
        L = np.linalg.norm(way(z + 0.0048)[0] - way(z - 0.0048)[0])
        if min(abs(z - t[0]) for t in T) < 0.021:
            continue
        for m in (-1, 1):
            w.part = "line"
            w.plate(p + u * 5 + s * m * 9, u, f, (7, 6, L * 0.95), A)


def bells(w):
    n = 34
    for i in range(n):                                            # nets, and behind the nets, bells
        z = 0.06 + 0.92 * (i + 0.5) / n
        for m in (-1, 1):
            p, q = spot(z - 0.013, m * 178), spot(z + 0.013, m * 178)
            u = W.unit(p)
            w.part = "net"
            w.plate((p + q) / 2 + u * 22, W.unit(np.cross(u, q - p)), W.unit(q - p), (34, 5, np.linalg.norm(q - p) * 0.95), C if i % 4 < 2 else W.BLUE)
            if (i + (m > 0)) % 2:
                continue
            p = spot(z, m * (220 + 34 * (i % 3)))
            u = W.unit(p)
            f = turned(u, spot(z, 0) - p)
            w.part = "person"
            person(w, p - u * 4, u, f, (B, A, C)[i // 2 % 3], (C, B, A)[i // 2 % 3], ((2.6, 0.7), (2.2, 2.2), (0.8, 2.8))[i // 2 % 3], 0.70)
            h = p + u * 82 + np.cross(u, f) * 30
            w.part = "bell"
            for j in range(4):
                g = math.tau * j / 4
                o = f * math.cos(g) + np.cross(u, f) * math.sin(g)
                w.plate(h + o * 9, W.unit(o - u * 0.3), u, (15, 4, 20), C)


def ends(w):
    p, u, f, s = way(0.0)                                         # beep, beep, beep
    c = UP * (hill(UP) - 6)
    w.part = "hut"
    for m in (-1, 1):
        for h in range(2):
            w.plate(c + S2 * m * 50 + UP * (24 + 42 * h), S2, S1, (40, 8, 74), B if h else W.BLUE)
        w.plate(c + S2 * m * 28 + UP * 104, W.unit(UP + S2 * m * 0.6), S1, (68, 8, 96), C)
    for h in range(2):
        w.plate(c - S1 * 40 + UP * (24 + 42 * h), S1, S2, (40, 8, 96), B if h else W.BLUE)
    w.part = "person"
    person(w, c + UP * 4 + S1 * 4, UP, S1, A, C, (1.7, 1.7), 0.70)
    z = 0.975
    for m in (-1, 1):
        p = spot(z, m * 132)
        u = W.unit(p)
        for h in range(4):
            w.part = "arch"
            w.plate(p + u * (22 + 42 * h), S1, u, (24, 20, 40), A if h % 2 else W.BLUE)
    p = spot(z, 0)
    u = W.unit(p)
    for x in range(8):
        w.part = "arch"
        w.plate(p + u * 196 + S2 * (x - 3.5) * 38, W.unit(way(z)[2]), u, (36, 9, 46), (C, W.BLUE)[x % 2])
    for k in range(46):                                           # and this is for the ones who do not stop
        g = 2.399963 * k
        d = UP * math.cos(1.36) + S1 * math.sin(1.36)
        f = turned(d, UP)
        s = np.cross(d, f)
        r = 13 * math.sqrt(k + 0.5)
        o = W.unit(d + f * 0.5 * math.sin(k) + s * 0.5 * math.cos(2 * k))
        w.part = "bale"
        w.plate(d * (hill(d) + max(8, 48 - 0.5 * r)) + (f * math.cos(g) * 0.6 + s * math.sin(g) * 1.7) * r, o, W.unit(np.cross(o, f)), (24, 19, 32), B if k % 3 else C)


def mountain(w):
    for k in range(72):
        g = 2.399963 * k
        a = 0.62 + 2.0 * ((k * 0.618) % 1.0)
        if abs(math.atan2(math.sin(g), math.cos(g))) < (0.72 if a < 1.5 else 0.2):
            continue
        d = UP * math.cos(a) + around(g) * math.sin(a)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (hill(d) - 5)
        w.part = "fir"
        for h in range(3):
            for j in range(5):
                t = math.tau * (j + 0.5 * (h % 2)) / 5
                o = f * math.cos(t) + s * math.sin(t)
                r = 25 - 7 * h
                w.plate(c + d * (28 + 28 * h) + o * r, W.unit(o + d * 0.7), W.unit(d - o * 0.7), (1.15 * r + 4, 6, 40 - 3 * h), A if (h + k) % 3 else B)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        b = abs(math.atan2(d @ S2, d @ S1)) * 470 * math.sin(a)
        if a < 1.25 and b < 170 and d @ S1 > 0:
            return ("piste", W.BLUE, False, 0)
        if a < 1.2:
            return ("rock", B, False, 0)
        return ("snowfield", W.BLUE if (i + h) % 4 else A, (i + 2 * h) % 4 == 0, 0)
    ground(w, hill, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ends(w)
    race(w)
    gates(w)
    bells(w)
    mountain(w)
    core(w)
    air.fill(w, "bell", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="flake")
    land.first(w, "person", "bell", "stick", "ski", "skier", "line", "gate", "net", "hut", "arch", "bale", "fir", "snow", "piste", "rock", "snowfield", "core")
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
    "whole": look(S1 * 900 + UP * 760 + S2 * 60, S1 * 200 + UP * 640, 104, UP),
    "start": look(spot(0.0, 0) + UP * 60 - S1 * 10, spot(0.30, 0), 104, UP),
    "gate": look(spot(0.40, 20) + W.unit(spot(0.40, 0)) * 90, spot(0.22, 0) + UP * 20, 104, UP),
    "beside": look(spot(0.66, 130) + W.unit(spot(0.66, 0)) * 60, spot(0.655, -40) + W.unit(spot(0.655, 0)) * 40, 104, UP),
    "finish": look(spot(0.86, 60) + S1 * 90 + UP * 40, spot(0.45, 0), 104, UP),
    "far": look(-S1 * 760 + UP * 620 - S2 * 600, UP * 500, 104, UP),
}
PARTS = {"nucleus": "Bells", "membrane": "Biggestsnowman", "cytoplasm": ("Downhill", "streams"), "sky": "Moosemorning"}
FLORA = [
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rootvole", "Time", 3), ("Mantid", "Mass", 4), ("YetiCrab", "Space", 4), ("Dynastes", "Charge", 4), ("Ichneumon", "Mass", 4))]
HIVES = []

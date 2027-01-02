"""A whole village underneath a house, carrying it down the road on bamboo poles to its new place.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisyourkitchen"
SEED = 4087
NAME = "Left a Bit, It Is Your Kitchen"
DESCRIPTION = "Neighbours are moving a wooden house by walking off with it. Seventy people are underneath, and granny would not get out."
ORIGIN = {
    "maker": "a neighbour who said that he was thinking of moving",
    "today": "a house, and enough bamboo to go under it",
    "needs": "everybody. It would not go up without the last two",
}
G0 = 456.0
H = W.frame([0.21, 0.93, 0.31], [0.90, 0.04, 0.42])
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


UP = Y                                                            # the road goes over the top, along S1
S1, S2 = X, Z
R = 470.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def road(t):
    return 0.13 * math.sin(2 * t + 0.4)


def place(t, y=0.0):
    d = at(t, road(t) + y)
    f = turned(d, at(t + 0.02, road(t + 0.02) + y) - d)
    return d, f, np.cross(d, f)


def house(w, c, d, f, s, K, col, trim, on):
    """On its stilts, and somebody has left the washing out."""
    def P(x, y, z):
        return c + s * x * K + f * y * K + d * z * K

    def put(p, n, l, size, team):
        w.plate(p, n, l, tuple(K * v for v in size), team)
    w.part = "stilt"
    for x in (-62, 0, 62):
        for y in (-86, -29, 29, 86):
            put(P(x, y, 20), f, d, (10, 10, 44), B)
    w.part = "floor"
    for y in range(6):
        put(P(0, (y - 2.5) * 36, 48), d, f, (156, 9, 34), W.BLUE if y % 2 else trim)
    for h in range(3):
        for m in (-1, 1):
            for y in range(5):
                if h == 1 and y in (1, 3):
                    continue
                w.part = "wall"
                put(P(m * 62, (y - 2) * 33, 68 + 28 * h), s, f, (26, 7, 31), col if (y + h) % 2 else W.BLUE)
            for x in range(4):
                if m > 0 and x == 1 and h < 2:
                    continue                                      # the door is open. Nobody could find the key
                put(P((x - 1.5) * 31, m * 84, 68 + 28 * h), f, s, (26, 7, 29), col if (x + h) % 2 else W.BLUE)
    for y in range(6):                                            # a big roof, for the rain
        for m in (-1, 1):
            for h in range(4):
                w.part = "roof"
                q = 92 - 26 * h
                put(P(m * (q - 11), (y - 2.5) * 40, 150 + 25 * h), W.unit(s * m + d * 1.05), W.unit(d - s * m * 1.05), (38, 7, 34), trim if (h + y) % 3 else C if trim is not C else A)
    w.part = "ridge"
    put(P(0, 0, 236), d, f, (17, 10, 252), B)
    for m in (-1, 1):
        put(P(0, m * 130, 250), s, W.unit(d + f * m * 0.8), (12, 8, 42), C)
    for m in (-1, 1):
        for h in range(3):
            w.part = "gable"
            put(P(0, m * 90, 160 + 24 * h), f, s, (22, 6, 118 - 42 * h), W.BLUE if h % 2 else col)
    w.part = "line"
    for j in range(5):
        put(P(-88, (j - 2) * 30, 112 - (4 if j % 2 else 0)), s, d, (22, 4, 26), (A, C, W.BLUE, B, C)[j])
    if on:                                                        # and granny would not get out
        w.part = "person"
        person(w, P(20, 104, 52), d, f, C, W.BLUE, (0.8, 2.6), 0.62)
        w.part = "floor"
        put(P(14, 108, 48), d, s, (36, 8, 60), W.BLUE)


def moving(w, t, y, K, col, trim, on):
    d, f, s = place(t, y)
    c = d * (R + 101)
    house(w, c, d, f, s, K, col, trim, on)
    for i in range(7):                                            # the frame underneath
        x = (i - 3) * 34 * K
        for h in range(5):
            w.part = "bamboo"
            w.plate(c + s * x + f * (h - 2) * 84 * K - d * 5, d, f, (10, 10, 80 * K), C if (i + h) % 2 else A)
    for i in range(6):
        yy = (i - 2.5) * 74 * K
        for h in range(3):
            w.plate(c + f * yy + s * (h - 1) * 96 * K - d * 16, d, s, (10, 10, 92 * K), A if (i + h) % 2 else C)
    n = 0
    for i in range(6):                                            # and under that, everybody
        for j in range(12):
            x = (i - 2.5) * 34 * K
            yy = (j - 5.5) * 35 * K
            e = W.unit(d * R + s * x + f * yy)
            g = turned(e, f)
            drop = np.linalg.norm(c - d * 20 + s * x + f * yy) - R - 6
            w.part = "mover"
            T = (A, B, C)[(i + j) % 3]
            q = e * (R + 6)
            H = min(drop, 112.0)
            a = 0.34 if (i + j) % 2 else -0.34
            for m in (-1, 1):
                w.plate(q + np.cross(e, g) * m * 6 + e * 17 + g * m * a * 14, g, W.unit(e + g * m * a * -1.0), (9, 9, 34), W.BLUE)
                w.plate(q + np.cross(e, g) * m * 15 + e * (H - 24), g, e, (7, 7, 38), T)
            w.plate(q + e * 50, g, e, (23, 14, 33), T)
            w.plate(q + e * 75, g, e, (15, 15, 15), W.BLUE)
            n += 1


def village(w):
    d, f, s = place(0.62)                                         # the one who is telling them where to go
    w.part = "person"
    person(w, d * (R + 6), d, -f, C, A, (2.8, 1.7), 1.0)
    w.part = "flag"
    w.plate(d * (R + 150) - s * 34, f, d, (34, 4, 26), C)
    d, f, s = place(1.02, -0.02)                                  # and this is where it is going to be
    for x in (-1, 0, 1):
        for y in range(4):
            w.part = "stone"
            w.plate(d * (R + 12) + s * x * 66 + f * (y - 1.5) * 62, d, f, (24, 16, 24), C)
    for k, (t, y, col, trim) in enumerate(((-0.55, 0.62, B, A), (0.30, -0.66, C, B), (1.55, 0.50, A, C), (1.75, -0.45, B, C), (2.45, 0.35, C, A), (-1.3, -0.5, A, B), (-1.75, 0.42, C, B), (-2.5, -0.3, B, A))):
        d, f, s = place(t, y)
        m = 1 if y > 0 else -1
        house(w, d * (R + 14), d, -s * m, np.cross(d, -s * m), 0.80, col, trim, False)
    for k in range(26):                                           # children, and a dog. They have been told to keep back
        t = -0.95 + 1.9 * ((k * 0.618) % 1.0)
        m = -1 if k % 2 else 1
        d, f, s = place(t, m * (0.40 + 0.05 * (k % 2)))
        w.part = "person"
        person(w, d * (R + 10), d, -s * m if k % 3 else f, (B, C, A)[k % 3], (A, B, C)[k % 3], ((2.7, 2.7), (0.6, 2.4), (1.5, 1.5))[k % 3], 0.62)
    for k in range(34):                                           # bananas
        t = 2.399963 * k
        y = (-1 if k % 2 else 1) * (0.72 + 0.6 * ((k * 0.7549) % 1.0))
        d, f, s = place(t, y)
        c = d * (R + 14)
        w.part = "leaf"
        for j in range(6):
            o = f * math.cos(math.tau * j / 6 + k) + s * math.sin(math.tau * j / 6 + k)
            w.plate(c + d * 86 + o * 24, W.unit(o - d * 0.5) * -1, W.unit(d + o * 0.5), (21, 5, 50), A)
            w.plate(c + d * 101 + o * 58, W.unit(d + o * 0.6), W.unit(o - d * 0.6), (18, 5, 38), A if j % 2 else W.BLUE)
        w.part = "trunk"
        for h in range(2):
            w.plate(c + d * (15 + 32 * h), f, d, (16, 16, 30), W.BLUE)
        w.part = "nut"
        w.plate(c + d * 50 + s * 15, s, d, (14, 11, 25), C)


def moves(w):
    moving(w, 0.0, 0.0, 1.0, W.BLUE if False else A, C, True)


def fields(w):
    def paint(d, i, h):
        t = math.atan2(d @ S1, d @ UP)
        y = math.asin(max(-1.0, min(1.0, d @ S2))) - road(t)
        if abs(y) < 0.24:
            return ("road", W.BLUE, False, 0)
        if abs(y) < 0.31:
            return ("verge", C, False, 0)
        q = int(math.floor(3.4 * t + 0.3 * math.sin(5 * y))) + 2 * int(abs(y) * 4)
        return ("field", (B, W.BLUE, A, B, W.BLUE)[q % 5], (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 2, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    moves(w)
    village(w)
    fields(w)
    core(w)
    air.fill(w, "pot", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="house")
    land.first(w, "person", "line", "mover", "bamboo", "stilt", "flag", "nut", "ridge", "gable", "wall", "roof", "floor", "stone", "leaf", "trunk", "road", "verge", "field", "core")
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
    "whole": look(at(0.62, 0.62, 1080), at(0.0, 0.0, 600), 104, UP),
    "front": look(at(0.78, 0.06, 640), at(0.0, 0.0, 640), 104, at(0.4)),
    "under": look(at(-0.60, 0.04, 580), at(0.0, 0.0, 560), 104, at(-0.2)),
    "side": look(at(0.10, 0.62, 640), at(0.0, 0.0, 620), 104, at(0.0, 0.3)),
    "behind": look(at(-0.60, -0.10, 780), at(0.2, 0.02, 620), 104, at(-0.2)),
    "far": look(-S1 * 800 - S2 * 820 + UP * 200, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Luggage", "membrane": "Mindthepiano", "cytoplasm": ("Cleanandjerk", "clumps"), "sky": "Fromtheroof"}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Earwig", "Space", 4), ("Musca", "Mass", 4), ("Greyhound", "Charge", 4), ("Corgi", "Time", 4), ("Tapirus", "Mass", 2))]
HIVES = []

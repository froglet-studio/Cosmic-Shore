"""A smoking mountain with a railway up it and a cafe on the rim.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "volcanocafe"
SEED = 3974
NAME = "Closed on Account of the Volcano"
DESCRIPTION = "A funicular up a smoking cone to a cafe on the rim, with the chairs stacked and a waiter still taking an order."
ORIGIN = {
    "maker": "a mountain that has gone off before",
    "today": "tables outside, with a view straight down",
    "needs": "the bill, quite soon",
}
G0 = 456.0
H = W.frame([0.96, 0.17, 0.21], [-0.19, 0.96, 0.19])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)

PEAK = 430.0
RIM = 150.0


def rise(d):
    return 467 + 4 * math.sin(6 * (d @ X) + 3 * (d @ Y)) + 3 * math.sin(8 * (d @ Z))


def ring(a):
    return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)


def side(t, a, up=0.0):
    """On the mountain, t of the way up, round at a."""
    q = 0.98 * (1 - t) ** 1.25 + 0.165 * t
    r = 462 + PEAK * t + 7 * math.sin(7 * a + 3 * t)
    o = ring(a)[0]
    p = (Z * math.cos(q) + o * math.sin(q)) * r
    return p + W.unit(o * 0.7 + Z * 0.7) * up


def mountain(w):
    m = 13
    for h in range(m):
        t = (h + 0.5) / m
        n = max(12, round(math.tau * (side(t, 0) @ X) / 58))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            u = W.unit(side(t + 0.02, a) - side(t - 0.02, a))
            s = W.unit(side(t, a + 0.03) - side(t, a - 0.03))
            wide = np.linalg.norm(side(t, a + math.pi / n) - side(t, a - math.pi / n))
            high = np.linalg.norm(side(t + 0.5 / m, a) - side(t - 0.5 / m, a))
            stream = math.sin(2.5 * a + 3.4 * t + 0.6) > 0.90 or math.sin(3 * a - 2 * t + 2.2) > 0.955
            w.part = "lava" if stream else "cone"
            w.plate(side(t, a), W.unit(np.cross(s, u)), u, (wide * 0.95, 14, high * 0.95), C if stream else ((B, W.BLUE, B)[(h + i // 3) % 3]))
    top = side(1.0, 0) @ Z
    for h in range(3):                                            # down inside. It is brighter than it was at breakfast
        for i in range(15):
            o, s = ring(math.tau * (i + 0.5 * (h % 2)) / 15)
            R = 128 - 27 * h
            w.part = "throat"
            w.plate(Z * (top - 26 - 40 * h) + o * R, W.unit(-o + Z * 0.7), s, (43, 11, math.tau * R / 15 * 0.93), C if h else B)
    for r, n in ((52, 9), (18, 3)):
        for i in range(n):
            o, s = ring(math.tau * i / n)
            w.part = "lava"
            w.plate(Z * (top - 142) + o * r, Z, o, (math.tau * r / n * 0.9, 14, 33), C)


def smoke(w):
    top = side(1.0, 0) @ Z
    for h in range(6):
        c = Z * (top - 60 + 52 * h) + ring(0.9)[0] * 7 * h * h
        R = 34 + 13 * h
        n = 8 + h
        for i in range(n):
            o, s = ring(math.tau * i / n + 0.4 * h)
            p = c + o * R + Z * 9 * math.sin(3 * i + h)
            if np.linalg.norm(p) > 1160:
                continue
            w.part = "smoke"
            w.plate(p, W.unit(o + Z * 0.5 * math.sin(h)), Z, (math.tau * R / n * 0.88, 9, 44), (W.BLUE, A)[h % 2])
    for i in range(13):                                           # and one or two of these
        a = 2.4 * i
        o, s = ring(a)
        q = 70 + 17 * i
        p = Z * (top + 130 - 0.0021 * q * q * (1 + i % 3) + 60 * math.sin(i)) + o * (120 + q)
        if not 640 < np.linalg.norm(p) < 1150:
            continue
        u = W.unit(o + Z * math.sin(3 * i))
        w.part = "bomb"
        w.plate(p, u, W.tangent_pair(u)[0], (30, 26, 34), C)
        for j in range(3):
            w.part = "tail"
            w.plate(p - W.unit(o * 0.6 + Z * 0.5) * (30 + 23 * j), W.tangent_pair(u)[1], W.unit(o * 0.6 + Z * 0.5), (13 - 3 * j, 7, 20), A if j else C)


def cafe(w):
    """Four tables, one waiter, and a man who has not decided between the cake and the other cake."""
    top = side(1.0, 0) @ Z
    n = 24
    for i in range(n):
        o, s = ring(math.tau * i / n)
        w.part = "terrace"
        w.plate(Z * (top + 12) + o * (RIM + 28), Z, s, (78, 12, math.tau * (RIM + 28) / n * 0.95), W.BLUE if i % 2 else A)
        w.part = "fence"
        w.plate(Z * (top + 42) + o * (RIM + 66), o, Z, (7, 7, 48), A)
        w.plate(Z * (top + 60) + o * (RIM + 66), Z, s, (8, 6, 30), W.BLUE)
    for k in range(7):
        a = math.tau * k / 7 + 0.25
        o, s = ring(a)
        c = Z * (top + 18) + o * (RIM + 26)
        w.part = "table"
        w.plate(c + Z * 21, o, Z, (6, 6, 42), B)
        w.plate(c + Z * 46, Z, o, (42, 6, 42), W.BLUE)
        if k in (1, 3, 5):                                        # an umbrella. It will not help
            w.part = "shade"
            w.plate(c + Z * 92, o, Z, (5, 5, 90), B)
            for i in range(6):
                e = o * math.cos(math.tau * i / 6) + s * math.sin(math.tau * i / 6)
                w.plate(c + Z * 146 + e * 34, W.unit(Z + e * 0.5), np.cross(Z, e), (36, 5, 32), C if i % 2 else A)
        elif k == 0:
            w.part = "people"
            person(w, c + s * 44, Z, W.unit(-s), A, B, (0.6, 2.2), 0.66)
            person(w, c - s * 52 + o * 8, Z, s, B, W.BLUE, (1.4, 1.5), 0.78)
            w.part = "tray"
            w.plate(c - s * 24 + Z * 78 + o * 4, Z, s, (24, 4, 24), A)
        else:
            for j in range(4):
                w.part = "chair"
                w.plate(c - s * 40 + Z * (14 + 15 * j), Z, s, (24, 5, 24), C)
                w.plate(c - s * 52 + Z * (24 + 15 * j), s, Z, (24, 5, 11), C)


def railway(w):
    """There are two cars. That one is coming down with everybody in it."""
    a = -0.55
    for i in range(34):
        t = 0.02 + 0.96 * i / 34
        o, s = ring(a)
        u = W.unit(side(t + 0.02, a) - side(t - 0.02, a))
        nn = W.unit(np.cross(s, u))
        nn = nn if nn @ o > 0 else -nn
        p = side(t, a) + nn * 24
        w.part = "sleeper"
        w.plate(p, nn, s, (11, 9, 88), W.BLUE)
        for k in (-1, 1):
            w.part = "rail"
            w.plate(p + nn * 10 + s * k * 25, nn, u, (8, 8, 23), A)
        if i in (9, 25):
            w.part = "car"
            down = i == 9
            for j in range(3):
                q = p + nn * (32 + 0 * j) + u * (-46 + 46 * j) + Z * 26 * j * 0
                w.plate(q + nn * 14, s, u, (54, 58, 42), C if j % 2 == 0 else A)
                w.plate(q + nn * 52, nn, u, (66, 8, 44), B)
            for j in range(4 if down else 0):
                w.part = "people"
                q = p + nn * 74 + u * (-54 + 34 * j)
                uu = W.unit(nn + Z * 0.6)
                person(w, q, uu, W.unit(np.cross(s, uu)) * (1 if j % 2 else -1), (B, A)[j % 2], C, (2.7, 2.7), 0.55)


def town(w):
    """They have put the shutters up and the hens in."""
    for i, d in enumerate(W.fibonacci(210)):
        if d @ Z > 0.36 or i % 2:
            continue
        c = d * (rise(d) + 3)
        k = i // 2
        if k % 4 == 0:
            w.sow(c, d, (W.BED, W.CLIMB, W.LEDGE)[k // 4 % 3])
        elif k % 4 in (1, 3):
            cottage(w, c, d, turned(d, X * math.sin(k) + Y * math.cos(k) + Z * 0.3), 1.05, W.BLUE, (A, C, B)[k // 2 % 3])
        else:
            round_tree(w, c, d, 1.0, A)


def floor(w):
    def paint(d, i, h):
        return ("field", (A, W.BLUE, B, W.BLUE)[(i // 3 + h // 2) % 4], False, 0)
    ground(w, rise, 30, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    cafe(w)
    railway(w)
    smoke(w)
    mountain(w)
    town(w)
    floor(w)
    core(w)
    air.fill(w, "cup", "train", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="cloud")
    land.first(w, "people", "tray", "table", "chair", "shade", "fence", "terrace", "car", "rail", "sleeper", "bomb", "tail", "smoke", "lava", "throat", "cone", "house", "roof", "trunk", "leaf", "field", "core")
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
    "whole": look(X * 900 + Z * 660 - Y * 420, Z * 580, 106, Z),
    "rim": look(Z * 1080 + X * 330 + Y * 60, Z * 900 + X * 60, 106, Z),
    "train": look(side(0.55, -0.55, 240) + Y * -190, side(0.62, -0.55, 20), 104, Z),
    "down": look(Z * 1080 - X * 130 - Y * 60, Z * 780, 104, X),
    "town": look(-Y * 760 - Z * 60 + X * 200, -Y * 480 - Z * 60, 106, Z),
    "far": look(-X * 900 + Z * 500 + Y * 260, Z * 420, 108, Z),
}
PARTS = {"nucleus": "Feast", "membrane": "Terminus", "cytoplasm": ("Teatime", "layers"), "sky": "Sunburst"}
FLORA = [
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Time", 4), ("Protoceratops", "Mass", 2), ("Chlamydoselachus", "Space", 4), ("Olm", "Charge", 4), ("Dimetrodon", "Charge", 2))]
HIVES = []

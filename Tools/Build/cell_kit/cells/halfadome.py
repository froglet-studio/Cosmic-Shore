"""A mountain with one half missing.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "halfadome"
SEED = 3959
NAME = "The Other Half Must Be Somewhere"
DESCRIPTION = "A granite dome split straight down with a sheer face, layers peeling off it like an onion, tents hanging on ropes half way up the wall."
ORIGIN = {
    "maker": "ice, leaning on it",
    "today": "the straightest thing that nobody ever built",
    "needs": "the other half",
}
G0 = 456.0
H = W.frame([0.96, 0.20, -0.18], [-0.22, 0.95, 0.21])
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

WIDE, TALL, FOOT = 300.0, 530.0, 462.0


def rise(d):
    return 468 + 9 * math.sin(4 * (d @ X) + 1) * math.sin(5 * (d @ Y)) + 5 * math.sin(9 * (d @ Z))


def half(w, base, up, out, along, part, k):
    """Half of a round mountain: `out` is the way the flat side looks."""
    rows = 13
    for h in range(rows):                                         # the round side
        t = math.pi / 2 * (h + 0.5) / rows
        r, y = WIDE * math.cos(t) ** 0.8, TALL * math.sin(t)
        n = max(3, round(math.pi * r / 54))
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            o = along * math.cos(a) - out * math.sin(a)
            slope = 0.8 * WIDE * math.sin(t) / (TALL * max(0.12, math.cos(t)) ** 1.0) * math.cos(t) ** 0.8
            nn = W.unit(o + up * min(4.0, slope))
            v = W.unit(np.cross(nn, np.cross(up, o)))
            L = math.pi / 2 / rows * math.hypot(TALL * math.cos(t), WIDE * math.sin(t))
            w.part = part
            w.plate(base + o * r + up * y, nn, v, (math.pi * r / n * 0.94, 15, L * 1.02), (C, W.BLUE, B, C, W.BLUE)[(h + (i // 3) * k) % 5])
    g = 46                                                        # and the flat side. It is very flat
    for i in range(-7, 8):
        for j in range(12):
            x, y = i * g, (j + 0.5) * g
            t = math.asin(min(1, y / TALL))
            if y > TALL - 12 or abs(x) > WIDE * math.cos(t) ** 0.8 - 14:
                continue
            streak = (math.sin(1.9 * i + 2) > 0.72)
            w.part = "face"
            w.plate(base + along * x + up * y + out * (4 + 5 * math.sin(2.3 * i + 1.1 * j)), out, up, (g * 0.94, 12, g * 0.95), B if streak and j > 2 else (A if (i + 2 * j) % 11 == 0 else W.BLUE))


def dome(w):
    half(w, Z * FOOT, Z, X, Y, "rock", 1)


def other(w):
    """It is round the back. It has been there the whole time."""
    half(w, -Z * 772 - Y * 250, Y, -Z, X, "rock2", 1)


def skins(w):
    """It comes off in layers, one every few thousand years, usually when nobody is under it."""
    for k in range(3):
        off = 26 + 22 * k
        for h in range(4 + k):
            t = 0.62 + 0.115 * h - 0.05 * k
            r, y = (WIDE + off) * math.cos(t) ** 0.8, (TALL + off) * math.sin(t)
            for i in range(5 - k):
                a = 1.05 + 0.62 * k + 0.17 * i
                o = Y * math.cos(a) - X * math.sin(a)
                nn = W.unit(o + Z * 1.1 * math.tan(t) * 0.8)
                w.part = "skin"
                w.plate(Z * FOOT + o * r + Z * y, nn, W.unit(np.cross(nn, np.cross(Z, o))), (r * 0.17 * 0.92, 8, 58), A if (h + k) % 2 else C)
    for i in range(12):
        a = 2.0 + 0.09 * i
        o = Y * math.cos(a) - X * math.sin(a)
        u = W.unit(o * math.sin(2 * i) + Z * math.cos(3 * i) + X * 0.4)
        w.part = "skin"
        w.plate(Z * (560 + 21 * i) + o * (372 + 13 * (i % 4)), u, W.tangent_pair(u)[0], (34, 9, 42), (C, A)[i % 2])


def climbers(w):
    """They are going to sleep there. On purpose."""
    for k, (y, z, hue) in enumerate(((-120, 690, C), (40, 800, A), (128, 640, C))):
        c = Z * z + Y * y + X * 44
        w.part = "tent"
        w.plate(c, Z, Y, (52, 7, 100), B)
        for s in (-1, 1):
            w.plate(c + Z * 34 + X * s * 15, W.unit(X * s + Z * 0.45), Y, (62, 6, 96), hue)
        for s in (-1, 1):
            w.part = "line"
            bar(w, c + Y * s * 44 + Z * 68, c + Z * 128 - X * 12, 2, 5, A if hue != A else C)
        w.part = "people"
        person(w, c + X * 32 + Z * -4 + Y * 62, Z, X, B if k % 2 else A, W.BLUE, ((0.6, 2.8), (1.3, 1.3), (2.6, 0.6))[k], 0.6)
    for i in range(13):
        w.part = "line"
        w.plate(Z * (505 + 36 * i) - Y * 28 + X * 30, X, Z, (5, 5, 32), C if i % 2 else A)
    for k, z in enumerate((566, 742, 872)):
        w.part = "people"
        person(w, Z * z - Y * 28 + X * 42, W.unit(Z * 0.93 + X * 0.36), W.unit(-X * 0.93 + Z * 0.36), (C, A, C)[k], B, ((2.7, 1.9), (2.0, 2.9), (2.8, 2.5))[k], 0.78)
    person(w, Z * (FOOT + TALL + 14) - X * 36, Z, X, A, C, (0.7, 1.9), 0.85)


def valley(w):
    for i in range(64):
        d = W.fibonacci(64)[i]
        if d @ Z > 0.76 or d @ Z < -0.72:
            continue
        c = d * (rise(d) + 3)
        if i % 4 == 0:
            w.sow(c, d, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])
        else:
            round_tree(w, c, d, 1.15, (B, A, B)[i % 3])
    for i in range(4):                                            # and four who are out looking, with a map
        d = W.unit(X * 0.95 + Y * (0.26 * i - 0.30) - Z * 0.05)
        f = W.unit(Y - d * (Y @ d))
        w.part = "people"
        person(w, d * (rise(d) + 5), d, f if i != 2 else -f, (C, A, B, C)[i], W.BLUE, ((2.2, 0.5), (1.3, 1.3), (1.3, 1.3), (0.5, 2.4))[i], 0.95)
        if i in (1, 2):
            w.part = "map"
            w.plate(d * (rise(d) + 66) + (f if i == 1 else -f) * 40, W.unit(d + (f if i == 1 else -f) * -0.6), np.cross(d, f), (34, 5, 46), A if i == 1 else C)


def floor(w):
    def paint(d, i, h):
        if abs(d @ Y - 0.34 * math.sin(3 * math.atan2(d @ Z, d @ X))) < 0.075 and d @ X > -0.2:
            return ("river", A, False, 0)
        return ("wood", (B, W.BLUE, A, W.BLUE)[(i // 2 + h) % 4], (i + 2 * h) % 14 == 0, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    climbers(w)
    dome(w)
    other(w)
    skins(w)
    valley(w)
    floor(w)
    core(w)
    air.fill(w, "tent", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "people", "line", "tent", "map", "face", "rock", "rock2", "skin", "trunk", "leaf", "river", "wood", "core")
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
    "whole": look(X * 920 + Z * 640 + Y * 330, Z * 560, 106, Z),
    "face": look(X * 430 + Z * 640 - Y * 160, Z * 790 + Y * 40, 106, Z),
    "tent": look(X * 260 + Z * 830 + Y * 210, Z * 760 - Y * 20, 104, Z),
    "round": look(-X * 830 + Z * 720 - Y * 300, Z * 700, 104, Z),
    "lost": look(-Z * 1110 + X * 280 - Y * 330, -Z * 760, 104, Y),
    "far": look(X * 1010 - Z * 260 + Y * 200, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Drillrig", "cytoplasm": ("Elementary", "clumps"), "sky": "Didntfeelathing"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ankylosaur", "Space", 2), ("Kudu", "Time", 2), ("Kentrosaurus", "Mass", 2), ("Dimetrodon", "Charge", 2), ("Diplodocus", "Charge", 2))]
HIVES = []

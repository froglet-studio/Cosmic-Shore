"""A valley full of tents and wooden flumes, with everybody standing in the river shaking a pan.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "anycolour"
SEED = 4070
NAME = "He Has Got Some, Look, No He Has Not"
DESCRIPTION = "The only one who is getting rich is the one who sells the shovels."
ORIGIN = {
    "maker": "somebody who shouted before thinking about it",
    "today": "four hundred people standing in one cold river",
    "needs": "a shovel, which is now eleven times the price",
}
G0 = 456.0
H = W.frame([0.21, 0.93, 0.30], [0.89, 0.02, -0.46])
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


UP = Y                                                            # the river goes all the way round, along S1
S1, S2 = X, Z
R = 488.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def bend(t):
    return 0.17 * math.sin(3 * t + 0.4) + 0.07 * math.sin(5 * t)


WET = 0.145


def rise(d):
    t, y = away(d)
    q = abs(y - bend(t))
    if q < WET:
        return R - 26
    return R + 175 * max(0.0, q - 0.55) + 14 * math.sin(7 * t + 4 * y) * min(1.0, 2 * max(0.0, q - 0.3))


def spot(t, a=0.0):
    d = at(t, bend(t) + a)
    f = turned(d, at(t + 0.01, bend(t + 0.01) + a) - d)
    return d, f, np.cross(d, f)


def miners(w):
    n = 46
    for k in range(n):                                            # up to the knees in it, all of them
        t = math.tau * k / n + 0.03 * math.sin(3 * k)
        a = (-0.095, 0.09, 0.0)[k % 3]
        d, f, s = spot(t, a)
        g = 2.399963 * k
        f = W.unit(f * math.cos(g) + s * math.sin(g))
        s = np.cross(d, f)
        c = d * (R - 34)
        w.part = "person"
        if k == 7:                                                # he has got some
            person(w, c + d * 12, d, f, C, B, (2.9, 2.9), 1.1)
            for j in range(5):
                w.part = "gold"
                w.plate(c + d * 146 + s * 11 * (j - 2) + d * 8 * math.sin(3 * j), d, f, (9, 11, 9), C)
            continue
        person(w, c, d, f, (B, A, W.BLUE)[k % 3], (C, B)[k % 2], (1.1, 1.1), 0.98)
        w.part = "pan"
        for j in range(6):
            o = f * math.cos(math.tau * j / 6) + s * math.sin(math.tau * j / 6)
            w.plate(c + f * 46 + d * 58 + o * 15, W.unit(o - d * 0.9), np.cross(d, o), (13, 5, 16), W.BLUE if k % 2 else C)
        w.plate(c + f * 46 + d * 52, d, f, (18, 5, 18), C if k % 9 == 7 else A)


def flume(w, t0, a0, a1, side, hue):
    """Down from the hill on legs, and into a long box with bars across the bottom of it."""
    n = 11
    for j in range(n):
        q = (j + 0.5) / n
        d, f, s = spot(t0 + 0.09 * q * math.sin(3 * q), side * (a0 + (a1 - a0) * q))
        e = spot(t0 + 0.09 * (q + 0.01) * math.sin(3 * q + 0.03), side * (a0 + (a1 - a0) * (q + 0.01)))[0]
        z = R + 150 - 128 * q
        v = W.unit(e * (z - 1.28) - d * z)
        x = np.cross(d, v)
        L = (a0 - a1) * R / n
        w.part = "flume"
        w.plate(d * z, W.unit(np.cross(v, x)), v, (34, 6, L * 0.96), A)
        for m in (-1, 1):
            w.plate(d * (z + 13) + x * m * 20, x, v, (28, 6, L * 0.96), hue if j % 2 else W.BLUE)
        g = rise(d)
        if z - g > 26 and j % 2 == 0:
            w.part = "leg"
            for m in (-1, 1):
                w.plate(d * (g + z - 6) / 2 + x * m * 27, v, W.unit(d - x * m * 0.2), (8, 8, z - g - 6), B)
            w.plate(d * (g + (z - g) * 0.5), v, x, (7, 7, 44), B)
    d, f, s = spot(t0 + 0.02, side * (WET + 0.02))
    for j in range(4):
        w.part = "pile"                                           # and this is all the rest of it, which is not gold
        r = 30 - 6 * j
        w.plate(d * (R + 8 + 12 * j) + f * 60, d, W.unit(f + s * 0.4 * j), (2 * r, 12, 2 * r), W.BLUE if j % 2 else B)


def flumes(w):
    for k in range(13):
        flume(w, math.tau * k / 13 + 0.1, 0.72, 0.13, 1 if k % 2 else -1, (C, B)[k % 3 == 0])


def tent(w, d, f, hue):
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    w.part = "tent"
    for m in (-1, 1):
        for x in (-1, 1):
            w.plate(c + s * m * 19 + f * x * 20 + d * 27, W.unit(s * m + d * 0.7), W.unit(d - s * m * 0.7), (38, 5, 62), hue)
    w.plate(c - f * 38 + d * 20, f, s, (36, 5, 40), hue)
    w.part = "pole"
    w.plate(c + f * 42 + d * 30, f, d, (6, 6, 62), B)


def camp(w):
    for k in range(76):
        t = math.tau * k * 0.618034
        a = (0.40 + 0.40 * ((k * 0.7549) % 1.0)) * (1 if k % 2 else -1)
        if min(abs(math.atan2(math.sin(t - math.tau * j / 13 - 0.1), math.cos(t - math.tau * j / 13 - 0.1))) + (0 if (1 if j % 2 else -1) == (1 if k % 2 else -1) else 9) for j in range(13)) < 0.12:
            continue
        if abs(math.atan2(math.sin(t - 0.75), math.cos(t - 0.75))) < 0.34 and a > 0:
            continue
        d, f, s = spot(t, a)
        tent(w, d, s * (-1 if a > 0 else 1) + f * 0.5 * math.sin(k), C)


def street(w):
    """The only people making any money."""
    for j in range(5):
        d, f, s = spot(0.75 + 0.145 * (j - 2), 0.44)
        f = turned(d, at(away(d)[0], bend(away(d)[0])) - d)
        s = np.cross(d, f)
        c = d * (R + 5)
        H = (92, 112, 140, 104, 92)[j]
        hue = (B, A, C, B, A)[j]
        for h in range(3):
            w.part = "front"
            for x in (-1, 1):
                w.plate(c + f * 34 + s * x * 19 + d * H / 3 * (h + 0.5), f, s, (H / 3 * 0.93, 7, 21 if h == 0 else 35), hue if h % 2 == 0 else W.BLUE)
            w.part = "shop"
            for m in (-1, 1):
                if h < 2:
                    w.plate(c + s * m * 33 - f * 8 + d * H / 3 * (h + 0.5), s, f, (H / 3 * 0.93, 7, 72), hue)
        w.plate(c - f * 10 + d * H * 0.69, d, s, (74, 7, 72), W.BLUE)
        w.part = "porch"
        w.plate(c + f * 60 + d * 56, W.unit(d + f * 0.2), s, (46, 6, 72), C if hue != C else A)
        for x in (-1, 1):
            w.plate(c + f * 78 + s * x * 30 + d * 27, f, d, (6, 6, 50), B)
        w.part = "person"
        person(w, c + f * (62 + 8 * (j % 2)) + s * 8, d, f, (A, C)[j % 2], B, (0.5, 2.6) if j == 2 else (0.7, 0.7), 0.7)
        if j == 2:                                                # one shovel. There were two just now
            for i in range(7):
                w.part = "shovel"
                x = c + f * 88 + s * (i - 3) * 12 + d * 30
                w.plate(x, f, d, (4, 4, 52), W.BLUE)
                w.plate(x + d * 34, f, d, (10, 4, 17), C)


def mules(w):
    for k in range(15):
        t = math.tau * k / 15 + 0.22
        d, f, s = spot(t, (0.30 + 0.03 * (k % 3)) * (-1 if k % 2 else 1))
        c = d * (rise(d) + 3)
        w.part = "mule"
        for x in (-1, 1):
            for m in (-1, 1):
                w.plate(c + f * x * 21 + s * m * 9 + d * 17, s, d, (8, 8, 34), B)
            w.plate(c + s * x * 20 + d * 47, s, f, (28, 15, 36), C)
        w.plate(c + d * 47, d, f, (22, 24, 60), B)
        w.plate(c + f * 38 + d * 66, s, W.unit(d + f * 0.8), (13, 14, 32), B)
        w.plate(c + f * 54 + d * 74, d, W.unit(f - d * 0.5), (12, 12, 27), B)
        for x in (-1, 1):
            w.plate(c + f * 45 + s * x * 6 + d * 92, s, W.unit(d + s * x * 0.2), (5, 5, 21), W.BLUE)


def valley(w):
    def paint(d, i, h):
        t, y = away(d)
        q = abs(y - bend(t))
        if q < WET:
            return ("river", A, False, 0)
        if q < 0.24:
            return ("shingle", W.BLUE, False, 0)
        return ("hill", W.BLUE if q < 0.62 else (B, C)[int((q - 0.62) / 0.22) % 2], q > 0.85 and (i + h) % 2 == 0, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    miners(w)
    street(w)
    flumes(w)
    mules(w)
    camp(w)
    valley(w)
    core(w)
    air.fill(w, "bucket", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "gold", "pan", "person", "shovel", "mule", "porch", "front", "shop", "pole", "tent", "flume", "leg", "pile", "river", "shingle", "hill", "core")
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
    "whole": look(UP * 1080 + S2 * 200, UP * 260, 104, S2),
    "river": look(spot(-0.42)[0] * 590, spot(0.05)[0] * 510, 104, spot(-0.2)[0]),
    "some": look(spot(math.tau * 7 / 46 - 0.24, 0.05)[0] * 560, spot(math.tau * 7 / 46 + 0.03, 0.05)[0] * 560, 104, spot(math.tau * 7 / 46)[0]),
    "street": look(spot(0.70, 0.02)[0] * 590, spot(0.76, 0.46)[0] * 555, 104, spot(0.75, 0.2)[0]),
    "flume": look(spot(math.tau * 5 / 13 - 0.20, 0.52)[0] * 665, spot(math.tau * 5 / 13 + 0.12, 0.30)[0] * 575, 104, spot(math.tau * 5 / 13, 0.4)[0]),
    "far": look(-UP * 640 - S2 * 930, UP * 0, 104, S1),
}
PARTS = {"nucleus": "Hats", "membrane": "Zellige", "cytoplasm": ("Burr", "even"), "sky": "Nottired"}
FLORA = [
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rosette", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heron", "Mass", 4), ("Salamander", "Charge", 4), ("Manatee", "Space", 2), ("Waterscorpion", "Time", 4), ("Argyroneta", "Charge", 4))]
HIVES = []

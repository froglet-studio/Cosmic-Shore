"""A lake that is a road for ten weeks of the year.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "crossingtheice"
SEED = 3973
NAME = "Undo Your Seat Belt"
DESCRIPTION = "A road ploughed across a frozen lake with lorries far apart, a crack running, and a cafe on skis in the middle."
ORIGIN = {
    "maker": "four feet of ice, which is enough. Probably",
    "today": "a road that will not be there in April",
    "needs": "everybody to stay a long way apart",
}
G0 = 456.0
H = W.frame([0.94, 0.30, -0.15], [-0.30, 0.95, 0.06])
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


TRUCKS = 9


def track(a):
    """The road goes round twice, because it has to keep off the thin bits."""
    z = 0.52 * math.sin(a * 0.5 + 0.4) + 0.14 * math.sin(2.5 * a)
    m = math.sqrt(1 - z * z)
    return X * m * math.cos(a) + Y * m * math.sin(a) + Z * z


ROAD = [track(math.tau * 2 * i / 240) for i in range(240)]
THIN = W.unit(-Z * 0.96 + X * 0.2)


def off(d):
    return min(np.linalg.norm(d - p) for p in ROAD)


def rise(d):
    q = off(d)
    if d @ THIN > 0.80:
        return 458
    return 470 + (0 if q < 0.082 else (24 if q < 0.15 else 4 + 3 * math.sin(9 * (d @ X) + 6 * (d @ Y))))


def go(i):
    d = ROAD[i % 240]
    return d, turned(d, ROAD[(i + 1) % 240] - d)


def lorries(w):
    """Doors open, belts off, windows down, and nobody is to stop."""
    for k in range(TRUCKS):
        d, f = go(26 * k + 7)
        g = np.cross(d, f)
        c = d * 473
        hue = (B, A, B)[k % 3]
        w.part = "cab"
        w.plate(c + d * 40 + f * 62, d, f, (52, 52, 44), hue)
        w.plate(c + d * 78 + f * 56, d, f, (48, 20, 30), W.BLUE)
        w.plate(c + d * 28 + f * 93, d, f, (44, 30, 14), W.BLUE)
        for s in (-1, 1):                                         # the doors are open, in case
            w.plate(c + d * 48 + f * 76 + g * s * 44, W.unit(f + g * s * 0.4), d, (30, 5, 42), hue)
            w.part = "lamp"
            w.plate(c + d * 30 + f * 104 + g * s * 16, f, d, (12, 7, 12), C if hue != C else A)
            for i in range(4):
                w.part = "wheel"
                w.plate(c + d * 11 + f * (68 - 50 * i) + g * s * 25, g, f, (25, 12, 25), W.BLUE)
            w.part = "cab"
        for i in range(3):
            w.part = "load"
            if k % 3 == 0:
                w.plate(c + d * 58 + f * (4 - 47 * i), d, f, (54, 60, 45), A if i % 2 else W.BLUE)
            elif k % 3 == 1:                                      # a house
                w.plate(c + d * 50 + f * (4 - 47 * i), d, f, (54, 44, 45), C)
                for s in (-1, 1):
                    w.plate(c + d * 90 + f * (4 - 47 * i) + g * s * 17, W.unit(d + g * s * 0.9), f, (45, 8, 45), B)
            else:
                for s in (-1, 1):
                    for h in range(2):
                        w.plate(c + d * (38 + 25 * h) + f * (4 - 47 * i) + g * s * 13, d, f, (23, 23, 45), C if h else A)


def cafe(w):
    """It is on skis. In March they pull it off, and one year they were late."""
    d = W.unit(X * 0.50 - Y * 0.30 + Z * 0.86)
    f = turned(d, Y)
    g = np.cross(d, f)
    c = d * (rise(d) + 4)
    for s in (-1, 1):
        for i in range(6):
            w.part = "ski"
            w.plate(c + g * s * 52 + f * (-125 + 50 * i) + d * (8 + (22 if i == 5 else 0)), W.unit(d - f * (0.6 if i == 5 else 0)), f, (18, 7, 48), A)
        for i in range(3):
            w.part = "cafe"
            w.plate(c + g * s * 60 + f * (-60 + 60 * i) + d * 78, g, f, (86, 9, 57), C if i != 1 else A)
            w.plate(c + g * s * 34 + f * (-60 + 60 * i) + d * 146, W.unit(d + g * s * 0.75), f, (84, 10, 58), B)
        w.plate(c + f * s * 92 + d * 78, f, g, (86, 9, 106), C)
    w.plate(c + d * 32, d, f, (118, 9, 180), W.BLUE)
    for h in range(3):
        w.part = "chimney"
        w.plate(c + d * (170 + 27 * h) + f * 44, f, d, (20, 20, 25), W.BLUE if h % 2 else C)
    for i in range(8):
        p = c + d * (262 + 29 * i) + f * (44 + 25 * i) + g * 17 * math.sin(1.1 * i)
        for j in range(5):
            o = f * math.cos(math.tau * j / 5 + i) + g * math.sin(math.tau * j / 5 + i)
            w.part = "smoke"
            w.plate(p + o * (12 + 3 * i), o, d, (15 + 3 * i, 5, 23), W.BLUE if i % 2 else A)
    w.part = "cup"                                                # that is the sign
    m = c + d * 225 - f * 62
    for i in range(9):
        o = f * math.cos(math.tau * i / 9) + g * math.sin(math.tau * i / 9)
        for h in range(2):
            w.plate(m + o * (31 + 4 * h) + d * (31 * h), W.unit(o - d * 0.15), d, (23, 6, 29), A)
    w.plate(m - f * 54 + d * 14, g, d, (20, 8, 34), A)
    for i in range(5):
        e = W.unit(d + g * (0.30 + 0.03 * i) + f * (-0.2 + 0.13 * i))
        w.part = "people"
        person(w, e * (rise(e) + 4), e, turned(e, -g if i % 2 else f), (B, A, C)[i % 3], C if i % 3 != 2 else A, ((1.4, 0.5), (0.5, 1.4), (1.4, 1.4))[i % 3], 0.9)


def crack(w):
    """It has done that all winter. It is meant to do that. It did not use to be so long."""
    a = W.unit(X * 0.9 + Z * 0.55 + Y * 0.2)
    b = W.unit(-X * 0.35 + Y * 0.9 - Z * 0.72)
    p = None
    for i in range(34):
        t = i / 33
        d = W.unit(a * (1 - t) + b * t)
        s = np.cross(d, W.unit(b - a))
        q = W.unit(d + s * 0.055 * (1 if i % 2 else -1) * (0.5 + 0.5 * math.sin(2.3 * i) ** 2))
        q = q * (rise(q) + 11)
        if p is not None:
            w.part = "crack"
            bar(w, p, q, 1, 12, A)
        if i % 5 == 2:
            for m in range(3):
                e = W.unit(q + s * (26 + 34 * m) * (1 if i % 2 else -1) + W.unit(b - a) * 22 * m)
                w.part = "crack"
                w.plate(e * (rise(e) + 9), e, turned(e, s * (1 if i % 2 else -1) + W.unit(b - a) * 0.6), (7, 8, 36), A)
        p = q


def spring(w):
    """And round here it is April already. He has got out, to have a look."""
    d = THIN
    x, y = W.tangent_pair(d)
    for i in range(34):
        r = 19 * math.sqrt(i + 0.7)
        a = 2.39996 * i
        o = x * math.cos(a) + y * math.sin(a)
        q = W.unit(d * 460 + o * r * 1.95)
        n = W.unit(q + o * 0.14 * math.sin(3 * i) + np.cross(q, o) * 0.12 * math.cos(2 * i))
        w.part = "floe"
        K = 42 + 13 * math.sin(2.7 * i)
        w.plate(q * 472, n, turned(n, o * math.cos(i) + np.cross(d, o) * math.sin(i)), (K, 16, K * 1.2), W.BLUE if i % 3 else B)
    for k in range(3):
        a = 2.1 * k + 0.4
        o = x * math.cos(a) + y * math.sin(a)
        q = W.unit(d * 460 + o * 384)
        w.part = "sign"
        c = q * (rise(q) + 4)
        f = turned(q, o)
        w.plate(c + q * 44, f, q, (9, 9, 88), B)
        for i in range(3):
            v = W.unit(np.cross(q, f) * math.cos(math.tau * i / 3 + math.pi / 2) + q * math.sin(math.tau * i / 3 + math.pi / 2))
            w.plate(c + q * 118 - v * 17, f, np.cross(f, v), (10, 9, 62), C)
        w.part = "people"
        e = W.unit(q + np.cross(q, f) * 0.19)
        person(w, e * (rise(e) + 4), e, turned(e, -o), (A, C, B)[k], C if k != 1 else A, ((0.4, 2.0), (1.7, 1.7), (1.3, 1.3))[k], 0.95)


def lights(w):
    """There is something to look at, at any rate."""
    for k in range(3):
        for i in range(46):
            a = math.tau * (0.62 * i / 46) + 2.05 * k
            z = 0.42 - 0.34 * k + 0.17 * math.sin(3 * a + k)
            m = math.sqrt(max(0, 1 - z * z))
            d = X * m * math.cos(a) + Y * m * math.sin(a) + Z * z
            r = 1010 + 50 * math.sin(4 * a + 2 * k)
            s = turned(d, np.cross(Z, d) + Z * 0.5 * math.cos(3 * a + k))
            w.part = "aurora"
            for h in range(2):
                w.plate(d * (r - 74 * h), np.cross(d, s), d, (39, 6, 68 + 14 * math.sin(5 * a)), (A, B, A)[k] if h == 0 else W.BLUE)


def drill(w):
    for k in range(7):
        i = 30 * k + 20
        d, f = go(i)
        g = np.cross(d, f)
        q = W.unit(d + g * 0.21 * (1 if k % 2 else -1))
        if q @ THIN > 0.72 or off(q) < 0.13 or q @ W.unit(X * 0.50 - Y * 0.30 + Z * 0.86) > 0.93:
            continue
        c = q * (rise(q) + 4)
        t = turned(q, d - q)
        w.part = "people"
        person(w, c, q, t, (C, B, A)[k % 3], A if k % 3 != 2 else C, (1.3, 1.3), 0.95)
        for h in range(5):
            w.part = "drill"
            w.plate(c + t * 46 + q * (12 + 21 * h), W.unit(t * math.cos(1.2 * h) + np.cross(q, t) * math.sin(1.2 * h)), q, (17 if h < 3 else 7, 5, 20), C if h % 2 else W.BLUE)
        w.plate(c + t * 46 + q * 116, t, np.cross(q, t), (7, 7, 52), C)
    for i, d in enumerate(W.fibonacci(130)):
        if i % 2 == 0 and off(d) > 0.19 and d @ THIN < 0.6 and d @ W.unit(X * 0.50 - Y * 0.30 + Z * 0.86) < 0.9:
            if i % 4 == 0:
                w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])


def floor(w):
    def paint(d, i, h):
        if d @ THIN > 0.80:
            return ("water", A, False, 0)
        q = off(d)
        if q < 0.082:
            return ("road", C, False, 0)
        if q < 0.15:
            return ("bank", W.BLUE, False, 0)
        return ("ice", W.BLUE if math.sin(5 * (d @ X) + 8 * (d @ Z)) > -0.2 else B, False, 0)
    ground(w, rise, 40, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    lorries(w)
    cafe(w)
    spring(w)
    drill(w)
    crack(w)
    lights(w)
    floor(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="snowman")
    land.first(w, "people", "sign", "lamp", "cab", "load", "wheel", "cup", "ski", "cafe", "chimney", "smoke", "drill", "crack", "floe", "aurora", "road", "bank", "ice", "water", "core")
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
    "whole": look(X * 760 + Z * 660 - Y * 420, Z * 100, 106, Z),
    "road": look(ROAD[2] * 590 - go(2)[1] * 60, ROAD[14] * 520, 106, ROAD[4]),
    "cafe": look(W.unit(X * 0.50 - Y * 0.30 + Z * 0.86) * 800 + Y * 260 + X * 260, W.unit(X * 0.50 - Y * 0.30 + Z * 0.86) * 590, 102, W.unit(X * 0.50 - Y * 0.30 + Z * 0.86)),
    "crack": look(W.unit(X * 0.35 + Y * 0.75) * 830 + Z * 200, W.unit(X * 0.3 + Y * 0.8) * 470, 104, Z),
    "spring": look(-Z * 800 + X * 420 + Y * 160, -Z * 480, 104, X),
    "far": look(-X * 760 - Y * 560 + Z * 200, Y * 0, 110, Z),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Scales", "cytoplasm": ("Snowday", "streams"), "sky": "Holdeverything"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Liverwort", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Betta", "Time", 4), ("Triops", "Charge", 4), ("Argyroneta", "Space", 4), ("Heron", "Mass", 4), ("Apalone", "Charge", 4))]
HIVES = []

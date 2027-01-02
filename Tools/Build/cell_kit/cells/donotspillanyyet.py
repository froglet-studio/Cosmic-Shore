"""Two lines of people from the river to the bakery, one passing full buckets up and one passing empty ones back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donotspillanyyet"
SEED = 4223
NAME = "Full Ones Up, Empty Ones Down"
DESCRIPTION = "Two lines of people from the river to the bakery, one passing full buckets up and one passing empty ones back. The bakery roof is alight. By the time a bucket gets there it is about a cupful, because of Mr. Pell, who is fourth from the end and waves when he talks. The bell is ringing. The baker is on the roof with a wet sack. The bread is fine, by the way."
ORIGIN = {
    "maker": "a river, a bakery, and a very small spark",
    "today": "buckets",
    "needs": "everybody. Yes, you as well",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.22], [0.95, 0.00, 0.31])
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


RIVER = -1.42


def way(d):
    return math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R


def wet(d):
    t, z = way(d)
    q = (t - RIVER - 0.10 * math.sin(z / 150) + math.pi) % math.tau - math.pi
    return 0.21 - abs(q)


def rise(d):
    if wet(d) > 0:
        return R - 3
    t, z = way(d)
    k = min(1.0, max(0.0, (abs(z) - 330) / 160))
    return R + 12 + k * 20 * (1 + math.sin(6 * d @ F + 4 * d @ UP))


def pail(w, c, d, f, k, hue, tip=0.0, full=0):
    v = W.unit(d + f * tip)
    w.part = "bucket"
    hoop(w, c, v, W.unit(np.cross(d, f)), 15 * k, 6, 29 * k, 6 * k, (hue,), -0.22)
    if full:
        w.plate(c + v * 13 * k, v, W.unit(np.cross(v, np.cross(d, f))), (22 * k, 6 * k, 22 * k), W.BLUE)
    w.plate(c + v * 25 * k, W.unit(np.cross(v, np.cross(d, f))), W.unit(np.cross(d, f)), (6 * k, 5 * k, 30 * k), W.BLUE)


def lines(w):
    n = 27
    for m in (-1, 1):
        for i in range(n):
            t = -1.17 + 2.06 * i / (n - 1)
            c = run(t, m * 62, 12)
            d = W.unit(c)
            f = W.unit(F * math.cos(t) - UP * math.sin(t))
            pell = m > 0 and i == n - 4                           # he waves when he talks
            person(w, c + d * 2, d, turned(d, S * -m + (f * (0.5 if i % 2 else -0.5))), W.BLUE if i % 2 else B, (B, W.BLUE, B)[i % 3], (2.6, 2.4) if pell else (1.15, 1.15), 0.86)
            if i < n - 1:
                g = run(t + 1.03 / (n - 1), m * 30, 12)
                e = W.unit(g)
                y = 58 + 9 * math.sin(2.1 * i)
                if m > 0:
                    pail(w, g + e * y, e, f, 1.05, A, 0.1 * math.sin(3 * i), 1)
                    if i % 3 == 0 or i > n - 6:                   # that was most of it
                        w.part = "splash"
                        for j in range(3):
                            w.plate(g + e * (y + 26 - 10 * j) - f * (9 + 8 * j) - S * (16 + 5 * j), W.unit(f + e * 0.4), e, (8, 6, 17), A)
                else:
                    pail(w, g + e * y, e, f, 1.05, C, 0.9 * (-1) ** i, 0)
    d = W.unit(run(-1.24, 10))
    f = turned(d, -F * math.cos(1.24) - UP * math.sin(1.24))
    person(w, d * (rise(d) + 2), d, f, A, C, (1.2, 0.8), 0.95)
    pail(w, d * (rise(d) + 30) + f * 62, d, f, 1.2, A, 0.8, 1)


def bakery(w):
    # the bread is fine
    c = run(1.13, 0, 12)
    d = W.unit(c)
    f = W.unit(UP * math.sin(1.13) - F * math.cos(1.13))          # its front looks back up the street
    s = np.cross(d, f)

    def at(x, z, y):
        return c + f * x + s * z + d * y
    for h in range(3):
        for i in range(4):
            z = (i - 1.5) * 56
            if h == 0 and i in (1, 2):
                continue
            w.part = "bakery"
            w.plate(at(52, z, 28 + 54 * h), f, s, (52, 11, 54), B if (i + h) % 2 else W.BLUE)
        for m in (-1, 1):
            for x in (-28, 24):
                w.plate(at(x, m * 112, 28 + 54 * h), s, d, (50, 11, 52), B)
        for i in range(4):
            w.plate(at(-56, (i - 1.5) * 56, 28 + 54 * h), f, s, (52, 11, 54), B)
    w.part = "bread"
    w.plate(at(38, 0, 24), d, s, (30, 8, 104), W.BLUE)
    for i in range(4):
        hoop(w, at(42, (i - 1.5) * 25, 38), s, d, 9, 5, 21, 6, (C,))
    w.plate(at(66, 0, 112), W.unit(f + d * 0.2), s, (28, 8, 150), C)
    w.plate(at(72, 0, 112), W.unit(f + d * 0.2), s, (11, 7, 110), W.BLUE)
    w.part = "tiles"
    for m in (-1, 1):
        for h in range(3):
            for i in range(5):
                if (i, h) in ((1, 1), (2, 1), (2, 2), (3, 2), (1, 2)):  # there was a roof there
                    continue
                w.plate(at(m * (56 - 21 * h), (i - 2) * 50, 172 + 25 * h), W.unit(d * 0.66 + f * m * 0.75), s, (33, 9, 48), C if (i + h) % 2 else B)
    w.part = "fire"
    for i in range(24):
        a = 2.399 * i
        r = 74 * math.sqrt((i + 0.5) / 24)
        tall = (78 - 0.55 * r) * (0.8 + 0.5 * ((i * 5) % 4) / 3)
        o = f * math.cos(a) * 0.55 + s * math.sin(a)
        b = at(0, 0, 190) + o * r
        for j in range(3):
            v = W.unit(d + s * 0.35 * math.sin(1.4 * j + i) - o * 0.12)
            w.plate(b + d * tall * (j + 0.4) * 0.62 + s * 8 * math.sin(1.5 * j + i), W.unit(np.cross(v, W.unit(o + f * 0.1))), v, ((25, 18, 9)[j], 8, tall * 0.6), C)
    w.part = "smoke"
    for i in range(8):
        e = at(0, 0, 372 + 31 * i) - f * (5 * i * i) + s * 30 * math.sin(0.8 * i)
        if np.linalg.norm(e) > 1120:
            break
        hoop(w, e, W.unit(d - f * 0.06 * i), s, 28 + 8.5 * i, 7, 33, 9, (W.BLUE, B), 0.25 * math.sin(2 * i), 0.5 * (i % 2))
    person(w, at(34, 82, 204), d, W.unit(-s + f * 0.3), A, W.BLUE, (2.6, 1.4), 1.0)     # with a wet sack
    w.part = "sack"
    for j in range(3):
        w.plate(at(46, 28 - 9 * j, 300 - 24 * j), W.unit(f + s * 0.3), W.unit(d + s * 0.4), (42, 8, 25), A)
    # a ladder, and the last bucket
    w.part = "ladder"
    for m in (-1, 1):
        stick(w, at(112, 84 + 14 * m, 2), at(66, 84 + 14 * m, 186), 7, 7, C)
    for h in range(6):
        w.plate(at(107 - 7.4 * h, 84, 20 + 29 * h), d, s, (7, 7, 26), C)


def village(w):
    for m in (-1, 1):
        for i in range(8):
            t = -0.98 + 0.235 * i
            if i == 7:
                continue
            c = run(t, m * 208, 12)
            d = W.unit(c)
            f = turned(d, -S * m)
            s = np.cross(d, f)
            many = 2 + (i * 3 + (m > 0)) % 2
            hue = (B, W.BLUE, B, C)[(i + (m > 0)) % 4]
            for h in range(many):
                w.part = "house"
                w.plate(c + f * 34 + d * (26 + 50 * h), f, s, (48, 9, 84), hue)
                w.plate(c - f * 40 + d * (26 + 50 * h), f, s, (48, 9, 84), hue)
                for q in (-1, 1):
                    w.plate(c + s * q * 41 - f * 3 + d * (26 + 50 * h), s, f, (48, 9, 62), hue)
                    w.part = "window"
                    w.plate(c + f * 42 + s * q * 20 + d * (30 + 50 * h), f, d, (18, 7, 25), A if (i + h) % 2 else C)
                    w.part = "house"
            w.part = "tiles"
            for q in (-1, 1):
                w.plate(c + f * (q * 25 - 3) + d * (50 * many + 20), W.unit(d + f * q * 0.7), s, (56, 9, 94), C if hue != C else B)
            w.part = "chimney"
            w.plate(c + s * 24 + d * (50 * many + 52), f, d, (17, 17, 42), W.BLUE)
            if i % 2 == 0:                                        # and somebody with advice
                w.part = "man"
                e = c + f * 43 + s * -20 * m + d * 86
                w.plate(e, f, d, (17, 15, 17), W.BLUE)
                w.plate(e + d * 14, d, f, (23, 7, 23), A)
    # ring it, ring it
    c = run(0.62, -340, 14)
    d = W.unit(c)
    f = turned(d, S)
    s = np.cross(d, f)
    w.part = "belfry"
    for h in range(6):
        for o in (f, -f, s, -s):
            if h == 4:
                continue
            w.plate(c + o * (34 - 2 * h) + d * (26 + 48 * h), o, d, (62 - 4 * h, 9, 46), B if h % 2 else W.BLUE)
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + (f * x + s * y) * 24 + d * 218, f, d, (10, 10, 48), W.BLUE)
    for o in (f, -f, s, -s):
        w.plate(c + o * 17 + d * 308, W.unit(o + d * 0.4), W.unit(d - o * 0.4), (38, 8, 62), C)
    w.part = "bell"
    v = W.unit(d + s * 0.6)
    for h in range(2):
        hoop(w, c + d * 232 - v * (6 + 15 * h), v, f, 9 + 8 * h, 6, 16, 6, (A,), 0.35)


def country(w):
    for i in range(44):                                           # ducks, and the other bank
        z = (i - 21.5) * 62
        t = RIVER + 0.10 * math.sin(z / 150)
        d = W.unit(run(t, z))
        w.part = "wave"
        f = turned(d, S)
        for q in (-1, 1):
            e = W.unit(d * R + np.cross(d, f) * q * 48)
            w.plate(e * (R + 8), W.unit(e + f * 0.2 * math.sin(i)), f, (15, 7, 44), A)
    for i in range(80):
        z = 1 - 2 * (i + 0.5) / 80
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        t, y = way(d)
        if wet(d) > -0.10 or d @ UP > -0.05 and abs(y) < 420 or d @ W.unit(run(0.62, -340)) > 0.93:
            continue
        c = d * (rise(d) - 4)
        f = turned(d, F + S * math.sin(5 * i))
        w.part = "trunk"
        w.plate(c + d * 32, f, d, (14, 14, 62), B)
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (72 + 28 * h), d, f, (30, 37, 23)[h], 6, 32, 8, (A, A, W.BLUE) if h % 2 else (A,), 0.45 * (h - 1), 0.5 * (h % 2))

    def paint(d, i, h):
        t, z = way(d)
        if wet(d) > 0:
            return ("river", W.BLUE if (i + 2 * h) % 4 else A, False, 0)
        if abs(z) < 100 and abs(t) < 1.3:
            return ("street", W.BLUE if (i + h) % 5 else C, False, 0)
        return ("grass", (B, W.BLUE, C)[(i // 2 + h) % 3] if d @ UP < 0 else W.BLUE if (i + h) % 3 else B, (i + 2 * h) % 3 == 0 and (d @ UP < 0 or abs(z) > 280), 0)
    ground(w, rise, 47, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bakery(w)
    lines(w)
    village(w)
    country(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="house")
    land.first(w, "man", "bucket", "splash", "bread", "bell", "sack", "ladder", "window", "fire", "smoke", "tiles", "bakery", "chimney", "belfry", "house", "wave", "trunk", "tree", "river", "street", "grass", "core")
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
    "whole": look(-F * 420 + S * 640 + UP * 880, UP * 520 + F * 120, 104, UP),
    "along": look(run(-1.0, 0, 118), run(0.3, 0, 90), 104, W.unit(run(-0.9))),
    "fire": look(run(0.42, 40, 190), run(1.08, 0, 200), 104, UP),
    "roof": look(run(1.02, 190, 330), run(0.1, 0, 60), 104, UP),
    "river": look(run(-1.75, 90, 130), run(-0.9, 0, 60), 104, W.unit(run(-1.5))),
    "far": look(F * 900 - S * 420 + UP * 420, UP * 260 + F * 200, 104, UP),
}
PARTS = {"nucleus": "Bakes", "membrane": "Flames", "cytoplasm": ("Bailing", "streams"), "sky": "Highboard"}
FLORA = [
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 4), ("Waterscorpion", "Space", 4), ("WaterBug", "Mass", 4), ("Triops", "Charge", 4), ("Shoebill", "Time", 4))]
HIVES = []

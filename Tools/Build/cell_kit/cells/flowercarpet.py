"""A whole street covered in a carpet made of flower petals, families kneeling at the last corner before the procession.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "flowercarpet"
SEED = 3985
NAME = "Nobody Step on It Yet"
DESCRIPTION = "Every family on the street does one square, all night, with petals. At noon the procession comes along and walks on it."
ORIGIN = {
    "maker": "petals, and every family on the street",
    "today": "a picture made in a night to be walked on by noon",
    "needs": "no wind at all, please",
}
G0 = 456.0
H = W.frame([0.96, 0.16, 0.24], [-0.18, 0.98, 0.06])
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

def rise(d):
    return 468 + (0 if abs(d @ Z) < 0.36 else 5 * math.sin(5 * (d @ X)) * math.sin(4 * (d @ Y)))


SLOTS = 12
CUT = 10


def street(a, b):
    """a along it, b across it."""
    return (X * math.cos(a) + Y * math.sin(a)) * math.cos(b) + Z * math.sin(b)


def motif(k, u, v):
    """Every family has its own. Nobody says so, but there is a prize."""
    r, t = math.hypot(u, v), math.atan2(v, u)
    if max(abs(u), abs(v)) > 0.88:
        return W.BLUE
    if k == 0:
        return C if r < 0.26 else (B if r < 0.66 + 0.26 * math.cos(8 * t) else A)
    if k == 1:
        return (C, A, B)[int((abs(u) + abs(v)) * 2.6) % 3]
    if k == 2:
        return (B, C, A)[int(r * 3.4) % 3]
    if k == 3:
        return C if abs(u * v) < 0.05 else (B if r > 0.85 else A)
    if k == 4:
        return (A, B, C)[int((v + abs(u)) * 2.4 + 6) % 3]
    return C if r < 0.42 else (A if math.cos(8 * t + 0.4) > 0 else B)


def carpet(w):
    for k in range(SLOTS - 1):
        for i in range(CUT):
            for j in range(CUT):
                u, v = (2 * i + 1) / CUT - 1, (2 * j + 1) / CUT - 1
                if k == SLOTS - 2 and u > -0.15 + 0.35 * math.sin(3 * v + 1):   # not finished
                    continue
                a = math.tau * (k + 0.5 + 0.475 * u) / SLOTS
                d = street(a, 0.275 * v)
                f = np.cross(Z, d)
                w.part = "petals"
                w.plate(d * 477, d, W.unit(f), (25, 9, 23), motif(k % 6, u, v))


def families(w):
    """It has been all night, and they have got as far as the corner, and somebody has run out of yellow."""
    for i in range(9):
        a = math.tau * (SLOTS - 2 + 0.60 + 0.05 * (i % 3)) / SLOTS
        v = -0.9 + 1.8 * i / 8
        d = street(a, 0.24 * v)
        f = turned(d, -np.cross(Z, d) + Z * 0.5 * math.sin(3 * i))
        u = W.unit(d + f * 0.55)
        w.part = "people"
        person(w, d * 452 , u, turned(u, f), (B, A, C)[i % 3], (C, C, A)[i % 3], (1.2, 0.8), (1.0, 0.72)[i % 2])
        if i % 2 == 0:
            p = street(a + 0.13, 0.24 * v)
            s = np.cross(p, f)
            for j in range(5):
                o = f * math.cos(math.tau * j / 5) + s * math.sin(math.tau * j / 5)
                w.part = "basket"
                w.plate(p * 484 + o * 15, W.unit(o - p * 0.2), p, (19, 6, 24), W.BLUE)
            w.part = "heap"
            w.plate(p * 499, p, f, (22, 13, 22), (B, A, C)[i // 2 % 3])


def procession(w):
    """And here they come."""
    a0 = math.tau * (SLOTS - 1) / SLOTS
    d = street(a0 + 0.30, 0)
    f = W.unit(np.cross(Z, d))
    for i in (-1, 1):
        for j in (-1, 1):
            p = W.unit(d * 470 + f * i * 62 + Z * j * 62)
            w.part = "people"
            person(w, p * 473, p, turned(p, f), W.BLUE, B, (2.1, 2.1), 0.98)
            w.part = "stick"
            w.plate(d * 473 + f * i * 74 + Z * j * 96 + d * 92, f, d, (8, 8, 176), C)
    for i in range(-2, 3):
        for j in (-1, 1):
            w.part = "canopy"
            w.plate(d * (662 - 5 * i * i) + f * i * 37 + Z * j * 36, W.unit(d + f * 0.16 * i + Z * j * 0.42), Z, (35, 8, 76), B if i % 2 else C)
            w.part = "fringe"
            w.plate(d * (632 - 5 * i * i) + f * i * 37 + Z * j * 80, Z, d, (31, 5, 28), A)
    w.part = "people"
    person(w, d * 474, d, f, C, W.BLUE, (2.0, 2.0), 1.22)
    m = d * 598 + f * 36
    for i in range(10):
        o = d * math.cos(math.tau * i / 10) + Z * math.sin(math.tau * i / 10)
        w.part = "sun"
        w.plate(m + o * 24, f, o, (9, 7, 21), C)
    for k in range(8):
        for j in (-1, 1):
            p = street(a0 + 0.04 - 0.105 * k * 0 + (0.50 if k == 7 else 0.0) - 0.0, 0)
            p = street(a0 + 0.10 - 0.075 * k, 0.075 * j) if k < 1 else street(a0 + 0.10 + 0.40 * (k == 1), 0.10 * j)
            if k > 1:
                continue
            w.part = "people"
            person(w, p * 474, p, turned(p, f), A, B, (1.6, 1.6), 0.92)
            w.part = "candle"
            q = p * 474 + turned(p, f) * 34 + p * 74
            w.plate(q, f, p, (7, 7, 58), W.BLUE)
            w.plate(q + p * 40, f, p, (12, 8, 18), C)


def arches(w):
    for k in range(SLOTS - 1):
        if k % 2:
            continue
        d = street(math.tau * k / SLOTS, 0)
        f = W.unit(np.cross(Z, d))
        n = 15
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            o = d * math.sin(a) * 1.12 + Z * math.cos(a)
            e = W.unit(d * math.cos(a) * 1.12 - Z * math.sin(a))
            w.part = "arch"
            w.plate(d * 466 + o * 158, W.unit(np.cross(e, f)), e, (32, 19, 36), (B, A)[k // 2 % 2] if i % 3 else C)


def houses(w):
    for k in range(20):
        for s in (-1, 1):
            a = math.tau * (k + 0.25 * (s + 1)) / 20
            d = street(a, 0.455 * s)
            f = turned(d, np.cross(Z, d))
            K = 1.25 + 0.2 * math.sin(2.7 * k + s)
            hue = (A, B)[(k + (s > 0)) % 2]
            cottage(w, d * (rise(d) + 2), d, f, K, hue, C if k % 2 else B if hue == A else A)
            if k % 2:
                t = -turned(d, Z) * s
                c = d * (rise(d) + 34 * K) + t * 40 * K
                w.part = "balcony"
                w.plate(c, d, f, (34, 7, 62), W.BLUE)
                w.plate(c + t * 17 + d * 13, t, f, (24, 6, 62), C)
                w.part = "people"
                person(w, c + d * 5 - t * 1, d, t, (B, W.BLUE, A)[k // 2 % 3], C, (1.4, 2.6), 0.66)


def church(w):
    """It is ringing already."""
    x, y = X, Y
    c = Z * (rise(Z) + 2)
    for h in range(6):
        for i in range(4):
            e = (x, y, -x, -y)[i]
            if h == 4:
                for j in (-1, 1):
                    w.part = "tower"
                    w.plate(c + Z * (32 + 62 * h) + e * 50 + np.cross(Z, e) * j * 41, e, Z, (18, 13, 58), A)
                continue
            w.part = "tower"
            w.plate(c + Z * (32 + 62 * h) + e * 50, e, Z, (92, 13, 58), A if h % 2 else W.BLUE)
    for i in range(6):
        o = x * math.cos(math.tau * i / 6) + y * math.sin(math.tau * i / 6)
        w.part = "bell"
        w.plate(c + Z * 280 + o * 17, W.unit(o + Z * 0.35), Z, (19, 7, 40), C)
    for h in range(4):
        for i in range(4):
            e = (x, y, -x, -y)[i]
            R = 46 - 12 * h
            w.part = "spire"
            w.plate(c + Z * (392 + 42 * h) + e * R, W.unit(e + Z * 0.3), Z, (2 * R + 8, 9, 42), B)
    for i in range(3):
        for s in (-1, 1):
            m = Z * (rise(Z) - 4) - x * (92 + 56 * i)
            w.part = "nave"
            w.plate(m + y * s * 62 + Z * (38 - 9 * i), y, x, (104, 12, 52), W.BLUE if i % 2 else A)
            w.part = "tiles"
            w.plate(m + y * s * 35 + Z * (112 - 9 * i), W.unit(Z + y * s * 0.8), x, (92, 9, 53), B)


def market(w):
    """That is what is left. It has to be out of the way before anybody important sees it."""
    x, y = X, Y
    for k in range(5):
        a = math.tau * k / 5
        d = W.unit(-Z + (x * math.cos(a) + y * math.sin(a)) * 0.44)
        e, g = W.tangent_pair(d)
        for h in range(4):
            n = (9, 7, 4, 1)[h]
            for i in range(n):
                b = math.tau * (i + 0.5 * h) / n
                o = e * math.cos(b) + g * math.sin(b)
                w.part = "pile"
                w.plate(d * (rise(d) + 9 + 21 * h) + o * (66, 46, 24, 0)[h], W.unit(d + o * 0.55), np.cross(d, o), (30, 15, 41), (A, B, C)[k % 3])
        p = W.unit(d - Z * 0.0 + np.cross(Z, d) * 0.24)
        w.part = "people"
        person(w, p * (rise(p) + 4), p, turned(p, d - p), (B, C, A)[k % 3], W.BLUE, (1.3, 1.3), 1.0)
        w.part = "shovel"
        v = turned(p, d - p)
        bar(w, p * (rise(p) + 80) + v * 10, p * (rise(p) + 22) + v * 52, 2, 7, W.BLUE)


def blown(w):
    """Somebody opened a window."""
    for i in range(90):
        a = 2.399 * i
        t = (i + 0.5) / 90
        d = street(a, 0.62 * math.sin(1.7 * i))
        r = 690 + 260 * t
        x, y = W.tangent_pair(d)
        w.part = "loose"
        w.plate(d * r, W.unit(d + x * math.sin(i) + y * math.cos(1.3 * i)), W.unit(np.cross(d, x) + d * 0.3 * math.sin(i)), (19, 5, 27), (B, A, C)[i % 3])


def lanes(w):
    def paint(d, i, h):
        if abs(d @ Z) < 0.33:
            return ("street", W.BLUE, False, 0)
        return ("green", B if (i + h) % 3 == 0 else W.BLUE, (i * 7 + h) % 19 == 0 and 0.55 < abs(d @ Z) < 0.86, 0)
    ground(w, rise, 28, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    families(w)
    procession(w)
    carpet(w)
    arches(w)
    church(w)
    market(w)
    houses(w)
    blown(w)
    lanes(w)
    core(w)
    air.fill(w, "flower", "fence", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bell")
    land.first(w, "people", "basket", "heap", "candle", "sun", "stick", "canopy", "fringe", "petals", "arch", "bell", "tower", "spire", "nave", "tiles", "shovel", "pile", "balcony", "roof", "house", "loose", "street", "green", "core")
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
    "whole": look(X * 760 + Y * 420 + Z * 560, Z * 40, 106, Z),
    "street": look(street(0.30, 0.0) * 620, street(0.95, 0) * 500, 106, street(0.6, 0)),
    "last": look(street(math.tau * 9.7 / 12, 0.05) * 690, street(math.tau * 10.7 / 12, 0) * 490, 104, street(math.tau * 10 / 12, 0)),
    "procession": look(street(0.42, 0.10) * 660, street(-0.23, 0) * 560, 104, street(0.1, 0)),
    "above": look(street(2.6, 0) * 860, street(2.7, 0) * 470, 104, Z),
    "far": look(-X * 800 - Y * 500 - Z * 560, Z * 0, 108, Z),
}
PARTS = {"nucleus": "Village", "membrane": "Allotments", "cytoplasm": ("Procession", "clumps"), "sky": "Hebroughtflowers"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BarnOwl", "Mass", 4), ("Hedgehog", "Space", 2), ("Acherontia", "Charge", 4), ("Wisp", "Time", 4), ("Vipera", "Space", 4))]
HIVES = []

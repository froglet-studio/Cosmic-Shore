"""Cloud pouring slowly over the edge of a ridge like a river that weighs nothing.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fogwaterfall"
SEED = 3948
NAME = "It Never Gets to the Bottom"
DESCRIPTION = "Cloud spills over a long ridge and falls into the next valley, vanishing before it lands, with a hut on the ridge."
ORIGIN = {
    "maker": "a warm sea on the wrong side of a hill",
    "today": "a river with nothing in it",
    "needs": "somewhere lower to go",
}
G0 = 456.0
H = W.frame([0.14, 0.97, 0.20], [0.96, -0.18, 0.22])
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


def crest(q):
    """How high the ridge is. There are peaks, and there are low places."""
    return 662 + 112 * math.sin(3 * q + 0.5) + 30 * math.sin(7 * q) + 16 * math.sin(11 * q + 1)


def flat(d):
    return math.asin(max(-1, min(1, float(d @ Y)))), math.atan2(d @ Z, d @ X)


def rise(d):
    a, q = flat(d)
    t = a - 0.03 * math.sin(4 * q)
    k = smooth(-0.44, 0.0, t) if t < 0 else smooth(0.46, 0.0, t)
    return 468 + (crest(q) - 468) * k * k * (1.6 - 0.6 * k) + 6 * math.sin(5 * q) * math.cos(3 * a) * (1 - k)


LEVEL = 634.0


def fog(w):
    """It is full up on that side, so over it goes, wherever it is low."""
    n = 76
    rows = 25
    for r in range(rows):
        a = 0.86 - 1.42 * r / (rows - 1)
        m = max(10, round(n * math.cos(a)))
        for i in range(m):
            q = math.tau * (i + 0.5 * (r % 2)) / m
            q = math.remainder(q, math.tau)
            c = crest(q)
            low = smooth(670, 600, c)                             # how low the ridge is just here
            d = dirn(q, a)
            if a >= 0.10:
                h = LEVEL + 12 * math.sin(4 * q + 7 * a) + 8 * math.sin(9 * q)
                if rise(d) > h - 26:
                    continue
                nn = W.unit(d + frame(q)[1] * 0.16 * math.cos(4 * q + 7 * a))
                w.part = "cloud"
                w.plate(d * h, nn, frame(q)[1], (math.pi * 0 + 1.42 * LEVEL / rows * 0.90, 10, math.tau * LEVEL * math.cos(a) / m * 0.93), W.BLUE)
                continue
            if low < 0.12:
                continue
            t = (0.10 - a) / 0.62                                 # over it, down it, and gone
            h = LEVEL + 22 - 150 * t ** 1.25 + 7 * math.sin(5 * q + 6 * t)
            h = max(h, rise(d) + 46 * low + 8)
            gone = t - 0.25 - 0.75 * low + 0.24 * math.sin(13 * q) + 0.13 * math.sin(29 * q + 5 * t)
            if gone > 0:
                continue
            nn = W.unit(d - Y * (0.15 + 0.85 * smooth(0, 0.5, t)))
            w.part = "fall"
            w.plate(d * h, nn, frame(q)[1], (1.42 * LEVEL / rows * 1.02, 10, math.tau * h * math.cos(a) / m * (0.94 - 0.30 * max(0, t))), A if (r + i) % 3 else W.BLUE)


def wisps(w):
    """And that is the last anybody sees of it."""
    for i in range(120):
        q = math.remainder(2.39996 * i, math.tau)
        low = smooth(670, 600, crest(q))
        if low < 0.4:
            continue
        a = -0.50 - 0.22 * ((i * 0.618) % 1)
        d = dirn(q, a)
        w.part = "wisp"
        w.plate(d * (rise(d) + 38 + 52 * ((i * 0.37) % 1)), W.unit(d - Y * 0.8), W.unit(Y - d * (Y @ d)), (13, 5, 42), A)


def keeper(w):
    """Every morning somebody comes out and has a go at it with a broom."""
    q = min((0.01 * k for k in range(-314, 314)), key=lambda v: abs(crest(v) - 690) + 9 * abs(v - 0.2))
    d = dirn(q, 0.0)
    f = W.unit(Y * -1 - d * (Y @ d) * -1)
    s = np.cross(d, f)
    c = d * (crest(q) + 2)
    for z in (-1, 1):
        w.part = "hut"
        w.plate(c + s * (z * 44 + 60) + d * 34, s, f, (66, 9, 78), C)
        w.plate(c + s * 60 + f * z * 36 + d * 34, f, s, (66, 9, 78), B)
        w.plate(c + s * 60 + f * z * 24 + d * 86, W.unit(d * 0.72 + f * z), s, (62, 8, 104), A)
    w.part = "people"
    person(w, c - s * 34 + d * 2, d, f, C, A, (1.1, 1.0), 1.0)
    w.part = "broom"
    a = c - s * 34 + f * 38 + d * 64
    v = W.unit(f * 0.75 - d)
    w.plate(a + v * 22, s, v, (6, 6, 92), B)
    w.plate(a + v * 80, W.unit(np.cross(s, v)), v, (30, 10, 26), C)


def valley(w):
    """Down here it is a sunny day."""
    for i in range(54):
        q = 2.39996 * i
        a = -0.62 - 0.72 * ((i * 0.618) % 1)
        d = dirn(q, a)
        x, y = W.tangent_pair(d)
        f = x * math.cos(1.7 * i) + y * math.sin(1.7 * i)
        c = d * (rise(d) + 3)
        if i % 3 == 0:
            cottage(w, c, d, f, 1.0, (C, B, C)[i // 3 % 3], (B, C, A)[i // 3 % 3])
        elif i % 3 == 1:
            round_tree(w, c, d, 1.0, (B, C)[i % 2])
        else:
            w.sow(c, d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
    for i in range(26):                                           # pines on the ridge with their feet wet
        q = math.tau * i / 26 + 0.05
        a = 0.13 * (1 if i % 2 else -1)
        d = dirn(q, a)
        if crest(q) < 625:
            continue
        round_tree(w, d * (rise(d) + 2), d, 0.8, B)
    for i in range(18):
        d = dirn(math.tau * i / 18, 0.0)
        w.sow(d * (rise(d) + 2), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def hills(w):
    def paint(d, i, h):
        r = rise(d)
        a, q = flat(d)
        if r > 540:
            return ("rock", (B, C, B, C, W.BLUE)[int(r // 30) % 5], False, 0)
        if a < 0:
            return ("field", (C, B, A)[(i // 3 + h // 2) % 3], a < -1.1 and (i + h) % 3 == 0, 0)
        return ("deep", W.BLUE, a > 1.0 and (i + h) % 2 == 0, 0)
    ground(w, rise, 38, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    keeper(w)
    fog(w)
    wisps(w)
    valley(w)
    hills(w)
    core(w)
    air.fill(w, "tree", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="leaf")
    land.first(w, "people", "broom", "hut", "fall", "cloud", "wisp", "house", "roof", "trunk", "leaf", "rock", "field", "deep", "core")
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
    "whole": look(dirn(1.2, -0.30) * 1080, dirn(1.2, 0.1) * 300, 106, Y),
    "fall": look(dirn(1.35, -0.62) * 860, dirn(1.25, 0.0) * 600, 108, dirn(1.3, 0.3)),
    "under": look(dirn(1.0, -0.33) * 575, dirn(1.7, -0.20) * 590, 110, dirn(1.3, 0)),
    "above": look(dirn(0.3, 0.62) * 800, dirn(0.2, -0.05) * 640, 106, dirn(0.2, 0.1)),
    "broom": look(dirn(0.55, 0.12) * 800, dirn(0.18, 0.0) * 700, 100, dirn(0.2, 0)),
    "far": look(dirn(4.2, 0.20) * 1080, Y * 0, 106, Y),
}
PARTS = {"nucleus": "Balloons", "membrane": "Shallibemother", "cytoplasm": ("Fairground", "layers"), "sky": "Comingdown"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kestrel", "Charge", 2), ("Hobby", "Time", 3), ("Leopard", "Mass", 1), ("Diplodocus", "Space", 2), ("Bison", "Space", 2))]
HIVES = []

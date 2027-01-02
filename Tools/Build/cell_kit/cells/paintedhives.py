"""A wall of beehives with a different picture painted on the front of each, so that everybody gets home.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "paintedhives"
SEED = 3992
NAME = "Third One Along, With the Bear on It"
DESCRIPTION = "A bee can not read, so they painted a picture on every door. There are two hundred doors. The bear is where the honey is, and there is also a bear."
ORIGIN = {
    "maker": "a plank, a pot of paint, and a joke",
    "today": "two hundred front doors, and nobody ever goes in the wrong one",
    "needs": "the bear to come away from there",
}
G0 = 456.0
H = W.frame([0.95, 0.14, -0.26], [-0.12, 0.98, 0.09])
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


def rise(d):
    return 467 + 6 * math.sin(5 * (d @ X) + 1) * math.sin(5 * (d @ Z))


PICTURES = ("..CC..|.CCCC.|.CCCC.|..CC..", "B....B|BBBBBB|BCBBCB|.BBBB.", "..C...|.CCC..|AAAAA.|ABABA.", ".C..C.|CCCCCC|.CCCC.|..CC..",
            "A..AA.|AAAACA|AAAAAA|A..AA.", "..A...|.AAA..|AAAAA.|..B...", "..CCC.|.CC...|.CC...|..CCC.", ".B.B..|BCBCB.|.BAB..|..A...")
HOUSES = [(q, t) for q, t in ((0.55, 0.36), (1.95, -0.30), (3.2, 0.40), (4.45, -0.34), (5.55, 0.46))]


def row(w, d, f, k):
    """Every door has a picture on it, because a bee can not read. That was the joke."""
    s = np.cross(d, f)
    c = d * (rise(d) - 8)
    P, Q = 17, 17
    for h in range(3):
        for i in range(5):
            m = c + s * (i - 2) * 112 + d * (62 + 84 * h)
            pic = PICTURES[(i + 3 * h + 2 * k) % 8].split("|")
            for y in range(4):
                for x in range(6):
                    ch = pic[y][x]
                    w.part = "picture"
                    w.plate(m + s * (x - 2.5) * P + d * (1.5 - y) * Q, f, d, (P - 1.2, 9, Q - 1.2), {"A": A, "B": B, "C": C, ".": W.BLUE}[ch])
            w.part = "door"
            w.plate(m - d * 38 + f * 13, d, s, (24, 5, 46), (B, A, C)[(i + h) % 3])
        w.part = "shelf"
        for i in range(5):
            w.plate(c + s * (i - 2) * 112 + d * (16 + 84 * h) - f * 24, d, s, (62, 8, 108), A)
    for i in range(6):
        for h in range(3):
            w.part = "frame"
            w.plate(c + s * (i - 2.5) * 112 + d * (58 + 84 * h) - f * 8, s, d, (52, 6, 74), B)
        for z in (-1, 1):
            w.part = "thatch"
            w.plate(c + s * (i - 2.5) * 116 + d * 291 - f * (14 - z * 38), W.unit(d + f * z * 0.55), s, (84, 13, 110), C if i % 2 else B)


def rows(w):
    for k, (q, t) in enumerate(HOUSES):
        d = dirn(q, t)
        row(w, d, turned(d, Y * (-1 if t > 0 else 1) + np.cross(Y, d) * 0.25), k)


def bee(w, c, f, u, K):
    """She has been out since six."""
    s = np.cross(u, f)
    for j in range(4):
        w.plate(c + f * (22 - 15 * j) * K, u, f, ((17, 25, 27, 17)[j] * K, (17, 23, 24, 15)[j] * K, 14 * K), C if j % 2 else B)
    for z in (-1, 1):
        w.plate(c + u * 19 * K + s * z * 23 * K, W.unit(u + s * z * 0.35), W.unit(s * z - f * 0.35), (17 * K, 4 * K, 36 * K), W.BLUE)


def bees(w):
    """Third one along, with the bear on it. Third one along, with the bear on it."""
    k = 0
    for q, t in HOUSES:
        d = dirn(q, t)
        f = turned(d, Y * (-1 if t > 0 else 1) + np.cross(Y, d) * 0.25)
        s = np.cross(d, f)
        for i in range(5):
            a = d * (550 + 60 * (i % 3)) + s * (i - 2) * 112 + f * 34
            for j in range(3):
                T = (j + 0.6) / 3
                p = a + f * 300 * T + d * (150 * T * T + 20 * math.sin(4 * T + i)) + s * 60 * math.sin(3 * T + 2 * i)
                k += 1
                v = W.unit(f + d * T * 0.8 + s * 0.6 * math.cos(3 * T + 2 * i)) * (1 if i % 2 else -1)
                u = W.unit(d - v * (d @ v))
                w.part = "bee"
                bee(w, p, v, u, 0.92 + 0.2 * (j % 2))


BEAR = dirn(2.62, 0.10)


def bear(w):
    """There is a bear on the third one along. There is also a bear."""
    d = BEAR
    f = turned(d, dirn(3.2, 0.40) - d)
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    for h in range(6):
        t = (h + 0.5) / 6
        R = 68 * math.sin(math.pi * (0.20 + 0.66 * t)) ** 0.8
        n = max(6, round(math.tau * R / 40))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "bear"
            w.plate(c + o * R + d * (20 + 26 * h), W.unit(o + d * (t - 0.45)), d, (math.tau * R / n * 0.95, 11, 27), W.BLUE if h in (2, 3) and o @ f > 0.6 else B)
    m = c + d * 206 + f * 12
    for i in range(8):
        a = math.tau * i / 8
        o = f * math.cos(a) + s * math.sin(a)
        for h in (0, 1):
            w.plate(m + o * (39 - 9 * h) + d * (30 * h - 10), W.unit(o + d * 0.7 * h), d, (29 - 6 * h, 10, 31), B)
    w.part = "face"
    w.plate(m + d * 34, d, f, (40, 9, 40), B)
    w.plate(m + f * 53 - d * 13, d, f, (29, 25, 27), W.BLUE)
    w.plate(m + f * 69 - d * 5, f, s, (14, 9, 17), C)
    for z in (-1, 1):
        w.plate(m + s * z * 32 + d * 42, f, d, (25, 11, 25), B)
        w.plate(m + s * z * 17 + f * 46 + d * 15, f, d, (9, 7, 12), C)
        w.part = "paw"
        for j in range(3):
            v = W.unit(f + d * (0.5 if z > 0 else -0.25) + s * z * (0.4 - 0.4 * j))
            w.plate(c + d * (146 + (15 if z > 0 else -8) * j) + s * z * (60 + 5 * j) + f * (28 + 31 * j), W.unit(np.cross(v, d)), v, (27, 25, 33), B)
        w.plate(c + d * 20 + s * z * 45 + f * 73, f, d, (35, 24, 42), B)
        w.plate(c + d * 20 + s * z * 45 + f * 87, f, d, (21, 6, 25), C)
        w.part = "face"
    w.part = "honey"
    q = c + d * 186 + s * 70 + f * 122
    for j in range(5):
        w.plate(q - d * (17 * j) + s * 4 * math.sin(2 * j), f, d, (24 - 4 * j, 13, 19), C)


def keeper(w):
    """He is going to go and have a word with it. In a minute."""
    d = W.unit(BEAR * 0.86 - Y * 0.32 - np.cross(Y, BEAR) * 0.30)
    f = turned(d, BEAR - d)
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    w.part = "people"
    person(w, c, d, f, W.BLUE, A, (1.4, 1.4), 1.2)
    w.part = "veil"
    for i in range(6):
        o = f * math.cos(math.tau * i / 6) + s * math.sin(math.tau * i / 6)
        w.plate(c + d * 98 + o * 25, o, d, (23, 4, 36), A)
    w.part = "smoker"
    w.plate(c + f * 54 + d * 74, f, d, (23, 23, 28), C)
    for i in range(6):
        w.part = "smoke"
        w.plate(c + f * (62 + 21 * i) + d * (106 + 23 * i) + s * 12 * math.sin(1.5 * i), s, W.unit(d + f * 0.7), (13 + 4 * i, 6, 27), W.BLUE if i % 2 else A)


def meadow(w):
    k = 0
    for i, d in enumerate(W.fibonacci(330)):
        if d @ BEAR > 0.95 or any(d @ dirn(q, t) > 0.90 for q, t in HOUSES):
            continue
        k += 1
        if k % 5 == 0:
            w.sow(d * (rise(d) + 7), d, (W.BED, W.CLIMB, W.LEDGE)[k // 5 % 3])
            continue
        x, y = W.tangent_pair(d)
        u = W.unit(d + x * 0.2 * math.sin(k) + y * 0.2 * math.cos(1.7 * k))
        H = 38 + 22 * abs(math.sin(2.3 * k))
        c = d * (rise(d) + 5)
        w.part = "stem"
        w.plate(c + u * H / 2, x, u, (5, 5, H), W.BLUE)
        hue = (C, A, B)[int(2 + 1.5 * math.sin(4 * (d @ X)) + 1.4 * math.sin(5 * (d @ Z))) % 3]
        for j in range(5):
            o = x * math.cos(math.tau * j / 5 + k) + y * math.sin(math.tau * j / 5 + k)
            w.part = "petal"
            w.plate(c + u * (H + 5) + o * 17, W.unit(u - o * 0.45), o, (15, 5, 23), hue)
        w.plate(c + u * (H + 7), u, x, (12, 8, 12), W.BLUE)


def grass(w):
    def paint(d, i, h):
        return ("grass", A if (i + 2 * h) % 5 < 2 else (B if (i + 2 * h) % 5 == 3 else W.BLUE), False, 0)
    ground(w, rise, 28, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bear(w)
    keeper(w)
    bees(w)
    rows(w)
    meadow(w)
    grass(w)
    core(w)
    air.fill(w, "flower", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "honey", "people", "veil", "smoker", "smoke", "bee", "paw", "face", "bear", "picture", "door", "shelf", "frame", "thatch", "stem", "petal", "grass", "core")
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
    "whole": look(X * 800 + Y * 520 + Z * 560, Y * 0, 106, Y),
    "doors": look(dirn(0.55, 0.36) * 640 + turned(dirn(0.55, 0.36), -Y + np.cross(Y, dirn(0.55, 0.36)) * 0.25) * 340, dirn(0.55, 0.36) * 610, 102, dirn(0.55, 0.36)),
    "bear": look(BEAR * 660 + turned(BEAR, dirn(3.2, 0.40) - BEAR) * 330 - Y * 130, BEAR * 590, 102, BEAR),
    "bees": look(dirn(4.45, -0.34) * 660 + Y * 390, dirn(4.45, -0.34) * 640, 106, dirn(4.45, -0.34)),
    "low": look(dirn(1.2, 0.05) * 540, dirn(1.95, -0.25) * 560, 106, dirn(1.5, 0)),
    "far": look(-X * 780 - Y * 420 - Z * 640, Y * 0, 108, Y),
}
PARTS = {"nucleus": "Village", "membrane": "Nestingdolls", "cytoplasm": ("Studio", "clumps"), "sky": "Foothills"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panorpa", "Charge", 4), ("Equus", "Time", 2), ("Corgi", "Mass", 4), ("SwordBill", "Space", 4), ("Dryocopus", "Mass", 4))]
HIVES = []

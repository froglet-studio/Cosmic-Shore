"""Vegetables grown on rafts on a lake, rowed with one foot.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "floatinggarden"
SEED = 3966
NAME = "The Tomatoes Have Drifted"
DESCRIPTION = "Long gardens floating on a lake, tied to poles, with rowers standing on one leg."
ORIGIN = {
    "maker": "weed, mud, poles and a very long time",
    "today": "tomatoes, going past the window",
    "needs": "somebody to hold this end",
}
G0 = 456.0
H = W.frame([0.94, -0.28, 0.20], [0.29, 0.95, 0.06])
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


LONG = 11


def rise(d):
    return 466 + 3 * math.sin(9 * (d @ X) + 5 * (d @ Y)) + 2 * math.sin(13 * (d @ Z))


def row(k):
    """The middle of garden k, and which way it points."""
    lane = (-0.62, -0.30, 0.02, 0.34, 0.66)[k % 5]
    a = math.tau * (k // 5) / 4 + 0.35 * (k % 5)
    m = math.sqrt(1 - lane * lane)
    return W.unit((X * math.cos(a) + Y * math.sin(a)) * m + Z * lane), a, lane


def along_row(k, i, q=0.0):
    d, a, lane = row(k)
    m = math.sqrt(1 - lane * lane)
    e = a + (i - LONG / 2 + 0.5) * 0.092 / m
    z = lane + q / 500
    return W.unit((X * math.cos(e) + Y * math.sin(e)) * math.sqrt(max(0, 1 - z * z)) + Z * z)


def garden(w, spots, k, lift=0):
    hue = (C, B, C, A)[k % 4]
    for i, (c, d, f) in enumerate(spots):
        g = np.cross(d, f)
        w.part = "raft"
        w.plate(c + d * 13, d, f, (74, 15, 43), B if i % 2 else W.BLUE)
        for s in (-1, 1):                                         # tomatoes, beans, and flowers for the back of a hat
            for j in range(2):
                p = c + g * s * 21 + f * (-13 + 26 * j)
                w.part = "leaf"
                w.plate(p + d * 48, f, W.unit(d + g * s * 0.12), (32, 5, 56), A if hue != A else B)
            w.part = "fruit"
            w.plate(c + g * s * 23 + d * (72 if i % 2 else 56), d, f, (24, 19, 19), hue)
        if i % 3 == 0:
            w.part = "pole"
            w.plate(c + g * 48 + d * 44, f, d, (8, 8, 116), C)


def gardens(w):
    for k in range(20):
        if k == 7:
            continue
        spots = []
        for i in range(LONG):
            d = along_row(k, i)
            spots.append((d * rise(d), d, W.unit(np.cross(Z, d))))
        garden(w, spots, k)


def loose(w):
    """That one has come undone. He was only going to water it, and now he can see the sea."""
    d0, a, lane = row(7)
    spots = []
    for i in range(LONG):
        d = along_row(7, i)
        t = i / (LONG - 1)
        c = d * (rise(d) + 40 + 270 * t * t)
        spots.append((c, d, W.unit(np.cross(Z, d))))
    out = []
    for i, (c, d, f) in enumerate(spots):
        p, q = spots[max(0, i - 1)][0], spots[min(LONG - 1, i + 1)][0]
        v = W.unit(q - p)
        out.append((c, W.unit(d - v * (d @ v)), v))
    garden(w, out, 6)
    c, u, f = out[-2]
    w.part = "people"
    person(w, c + u * 22, u, f, A, C, (1.4, 2.8), 0.95)
    c, u, f = out[0]
    p = along_row(7, -4) * (rise(along_row(7, -4)) + 30)
    w.part = "rope"
    bar(w, c, p + along_row(7, -4) * 50, 6, 5, C, A)
    boat(w, along_row(7, -5), W.unit(-np.cross(Z, along_row(7, -5))), 2)


def boat(w, d, f, k):
    """You hold the oar with your leg. Then you have both hands free to shout."""
    c = d * (rise(d) + 10)
    g = np.cross(d, f)
    for i in range(7):
        r = (7, 14, 19, 20, 18, 13, 6)[i]
        z = (15, 4, 0, 0, 0, 5, 17)[i]
        w.part = "boat"
        for s in (-1, 1):
            w.plate(c + f * (-93 + 31 * i) + g * s * r + d * (12 + z), W.unit(g * s - d * 0.4), f, (18, 6, 30), C)
        w.plate(c + f * (-93 + 31 * i) + d * z, d, f, (2 * r, 6, 30), B)
    w.part = "people"
    person(w, c + f * 78 + d * 18, d, f, (A, B, A)[k % 3], C if k % 3 else B, ((2.6, 0.5), (0.5, 2.6), (1.4, 1.4))[k % 3], 0.95)
    w.part = "oar"
    bar(w, c + f * 88 + g * 24 + d * 112, c + f * 60 + g * 62 - d * 2, 4, 6, A, W.BLUE)
    w.plate(c + f * 57 + g * 66 + d * 6, g, d, (21, 5, 34), A)
    if k % 2:
        for j in range(4):
            w.part = "load"
            w.plate(c + f * (-48 + 25 * j) + d * 26, W.unit(d + g * 0.3 * math.sin(j)), f, (24, 20, 20), (A, C)[j % 2])


def boats(w):
    for k in range(13):
        d, a, lane = row(k + 2)
        q = along_row(k + 2, 3 + (k * 3) % 5, 64 if k % 2 else -76)
        boat(w, q, W.unit(np.cross(Z, q)) * (1 if k % 3 else -1), k)


def village(w):
    """The houses stay where they are. It is everything else that goes by."""
    for k in range(9):
        a = math.tau * k / 9
        d = W.unit(Z * 0.97 + (X * math.cos(a) + Y * math.sin(a)) * (0.52 if k else 0))
        f = turned(d, X * math.cos(a + 2) + Y * math.sin(a + 2) + X * 0.01)
        g = np.cross(d, f)
        c = d * rise(d)
        hue = (C, A, B)[k % 3]
        for x in (-1, 1):
            for y in (-1, 1):
                w.part = "leg"
                w.plate(c + f * x * 44 + g * y * 34 + d * 40, f, d, (11, 11, 86), B)
        w.part = "house"
        w.plate(c + d * 88, d, f, (104, 10, 126), W.BLUE)
        for s in (-1, 1):
            w.plate(c + g * s * 38 + d * 128, g, f, (68, 9, 94), W.BLUE)
            w.plate(c + f * s * 49 + d * 128, f, g, (68, 9, 64), hue if s > 0 else W.BLUE)
            w.part = "roof"
            w.plate(c + g * s * 31 + d * 190, W.unit(g * s + d * 0.8), f, (80, 12, 136), hue)
            w.part = "house"
    d = -Z                                                        # and a cat, who has been taught one thing
    c = d * (rise(d) + 6)
    x, y = X, np.cross(d, X)
    for j in range(16):
        o = x * math.cos(math.tau * j / 16) + y * math.sin(math.tau * j / 16)
        w.part = "raft"
        w.plate(c + o * 74 + d * 12, d, o, (28, 12, 62), W.BLUE if j % 2 else B)
        e = x * math.cos(math.tau * j / 16) + d * math.sin(math.tau * j / 16)
        w.part = "hoop"
        w.plate(c + d * 122 + e * 62, e, np.cross(y, e), (9, 9, 22), C)
    for i in range(4):
        w.part = "cat"
        w.plate(c + d * (126 - 3 * (i - 1.5) ** 2) + y * (-33 + 22 * i), d, y, (22, 23, 21), A)
    w.plate(c + d * 129 + y * 64, y, d, (27, 23, 26), A)
    for s in (-1, 1):
        w.plate(c + d * 148 + y * 64 + x * s * 9, W.unit(x * s + d), d, (9, 6, 12), C)
        w.plate(c + d * 117 + y * 88 + x * s * 8, x, y, (7, 7, 36), A)
        w.plate(c + d * 114 - y * 62 + x * s * 8, x, W.unit(y + d * 0.2), (7, 7, 36), A)
    for i in range(4):
        w.plate(c + d * (130 + 8 * i) - y * (58 + 15 * i), x, W.unit(-y + d * 0.6), (7, 7, 16), A)
    w.part = "people"
    person(w, c + d * 18 + x * 112, d, y, B, C, (1.5, 1.5), 0.95)


def reeds(w):
    for i, d in enumerate(W.fibonacci(150)):
        near = min(np.linalg.norm(d - along_row(k, j)) for k in range(20) for j in (0, 3, 5, 7, 10))
        if near < 0.15 or abs(d @ Z) > 0.86:
            continue
        if i % 3 == 0:
            w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
        else:
            x, y = W.tangent_pair(d)
            for j in range(4):
                o = x * math.cos(math.tau * j / 4 + i) + y * math.sin(math.tau * j / 4 + i)
                w.part = "reed"
                w.plate(d * (rise(d) + 28) + o * 9, o, W.unit(d + o * 0.35), (6, 4, 56), B if j % 2 else A)


def floor(w):
    def paint(d, i, h):
        return ("lake", A if math.sin(9 * (d @ X) + 7 * (d @ Z) + 3 * math.sin(4 * (d @ Y))) > 0.45 else W.BLUE, False, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    loose(w)
    village(w)
    boats(w)
    gardens(w)
    reeds(w)
    floor(w)
    core(w)
    air.fill(w, "flower", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="duck")
    land.first(w, "people", "cat", "hoop", "oar", "load", "rope", "boat", "pole", "fruit", "leaf", "raft", "leg", "house", "roof", "reed", "lake", "core")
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
    "whole": look(X * 760 + Z * 680 - Y * 420, Z * 120, 106, Z),
    "loose": look(along_row(7, 9) * 700 + Z * 300, along_row(7, 7) * 620, 102, along_row(7, 7)),
    "lane": look(along_row(12, -3, 40) * 560, along_row(12, 9, 40) * 520, 108, along_row(12, 2)),
    "town": look(Z * 720 + X * 330 - Y * 200, Z * 540, 104, Z),
    "cat": look(-Z * 660 + X * 240 + Y * 230, -Z * 575, 100, -Z),
    "far": look(-X * 860 - Y * 460 + Z * 260, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Allotment", "membrane": "Cranesover", "cytoplasm": ("Kitchengarden", "layers"), "sky": "Stillwater"}
FLORA = [
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argyroneta", "Space", 4), ("Calopteryx", "Charge", 4), ("Chelodina", "Mass", 4), ("Triturus", "Time", 4), ("Paddlefish", "Mass", 4))]
HIVES = []

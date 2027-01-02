"""A swimming pool built out in the sea, with lanes, and waves coming over the wall.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seapool"
SEED = 4001
NAME = "Lane Four Has a Seal in It"
DESCRIPTION = "They built a pool in the sea, so that you could swim in the sea without being in the sea. Now and then a wave comes over the wall to see how it is going."
ORIGIN = {
    "maker": "a wall, and the sea on both sides of it",
    "today": "the sea, but with lanes",
    "needs": "the seal to keep to the left",
}
G0 = 456.0
H = W.frame([0.95, 0.25, 0.18], [-0.24, 0.97, -0.03])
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


LONG, WIDE, POOL = 330, 212, 498


def put(x, y):
    return W.unit(Z * 470 + X * x + Y * y)


def flat(d):
    """Where that is on the plan of it."""
    q = max(0.05, float(d @ Z))
    return (d @ X) / q * 470, (d @ Y) / q * 470


def inside(d, more=0.0):
    if d @ Z < 0.3:
        return False
    x, y = flat(d)
    return abs(x) < LONG + more and abs(y) < WIDE + more


SHORE = W.unit(Z * 0.45 - Y * 0.89)


def rise(d):
    b = d @ SHORE
    if b > 0.62:
        return 497 + 60 * min(1.0, (b - 0.62) / 0.2)
    return 482 + 9 * math.sin(13 * (d @ X) + 4 * (d @ Y)) * math.sin(8 * (d @ Z) + 3 * (d @ Y))


def pool(w):
    for i in range(15):
        for j in range(8):
            d = put(-LONG + (i + 0.5) * 2 * LONG / 15, -WIDE + (j + 0.5) * 2 * WIDE / 8)
            w.part = "pool"
            w.plate(d * POOL, d, turned(d, X), (2 * WIDE / 8 * 0.90, 9, 2 * LONG / 15 * 0.90), A)
    for j in range(1, 8):                                         # the lines, so that you know which bit is yours
        for i in range(24):
            d = put(-LONG + (i + 0.5) * 2 * LONG / 24, -WIDE + j * 2 * WIDE / 8)
            w.part = "float"
            w.plate(d * (POOL + 12), d, turned(d, X), (12, 11, 21), C if i % 2 else W.BLUE)
    for x in range(-7, 8):
        for z in (-1, 1):
            d = put(x * 49, z * (WIDE + 21))
            w.part = "wall"
            w.plate(d * 497, turned(d, Y), turned(d, X), (72, 30, 47), B)
    for y in range(-4, 5):
        for z in (-1, 1):
            d = put(z * (LONG + 21), y * 50)
            w.part = "wall"
            w.plate(d * 497, turned(d, X), turned(d, Y), (72, 30, 47), B)
            if abs(y) < 4:
                e = put(z * (LONG + 6), y * 53 - 26)
                w.part = "block"
                w.plate(e * 543, W.unit(e - turned(e, X) * z * 0.25), turned(e, Y), (32, 26, 32), C)


def swimmers(w):
    k = 0
    for j in range(8):
        for i in range(3):
            k += 1
            if j == 3 and i == 1:
                continue
            z = 1 if (i + j) % 2 else -1
            d = put(-LONG + 80 + 230 * i + 57 * ((j * 3 + i) % 4) * 0.8 - 10, -WIDE + (j + 0.5) * 2 * WIDE / 8)
            f = turned(d, X * z)
            s = np.cross(d, f)
            c = d * (POOL + 15)
            w.part = "swimmer"
            w.plate(c, d, f, (25, 14, 44), (C, B, W.BLUE)[k % 3])
            w.plate(c + f * 32 + d * 3, d, f, (18, 18, 18), (B, C, C)[k % 3])
            r = 1 if k % 2 else -1
            w.plate(c + f * 26 + s * r * 19 + d * 17, s, W.unit(f + d * 0.7), (8, 8, 38), W.BLUE)
            w.plate(c - f * 6 - s * r * 18, s, W.unit(-f - s * r * 0.3), (8, 8, 32), W.BLUE)
            for q in (-1, 1):
                w.plate(c - f * 40 + s * q * 8 + d * 3 * q, d, W.unit(f + d * 0.12 * q), (9, 9, 38), W.BLUE)
            for q in range(3):
                w.part = "splash"
                w.plate(c - f * (64 + 8 * q) + d * (14 + 11 * q) + s * (q - 1) * 12, s, W.unit(d - f * 0.5 + s * (q - 1) * 0.5), (8, 5, 22), W.BLUE)


def seal(w):
    """It has been told. It was very polite about it."""
    d = put(20, -WIDE + 3.5 * 2 * WIDE / 8)
    f = turned(d, X)
    s = np.cross(d, f)
    c = d * (POOL + 12)
    P = [(-88, 2, 13), (-62, 8, 23), (-32, 14, 34), (0, 22, 38), (28, 40, 34), (46, 66, 28)]
    for i, (x, z, r) in enumerate(P):
        v = W.unit(f + d * (0.05, 0.1, 0.2, 0.45, 0.9, 1.2)[i])
        u = W.unit(np.cross(v, s))
        u = u if u @ d > 0 else -u
        n = 7
        for j in range(n):
            a = math.tau * j / n
            o = s * math.cos(a) + u * math.sin(a)
            w.part = "seal"
            w.plate(c + f * x + d * z + o * r * 0.72, o, v, (math.tau * r * 0.72 / n * 0.96, 8, 31), B if o @ u > -0.5 else W.BLUE)
    h = c + f * 62 + d * 94
    w.plate(h, W.unit(d - f * 0.2), f, (35, 29, 38), B)
    w.plate(h + f * 24 - d * 5, d, f, (24, 18, 20), W.BLUE)
    w.plate(h + f * 36 - d * 1, f, s, (8, 6, 11), C)
    for z in (-1, 1):
        w.plate(h + s * z * 13 + f * 17 + d * 12, f, d, (8, 6, 9), C)
        w.plate(c + f * 20 + s * z * 44 + d * 12, d, W.unit(s * z - f * 0.5), (22, 6, 45), B)
        w.plate(c - f * 112 + s * z * 14, d, W.unit(-f + s * z * 0.7), (19, 6, 37), B)


def waves(w):
    """Here comes one now."""
    for k, (x0, z, big) in enumerate(((-150, 1, 1.0), (190, 1, 0.75))):
        for i in range(9):
            x = x0 + (i - 4) * 37
            h = big * (1 - ((i - 4) / 5.2) ** 2)
            for j in range(8):
                a = -0.25 + 2.9 * j / 7
                y = WIDE + 120 - 74 * h * math.sin(a) * (1.25 if a > 1.5 else 1.0) - 18 * j * h * 0.5
                r = 496 + 88 * h * (1 - math.cos(a)) * 0.78
                d = put(x, y)
                f = turned(d, -Y)
                v = W.unit(f * math.cos(a) + d * math.sin(a))
                w.part = "wave"
                w.plate(d * r, W.unit(np.cross(v, turned(d, X))), v, (35, 9, 30 * max(0.6, h)), C if j > 5 else B)
            for j in range(3):
                d = put(x + 12 * math.sin(5 * i + j), WIDE + 36 - 32 * j)
                w.part = "splash"
                w.plate(d * (560 + 60 * h + 17 * math.sin(3 * i + 2 * j)), turned(d, X), W.unit(d - Y * 0.6 + X * 0.5 * math.sin(i + j)), (10, 6, 27), W.BLUE)


def shore(w):
    for k in range(3):
        for i in range(17):
            x = (i - 8) * 47
            d = W.unit(SHORE * 470 + X * x + turned(SHORE, -Z) * (-40 + 52 * k))
            f = turned(d, Z)
            q = d * (rise(d) + 6 + 21 * k)
            w.part = "bench"
            w.plate(q, d, X, (47, 19, 44), W.BLUE if i % 2 else B)
            if (i * 5 + k * 3) % 7 < 5:
                w.part = "people"
                person(w, q + d * 8, d, f, (C, A, W.BLUE, B)[(i + 2 * k) % 4], (A, C, B)[(i + k) % 3], ((0.6, 0.6), (2.7, 1.0), (1.6, 1.6))[(i + k) % 3], 0.92)
    for i in range(9):                                            # and somewhere to be cold in afterwards
        d = W.unit(SHORE * 470 + X * (i - 4) * 86 + turned(SHORE, -Z) * 175)
        f = turned(d, Z)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        hue = (C, B, A)[i % 3]
        for z in (-1, 1):
            w.part = "hut"
            w.plate(c + s * z * 29 + d * 45, s, f, (88, 8, 60), hue)
            w.plate(c + f * z * 30 + d * 45, f, s, (88, 8, 48), W.BLUE if z > 0 else hue)
            w.part = "roof"
            w.plate(c + s * z * 19 + d * 104, W.unit(d + s * z * 0.8), f, (50, 7, 76), (B, A, C)[i % 3])


def sea(w):
    for i, d in enumerate(W.fibonacci(120)):
        if inside(d, 90) or d @ SHORE > 0.6:
            continue
        if i % 3 == 0:
            w.sow(d * (rise(d) + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
        elif i % 3 == 1:                                          # rocks, with somebody on that one
            x, y = W.tangent_pair(d)
            for j in range(5):
                o = x * math.cos(1.9 * j + i) + y * math.sin(1.9 * j + i)
                w.part = "rock"
                w.plate(d * (rise(d) + 14 + 9 * (j % 3)) + o * 36, W.unit(o + d * (0.4 + 0.3 * (j % 3))), W.unit(np.cross(d, o)), (40, 26, 42), B if j % 2 else C)

    def paint(d, i, h):
        if inside(d, 34):
            return ("bottom", W.BLUE, False, 30)
        if d @ SHORE > 0.62:
            return ("beach", C if (i + h) % 3 == 0 else W.BLUE, False, 0)
        return ("sea", (B if (i + h) % 3 == 0 else W.BLUE) if h % 2 else W.BLUE, False, 0)
    ground(w, rise, 34, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    seal(w)
    swimmers(w)
    waves(w)
    pool(w)
    shore(w)
    sea(w)
    core(w)
    air.fill(w, "shell", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="duck")
    land.first(w, "people", "seal", "swimmer", "float", "splash", "block", "wall", "wave", "pool", "bench", "hut", "roof", "rock", "beach", "sea", "bottom", "core")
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
    "whole": look(Z * 960 - Y * 460 + X * 420, Z * 470, 104, Z),
    "lane": look(put(-300, -20) * 590, put(120, -10) * 520, 104, Z),
    "seal": look(put(210, -140) * 620, put(30, -30) * 560, 98, Z),
    "wave": look(put(-330, 330) * 640, put(-60, 220) * 560, 104, Z),
    "beach": look(SHORE * 800 + Z * 60 + X * 130, SHORE * 540 + Z * 80, 104, SHORE),
    "far": look(-Z * 620 + Y * 760 + X * 360, Z * 120, 108, Z),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Greatwave", "cytoplasm": ("Bathtime", "even"), "sky": "Highboard"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Space", 2), ("Cotylorhiza", "Charge", 4), ("Remora", "Time", 4), ("Aurelia", "Mass", 4), ("Puffer", "Mass", 4))]
HIVES = []

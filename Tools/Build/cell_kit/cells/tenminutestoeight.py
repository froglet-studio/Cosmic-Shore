"""A flower clock as big as a park, where every hour is a bed of something that opens then.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "tenminutestoeight"
SEED = 3931
NAME = "The Daisies Are a Bit Slow"
DESCRIPTION = "It has got twenty thousand plants in it and it tells the time. The big hand is made of thyme, and that is a joke, and the gardener is very proud of it. Every number is flowers. He cuts them with scissors, on a plank, because you must not tread on the six. There is a real clock down there underneath, in a little room with a ladder, all oil and chain, and a mole. The mole was the reason it was a quarter past two for all of June. On the hour there is a wooden bird that comes out of a hut and says the time, and all the children say it too. In the winter there is only earth, and two hands going round over nothing, and he goes out and clears the snow off the three. It does not matter. The bus is late as well."
ORIGIN = {
    "maker": "a gardener with a plank",
    "today": "a clock that you have to water",
    "needs": "a mole-proof fence",
}
G0 = 456.0
H = W.frame([-0.09, 0.98, 0.18], [0.97, 0.05, 0.23])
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


FACE = 590.0
RIGHT = -Z
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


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


def clock(a, r, y=0.0):
    """Which way an hour is, if you are standing up there looking down."""
    return X * math.cos(a) * r + RIGHT * math.sin(a) * r + Y * (FACE + y)


def digit(w, c, t, K, hue):
    bars = {"a": (0, 1, 1), "b": (0.5, 0.5, 0), "c": (0.5, -0.5, 0), "d": (0, -1, 1), "e": (-0.5, -0.5, 0), "f": (-0.5, 0.5, 0), "g": (0, 0, 1)}
    for g in SEG[t]:
        x, y, flat = bars[g]
        w.part = "number"
        w.plate(c + RIGHT * x * 34 * K + X * y * 34 * K + Y * 6, Y, RIGHT if flat else X, (15 * K, 22, (22 if flat else 25) * K), hue)


def dial(w):
    for k in range(12):                                           # do not tread on the six
        a = math.tau * (k + 1) / 12
        c = clock(a, 332, 26)
        t = str(k + 1)
        for j, g in enumerate(t):
            digit(w, c + RIGHT * (40 * (j - (len(t) - 1) / 2)) * 1.05, g, 1.05, C)
    rows = ((60, 40, B), (120, 60, W.BLUE), (182, 60, W.BLUE), (246, 62, A), (332, 104, W.BLUE), (408, 44, B))
    for r, b, hue in rows:                                        # lawn, and a path
        n = max(8, round(math.tau * r / 66))
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            v = X * math.cos(a) + RIGHT * math.sin(a)
            w.part = "bed"
            w.plate(clock(a, r), Y, np.cross(Y, v), (b * 0.94, 13, math.tau * (r - b * 0.3) / n * 0.96), hue)
    for i in range(60):                                           # box hedge, clipped
        a = math.tau * (i + 0.5) / 60
        v = X * math.cos(a) + RIGHT * math.sin(a)
        w.part = "hedge"
        w.plate(clock(a, 440, 6), v, np.cross(Y, v), (54 if i % 5 else 74, 17, 44), A if i % 5 else C)


def hands(w):
    """Ten minutes to eight. The big one is thyme."""
    for turn, L, b, y, hue in ((math.tau * 50 / 60, 385, 26, 74, C), (math.tau * (7 + 5 / 6) / 12, 262, 38, 56, B)):
        v = X * math.cos(turn) + RIGHT * math.sin(turn)
        s = np.cross(Y, v)
        n = round((L + 70) / 44)
        for i in range(n):
            r = -70 + (L + 70) * (i + 0.5) / n
            if abs(r) < 27:
                continue
            q = max(0, r) / L
            w.part = "hand"
            w.plate(v * r + Y * (FACE + y), Y, v, (b * (1.25 - 0.5 * q if q < 0.8 else 0.9), 15, 42), hue)
        for z in (-1, 1):
            w.plate(v * (L + 16) + s * z * 12 + Y * (FACE + y), Y, W.unit(v - s * z * 0.65), (17, 15, 52), hue)
    for j in range(8):
        e, s = frame(math.tau * j / 8)
        w.part = "hand"
        w.plate(e * 17 + Y * (FACE + 62), e, Y, (13, 10, 76), W.BLUE)


def flowers(w):
    for i in range(150):
        r = 92 + 172 * math.sqrt((i + 0.5) / 150)
        a = 2.39996 * i
        k = int((a % math.tau) / math.tau * 12)
        c = clock(a, r, 20 + 5 * (i % 3))
        hue = (C, B, A, C, B, C)[k % 6]
        for j in range(5):
            e, s = frame(math.tau * j / 5 + a)
            w.part = "petal"
            w.plate(c + e * 11, W.unit(Y - e * 0.45), e, (10, 4, 13), hue)
        w.part = "eye"
        w.plate(c + Y * 3, Y, X, (8, 7, 8), W.BLUE)
    for i in range(24):
        a = math.tau * (i + 0.5) / 24
        w.sow(clock(a, 246 if i % 2 else 410, 10), Y, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def gardener(w):
    for i, a in enumerate((math.tau * 5.4 / 12, math.tau * 10.5 / 12)):
        v = X * math.cos(a) + RIGHT * math.sin(a)
        s = np.cross(Y, v)
        w.part = "plank"
        w.plate(v * 344 + Y * (FACE + 50), Y, v, (22, 6, 224), C if i == 0 else W.BLUE)
        w.part = "people"
        person(w, v * 330 + Y * (FACE + 53), Y, s, (B, A)[i], C, (1.2, 1.4), 0.75)


def wheel(w, c, axis, R, teeth, thick, hue):
    x, y = W.tangent_pair(axis)
    n = teeth
    for j in range(n):
        a = math.tau * j / n
        e = x * math.cos(a) + y * math.sin(a)
        w.part = "tooth"
        w.plate(c + e * (R + 9), axis, e, (math.tau * R / n * 0.48, thick, 17), hue)
    m = max(8, n // 2)
    for j in range(m):
        a = math.tau * (j + 0.5) / m
        e = x * math.cos(a) + y * math.sin(a)
        w.part = "gear"
        w.plate(c + e * (R - 10), e, np.cross(axis, e), (thick, 18, math.tau * (R - 19) / m * 0.95), hue)
    for j in range(5):
        a = math.tau * j / 5
        e = x * math.cos(a) + y * math.sin(a)
        w.part = "spoke"
        w.plate(c + e * R * 0.48, axis, e, (12, thick * 0.6, R * 0.64), W.BLUE)
    w.plate(c, x, axis, (17, 17, thick * 2.6), W.BLUE)


def works(w):
    """All oil and chain, under the daisies. Teeth that fit."""
    p = 5.6                                                       # so much round the edge to each tooth
    train = [(0.4, 40, C), (2.0, 24, B), (3.3, 32, A), (4.7, 20, C)]
    for k, (q, n, hue) in enumerate(train):
        e, s = frame(q)
        R = n * p * 0.62
        wheel(w, e * 262 + Y * 484, Y, R, n, 15, hue)
        w.part = "axle"
        w.plate(e * 262 + Y * 532, e, Y, (13, 13, 76), W.BLUE)
        wheel(w, e * 410 + Y * 414, e, 74, 18, 15, (B, A, C, B)[k])
    for i in range(12):                                           # iron legs
        e, s = frame(math.tau * (i + 0.5) / 12)
        a, b = e * 398 + Y * 575, e * 424 + Y * 214
        w.part = "leg"
        for g in range(4):
            c = a + (b - a) * (g + 0.5) / 4
            w.plate(c, e, W.unit(b - a), (17, 17, np.linalg.norm(b - a) / 4 * 0.96), B)


def cuckoo(w):
    """He comes out and says it, and all the children say it too."""
    d = dirn(0.0, -0.05)
    e, s = frame(0.0)
    for side, q in enumerate((0.0, math.pi)):
        e, s = frame(q)
        c = e * 520 + Y * 60
        d = W.unit(c)
        f = W.unit(Y - d * (Y @ d))
        g = np.cross(d, f)
        cottage(w, d * 478, d, f, 1.9, (C, B)[side], (B, C)[side])
        w.part = "bird"
        b = d * 548 + f * 100
        for z in (-1, 1):
            w.plate(b + g * z * 10, W.unit(g * z + d * 0.4), f, (27, 9, 46), A)
            w.plate(b + g * z * 26 + d * 10, W.unit(d + g * z * 0.3), W.unit(g * z - f * 0.4), (22, 5, 38), A)
        w.plate(b + f * 34 + d * 16, f, g, (22, 22, 22), A)
        w.plate(b + f * 54 + d * 14, g, f, (8, 8, 18), C)
        w.plate(b - f * 36 + d * 4, d, f, (18, 5, 30), A)
        for k in range(5):
            o = d * 474 + f * 190 + g * (k - 2) * 42
            u = W.unit(o)
            w.part = "people"
            person(w, u * 474, u, W.unit(-f + u * (f @ u)), (B, C, A)[k % 3], W.BLUE, (2.7, 2.7) if k % 2 else (1.6, 1.6), 0.55)


def park(w):
    for i in range(34):
        v = W.fibonacci(60)[i + 26]
        d = W.unit(X * v[0] - abs(v[1]) * Y + Z * v[2])
        if d @ Y > -0.12 or abs(d @ X) > 0.93:
            continue
        round_tree(w, d * 474, d, 0.9 + 0.5 * ((i * 0.618) % 1), (A, B, A)[i % 3])
        if i % 3 == 0:
            x, y = W.tangent_pair(d)
            u = W.unit(d * 474 + x * 72)
            w.sow(u * 474, u, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
    e, s = frame(4.7)                                             # the bus is late as well
    d = W.unit(e - Y * 0.55)
    f = W.unit(s)
    g = np.cross(d, f)
    c = d * 482
    for h in range(2):
        for z in (-1, 1):
            w.part = "bus"
            w.plate(c + g * z * 32 + d * (32 + 50 * h), g, f, (30, 7, 158), C)
            w.plate(c + f * z * 80 + d * (32 + 50 * h), f, g, (30, 7, 58), C)
            w.part = "glass"
            w.plate(c + g * z * 32 + d * (57 + 48 * h), g, f, (17, 5, 150), W.BLUE)
    w.part = "bus"
    w.plate(c + d * 114, d, f, (66, 7, 164), C)
    for x in (-50, 50):
        for z in (-1, 1):
            w.plate(c + f * x + g * z * 38 + d * 12, g, f, (28, 9, 28), B)


def rise(d):
    return 466 + 4 * math.sin(7 * (d @ X)) * math.sin(6 * (d @ Z))


def lawn(w):
    def paint(d, i, h):
        if d @ Y > 0.5:
            return ("floor", W.BLUE if (i + h) % 2 else B, False, 0)
        path = abs(d @ Y + 0.30 + 0.10 * math.sin(3 * math.atan2(d @ Z, d @ X))) < 0.045
        return ("path", C, False, 0) if path else ("lawn", A if h % 2 else W.BLUE, (i + 3 * h) % 13 == 0, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    hands(w)
    gardener(w)
    dial(w)
    works(w)
    cuckoo(w)
    flowers(w)
    park(w)
    lawn(w)
    core(w)
    air.fill(w, "flower", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="clock")
    land.first(w, "people", "bird", "eye", "petal", "number", "hand", "plank", "bus", "glass", "tooth", "spoke", "gear", "axle", "leg", "house", "roof", "trunk", "leaf", "hedge", "bed", "path", "lawn", "floor", "core")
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
    "whole": look(Y * 1060 - X * 210, Y * 560 - X * 10, 92, X),
    "side": look(eye(0.6, 960, 760), Y * 300, 104, Y),
    "face": look(clock(math.tau * 6 / 12, 470, 160), clock(math.tau * 11 / 12, 120, 20), 104, Y),
    "works": look(frame(1.2)[0] * 520 + Y * 470, frame(2.6)[0] * 250 + Y * 500, 110, Y),
    "bird": look(X * 700 + Y * 420 + Z * 160, X * 500 + Y * 90, 104, X),
    "far": look(eye(3.9, 1000, 120), Y * 150, 106, Y),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Runningout", "cytoplasm": ("Horology", "streams"), "sky": "Eggtimers"}
FLORA = [
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Time", 4), ("Wolf", "Mass", 2), ("Triturus", "Space", 4), ("Goose", "Time", 4), ("Spirobranchus", "Charge", 4))]
HIVES = []

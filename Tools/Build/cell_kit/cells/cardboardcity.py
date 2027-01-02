"""A city model on a planner's table with a cup of coffee standing in the river.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cardboardcity"
SEED = 3971
NAME = "They Have Put the Cup on the Library"
DESCRIPTION = "A model city of card, with trees of sponge, a giant hand putting in a tower and a coffee cup in the park."
ORIGIN = {
    "maker": "card, glue, a sharp knife and a grant",
    "today": "a whole new town, and no wind in it",
    "needs": "a decision, by Thursday",
}
G0 = 456.0
H = W.frame([0.95, 0.19, 0.25], [-0.21, 0.96, 0.18])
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
    return 468.0


def river(d):
    """It is blue paper. It goes where he drew it."""
    q = math.atan2(d @ Y, d @ X)
    return abs(d @ Z - 0.30 * math.sin(2 * q + 0.6) - 0.10 * math.sin(3 * q)) - 0.075


CUP = W.unit(X * 0.62 + Y * 0.52 + Z * 0.58)
HAND = W.unit(-Y * 0.72 + X * 0.35 + Z * 0.60)
CAT = W.unit(-X * 0.90 + Z * 0.12 - Y * 0.30)


def towers(w):
    """These are the offices. These are also the offices. That one is the swimming pool."""
    n = 330
    for i, d in enumerate(W.fibonacci(n)):
        if river(d) < 0.05 or max(d @ CUP - 0.02, d @ HAND + 0.03, d @ CAT) > 0.90:
            continue
        x = turned(d, X * math.cos(1.3) + Z * 0.2 + Y * 0.1)
        y = np.cross(d, x)
        c = d * 473
        kind = i % 7
        if kind in (2, 5):
            if kind == 2 and i % 2:
                w.sow(c, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])
            else:                                                 # a tree. It is a bit of sponge on a pin
                w.part = "pin"
                w.plate(c + d * 14, x, d, (5, 5, 28), W.BLUE)
                for v in W.fibonacci(9):
                    w.part = "sponge"
                    w.plate(c + d * 42 + v * 16, v, W.tangent_pair(v)[0], (17, 7, 17), A)
            continue
        hill = max(0, 1 - np.linalg.norm(d - W.unit(X * 0.75 - Y * 0.25 + Z * 0.45)) / 0.85)
        H = 44 + 210 * hill ** 1.6 + 30 * ((i * 0.618) % 1)
        R = 21 + 5 * math.sin(3 * i)
        hue = (C, B, W.BLUE, C, B)[i % 5]
        if kind in (0, 3, 6):
            m = max(1, round(H / 52))
            for j in range(m):
                for s in (-1, 1):
                    w.part = "card"
                    w.plate(c + d * H * (j + 0.5) / m + x * s * R, x, d, (2 * R - 6, 6, H / m * 0.94), hue)
                    w.plate(c + d * H * (j + 0.5) / m + y * s * R, y, d, (2 * R - 6, 6, H / m * 0.94), W.BLUE if hue != W.BLUE else C)
            w.part = "lid"
            w.plate(c + d * (H + 5), d, x, (2 * R + 8, 6, 2 * R + 8), hue)
        elif kind == 1:                                           # a round one. They fell out about the round one
            m = max(1, round(H / 50))
            for j in range(m):
                for g in range(7):
                    o = x * math.cos(math.tau * g / 7) + y * math.sin(math.tau * g / 7)
                    w.part = "card"
                    w.plate(c + o * R + d * H * (j + 0.5) / m, o, d, (math.tau * R / 7 * 0.93, 6, H / m * 0.94), hue)
            w.part = "lid"
            w.plate(c + d * (H + 5), d, x, (2 * R - 4, 6, 2 * R - 4), W.BLUE)
        else:
            for j in range(4):
                w.part = "card"
                w.plate(c + d * (8 + 15 * j), d, x, (2 * R + 18 - 13 * j, 12, 2 * R + 18 - 13 * j), hue if j % 2 else W.BLUE)


def cup(w):
    """That is where the library goes. He says it is only there for a minute."""
    u, c = CUP, CUP * 474
    x, y = W.tangent_pair(u)
    for i in range(26):
        o = x * math.cos(math.tau * i / 26) + y * math.sin(math.tau * i / 26)
        w.part = "saucer"
        w.plate(c + o * 176 + u * 26, W.unit(u - o * 0.35), np.cross(u, o), (62, 9, 41), W.BLUE if i % 2 else B)
        w.plate(c + o * 122 + u * 13, W.unit(u - o * 0.1), np.cross(u, o), (52, 9, 28), W.BLUE)
    for h in range(6):
        R = 80 + 9 * h
        for i in range(17):
            o = x * math.cos(math.tau * (i + 0.5 * (h % 2)) / 17) + y * math.sin(math.tau * (i + 0.5 * (h % 2)) / 17)
            w.part = "cup"
            w.plate(c + o * R + u * (44 + 33 * h), W.unit(o - u * 0.25), W.unit(u + o * 0.25), (math.tau * R / 17 * 0.95, 10, 32), B if h in (3, 4) else W.BLUE)
    for r, n in ((102, 15), (62, 9), (22, 3)):
        for i in range(n):
            o = x * math.cos(math.tau * i / n) + y * math.sin(math.tau * i / n)
            w.part = "coffee"
            w.plate(c + o * r + u * 196, u, o, (math.tau * r / n * 0.92, 8, 36), C)
    for i in range(9):
        t = -1.35 + 2.7 * (i + 0.5) / 9
        o = x * math.cos(t) * 74 + u * math.sin(t) * 74
        w.part = "handle"
        w.plate(c + x * 100 + u * 136 + o, W.unit(o), np.cross(y, W.unit(o)), (24, 14, 24), B)
    for k in range(3):
        for i in range(7):
            p = c + u * (232 + 32 * i) + x * (-44 + 44 * k + 17 * math.sin(0.9 * i + k)) + y * 20 * math.cos(0.8 * i + 2 * k)
            w.part = "steam"
            w.plate(p, y, W.unit(u + x * 0.5 * math.cos(0.9 * i + k)), (13, 5, 31), W.BLUE if i % 2 else A)


def hand(w):
    """And we thought, something tall, here."""
    u = HAND
    x = turned(u, X)
    y = np.cross(u, x)
    c = u * 476
    for j in range(6):                                            # the something tall
        for s in (-1, 1):
            for a, b in ((x, y), (y, x)):
                w.part = "new"
                w.plate(c + u * (78 + 38 * j) + a * s * (31 - 2.4 * j), a, u, (52 - 5 * j, 7, 36), C if j % 2 else A)
    w.plate(c + u * 306, u, x, (27, 40, 27), C)
    m = c + u * 330 - x * 116
    for s, z, L in ((1, 6, 3), (-1, -14, 3)):                     # a finger and a thumb
        for i in range(L):
            w.part = "hand"
            p = m + x * (92 - 40 * i) + y * s * (33 + 13 * i) + u * (z + 15 * i - 32)
            w.plate(p, W.unit(u + y * s * 0.4), W.unit(x - y * s * 0.3 - u * 0.35), (30, 28, 41), W.BLUE)
    for i in range(3):
        for k in range(3):
            w.part = "hand"
            w.plate(m - x * (40 + 0 * k) + y * (-30 + 30 * i) + u * (18 + 22 * k), u, x, (28, 20, 78), W.BLUE)
        w.plate(m + x * (16 + 4 * i) + y * (-28 + 28 * i) + u * 66, W.unit(u + x * 0.7), W.unit(x - u * 0.7), (25, 24, 52), W.BLUE)
    for i in range(5):
        for k in range(8):
            o = y * math.cos(math.tau * k / 8) + u * math.sin(math.tau * k / 8)
            w.part = "sleeve"
            w.plate(m + u * 40 - x * (100 + 47 * i) + u * 12 * i + o * (55 + 7 * i), o, x, (44 + 5 * i, 9, 45), (A if i == 0 else B))


def cat(w):
    """It has not been consulted."""
    u = CAT
    f = turned(u, Z + Y * 0.3)
    g = np.cross(u, f)
    c = u * 474
    for i, (h, r, z) in enumerate(((34, 74, -30), (92, 78, -26), (150, 64, -12), (200, 48, 2))):
        for k in range(11):
            o = f * math.cos(math.tau * k / 11) + g * math.sin(math.tau * k / 11)
            w.part = "cat"
            w.plate(c + u * h + f * z + o * r, o, u, (math.tau * r / 11 * 0.95, 14, 55 if i < 3 else 44), C if i % 2 else B)
    m = c + u * 258 + f * 20
    for v in W.fibonacci(40):
        w.part = "cat"
        w.plate(m + v * 50, v, W.tangent_pair(v)[0], (25, 9, 25), C if v @ u < 0.5 else B)
    for s in (-1, 1):
        for i in range(3):
            w.plate(m + u * (46 + 15 * i) + g * s * (30 + 2 * i) , f, W.unit(u + g * s * 0.2), (31 - 10 * i, 10, 14), C)
        w.part = "eye"
        w.plate(m + W.unit(f + g * s * 0.45 + u * 0.22) * 60, W.unit(f + g * s * 0.45 + u * 0.22), u, (13, 6, 19), A)
        w.part = "whisker"
        for i in range(2):
            w.plate(m + f * 50 + g * s * 56 - u * (10 + 12 * i), f, W.unit(g * s - u * 0.2 * i), (4, 4, 52), W.BLUE)
        w.part = "cat"
        w.plate(c + f * 66 + g * s * 26 + u * 15, u, f, (34, 26, 58), W.BLUE)
    for i in range(12):
        a = 2.5 + 0.21 * i
        w.plate(c + (f * math.cos(a) + g * math.sin(a)) * 112 + u * 15 - u * 0.5 * i, u, W.unit(np.cross(u, f * math.cos(a) + g * math.sin(a))), (27, 24, 25), C if i % 2 else B)
    for i in range(7):                                            # that was the new hospital
        o = f * math.cos(0.5 * i - 1.2) + g * math.sin(0.5 * i - 1.2)
        n = W.unit(u + o * math.sin(3 * i))
        w.part = "card"
        w.plate(u * (480 + 5 * (i % 3)) + o * (138 + 17 * (i % 3)), n, W.tangent_pair(n)[1], (38, 6, 48), A if i % 2 else W.BLUE)


def desk(w):
    """And his pencil, and a ruler, which is a bridge now."""
    d = W.unit(-Z * 0.95 + Y * 0.2)
    f = turned(d, X + Y * 0.4)
    g = np.cross(d, f)
    for i in range(9):
        for k in range(6):
            o = d * math.cos(math.tau * k / 6) + g * math.sin(math.tau * k / 6)
            w.part = "pencil"
            r = 22 if i else 11
            w.plate(d * 520 + f * (-210 + 50 * i) + o * r, W.unit(o - f * (0.5 if i == 0 else 0)), f, (r * 1.1, 6, 48), C if i else W.BLUE)
    e = W.unit(-Z * 0.70 - Y * 0.72)
    v = turned(e, X)
    for i in range(13):
        w.part = "ruler"
        w.plate(e * 548 + v * (-300 + 50 * i), e, v, (66, 7, 48), W.BLUE if i % 2 else A)
        w.part = "mark"
        w.plate(e * 554 + v * (-300 + 50 * i) + np.cross(e, v) * 20, e, np.cross(e, v), (5, 6, 24 if i % 2 else 14), B)


def floor(w):
    def paint(d, i, h):
        if river(d) < 0:
            return ("river", A, False, 0)
        return ("board", W.BLUE if (i + h) % 4 else B, False, 0)
    ground(w, rise, 34, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hand(w)
    cat(w)
    cup(w)
    desk(w)
    towers(w)
    floor(w)
    core(w)
    air.fill(w, "cup", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="page")
    land.first(w, "steam", "handle", "coffee", "cup", "saucer", "new", "hand", "sleeve", "eye", "whisker", "cat", "pencil", "mark", "ruler", "card", "lid", "pin", "sponge", "river", "board", "core")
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
    "whole": look(X * 860 + Z * 620 - Y * 420, Z * 150, 106, Z),
    "hand": look(HAND * 820 + X * 420 + Z * 60, HAND * 740, 104, HAND),
    "cup": look(CUP * 860 + Z * 330 - X * 120, CUP * 640, 104, CUP),
    "cat": look(CAT * 760 + Z * 470 + Y * 120, CAT * 640, 102, CAT),
    "street": look(W.unit(X * 0.75 - Y * 0.25 + Z * 0.05) * 590, W.unit(X * 0.75 - Y * 0.25 + Z * 0.55) * 600, 108, W.unit(X * 0.75 - Y * 0.25 + Z * 0.3)),
    "far": look(-Z * 960 - Y * 300 + X * 200, Y * 0, 108, X),
}
PARTS = {"nucleus": "Village", "membrane": "Itgoesonlikethat", "cytoplasm": ("Brewup", "even"), "sky": "Downtown"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("Squirrel", "Space", 2), ("Mouse", "Mass", 4), ("Meleagris", "Charge", 4), ("Gallus", "Space", 4))]
HIVES = []

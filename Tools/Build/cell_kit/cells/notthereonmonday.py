"""A ship blowing sand in a great arch out of the sea to make a new island in the shape of a tree.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notthereonmonday"
SEED = 4091
NAME = "There Was Not an Island Here on Monday"
DESCRIPTION = "A dredger spraying sand over its bow, bulldozers pushing it flat, and somebody with a deck chair who has been here since ten."
ORIGIN = {
    "maker": "a sea that was not very deep, just there",
    "today": "a ship that swallows sand, and gives it back",
    "needs": "a map, which is wrong again",
}
G0 = 456.0
H = W.frame([0.23, 0.93, 0.29], [0.88, 0.02, 0.47])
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


UP = Y                                                            # the island is over the top, shaped like a tree
S1, S2 = X, Z
R = 468.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def flat(d):
    """Where it is on the map. x is along S1 and y along S2."""
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    v = np.array([d @ S1, d @ S2])
    n = np.linalg.norm(v)
    return v / n * a if n > 1e-9 else np.zeros(2)


def unflat(x, y, r=1.0):
    a = math.hypot(x, y)
    if a < 1e-9:
        return UP * r
    return (UP * math.cos(a) + (S1 * x + S2 * y) / a * math.sin(a)) * r


FRONDS = 7


def frond(j, u):
    """Down the middle of frond j, u of the way along it. They all start at the same place and lean over."""
    m = -1 if j % 2 else 1
    k = (j + 1) // 2
    b = math.pi - m * 0.50 * k
    L = 0.74 - 0.03 * k
    x = 0.22 + u * L * math.cos(b) * (1 - 0.10 * u)
    y = u * L * math.sin(b)
    return np.array([x + 0.16 * u * u * (k / 3.0), y])


LINES = np.array([[frond(j, u / 14) for u in range(15)] for j in range(FRONDS)])


def dry(p):
    """How far inside the edge of it, or outside, with a minus."""
    best = -9.0
    x, y = p
    if 0.1 < x < 0.86:
        best = max(best, 0.075 - abs(y))
    q = np.linalg.norm(LINES - p, axis=2)
    j, u = divmod(int(np.argmin(q)), 15)
    best = max(best, 0.066 * (1.05 - 0.35 * u / 14) - q[j, u])
    r = math.hypot(x + 0.02, y)                                   # and a ring round it, to keep the waves off
    b = math.atan2(y, x)
    if abs(b) > 0.50 and 0.12 < abs(b) % 1.1:
        best = max(best, 0.040 - abs(r - 0.94))
    return best


def island(w):
    G = 0.047
    for i in range(-24, 25):
        for j in range(-24, 25):
            x, y = (i + 0.5 * (j % 2)) * G, j * G * 0.90
            if math.hypot(x, y) > 1.12:
                continue
            e = dry(np.array([x, y]))
            if e < 0:
                continue
            d = unflat(x, y)
            f = turned(d, unflat(x + 0.01, y) - d)
            w.part = "sand"
            w.plate(d * (R + 13 + min(9, 150 * e)), d, f, (R * G * 0.84, 22, R * G * 0.93), C if e > 0.018 else W.BLUE)
    for k in range(5):                                            # they have sold these already
        x, y = LINES[k + 1][8 + k % 3]
        d = unflat(x, y)
        f = turned(d, S1)
        s = np.cross(d, f)
        c = d * (R + 34)
        w.part = "sign"
        w.plate(c + d * 24, f, d, (6, 6, 46), W.BLUE)
        w.plate(c + d * 54, f, d, (44, 6, 26), A)
    for k in range(5):                                            # bulldozers
        x, y = ((0.34, 0.02), (0.60, -0.03), (-0.10, 0.03), (0.02, 0.27), (-0.05, -0.30))[k]
        d = unflat(x, y)
        f = turned(d, S1 * math.cos(2.2 * k) + S2 * math.sin(2.2 * k))
        s = np.cross(d, f)
        c = d * (R + 34)
        w.part = "dozer"
        for m in (-1, 1):
            w.plate(c + s * m * 19 + d * 10, d, f, (13, 20, 56), B)
        w.plate(c + d * 27, d, f, (28, 18, 44), A)
        w.plate(c + d * 48 - f * 8, d, f, (28, 24, 24), W.BLUE)
        w.plate(c + f * 44 + d * 14, f, s, (28, 7, 62), W.BLUE)


def ship(w, y0=-0.02):
    """It is as full as it can be, and it is letting go."""
    d = unflat(1.55, y0)
    f = turned(d, UP - d)
    s = np.cross(d, f)

    def P(y, x, z):
        e = W.unit(d * R + f * y)
        return e * (R + z) + s * x, e, turned(e, f)
    n = 10
    for i in range(n):
        y = (i - 4.5) * 32
        x = 48 * min(1.0, (10.4 - i) * 0.36) ** 0.7
        for h in range(2):
            for m in (-1, 1):
                q, e, g = P(y, m * x * (0.86 + 0.14 * h), 13 + 30 * h)
                w.part = "hull"
                w.plate(q, W.unit(s * m - e * 0.2 + g * (0.6 if i > 7 else 0)), g, (29, 8, 31), B if h == 0 else A)
        q, e, g = P(y, 0, 42)
        w.part = "deck"
        w.plate(q, e, g, (2 * x - 8, 7, 31), C if 2 < i < 8 else W.BLUE)
    for h in range(3):
        q, e, g = P(-104, 0, 60 + 26 * h)
        w.part = "house"
        w.plate(q, e, g, (72 - 8 * h, 24, 52 - 8 * h), W.BLUE if h % 2 == 0 else A)
    q, e, g = P(-142, 0, 100)
    w.plate(q, g, e, (22, 18, 52), C)
    for m in (-1, 1):                                             # the pipes that go down to the bottom
        for i in range(6):
            q, e, g = P(60 - 34 * i, m * 58, 44 - 9 * i)
            w.part = "pipe"
            w.plate(q, s, W.unit(g + e * 0.27), (15, 15, 34), W.BLUE if i % 2 else C)
    q, e, g = P(150, 0, 62)
    w.part = "pipe"
    w.plate(q, s, W.unit(g + e * 0.8), (20, 20, 48), B)
    w.part = "person"
    q, e, g = P(96, 26, 46)
    person(w, q, e, g, C, W.BLUE, (0.7, 2.7), 0.62)
    return P(168, 0, 76)[0]


def arch(w):
    a = ship(w)
    b = unflat(0.80, 0.0) * (R + 22)
    ua = W.unit(a)
    v0 = b - a
    side = W.unit(np.cross(W.unit(a + b), v0))

    def over(z, x, y):                                            # x across it and y through it
        p = a * (1 - z) + b * z
        e = W.unit(p)
        h = np.linalg.norm(a) * (1 - z) + np.linalg.norm(b) * z + 360 * z * (1 - z) * (1.35 - 0.7 * z)
        return e * (h + y * (8 + 34 * z)) + side * x * (9 + 62 * z ** 1.2)
    for k in range(12):                                           # all of Tuesday, going over
        g = 2.399963 * k
        x, y = math.sqrt((k + 0.5) / 12) * math.cos(g), math.sqrt((k + 0.5) / 12) * math.sin(g)
        for i in range(19):
            z = (i + 0.35 + 0.5 * (k % 2)) / 19.6
            if z < 0.30 and k % 3:
                continue                                          # it is only thin when it comes out
            p, q = over(max(0.0, z - 0.022), x, y), over(min(1.0, z + 0.022), x, y)
            w.part = "spray"
            w.plate((p + q) / 2, W.unit(W.unit(p) + side * 0.6 * math.sin(g)), W.unit(q - p), (9 + 7 * z, 7, np.linalg.norm(q - p) * 0.92), C if (i + k) % 5 else W.BLUE)


def sea(w):
    p = LINES[0][10]                                              # it has been here since about ten o'clock, and so have they
    d = unflat(*p)
    f = turned(d, -S1)
    s = np.cross(d, f)
    c = d * (R + 34)
    w.part = "chair"
    w.plate(c + d * 14, W.unit(d + f * 0.2), f, (32, 6, 42), A)
    w.plate(c + d * 34 - f * 30, W.unit(f + d * 0.6), W.unit(d - f * 0.6), (32, 6, 46), W.BLUE)
    w.part = "person"
    person(w, c + s * 46, d, f, B, A, (1.4, 2.6), 0.8)
    for j in range(8):
        o = f * math.cos(math.tau * j / 8) + s * math.sin(math.tau * j / 8)
        w.part = "umbrella"
        w.plate(c - s * 30 + d * 112 + o * 25, W.unit(d + o * 0.5), np.cross(d, o), (38, 5, 20), A if j % 2 else W.BLUE)
    w.plate(c - s * 30 + d * 54, f, d, (6, 6, 106), W.BLUE)
    for k in range(9):                                            # and boats, looking at their maps
        x, y = 1.75 * math.cos(0.9 + 0.62 * k), 1.45 * math.sin(0.9 + 0.62 * k)
        d = unflat(x, y)
        f = turned(d, S1 * math.sin(k) + S2 * math.cos(2 * k))
        s = np.cross(d, f)
        c = d * (R + 3)
        w.part = "boat"
        for i in range(3):
            for m in (-1, 1):
                w.plate(c + f * (i - 1) * 30 + s * m * (15 - 5 * (i == 2)) + d * 12, W.unit(s * m - d * 0.3), f, (22, 6, 29), (B, C, A)[k % 3])
        for h in range(4):
            w.part = "sail"
            w.plate(c + d * (36 + 25 * h) - f * (13 - 3 * h), s, f, (24, 4, 54 - 12 * h), W.BLUE if h % 2 else (C, A, B)[k % 3])

    def paint(d, i, h):
        q = flat(d)
        if dry(q) > 0.03:
            return None
        a = math.hypot(*q)
        if a < 1.15:
            return ("sea", A, False, 0)
        return ("sea", (W.BLUE, B, A)[int(a * 5 + 0.8 * math.sin(4 * math.atan2(q[1], q[0]))) % 3], (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 3 + 5 * math.sin(11 * (d @ S1) + 7 * (d @ S2)), 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    arch(w)
    island(w)
    sea(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "person", "chair", "umbrella", "sign", "dozer", "pipe", "house", "sail", "boat", "hull", "deck", "sand", "spray", "sea", "core")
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
    "whole": look(at(0.45, 0.38, 1150), at(0.30, 0.0, 520), 104, UP),
    "plan": look(UP * 1160 - S1 * 60, UP * 400, 104, S1),
    "arch": look(unflat(1.02, 0.30, 540), unflat(1.15, 0.0, 620), 104, unflat(1.1, 0.1)),
    "ship": look(unflat(1.98, 0.14, 600), unflat(1.1, 0.0, 620), 104, unflat(1.6, 0.0)),
    "beach": look(unflat(-0.72, 0.10, 560), unflat(0.10, 0.0, 510), 104, unflat(-0.4, 0.0)),
    "far": look(-UP * 260 + S1 * 1080, UP * 80, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Treasuremap", "cytoplasm": ("Guidinglight", "even"), "sky": "Dockside"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Enhydra", "Space", 4), ("Aurelia", "Charge", 4), ("Tursiops", "Mass", 2), ("Delphinapterus", "Time", 2), ("Uca", "Time", 4))]
HIVES = []

"""A sledge made of a basket, going down a street with no snow, with two men hanging on the back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "strawhatsandboots"
SEED = 4141
NAME = "The Brakes Are Their Boots"
DESCRIPTION = "It is a very steep hill and it is never cold here, so nobody has ever seen any snow. There are sledges all the same. They are a basket chair on two wooden rails, and two men in white with straw hats run behind it and then jump on. There are no brakes. They have thick boots, and they put those down. It goes at thirty miles an hour, round the corners, between the garden walls, and across the main road at the bottom. Go down after them, and mind the cat."
ORIGIN = {
    "maker": "a steep town, where it has never once snowed",
    "today": "a basket, two rails, two men and four boots",
    "needs": "a corner that they have not been round before",
}
G0 = 456.0
H = W.frame([0.21, 0.95, 0.23], [0.93, 0.02, -0.37])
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
R = 462.0
TURNS = 3.0
W2 = 58.0


def height(d):
    """it is all one hill, and it has got the whole world to be steep on"""
    return R + 92 * ((1 + d @ UP) / 2) ** 1.5


def way(t):
    """down, from the church to the sea"""
    r = 0.30 + 2.25 * t
    a = math.tau * TURNS * t + 0.30 * math.sin(math.tau * 5 * t)
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def road(t, y=0.0):
    d = way(t)
    p = d * height(d)
    q = way(t + 0.002)
    f = W.unit(q * height(q) - p)
    s = W.unit(np.cross(d, f))
    u = W.unit(np.cross(f, s))
    return p + s * y + u * 8, u, f, s


def sledge(w, t, y, k):
    p, u, f, s = road(t, y)
    a = 0.30 * math.sin(2.1 * k)                                  # it goes round corners sideways
    f, s = W.unit(f * math.cos(a) + s * math.sin(a)), W.unit(s * math.cos(a) - f * math.sin(a))
    w.part = "rail"
    for m in (-1, 1):
        for i in range(3):
            w.plate(p + s * m * 24 + f * (i - 1) * 41 + u * (7 + (5 if i == 2 else 0)), s, W.unit(f + u * (0.25 if i == 2 else 0)), (11, 8, 39), B)
    w.part = "basket"
    for i in range(5):
        x = -30 + 15 * i
        w.plate(p + f * x + u * 17, u, s, (13, 6, 56), W.BLUE)
        for m in (-1, 1):
            w.plate(p + f * x + s * m * 31 + u * 36, W.unit(s * m + u * -0.2), u, (13, 6, 33), W.BLUE if i % 2 else C)
    for i in range(4):
        w.plate(p - f * 39 + s * (i - 1.5) * 15 + u * 50, W.unit(f + u * 0.25), W.unit(u - f * 0.25), (13, 6, 62), C if i % 2 else W.BLUE)
    w.part = "cushion"
    w.plate(p - f * 12 + u * 27, u, s, (32, 12, 49), A)
    for m in (-1, 1):                                             # they paid for this
        w.part = "visitor"
        q = p + s * m * 13 - f * 14 + u * 34
        w.plate(q + u * 18, f, u, (21, 15, 33), (A, B, C)[(k + m) % 3])
        w.plate(q + u * 45, f, u, (14, 14, 15), W.BLUE)
        w.plate(q + f * 20 + u * 1, u, f, (17, 11, 34), (A, B, C)[(k + m) % 3])
        z = W.unit(u + s * m * (0.35 if k % 2 else 1.2))
        w.plate(q + s * m * 12 + u * 38 + z * 17, f, z, (8, 8, 34), (B, C, A)[(k + m) % 3])
    for m in (-1, 1):                                             # and these two do it for a living
        q = p - f * 62 + s * m * 21
        lean = W.unit(u * 1.0 - s * m * 0.05 - f * 0.45)
        w.part = "man"
        w.plate(q + lean * 54, W.unit(f + u * 0.4), lean, (26, 19, 41), W.BLUE)
        w.plate(q + lean * 86, f, lean, (15, 15, 16), B)
        w.part = "hat"
        w.plate(q + lean * 96, lean, f, (40, 5, 40), C)
        w.plate(q + lean * 102, lean, f, (21, 9, 21), C)
        for e in (0, 1):
            w.part = "man"
            w.plate(q + u * 21 + f * (12 * e + 3) + s * m * (17 * e), s, W.unit(u - f * (0.3 + 0.4 * e) - s * m * 0.5 * e), (12, 12, 37), W.BLUE)
            w.part = "boot"
            w.plate(q + u * 5 + f * (22 * e + 6) + s * m * 26 * e, u, f, (13, 10, 26), B)
        w.part = "man"
        w.plate(q + lean * 66 + f * 24, u, f, (9, 9, 42), W.BLUE)
    for i in range(3):                                            # the smell is the grease, and the boots
        for m in (-1, 1):
            w.part = "spark"
            w.plate(p - f * (96 + 27 * i) + s * m * (26 + 7 * i) + u * (7 + 5 * i), W.unit(u + f * 0.3), f, (10, 5, 19), A)


def street(w):
    n = 13
    for k in range(n):
        sledge(w, 0.035 + 0.93 * k / n + 0.008 * math.sin(3 * k), 13 * (-1) ** k, k)
    n = 190
    for i in range(n):
        t = (i + 0.5) / n
        p, u, f, s = road(t)
        L = np.linalg.norm(road(t + 0.5 / n)[0] - road(t - 0.5 / n)[0])
        for j in range(3):
            w.part = "street"
            w.plate(p + s * (j - 1) * W2 * 0.70 - u * 6, u, f, (W2 * 0.66, 9, L * 0.95), B if j != 1 else W.BLUE)
        for m in (-1, 1):
            if (i + 5 * m) % 13 == 0:
                continue
            w.part = "wall"
            w.plate(p + s * m * (W2 + 9) + u * 15, s, f, (38, 9, L * 0.92), W.BLUE if i % 4 else C)
        if i % 9 == 4:
            m = 1 if i % 2 else -1
            w.part = "aunt"
            person(w, p + s * m * (W2 + 34) + u * 4, u, W.unit(s * -m), (A, C, B)[i % 3], (C, B, A)[i // 9 % 3], ((2.9, 0.6), (2.6, 2.6))[i // 9 % 2], 0.62)
    for t in (0.30, 0.62):                                        # the cat
        p, u, f, s = road(t, 30)
        w.part = "cat"
        w.plate(p + u * 17, u, s, (13, 15, 34), C)
        w.plate(p + u * 34 - s * 21, u, s, (14, 14, 14), C)
        w.plate(p + u * 38 + s * 22, s, W.unit(u + s * 0.3), (5, 5, 40), C)
        for m in (-1, 1):
            w.plate(p + s * m * 12 + u * 4, s, u, (7, 7, 13), W.BLUE)


def church(w):
    top = UP * (height(UP) + 2)
    for h in range(6):
        for m in (-1, 1):
            c = top + S * m * 46
            for j in range(4):
                o = (F, S, -F, -S)[j]
                w.part = "church"
                w.plate(c + o * 25 + UP * (22 + 42 * h), o, UP, (42, 7, 40), W.BLUE if h % 3 else C)
    for m in (-1, 1):
        for j in range(4):
            o = (F, S, -F, -S)[j]
            w.part = "church"
            w.plate(top + S * m * 46 + o * 13 + UP * 283, W.unit(o + UP * 0.4), W.unit(UP - o * 0.4), (32, 6, 58), A)
    for i in range(3):
        w.part = "church"
        w.plate(top + UP * (22 + 42 * i) + F * 2, F, UP, (40, 8, 40), B if i else A)
        w.plate(top - F * 72 + UP * (22 + 42 * i), F, S, (40, 8, 86), W.BLUE)


def town(w):
    SEEN.clear()
    P = [way(i / 150) for i in range(151)]
    for k in range(420):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.965 or z < -0.80 or any(d @ p > math.cos(0.245) for p in P) or any(d @ q > math.cos(0.165) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, -UP)
        s = np.cross(d, f)
        c = d * (height(d) + 1)
        if n % 4 == 2:
            for j in range(8):
                g = 2.4 * j
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "tree"
                w.plate(c + d * (52 + 8 * j) + o * (28 - 2.5 * j), W.unit(o + d * 0.4), np.cross(d, o), (27, 8, 30), A)
            w.plate(c + d * 21, f, d, (13, 13, 40), B)
            continue
        for m in (-1, 1):
            w.part = "house"
            w.plate(c + f * m * 28 + d * 27, f, s, (52, 7, 62), W.BLUE)
            w.plate(c + s * m * 34 + d * 27, s, f, (52, 7, 48), W.BLUE)
            w.part = "roof"
            w.plate(c + f * m * 17 + d * 64, W.unit(d + f * m * 0.7), s, (41, 7, 78), C)
            w.part = "pane"
            w.plate(c + f * 35 + s * m * 16 + d * 31, f, d, (13, 5, 20), A if n % 2 else B)
    for i in range(5):                                            # ships, in the harbour at the bottom
        g = math.tau * i / 5
        d = W.unit(-UP + (F * math.cos(g) + S * math.sin(g)) * 0.33)
        f = turned(d, F * math.sin(g) - S * math.cos(g))
        s = np.cross(d, f)
        c = d * (R + 2)
        for j in range(4):
            for m in (-1, 1):
                w.part = "boat"
                w.plate(c + f * (j - 1.5) * 27 + s * m * (18 - 3 * abs(j - 1.5)) + d * 11, W.unit(s * m - d * 0.3), f, (24, 6, 25), C if i % 2 else W.BLUE)
        w.plate(c + d * 76, f, d, (7, 7, 118), W.BLUE)
        w.plate(c + d * 82 + f * 24, s, W.unit(d - f * 0.3), (43, 5, 86), B if i % 2 else C)

    def paint(d, i, h):
        if d @ UP < -0.84:
            return ("sea", A if (i + 2 * h) % 4 else W.BLUE, False, 0)
        near = max(d @ p for p in P) > math.cos(0.17)
        return ("garden", (A, W.BLUE, B, C)[(i // 2 + h) % 4], not near and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: height(d) - 6, 48, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    street(w)
    church(w)
    town(w)
    core(w)
    air.fill(w, "sledge", "steps", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="hat")
    land.first(w, "spark", "boot", "hat", "visitor", "cushion", "man", "rail", "basket", "cat", "aunt", "pane", "wall", "street", "church", "boat", "roof", "house", "tree", "garden", "sea", "core")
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
    "whole": look(F * 660 + S * 420 + UP * 860, UP * 260, 104, UP),
    "behind": look(road(0.30)[0] + road(0.30)[1] * 118, road(0.345)[0] + road(0.345)[1] * 40, 104, road(0.30)[1]),
    "ahead": look(road(0.478)[0] + road(0.478)[1] * 82, road(0.455)[0] + road(0.455)[1] * 48, 104, road(0.47)[1]),
    "corner": look(road(0.70)[0] * 1.38, road(0.75)[0], 104, road(0.70)[1]),
    "church": look(way(0.12) * 760, UP * 660, 104, UP),
    "far": look(F * -760 + S * 760 - UP * 120, F * -80, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Snowdome", "cytoplasm": ("Splashing", "clumps"), "sky": "Knowsthistune"}
FLORA = [
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Snowflake", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Time", 2), ("Walrus", "Mass", 2), ("MuskOx", "Space", 2), ("Stag", "Time", 2), ("Ram", "Charge", 3))]
HIVES = []

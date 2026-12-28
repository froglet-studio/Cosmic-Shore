"""It is a ship, until about halfway down the harbour.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "landsonwater"
SEED = 4131
NAME = "It Is a Boat Until You Pull the Stick"
DESCRIPTION = "A flying boat as big as a house coming up off the water, with two floors, a dining room with table cloths, and a long white line behind it."
ORIGIN = {
    "maker": "a place a long way off, with a harbour and no aerodrome",
    "today": "a very big aeroplane, with a very big boat underneath it",
    "needs": "another cup of tea, while there is still a table to put it on",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.92, 0.04, 0.39])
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
S = Z
R = 460.0
F = W.unit(X + UP * 0.10)                                         # nose up. She has just stopped being a boat
U = W.unit(np.cross(F, np.cross(UP, F)))
P = np.cross(U, F)
C0 = UP * 668
LEN = 700.0


def shape(x):
    """half width, keel and roof, x from -1 at the tail to 1 at the nose"""
    if x > 0:
        q = math.sqrt(max(0.0, 1 - x ** 4.5))
        return 74 * q, -84 * q ** 0.8, 80 * q ** 0.7
    t = -x
    lift = 118 * max(0.0, t - 0.25) ** 1.5
    return 74 * (1 - 0.86 * t ** 1.8), -84 * (1 - 0.45 * t) + lift + (14 if t > 0.12 else 0), 80 * (1 - 0.30 * t) + lift * 0.32


def skin(x, g):
    """g goes from -1 at the keel up the side to 1 at the roof"""
    h, lo, hi = shape(x)
    if g < 0:                                                     # the bottom half is a boat
        v = 1 + g
        return h * min(1.0, 1.35 * v ** 0.75), lo + (0 - lo) * v
    a = g * math.pi / 2
    return h * math.cos(a) ** 0.7, hi * math.sin(a)


def hull(w):
    n = 17
    G = (-1.0, -0.62, -0.28, 0.02, 0.20, 0.38, 0.62, 0.84, 1.0)
    for i in range(n):
        x0, x1 = -1 + 1.985 * i / n, -1 + 1.985 * (i + 1) / n
        for j in range(8):
            if j in (3, 5) and 3 < i < n - 1:                     # two floors of windows
                continue
            for m in (-1, 1):
                q = [C0 + F * x * LEN / 2 + P * m * skin(x, g)[0] + U * skin(x, g)[1] for x in (x0, x1) for g in (G[j], G[j + 1])]
                mid = sum(q) / 4
                v = W.unit(q[2] + q[3] - q[0] - q[1])
                t = (q[1] + q[3] - q[0] - q[2]) / 2
                nn = W.unit(np.cross(v, t))
                nn = nn if nn @ (mid - C0 - F * ((mid - C0) @ F)) > 0 else -nn
                w.part = "hull"
                w.plate(mid, nn, v, (np.linalg.norm(t) * 0.95, 8, np.linalg.norm(q[2] - q[0]) * 0.95), (C, C, C, B, W.BLUE, B, W.BLUE, W.BLUE)[j])
        if 3 < i < n - 1:
            for m in (-1, 1):
                for g in (0.11, 0.50):
                    h, y = skin(x0, g)
                    w.part = "post"
                    w.plate(C0 + F * x0 * LEN / 2 + P * m * h + U * y, P, U, (9, 7, 14 if g < 0.2 else 20), W.BLUE)


def inside(w):
    for i in range(9):
        x = -0.38 + 0.125 * i
        h = shape(x)[0]
        for y, col in ((-22, B), (27, W.BLUE)):
            w.part = "floor"
            w.plate(C0 + F * x * LEN / 2 + U * y, U, F, (h * 1.72, 6, 41), col)
        if i in (0, 8):
            continue
        for m in (-1, 1):                                         # soup, and it is all leaning the same way
            c = C0 + F * x * LEN / 2 + P * m * h * 0.52
            w.part = "table"
            w.plate(c - U * 0, U, F, (30, 5, 25), W.BLUE)
            w.plate(c + U * 4, U, F, (9, 4, 9), A)
            w.plate(c + U * 6 + F * 7, F, U, (4, 4, 9), C)
            for e in (-1, 1):
                w.part = "diner"
                person(w, c + F * e * 17 - U * 19 - P * m * 1, U, -F * e, (A, C)[(i + m) % 2], (B, W.BLUE, A)[i % 3], (1.4, 1.4), 0.33)
        w.part = "waiter"
        if i == 4:
            person(w, C0 + F * x * LEN / 2 - U * 18, U, F, W.BLUE, B, (2.2, 0.5), 0.40)
    for m in (-1, 1):
        w.part = "pilot"
        person(w, C0 + F * LEN * 0.40 + P * m * 17 + U * 30, U, F, B, C, (1.5, 1.5), 0.36)


def wings(w):
    root = C0 + F * 62 + U * 86
    for m in (-1, 1):
        for i in range(10):
            z = 22 + 49 * i
            ch = 142 - 9.2 * i
            for j in range(3):
                w.part = "wing"
                w.plate(root + P * m * z + U * (0.035 * z) + F * ((j - 1) * ch / 3 - 0.06 * z), W.unit(U - P * m * 0.035), P, (ch / 3 * 0.94, 17 - 4 * abs(j - 1) - 0.6 * i, 47), (W.BLUE if i % 2 else A) if i < 9 else C)
        for k, z in enumerate((128, 262)):                        # two on each side, and all of them loud
            c = root + P * m * z + U * (0.035 * z) + F * (92 - 0.10 * z)
            for i in range(3):
                for j in range(6):
                    g = math.tau * j / 6
                    o = P * math.cos(g) + U * math.sin(g)
                    w.part = "engine"
                    w.plate(c + F * (26 * i - 38) + o * (24 - 3 * abs(i - 1)), o, F, (23, 8, 25), B if i < 2 else C)
            for j in range(3):
                g = math.tau * j / 3 + k
                o = P * math.cos(g) + U * math.sin(g)
                w.part = "propeller"
                w.plate(c + F * 48 + o * 38, W.unit(F + np.cross(F, o) * 0.5), o, (13, 5, 56), A)
            for j in range(14):
                g = math.tau * j / 14
                o = P * math.cos(g) + U * math.sin(g)
                w.plate(c + F * 48 + o * 74, o, np.cross(F, o), (5, 5, 27), W.BLUE)
        c = root + P * m * 372 + F * -14 - U * 78                 # a little boat for each end, in case
        for i in range(4):
            for e in (-1, 1):
                w.part = "float"
                w.plate(c + F * (i - 1.5) * 28 + P * e * (13 - 3 * abs(i - 1.5)), P, F, (24, 7, 27), C)
        for e in (-1, 1):
            w.plate(c + U * 45 + F * e * 16, F, W.unit(U * 3 + F * e), (7, 7, 62), W.BLUE)
    t = C0 - F * LEN * 0.46 + U * 44
    for i in range(5):
        w.part = "tail"
        w.plate(t + U * (30 + 35 * i) - F * 11 * i, P, U, (98 - 11 * i, 9, 33), B if i % 2 == 0 else C)
    for m in (-1, 1):
        for i in range(4):
            w.part = "tail"
            w.plate(t + U * 34 + P * m * (26 + 39 * i) - F * 6 * i, U, P, (66 - 7 * i, 8, 37), W.BLUE if i % 2 else A)


def spray(w):
    for i in range(20):                                           # that is the part that is still a boat
        t = i / 19
        for m in (-1, 1):
            d = W.unit(UP + X * (0.16 - 0.95 * t) + S * m * (0.05 + 0.26 * t))
            for h in range(3 if t < 0.65 else 1):
                w.part = "spray"
                w.plate(d * (R + 16 + 33 * h * (1 - 0.6 * t)) + S * m * 17 * h, W.unit(S * m + d * (0.4 + 0.3 * h)), turned(d, X), (32 - 6 * h, 9, 40), W.BLUE if (i + h) % 3 else A)
    for i in range(16):
        d = W.unit(UP + X * (0.02 - 0.09 * i))
        w.part = "spray"
        w.plate(d * (R + 7), d, turned(d, X), (30 + 2 * i, 9, 36), W.BLUE)
    for i in range(18):                                           # and it drips
        p = C0 + F * (120 - 26 * i) - U * (108 + 13 * (i % 4)) + P * 22 * math.sin(2.4 * i)
        if np.linalg.norm(p) < R + 20:
            continue
        w.part = "drip"
        w.plate(p, F, UP, (7, 7, 17), A)


def sea(d):
    return d @ X > -0.86 and abs(d @ S) < 0.62 and d @ UP > -0.62


def harbour(w):
    for k in range(12):
        g = 0.8 * k
        d = W.unit(UP * (0.45 + 0.4 * math.sin(3 * k)) + X * math.cos(g) * 1.1 + S * math.sin(g) * 0.55)
        if not sea(d) or (d @ UP > 0.6 and abs(d @ S) < 0.34):
            continue
        f = turned(d, X)
        s = np.cross(d, f)
        c = d * (R + 1)
        for i in range(4):
            x = 18 - 3.3 * (i - 1.5) ** 2
            for m in (-1, 1):
                w.part = "boat"
                w.plate(c + f * (i - 1.5) * 27 + s * m * x + d * 12, W.unit(s * m - d * 0.3), f, (23, 6, 26), C if k % 2 else B)
        w.plate(c + d * 74, f, d, (7, 7, 116), W.BLUE)
        for h in range(3):
            w.plate(c + d * (46 + 33 * h) + f * (27 - 9 * h), s, f, (31, 5, 50 - 14 * h), W.BLUE if k % 2 else A)
    for m in (-1, 1):                                             # everybody has come down to wave at Aunt Margaret
        for i in range(9):
            d = W.unit(UP * 0.80 + S * m * (0.60 - 0.035 * i) + X * 0.42)
            f = turned(d, S * m)
            s = np.cross(d, f)
            w.part = "jetty"
            w.plate(d * (R + 26), d, f, (66, 8, 19), B if i % 2 else W.BLUE)
            for e in (-1, 1):
                w.plate(d * (R + 8) + s * e * 26, f, d, (9, 9, 29), B)
            if i % 2:
                for e in (-1, 1):
                    w.part = "waving"
                    person(w, d * (R + 31) + s * e * 17, d, turned(d, UP), (A, B, C)[(i + e) % 3], (C, A, B)[i % 3], (2.8, 0.5), 0.58)
    SEEN.clear()
    for k in range(120):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = S * z + (X * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        if sea(d) or any(d @ e > math.cos(0.19) for e in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, -S * np.sign(d @ S))
        s = np.cross(d, f)
        c = d * (R + 8)
        if n % 3:
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 27 + d * 24, f, s, (45, 7, 72), W.BLUE)
                w.plate(c + s * m * 39 + d * 24, s, f, (45, 7, 46), W.BLUE)
                w.part = "roof"
                w.plate(c + f * m * 17 + d * 59, W.unit(d + f * m * 0.8), s, (43, 7, 86), (C, B, A)[n % 3 + n % 2 - 1])
        else:
            for h in range(4):
                w.part = "palm"
                w.plate(c + d * (22 + 39 * h) + s * 3 * h * h, f, W.unit(d + s * 0.12 * h), (13 - 1.5 * h, 13 - 1.5 * h, 38), B)
            for j in range(6):
                g = math.tau * j / 6
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + d * 172 + s * 34 + o * 31, W.unit(d + o * 0.45), W.unit(o - d * 0.45), (15, 5, 54), A)

    def paint(d, i, h):
        if sea(d):
            return ("sea", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        return ("land", (B, W.BLUE, C, W.BLUE)[(i // 2 + h // 2) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6 if sea(d) else R + 5, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hull(w)
    inside(w)
    wings(w)
    spray(w)
    harbour(w)
    core(w)
    air.fill(w, "gulls", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "diner", "waiter", "pilot", "table", "propeller", "engine", "float", "tail", "wing", "hull", "post", "floor", "drip", "waving", "jetty", "boat", "spray", "house", "roof", "palm", "sea", "land", "core")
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
    "whole": look(X * 640 + UP * 900 + S * 620, UP * 620, 104, UP),
    "nose": look(C0 + F * 640 + U * 40 + P * 190, C0 + F * 100, 104, UP),
    "dinner": look(C0 - F * 128 + U * 16, C0 + F * 120 - U * 2, 104, U),
    "wing": look(C0 + P * 430 + U * 200 - F * 160, C0 + F * 60 + U * 40, 104, UP),
    "behind": look(C0 - F * 640 - U * 90 + P * 60, C0 + F * 100, 104, UP),
    "far": look(S * -1000 + UP * 640 - X * 200, UP * 540, 104, UP),
}
PARTS = {"nucleus": "Pod", "membrane": "Captainsbeard", "cytoplasm": ("Seafront", "layers"), "sky": "Everythingup"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Octopus", "Space", 4), ("Uca", "Mass", 4), ("Guitarfish", "Charge", 4), ("Enhydra", "Time", 4), ("Heterocentrotus", "Space", 4))]
HIVES = []

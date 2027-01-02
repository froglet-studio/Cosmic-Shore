"""One blade of a windmill, as long as a street, going through a village on a lorry, at a corner.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "measuredit"
SEED = 4048
NAME = "Somebody Said They Had Measured It"
DESCRIPTION = "It has got round the church, and it has not got round the pub. There is a man right at the back who steers the back. The thin end has gone in at a bedroom window and out at the other one, and nobody has told the front."
ORIGIN = {
    "maker": "a hill with a good wind on it, thirty miles away",
    "today": "a corner, built for a cow",
    "needs": "somebody to go back and tell them",
}
G0 = 456.0
H = W.frame([0.10, 0.96, 0.26], [0.96, -0.06, -0.28])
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


UP = Y                                                            # it is going along S1, up to a point
S1, S2 = X, Z
R = 468.0


def at(t, y=0.0, r=1.0):
    d = W.unit((UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y))
    return d * r


def way(t, y=0.0):
    d = at(t, y)
    return turned(d, at(t + 0.02, y) - d)


T0, T1 = -1.32, 0.86                                              # the thin end, and the fat end


def spine(t):
    x = (t - T0) / (T1 - T0)
    return at(t, 0.0, R + 104 + 44 * (1 - x) ** 2)


def blade(w):
    """Sixty-two metres. It says so on the side."""
    n = 30
    for i in range(n):
        t0, t1 = T0 + (T1 - T0) * i / n, T0 + (T1 - T0) * (i + 1) / n
        x = (i + 0.5) / n
        p, q = spine(t0), spine(t1)
        v = W.unit(q - p)
        d = W.unit(p + q)
        s = np.cross(d, v)
        L = np.linalg.norm(q - p) * 0.97
        root = max(0.0, (x - 0.80) / 0.20)
        chord = (34 + 108 * min(1.0, x / 0.74)) * (1 - root) + 84 * root
        thick = (9 + 40 * x) * (1 - root) + 84 * root
        a = 0.62 * (1 - x) ** 1.3
        e, u = s * math.cos(a) + d * math.sin(a), d * math.cos(a) - s * math.sin(a)
        c = (p + q) / 2
        tip = i < 3 or i in (6, 7)
        hue = C if tip else W.BLUE
        w.part = "blade"
        if root > 0.55:
            m = 10
            for j in range(m):
                b = math.tau * j / m
                o = e * math.cos(b) + u * math.sin(b)
                w.plate(c + o * 40, o, v, (math.tau * 40 / m * 0.94, 8, L), A if i == n - 1 else W.BLUE)
            continue
        m = 5                                                     # one side round and one side nearly flat
        prof = [(-0.46, 0.10), (-0.24, 0.46), (0.02, 0.42), (0.27, 0.26), (0.5, 0.0)]
        for z in (-1, 1):
            for (x0, h0), (x1, h1) in zip(prof, prof[1:]):
                g, h = e * x0 * chord + u * z * h0 * thick * (1 if z > 0 else 0.55), e * x1 * chord + u * z * h1 * thick * (1 if z > 0 else 0.55)
                k = W.unit(h - g)
                w.plate(c + (g + h) / 2 + u * z * 2, W.unit(np.cross(v, k)), v, (np.linalg.norm(h - g) * 0.95, 5, L), hue if z > 0 or tip else A)


def wheels(w, t, y, hue, cab):
    d, f = at(t, y), way(t, y)
    s = np.cross(d, f)
    c = d * R
    w.part = "lorry"
    w.plate(c + d * 34, d, f, (66, 12, 150), hue)
    for x in (-52, -20, 20, 52):
        for m in (-1, 1):
            for j in range(3):
                b = math.pi * j / 3
                w.plate(c + f * x + s * m * 36 + d * 16, W.unit(f * math.cos(b) + d * math.sin(b)), W.unit(d * math.cos(b) - f * math.sin(b)), (14 if j == 0 else 9, 26, 26) if j == 0 else (5, 30, 8), W.BLUE)
    for m in (-1, 1):                                             # a cradle
        w.plate(c + s * m * 46 + d * 66, W.unit(s * m - d * 0.4), f, (54, 10, 60), hue)
    if cab:
        for m in (-1, 1):
            w.plate(c + f * 130 + s * m * 36 + d * 62, s, f, (88, 8, 74), hue)
            w.plate(c + f * (130 + m * 40) + d * 46, f, s, (56, 8, 68), hue)
        w.plate(c + f * 172 + d * 90, f, s, (30, 6, 66), A)
        w.plate(c + f * 130 + d * 110, d, f, (76, 8, 84), C if hue != C else A)
        w.plate(c + f * 130 + d * 34, d, f, (64, 12, 90), W.BLUE)


def house(w, t, y, face, hue, K, through=False):
    d = at(t, y)
    f = turned(d, face)
    s = np.cross(d, f)
    c = d * (R - 2)
    a, b = 62 * K, 48 * K
    for h in range(3 if K > 1.05 else 2):
        z = 27 + 52 * h
        for m in (-1, 1):
            for x in (-1, 1):
                w.part = "house"
                if through and h == 2:
                    continue
                w.plate(c + f * m * b + s * x * a * 0.5 + d * z, f, s, (50, 8, a * 0.93), hue)
                w.plate(c + s * m * a + f * x * b * 0.5 + d * z, s, f, (50, 8, b * 0.93), hue if h % 2 == 0 else W.BLUE)
            w.part = "window"
            if not (through and h == 2):
                w.plate(c + f * m * (b + 6) + s * a * 0.45 * m + d * (z + 4), f, d, (26, 5, 30), C if hue != C else A)
    H = 52 * (3 if K > 1.05 else 2)
    w.part = "roof"
    for m in (-1, 1):
        for x in (-1, 1):
            w.plate(c + f * m * b * 0.52 + s * x * a * 0.52 + d * (H + 36 * K), W.unit(d + f * m * 0.85), s, (b * 1.42, 8, a * 1.02), B if hue != B else C)
    w.plate(c + s * a * 0.6 + d * (H + 78 * K), s, d, (20, 20, 46), hue)


def village(w):
    k = 0
    for i in range(13):                                           # both sides of the road
        t = -2.75 + 0.375 * i
        for z in (-1, 1):
            if t > 1.0 and z > 0 and t < 1.7:
                continue
            k += 1
            pub = abs(t + 1.25) < 0.01 and z > 0
            hue = (A, B, C, W.BLUE, B)[(i * 2 + (z > 0)) % 5]
            house(w, t, z * 0.32, S2 * -z, hue, 0.95 + 0.1 * (k % 2))
    d = at(-1.02, 0.0)                                            # the pub
    house(w, 1.36, 0.0, -way(1.36), C, 1.15)
    for q, (t, y) in enumerate(((0.95, 0.72), (0.95, 1.06), (1.35, 0.72), (1.35, 1.06), (0.2, 0.78), (-0.5, 0.80), (-1.2, 0.78), (0.0, -0.82), (-0.8, -0.80), (0.8, -0.80), (2.6, 0.8), (3.0, -0.8))):
        if q % 4 == 3:
            continue
        house(w, t, y, S1, (B, A, W.BLUE, C)[q % 4], 0.9)
    d = at(-0.16, -0.62)                                          # the church. It got round the church
    f = turned(d, S2)
    s = np.cross(d, f)
    c = d * (R - 2)
    for h in range(6):
        for m in (-1, 1):
            w.part = "church"
            w.plate(c + f * m * 34 + d * (27 + 52 * h), f, s, (50, 9, 58), W.BLUE if h % 2 else A)
            w.plate(c + s * m * 34 + d * (27 + 52 * h), s, f, (50, 9, 58), W.BLUE if h % 2 else A)
    for m in range(4):
        b = math.pi / 2 * m
        o = f * math.cos(b) + s * math.sin(b)
        w.plate(c + o * 17 + d * 384, W.unit(o + d * 0.3), d, (30, 8, 134), C)


def bedroom(w):
    """Good morning."""
    t = T0 + 0.05
    d, f = at(t), way(t)
    s = np.cross(d, f)
    c = d * (R - 2)
    for h in range(4):
        for m in (-1, 1):
            w.part = "house"
            if h == 2:
                for y in (-1, 1):                                 # in here, and out there
                    w.plate(c + f * m * 52 + s * y * 58 + d * (28 + 54 * h), f, d, (28, 8, 50), B)
            else:
                w.plate(c + f * m * 52 + d * (28 + 54 * h), f, s, (51, 8, 140), B)
            w.plate(c + s * m * 74 + d * (28 + 54 * h), s, f, (51, 8, 94), B if h % 2 else W.BLUE)
            w.part = "roof"
            if h == 3:
                w.plate(c + f * m * 32 + d * 256, W.unit(d + f * m * 0.9), s, (84, 8, 160), C)
    w.part = "person"
    person(w, c + s * 62 + f * 84 + d * 112, d, f, A, C, (2.7, 2.7), 0.72)


def folk(w):
    d, f = at(-0.98, 0.10), way(-0.98)
    w.part = "person"
    for t, y, z, hat, arms in ((T1 + 0.42, 0.08, -1, C, (2.7, 2.7)), (T1 + 0.36, -0.12, -1, A, (1.6, 1.6)), (-0.72, 0.13, 1, C, (2.7, 0.8)), (-0.95, -0.13, 1, A, (2.4, 2.4)), (-1.58, 0.05, 1, C, (0.9, 0.9)), (0.25, 0.17, -1, A, (1.9, 0.5)), (-0.2, 0.17, -1, B, (2.0, 2.0))):
        d = at(t, y)
        person(w, d * (R + 1), d, way(t, y) * z, (B, A)[z > 0], hat, arms, 1.0)
    for k in range(9):                                            # and everybody else, waiting
        t = -1.72 - 0.17 * k
        d, f = at(t, -0.055), way(t)
        s = np.cross(d, f)
        c = d * R
        hue = (C, A, B)[k % 3]
        w.part = "car"
        w.plate(c + d * 20, d, f, (38, 20, 66), hue)
        w.plate(c + d * 38 - f * 4, d, f, (33, 15, 36), W.BLUE)
        for m in (-1, 1):
            for x in (-20, 20):
                w.plate(c + d * 8 + f * x + s * m * 21, s, f, (14, 7, 14), W.BLUE)


def country(w):
    def paint(d, i, h):
        t, y = math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))
        if abs(y) < 0.13 and not 1.1 < t < 1.6:
            return ("road", W.BLUE, False, 0)
        if 1.03 < t < 1.24 and y > 0:                             # that is the corner
            return ("road", W.BLUE, False, 0)
        return ("green", (B, A, W.BLUE)[(i + h) % 3], abs(y) > 0.95 and (i + h) % 2 == 0 or (i * 3 + h) % 7 == 0 and abs(y) > 0.5, 0)
    ground(w, lambda d: R - 6, 40, paint)
    for i in range(16):
        t = -2.9 + 0.24 * i
        if t < 1.0:
            w.part = "line"
            w.plate(at(t, 0.0, R + 2), at(t), way(t), (7, 5, 46), C)


def job(w):
    wheels(w, T1 - 0.02, 0.0, B, True)
    wheels(w, -0.62, 0.0, C, False)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    folk(w)
    blade(w)
    bedroom(w)
    job(w)
    village(w)
    country(w)
    core(w)
    air.fill(w, "windmill", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "person", "car", "blade", "lorry", "window", "roof", "church", "house", "line", "road", "green", "core")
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
    "whole": look(S2 * -760 + UP * 900 + S1 * 120, UP * 380, 104, UP),
    "bedroom": look(at(T0 + 0.42, 0.26, 790), at(T0 + 0.02, 0.0, 610), 104, at(-1.1)),
    "under": look(at(0.42, 0.0, 512), at(-0.5, 0.0, 540), 104, at(0.0)),
    "front": look(at(1.75, 0.18, 640), at(0.9, 0.0, 550), 104, at(1.3)),
    "along": look(at(1.06, 0.03, 730), at(0.0, 0.0, 575), 104, at(0.6)),
    "far": look(S2 * 800 + UP * 820 - S1 * 380, UP * 340, 104, UP),
}
PARTS = {"nucleus": "Books", "membrane": "Casements", "cytoplasm": ("Seabreeze", "streams"), "sky": "Windmills"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colugo", "Charge", 4), ("Nyctosaurus", "Time", 4), ("Tapejara", "Space", 2), ("Snakefly", "Mass", 4), ("Microraptor", "Space", 4))]
HIVES = []

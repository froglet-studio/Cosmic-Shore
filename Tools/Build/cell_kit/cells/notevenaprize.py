"""Ten horses racing three times round a town square covered in earth, with mattresses on the corners and no saddles.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notevenaprize"
SEED = 4299
NAME = "It Counts Even If He Falls Off"
DESCRIPTION = "Once in the summer they put earth down over the paving stones of the square and hang mattresses on the corner, and ten horses go round it three times for the ten streets of the town. It is over in ninety seconds. They talk about it for the rest of the year. There are no saddles, and a horse that comes in first with nobody on it has won just the same. The whole town stands in the middle and turns round as they go by. Fly round with the horses past the mattresses, low over the flags of the ten streets, and up the thin tower"
ORIGIN = {
    "maker": "ten streets that do not speak to each other in July",
    "today": "earth, mattresses, and ten horses",
    "needs": "ninety seconds",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def horse(w, c, d, f, k, hue, trim, n, coat=None):
    # going as fast as it can
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "horse"
    for i in range(3):
        w.plate(at(-30 + 27 * i, 0, 60 + (2, 0, 3)[i]), d, f, ((24, 22, 25)[i] * k, (27, 25, 29)[i] * k, 26 * k), hue)
    w.plate(at(50, 0, 80), W.unit(f - d * 0.8), W.unit(d + f * 0.8), (16 * k, 19 * k, 40 * k), hue)
    w.plate(at(73, 0, 95), W.unit(d + f * 0.35), W.unit(f - d * 0.35), (14 * k, 15 * k, 34 * k), hue)
    w.part = "mane"
    w.plate(at(39, 0, 95), W.unit(d - f * 0.9), W.unit(d + f * 0.9), (6 * k, 10 * k, 38 * k), trim)
    w.plate(at(-58, 0, 63), W.unit(d + f * 0.4), W.unit(-f + d * 0.1), (8 * k, 8 * k, 36 * k), trim)
    w.part = "horse"
    a = (0.9, 0.5, -0.7, -1.0) if n % 2 else (-0.8, 1.0, 0.7, -0.5)
    for i, (x, z) in enumerate(((24, 8), (24, -8), (-32, 8), (-32, -8))):
        v = W.unit(-d * math.cos(a[i]) + f * math.sin(a[i]))
        p = at(x, z, 48)
        w.plate(p + v * 13 * k, np.cross(v, s), v, (9 * k, 10 * k, 25 * k), hue)
        g = W.unit(v - f * (0.9 if i < 2 else 0.2) * (1 if a[i] > 0 else 0.5))
        w.plate(p + (v * 26 + g * 12) * k, np.cross(g, s), g, (7 * k, 8 * k, 24 * k), trim)
    if coat is not None:                                          # it is wearing a tent
        w.part = "coat"
        for m in (-1, 1):
            for i in range(3):
                w.plate(at(-31 + 29 * i, m * 18, 49), W.unit(s * m + d * 0.15), f, (43 * k, 6 * k, 27.5 * k), coat if i % 2 == 0 else trim)


IN, OUT = 0.62, 0.90


def ang(d):
    return math.acos(max(-1.0, min(1.0, d @ UP)))


def rise(d):
    q = ang(d)
    return R + 5 + 16 * smooth(OUT, OUT + 0.05, q) + 14 * smooth(1.3, 2.0, q) * (1 + math.sin(5 * math.atan2(d @ S, d @ F)))


def folk(w, c, d, f, k, a, b):
    w.part = "crowd"
    w.plate(c + d * 34 * k, d, f, (22 * k, 62 * k, 24 * k), a)
    w.plate(c + d * 78 * k, d, f, (19 * k, 19 * k, 19 * k), b)


def flag(w, p, u, v, k, i):
    # every street has got its own
    n = np.cross(u, v)
    a, b = ((B, C), (A, W.BLUE), (C, A), (W.BLUE, B), (B, A), (C, W.BLUE), (A, B), (W.BLUE, C), (B, W.BLUE), (A, C))[i % 10]
    w.part = "flag"
    for y in range(2):
        for x in range(2):
            w.plate(p + (v * (22 * x - 11) + u * (22 * y - 11)) * k, n, v, (21 * k, 5, 21 * k), a if (x + y) % 2 else b)


def race(w):
    AT = [0.0, 0.17, 0.27, 0.46, 0.57, 0.78, 0.99, 1.10, 1.42, 2.05]
    for i, a in enumerate(AT):
        a = -a + 0.5
        q = 0.70 + 0.052 * (i * 2 % 4)
        d = spot(a, q)
        f = turned(d, spot(a + 0.1, q) - d)
        s = np.cross(d, f)
        inn = turned(d, UP)
        u = W.unit(d + inn * 0.28)
        c = d * (rise(d) + 6 + 10 * (i % 2))
        k = 1.7 if i == 0 else 1.15
        horse(w, c, u, turned(u, f), k, (C, W.BLUE, B)[i % 3], (B, C, A)[i % 3], i)
        if i == 2:                                                # that one still counts
            e = spot(a - 0.12, q + 0.10)
            g = turned(e, f)
            person(w, e * (rise(e) + 14), W.unit(g + e * 0.2), e, B, A, (2.6, 1.9), 0.9)
            continue
        g = turned(u, f)
        person(w, c + (u * 66 + g * 2) * k, W.unit(u + g * 0.45), g, (A, B, C)[i % 3], (W.BLUE, A)[i % 2], (1.7, 2.5), 0.62 * k)
    for j in range(26):
        a = 0.35 - 2.3 * j / 26
        d = spot(a, 0.68 + 0.17 * ((j * 0.618) % 1))
        w.part = "dust"
        w.plate(d * (rise(d) + 14 + 9 * (j % 3)), W.unit(d + S * math.sin(j)), turned(d, F + S * math.sin(2 * j)), (17, 13, 19), C)


def square(w):
    n = 0
    for r in range(8):                                            # the whole town, turning round
        q = 0.10 + 0.061 * r
        m = max(5, round(math.tau * math.sin(q) * R / 35))
        for i in range(m):
            a = math.tau * (i + 0.5 * (r % 2)) / m
            if (i * 7 + r) % 9 == 0:
                continue
            d = spot(a, q)
            n += 1
            block = int(a / math.tau * 10)
            folk(w, d * (rise(d) + 3), d, turned(d, spot(a, q + 0.1) - d), 0.72, (A, B, W.BLUE, C, A, W.BLUE, B, A, C, W.BLUE)[block], (W.BLUE, C, A, B, C)[(i + r) % 5 if i % 4 == 0 else block % 5])
            if n % 23 == 0:
                w.part = "pole"
                c = d * (rise(d) + 3)
                f = turned(d, S)
                stick(w, c + d * 30 + f * 14, c + d * 150 + f * 14, 6, 6, C)
                flag(w, c + d * 134 + f * 40, d, f, 1.05, block)
    for i in range(40):
        a = math.tau * i / 40
        d = spot(a, 0.592)
        w.part = "rail"
        w.plate(d * (rise(d) + 22), turned(d, UP), np.cross(d, turned(d, UP)), (34, 7, 40), W.BLUE)


def round_(w):
    for i in range(16):                                           # the corner that everybody is waiting for
        a = -1.15 + 0.065 * (i % 8)
        d = spot(a, 0.915)
        f = turned(d, UP)
        h = i // 8
        w.part = "mattress"
        w.plate(d * (rise(d) + 34 + 62 * h) + f * 4, f, np.cross(d, f), (58, 22, 29), W.BLUE if (i + h) % 2 else A)
    n = 26
    for i in range(n):
        a = math.tau * i / n
        d = spot(a, 1.06)
        f = turned(d, UP)
        street = i % 13 in (3, 9)
        if street:
            continue
        home(w, d, f, (B, W.BLUE)[i % 2], C, 1.12, 3 if i % 3 else 2, A)
        s = np.cross(d, f)
        flag(w, d * (rise(d) + 82) + f * 52, d, s, 1.25, i)
        for g in (-1, 1):
            e = W.unit(d + s * g * 0.055 - f * -0.10)
            folk(w, e * (rise(e) + 3), e, turned(e, UP), 0.9, (C, A, B)[(i + g) % 3], (B, W.BLUE)[i % 2])
    d = spot(0.72 + math.tau * 0.0, 1.07)
    d = spot(math.tau * 3 / 26, 1.03)                             # up the thin tower
    f = turned(d, UP)
    c = d * (rise(d) - 4)
    w.part = "tower"
    for h in range(9):
        hoop(w, c + d * (22 + 40 * h), d, f, 25, 6, 39, 10, (C,) if h % 3 != 1 else (B,))
    hoop(w, c + d * 392, d, f, 36, 8, 34, 9, (W.BLUE, C))
    hoop(w, c + d * 428, d, f, 20, 6, 32, 9, (W.BLUE,))
    w.part = "pole"
    stick(w, c + d * 446, c + d * 500, 6, 6, C)


def town(w):
    made = []
    k = 0
    for i in range(330):
        d = spot(2.399963 * i, math.acos(0.18 - 1.16 * (i + 0.5) / 330))
        a = math.atan2(d @ S, d @ F)
        if any(d @ e > 0.955 for e in made) or min(abs(math.atan2(math.sin(a - math.tau * j / 10), math.cos(a - math.tau * j / 10))) for j in range(10)) * math.sin(ang(d)) < 0.10:
            continue
        made.append(d)
        k += 1
        home(w, d, turned(d, F * math.sin(k) + S * math.cos(k)), (W.BLUE, B, W.BLUE)[k % 3], C, 0.95, 1 + k % 2, A)
    for j in range(10):
        for x in range(5):
            d = spot(math.tau * j / 10, 1.36 + 0.27 * x)
            f = turned(d, spot(math.tau * j / 10 + 0.1, 1.36 + 0.27 * x) - d)
            c = d * (rise(d) + 3)
            w.part = "pole"
            stick(w, c, c + d * 150, 8, 8, C)
            flag(w, c + d * 122 + f * 42, d, f, 1.35, j)


def ground_(w):
    def paint(d, i, h):
        q = ang(d)
        if q < IN - 0.02:
            return ("stone", W.BLUE if (i + h) % 3 else B, False, 0)
        if q < OUT:
            return ("earth", C, False, 0)
        a = math.atan2(d @ S, d @ F)
        if q < 1.2 or min(abs(math.atan2(math.sin(a - math.tau * j / 10), math.cos(a - math.tau * j / 10))) for j in range(10)) * math.sin(q) < 0.09:
            return ("stone", W.BLUE, False, 0)
        return ("garden", A, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    race(w)
    square(w)
    round_(w)
    town(w)
    ground_(w)
    core(w)
    air.fill(w, "trumpet", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="crown")
    land.first(w, "hat", "head", "arm", "man", "horse", "mane", "coat", "flag", "pole", "rail", "mattress", "dust", "tower", "crowd", "window", "house", "roof", "stone", "earth", "garden", "core")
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
    "whole": look(F * 560 + S * 420 + UP * 1040, UP * 470, 104, UP),
    "race": look(spot(0.95, 0.70) * (R + 150), spot(0.25, 0.74) * (R + 60), 104, UP),
    "corner": look(spot(-0.55, 0.62) * (R + 190), spot(-1.05, 0.90) * (R + 60), 104, UP),
    "crowd": look(spot(2.6, 0.30) * (R + 160), spot(0.3, 0.80) * (R + 60), 104, UP),
    "tower": look(spot(0.72, 0.86) * (R + 560), spot(-0.6, 0.55) * (R + 30), 104, UP),
    "far": look(-F * 860 - S * 420 + UP * 620, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Horses", "membrane": "Trojanhorse", "cytoplasm": ("Farriery", "streams"), "sky": "Domes"}
FLORA = [
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Mass", 4), ("Badger", "Space", 4), ("Oryx", "Charge", 2), ("Litocranius", "Time", 4), ("Corgi", "Time", 4))]
HIVES = []

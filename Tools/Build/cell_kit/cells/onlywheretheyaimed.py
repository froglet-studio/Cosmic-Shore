"""One thin stripe of white snow down a green mountain, made by a row of cannons, with everybody in the country on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlywheretheyaimed"
SEED = 4298
NAME = "It Is Only White Where They Aimed It"
DESCRIPTION = "It has not snowed since last year, and the cows are still out. So they have a lake at the top, a pipe, and forty cannons that roar all night, and in the morning there is one white stripe down the green mountain, as wide as a road, and four thousand people are on it with their arms out. If you turn too late you are in the grass with a cow looking at you. Fly up over the cows beside the lift, along the row of cannons through the spray, and then down the middle of the white as fast as you can"
ORIGIN = {
    "maker": "a hotel that had already sold the tickets",
    "today": "a lake, a pipe, and forty loud cannons",
    "needs": "one cold night",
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


DOWN = 2.05


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    return R + 5 + 235 * math.exp(-((q / 0.80) ** 2.4)) + 12 * math.sin(5 * a) * smooth(0.3, 0.8, q) * smooth(2.2, 1.4, q)


def course(k):
    return spot(0.42 * math.sin(4.6 * k + 0.4) * smooth(0, 0.2, k) * (1 - 0.35 * k), 0.17 + (DOWN - 0.17) * k)


LINE = [course(i / 120) for i in range(121)]


def near(d):
    best, k = -2.0, 0
    for i in range(0, 121, 2):
        v = float(d @ LINE[i])
        if v > best:
            best, k = v, i
    return best, k / 120


def beside(k, off, h=0.0):
    d = course(k)
    f = turned(d, course(min(1, k + 0.01)) - course(max(0, k - 0.01)))
    e = W.unit(d + np.cross(d, f) * off)
    return e * (rise(e) + h), W.unit(e), turned(e, f)


def cannons(w):
    for i in range(20):
        k = 0.05 + 0.90 * i / 19
        p, d, f = beside(k, 0.185, 0)
        s = np.cross(d, f)
        v = W.unit(-s + d * 0.75 + f * 0.25)
        t = np.cross(v, f)
        big = i == 5
        z = 1.5 if big else 0.95
        c = p + d * 62 * z
        w.part = "cannon"
        for j in range(3):
            hoop(w, c + v * (24 * j - 24) * z, v, f, (21 - 2 * j) * z, 8, 23 * z, 7 * z, (C,) if j != 1 else (W.BLUE,))
        for g in range(3):
            a = math.pi * g / 3
            w.plate(c - v * 20 * z, v, f * math.cos(a) + t * math.sin(a), (7 * z, 6, 34 * z), B)
        for g in range(3):
            a = math.tau * g / 3
            stick(w, c - d * 20 * z, p + (f * math.cos(a) + s * math.sin(a)) * 32 * z, 8 * z, 8 * z, C)
        w.part = "spray"
        for j in range(15):
            x = 58 + 11 * j
            r = 5 + 0.26 * x
            a = 2.4 * j + i
            w.plate(c + (v * x + (f * math.cos(a) + t * math.sin(a)) * r * 0.9 - d * 0.0016 * x * x) * z, W.unit(v + f * math.sin(3 * j)), t, (8 + 0.05 * x, 7, 13 + 0.05 * x), W.BLUE)
    for i in range(44):
        a, _, _ = beside(0.02 + 0.95 * i / 44, 0.255, 9)
        b, _, _ = beside(0.02 + 0.95 * (i + 1) / 44, 0.255, 9)
        w.part = "pipe"
        w.plate((a + b) / 2, W.unit(a), W.unit(b - a), (12, 12, float(np.linalg.norm(b - a)) * 0.93), B)


def skier(w, p, d, f, hue, hat, n, k=0.85):
    s = np.cross(d, f)
    person(w, p + d * 5, W.unit(d + f * 0.28 + s * 0.15 * math.sin(n)), f, hue, hat, (1.6, 1.3) if n % 3 else (2.4, 1.9), k)
    w.part = "ski"
    for g in (-1, 1):
        w.plate(p + s * g * 11 * k + d * 4, d, W.unit(f + s * 0.14 * g * (n % 2)), (8 * k, 5 * k, 88 * k), hue)


def everybody(w):
    for i in range(82):
        k = 0.05 + 0.90 * ((i * 0.618034) % 1.0)
        off = 0.115 * math.sin(2.4 * i)
        p, d, f = beside(k, off, 6)
        s = np.cross(d, f)
        skier(w, p, d, W.unit(f + s * 0.8 * math.sin(1.3 * i)), (C, A, B)[i % 3], (B, C, W.BLUE)[i % 3], i, 0.85 if i % 4 else 0.55)
    for k in (0.24, 0.47, 0.71):                                  # too late
        p, d, f = beside(k, -0.225, 6)
        s = np.cross(d, f)
        skier(w, p, d, -s, C, B, 1)
        cow(w, p - s * 92 + f * 20, d, s, 1.15)


def cow(w, p, d, f, k):
    s = np.cross(d, f)
    p = p + d * 2
    w.part = "horn"
    for g in (-1, 1):
        w.plate(p + (f * 48 + s * g * 15 + d * 70) * k, f, W.unit(s * g + d), (6 * k, 5 * k, 17 * k), W.BLUE)
    w.part = "cow"
    w.plate(p + d * 42 * k, d, f, (34 * k, 34 * k, 62 * k), C)
    w.plate(p + (d * 58 + f * 45) * k, W.unit(d + f * 0.5), f, (20 * k, 21 * k, 29 * k), C)
    for g in (-1, 1):
        for q in (-1, 1):
            stick(w, p + (f * 23 * q + s * g * 11 + d * 25) * k, p + (f * 23 * q + s * g * 11) * k, 9 * k, 9 * k, C)


def lift(w):
    n = 11
    tops = []
    for i in range(n):
        p, d, f = beside(0.02 + 0.95 * i / (n - 1), -0.36, 0)
        s = np.cross(d, f)
        w.part = "pylon"
        stick(w, p - d * 4, p + d * 142, 15, 15, B)
        w.plate(p + d * 146, d, s, (13, 10, 84), B)
        tops.append((p + d * 156, d, f, s))
    m = 0
    for (p, d, f, s), (q, e, g, r) in zip(tops, tops[1:]):
        for side in (-1, 1):
            a, b = p + s * 36 * side, q + r * 36 * side
            for j in range(4):
                u, v = a + (b - a) * (j / 4), a + (b - a) * ((j + 1) / 4)
                w.part = "rope"
                w.plate((u + v) / 2, W.unit(u), W.unit(v - u), (6, 6, float(np.linalg.norm(v - u)) * 0.96), W.BLUE)
            m += 1
            c = a + (b - a) * 0.5
            o = W.unit(c)
            h = turned(o, (b - a) * -side)
            t = np.cross(o, h)
            w.part = "chair"
            stick(w, c - o * 5, c - o * 50, 5, 5, C)
            w.plate(c - o * 70, o, t, (24, 6, 62), C)
            w.plate(c - o * 57 - h * 13, h, t, (24, 5, 62), C)
            for x in (-1, 1):
                if side > 0:
                    person(w, c - o * 98 + t * 16 * x + h * 5, o, h, (A, B)[m % 2], C, (0.7, 0.7), 0.6)


def bottom(w):
    for i in range(12):                                           # the lake at the top that it all comes out of
        a = math.tau * i / 12
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "lake"
        w.plate(UP * (R + 262) + o * 46, UP, np.cross(UP, o), (46, 9, 21), A)
    made = []
    k = 0
    for i in range(420):
        d = spot(2.399963 * i, math.acos(0.97 - 1.95 * (i + 0.5) / 420))
        v, x = near(d)
        if v > math.cos(0.45 if x > 0.02 else 0.30) or any(d @ e > 0.972 for e in made):
            continue
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        made.append(d)
        k += 1
        f = turned(d, -UP + F * 0.3)
        c = d * (rise(d) + 2)
        if q > 1.75 and k % 3 == 0:
            home(w, d, f, W.BLUE, B, 1.0, 2, A)
        elif k % 3 == 1 and q < 1.9:
            cow(w, c, d, turned(d, F * math.sin(k) + S * math.cos(k)), 0.95)
        else:
            w.part = "tree"
            stick(w, c, c + d * 30, 11, 11, C)
            for h in range(3):
                hoop(w, c + d * (40 + 28 * h), d, f, 31 - 9 * h, 7, 32, 8, (B,), 0.75)


def mountain(w):
    def paint(d, i, h):
        v, k = near(d)
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if v > math.cos(0.155) or (k > 0.97 and v > math.cos(0.30)):
            return ("snow", W.BLUE, False, 0)
        if q > 1.75:
            return ("hay", C if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("grass", A if k < 0.62 else (B, W.BLUE)[(i + h) % 2], (i + 2 * h) % 4 == 0 and v < math.cos(0.45), 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cannons(w)
    everybody(w)
    lift(w)
    bottom(w)
    mountain(w)
    core(w)
    air.fill(w, "snowman", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="flake")
    land.first(w, "hat", "head", "arm", "man", "ski", "horn", "cow", "cannon", "spray", "pipe", "chair", "rope", "pylon", "window", "house", "roof", "tree", "lake", "snow", "hay", "grass", "core")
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
    "whole": look(F * 1020 + S * 260 + UP * 520, UP * 220 + F * 90, 104, UP),
    "top": look(beside(0.03, -0.05, 150)[0], beside(0.32, 0.02, 20)[0], 104, UP),
    "cannon": look(beside(0.36, -0.03, 90)[0], beside(0.29, 0.16, 60)[0], 104, course(0.3)),
    "lift": look(beside(0.62, -0.42, 210)[0], beside(0.30, -0.30, 90)[0], 104, course(0.5)),
    "cow": look(beside(0.52, -0.10, 70)[0], beside(0.46, -0.30, 40)[0], 104, course(0.5)),
    "far": look(-F * 700 + S * 860 + UP * 420, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Firs", "membrane": "Longspoon", "cytoplasm": ("Snowday", "streams"), "sky": "Sierra"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Charge", 2), ("Badger", "Space", 4), ("Colinus", "Time", 4), ("Mantid", "Mass", 4), ("YetiCrab", "Mass", 4))]
HIVES = []

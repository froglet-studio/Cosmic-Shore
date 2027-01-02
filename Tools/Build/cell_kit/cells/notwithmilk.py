"""A harbour at night, and a hundred people dressed up as somebody else, throwing three hundred and forty two boxes of tea off three ships.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notwithmilk"
SEED = 4385
NAME = "Nobody Asked Them How They Took It"
DESCRIPTION = "It is not about the tea. It is about who said that they had to pay for it. They are being very quiet and very polite, and somebody has swept the deck afterwards, and one man has been sent home for filling his pockets. The harbour has gone brown. It was the good tea, as well."
ORIGIN = {
    "maker": "somebody a long way off, who put up the price",
    "today": "three ships and three hundred and forty two boxes",
    "needs": "a dark night and some old blankets",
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


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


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


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


QUAY = 96.0                                              # the town starts here


def rise(d):
    x, z = flat(d)
    return R + (4 if z < QUAY else 40 + 26 * smooth(200, 520, z))


SHIPS = ((-292, A), (0, B), (292, A))


def ship(w, x, hue, k):
    d, f, s = axes(x, 0)
    K = 1.18
    c = d * (R + 34)
    P = lambda a, y, b=0.0: c + (f * a + d * y + s * b) * K
    wide = lambda a: 34 * (1 - abs(a / 118) ** 3.4) + 4
    w.part = "hull"
    n = 8
    for i in range(n):
        a = 224 * (i + 0.5) / n - 112
        for g in (-1, 1):
            for h in range(3):
                r, r2 = wide(a) * (0.66 + 0.17 * h), wide(a + 8) * (0.66 + 0.17 * h)
                v = W.unit(f * 8 + s * g * (r2 - r))
                up = 5 * (a / 112) ** 2
                w.plate(P(a, -14 + 19 * h + up, g * r), W.unit(np.cross(v, d) * g * (1 if np.cross(v, d) @ s > 0 else -1) - d * 0.35), v, (19 * K, 5 * K, 224 / n * 1.0 * K), W.BLUE if h == 2 else hue)
    w.part = "deck"
    for i in range(6):
        a = 32 * (i - 2.5)
        if i in (2, 4):                                           # this is where it is coming up from
            continue
        w.plate(P(a, 23), d, f, (2 * wide(a) * 0.86 * K, 5 * K, 30 * K), hue if i % 2 else W.BLUE)
    w.part = "mast"
    for m, a in enumerate((-62, 0, 62)):
        tall = (150, 182, 160)[m]
        for h in range(4):
            stick(w, P(a, 26 + tall * h / 4), P(a, 26 + tall * (h + 1) / 4), (7 - h) * K, (7 - h) * K, C if hue is not C else B)
        for h in range(3):                                        # rolled up, for the night
            y = 26 + tall * (0.42 + 0.24 * h)
            w.part = "yard"
            w.plate(P(a + 4, y), d, s, (5 * K, 5 * K, (86 - 20 * h) * K), W.BLUE)
            w.part = "sail"
            for g in (-1, 1):
                w.plate(P(a + 8, y - 5, g * (21 - 5 * h)), W.unit(f + d), s, (10 * K, 9 * K, (34 - 8 * h) * K), W.BLUE)
            w.part = "mast"
    w.part = "bowsprit"
    stick(w, P(104, 34), P(164, 62), 6 * K, 6 * K, hue)
    # and here is how they take it
    for g in (-1, 1):
        for m in range(4):
            a = -84 + 54 * m + 9 * g
            q = P(a, 27, g * wide(a) * 0.72)
            person(w, q, d, s * g, (A, C if hue is not C else B)[(m + k) % 2], A if (m + k) % 2 else W.BLUE, (2.0, 2.0) if m % 2 else (2.7, 2.7), 0.60)
            w.part = "feather"
            w.plate(q + d * 66, s, d, (5, 3, 17), W.BLUE)
            for j in range(4):
                t = 0.12 + 0.27 * j
                p = P(a, 74 + 40 * t - 118 * t * t, g * (wide(a) + 9 + 46 * t))
                w.part = "chest"
                w.plate(p, W.unit(d + f * math.sin(2.1 * j + m)), W.unit(f + s * math.cos(3 * j + m)), (21, 19, 21), C if (j + m) % 3 else W.BLUE)
                if j == 2:
                    w.part = "tea"
                    for i in range(3):
                        w.plate(p - d * (14 + 11 * i) + f * 9 * (i - 1), W.unit(d + f * (i - 1)), s, (9, 7, 9), C)
    w.part = "tea"                                                # it was the good tea
    for i in range(20):
        q = math.tau * i / 20
        a, b = 158 * math.cos(q) * (1 + 0.1 * math.sin(5 * q)), 74 * math.sin(q)
        if b > 62:
            continue
        e = W.unit(P(a / K, 0, b / K))
        w.plate(e * (rise(e) + 12), e, f, (31, 5, 44), C)


def fleet(w):
    for k, (x, hue) in enumerate(SHIPS):
        ship(w, x, hue, k)


def quay(w):
    n = 0
    for i in range(36):
        x = math.tau * (R + 40) * i / 36
        d, f, s = axes(x, QUAY)
        w.part = "stone"
        for h in range(2):
            w.plate(d * (R + 12 + 22 * h), s, f, (21, 11, 82), B if (i + h) % 3 else W.BLUE)
        if min(abs(x), abs(x - math.tau * (R + 40))) < 520:       # nobody is saying anything
            for m in range(2):
                n += 1
                e, f2, s2 = axes(x + 36 * m, QUAY + 28 + 17 * (n % 2))
                person(w, e * (rise(e) + 9), e, -s2, (B, W.BLUE)[n % 2], (A, B)[(n // 2) % 2], (0.3, 0.3), 0.7)
        if i % 4 == 2:
            w.part = "lantern"
            stick(w, d * (R + 40) + s * 20, d * (R + 128) + s * 20, 6, 6, W.BLUE)
            hoop(w, d * (R + 140) + s * 20, d, f, 10, 6, 21, 4, (C,))
    for x, _ in SHIPS:                                            # planks, to get on by
        w.part = "plank"
        d, f, s = axes(x, 62)
        w.plate(d * (R + 62), W.unit(d - s * 0.1), s, (20, 4, 62), C)


def town(w):
    def clear(d, x, z):
        return z < QUAY + 74

    def put(k, d, x, z):
        f = turned(d, -S)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 13 == 4:                                           # they met in here
            w.part = "steeple"
            for h in range(5):
                hoop(w, c + d * (22 + 42 * h), d, f, 27 - 3 * h, 4, 40, 7, (B if h % 2 else W.BLUE,))
            hoop(w, c + d * 252, d, f, 11, 4, 76, 6, (C,), tilt=0.22)
            w.part = "nave"
            for g in (-1, 1):
                w.plate(c - f * 62 + s * 29 * g + d * 32, s, f, (62, 7, 86), B)
                w.plate(c - f * 62 + s * 17 * g + d * 80, W.unit(d + s * g), f, (48, 6, 90), W.BLUE)
            return
        home(w, d, f, (W.BLUE, B, C)[k % 3], (B, W.BLUE, B)[k % 3], 0.95, 1 + k % 3, C if k % 5 == 0 else A)
    spread(w, 150, clear, put)


def harbour(w):
    def paint(d, i, h):
        x, z = flat(d)
        if z < QUAY and z > -330 and abs(x) < 560 - 0.5 * abs(z):  # the harbour has gone brown
            return ("water", C, False, 0)
        if z < QUAY:
            return ("water", A if (i + 2 * h) % 6 else W.BLUE, (i + h) % 4 == 0 and z < -190, 0)
        return ("land", B if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)
    for k in range(9):                                            # somebody else's boats
        q = math.tau * k / 9 + 0.3
        d = W.unit(-S * (0.75 + 0.2 * math.sin(3 * k)) + (UP * math.cos(q) + F * math.sin(q)) * 0.7)
        f = turned(d, UP * math.sin(k) + F)
        s = np.cross(d, f)
        c = d * (rise(d) + 14)
        w.part = "boat"
        for g in (-1, 1):
            w.plate(c + s * 13 * g + d * 6, W.unit(s * g - d * 0.6), f, (22, 5, 66), B)
        stick(w, c, c + d * 92, 5, 5, C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    fleet(w)
    quay(w)
    town(w)
    harbour(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    fleet(w)
    quay(w)
    town(w)
    harbour(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="feather")
    land.first(w, "hat", "head", "arm", "man", "feather", "chest", "tea", "bowsprit", "yard", "sail", "mast", "deck", "hull", "plank", "lantern", "stone", "boat", "steeple", "nave", "window", "house", "roof", "water", "land", "core", "core")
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
    "whole": look(F * 420 - S * 900 + UP * 900, UP * 480, 104, UP),
    "throw": look(at(150, -170, 160), at(20, -20, 90), 104, UP),
    "deck": look(at(-130, 20, 160), at(60, 0, 90), 104, UP),
    "row": look(at(-520, -80, 210), at(-120, -10, 100), 104, axes(-420, 0)[0]),
    "quay": look(at(130, 230, 200), at(0, 20, 90), 104, UP),
    "far": look(-F * 760 + S * 860 + UP * 560, UP * 360, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Oceanliner", "cytoplasm": ("Redskirts", "clumps"), "sky": "Billfull"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Pomegranate", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.58},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Time", 4), ("SandDollar", "Space", 4), ("Panda", "Charge", 2), ("Ailurus", "Mass", 4), ("Cotylorhiza", "Time", 4))]
HIVES = []

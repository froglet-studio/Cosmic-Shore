"""A whale that has come up on the beach by mistake, and a whole town with buckets keeping it wet until the sea comes back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itcomesbackateleven"
SEED = 4381
NAME = "The Sea Comes Back at Eleven"
DESCRIPTION = "He took a wrong turn in the night. He is as long as the street, and he must not dry out, so everybody has come, in their pyjamas. There are four lines of buckets, and wet sheets, and a man with a watch. The sea comes back at eleven. Somebody is telling him that, quietly, near the eye."
ORIGIN = {
    "maker": "a wrong turn, in the night",
    "today": "one whale and a town with buckets",
    "needs": "eleven o'clock",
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


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


SHORE = -0.36


def rise(d):
    if d @ S < SHORE + 0.03 * math.sin(9 * (d @ F)):
        return min(table(d, 300, 0.92), R + 4 + 420 * max(0.0, d @ S - SHORE + 0.06))
    return table(d, 300, 0.92)


def shape(t):
    """how thick the whale is, from its nose (0) to its tail (1), and how high its middle is"""
    r = 98 * math.sin(math.pi * min(1.0, t * 0.92 + 0.10) ** 0.72) ** 0.8 * (1 - 0.35 * t) + 9
    return r, max(24.0, r * 0.80)


def where(t):
    return 290 - 545 * t, 26 * math.sin(2.6 * t)


def whale(w):
    n = 17
    for j in range(n):
        t = (j + 0.5) / n
        x, z = where(t)
        x2, z2 = where(t + 0.02)
        v = W.unit(F * (x - x2) + S * (z - z2))
        r, y = shape(t)
        r2, _ = shape(min(1, t + 0.03))
        c = G(x, y + 3, z)
        m = max(8, round(math.tau * r / 40))
        side = np.cross(v, UP)
        for i in range(m):
            q = math.tau * (i + 0.5 * (j % 2)) / m
            o = side * math.cos(q) + UP * math.sin(q)
            p = c + o * r
            if (p - G(0, 0, 0)) @ UP < 0:
                continue
            low = math.sin(q) < -0.05
            wet = math.sin(q) > 0.72 and 5 <= j <= 11            # somebody's sheets
            w.part = "sheet" if wet else "belly" if low else "skin"
            w.plate(p + o * (5 if wet else 0), W.unit(o - v * (r2 - r) / 17), W.unit(side * -math.sin(q) + UP * math.cos(q)), (545 / n * 1.0, 9, math.tau * r / m * 0.95), W.BLUE if low else (C if (i + j) % 3 == 0 else W.BLUE) if wet else B)
    w.part = "mouth"                                              # it goes a long way back
    for g in (-1, 1):
        for m in range(6):
            t = 0.03 + 0.036 * m
            x, z = where(t)
            r, y = shape(t)
            w.plate(G(x, y - 8 - 3 * m + 0.7 * m * m, z + g * (r * 0.99 + 6)), W.unit(S * g + F * 0.4 * (5 - m) / 5), F, (6, 5, 21), A)
    w.part = "eye"
    t = 0.27
    x, z = where(t)
    r, y = shape(t)
    for g in (-1, 1):
        w.plate(G(x, y + 6, z + g * (r + 6)), S * g, F, (22, 8, 27), W.BLUE)
        w.plate(G(x, y + 6, z + g * (r + 11)), S * g, F, (13, 8, 14), A)
    w.part = "fin"
    for g in (-1, 1):
        x, z = where(0.40)
        for m in range(4):
            v = W.unit(S * g - F * 0.75 - UP * 0.16)
            w.plate(G(x, 40, z + 84 * g) + v * (22 + 34 * m), W.unit(UP + S * g * 0.2), v, (52 - 10 * m, 9, 33), B)
    w.part = "fluke"
    x, z = where(1.0)
    for g in (-1, 1):
        for m in range(4):
            v = W.unit(S * g - F * (0.25 + 0.16 * m) + UP * 0.5)
            w.plate(G(x - 9 - 9 * m, 44, z) + v * (18 + 30 * m), W.unit(UP - S * g * 0.5), v, (56 - 9 * m, 9, 30), B)
    w.part = "spout"                                              # and it is all right
    x, z = where(0.20)
    r, y = shape(0.20)
    for m in range(4):
        hoop(w, G(x, y + r + 24 + 30 * m, z), UP, F, 8 + 9 * m, 6, 27, 5, (A, W.BLUE), tilt=-0.35, off=0.3 * m)


def lines(w):
    # four lines, and it goes along from hand to hand
    n = 0
    for k, t in enumerate((0.12, 0.36, 0.60, 0.84)):
        x, z = where(t)
        r, y = shape(t)
        for g in (-1, 1):
            if g > 0 and k % 2:
                continue
            for m in range(11 if g < 0 else 3):
                a = z + g * (r + 40 + 41 * m)
                d = W.unit(G(x + 16 * math.sin(m + k), 0, a))
                f = turned(d, F if k % 2 else -F)
                n += 1
                person(w, d * (rise(d) + 9), d, f, (C, A, B, W.BLUE)[n % 4], (W.BLUE, C, A)[n % 3], (1.3, 1.3), 0.66)
                w.part = "bucket"
                if m % 2 == 0:
                    e = d * (rise(d) + 9 + 38) + f * 26
                    hoop(w, e, d, f, 10, 6, 17, 3, (A,), tilt=-0.3)
        for m in range(2):                                        # on the ladders, with the wet end of it
            p = G(x + 34 * (m - 0.5), y + r * 0.62, z - r * 0.98)
            u = W.unit(UP + S * 0.35)
            w.part = "ladder"
            for g in (-1, 1):
                stick(w, G(x + 34 * (m - 0.5) + 9 * g, 4, z - r - 62), p + F * 9 * g - S * 6 + UP * 30, 4, 4, C)
    x, z = where(0.27)
    r, _ = shape(0.27)
    person(w, G(x + 8, 6, z - r - 30), UP, S, A, C, (0.5, 1.9), 0.85)          # she is telling him
    b = Bigger(w, G(330, 6, 40), 1.6)                             # and he has the watch
    person(b, G(330, 6, 40), UP, -F, A, W.BLUE, (2.0, 0.4), 1.0)
    w.part = "watch"
    b.plate(G(330, 6, 40) - F * 32 + UP * 72, F, UP, (17, 4, 17), C)


def town(w):
    def clear(d, x, z):
        return d @ S < 0.24 + 0.05 * math.sin(6 * (d @ F)) or d @ UP > math.cos(0.66)

    def put(k, d, x, z):
        f = turned(d, -S)
        home(w, d, f, (C, W.BLUE, B)[k % 3], (B, C, W.BLUE)[k % 3], 0.95, 1 + k % 3, A)
        if k % 3 == 0:
            s = np.cross(d, f)
            person(w, d * (rise(d) + 6) + f * 66, d, f, C, W.BLUE, (1.0, 1.2), 0.66)
            w.part = "bucket"
            hoop(w, d * (rise(d) + 34) + f * 82, d, f, 9, 6, 15, 3, (A,), tilt=-0.3)
    spread(w, 150, clear, put)


def sea(w):
    # which is on its way
    w.part = "wave"
    for h in range(5):
        lat = -0.62 - 0.15 * h
        r = R + 14 + 6 * h
        n = 22 - 2 * h
        for i in range(n):
            q = math.tau * i / n + 0.2 * h
            d = W.unit(S * math.sin(lat) + (UP * math.cos(q) + F * math.sin(q)) * math.cos(lat))
            t = W.unit(F * math.cos(q) - UP * math.sin(q))
            y = r + 11 * math.sin(3 * q + h)
            w.plate(d * y, W.unit(d + np.cross(d, t) * 0.7), t, (27, 8, math.tau * R * math.cos(lat) / n * 0.9), W.BLUE if i % 3 else A)
    for k in range(5):
        q = math.tau * k / 5 + 0.7
        d = W.unit(-S * 0.72 + (UP * math.cos(q) + F * math.sin(q)) * 0.69)
        c = d * (R + 26)
        f = turned(d, F * math.cos(k) + UP)
        s = np.cross(d, f)
        w.part = "boat"
        for g in (-1, 1):
            w.plate(c + s * 13 * g + d * 6, W.unit(s * g - d * 0.6), f, (22, 5, 66), C)
        w.part = "sail"
        stick(w, c, c + d * 96, 5, 5, W.BLUE)
        w.plate(c + d * 58 + f * 19, s, W.unit(d - f * 0.3), (32, 4, 68), C if k % 2 else B)


def beach(w):
    def paint(d, i, h):
        if d @ S < SHORE + 0.03 * math.sin(9 * (d @ F)):
            return ("water", A if (i + 2 * h) % 6 else W.BLUE, (i + h) % 4 == 0 and d @ S < -0.6, 0)
        if d @ S < 0.24:
            return ("land", C if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0 and d @ UP < 0.4, 0)
        return ("land", B if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    whale(w)
    lines(w)
    town(w)
    sea(w)
    beach(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    whale(w)
    lines(w)
    town(w)
    sea(w)
    beach(w)
    core(w)
    air.fill(w, "bucket", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="shell")
    land.first(w, "hat", "head", "arm", "man", "watch", "bucket", "ladder", "eye", "mouth", "spout", "fluke", "fin", "sheet", "skin", "belly", "sail", "boat", "wave", "window", "house", "roof", "water", "land", "core", "core")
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
    "whole": look(F * 420 - S * 860 + UP * 960, UP * 560, 104, UP),
    "whale": look(G(330, 250, -330), G(60, 60, 0), 104, UP),
    "eye": look(G(250, 90, -240), G(130, 60, -60), 104, UP),
    "tail": look(G(-420, 210, 190), G(-140, 60, 0), 104, UP),
    "line": look(G(-60, 80, -400), G(20, 70, 0), 104, UP),
    "far": look(-F * 700 + S * 900 + UP * 520, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Oceanliner", "cytoplasm": ("Drop", "clumps"), "sky": "Lookouts"}
FLORA = [
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hammerhead", "Time", 2), ("Firefish", "Space", 4), ("Wobbegong", "Charge", 4), ("Megaptera", "Mass", 2), ("Zanclus", "Charge", 4))]
HIVES = []

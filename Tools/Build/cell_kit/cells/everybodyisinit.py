"""A steel bean as big as three houses, polished until you cannot see it, only everybody else.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodyisinit"
SEED = 4560
NAME = "You Are the One Waving"
DESCRIPTION = "A mirror in the shape of a bean, as heavy as a hundred elephants, with a whole city bent round it upside down, and people walking about underneath with one arm in the air trying to find out which of them they are. Fly in under the arch and look up."
ORIGIN = {
    "maker": "somebody who wanted to bring the sky down",
    "today": "a hundred and sixty eight pieces, and no joins",
    "needs": "somebody to keep wiping it",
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


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def rise(d):
    return table(d, 500, 0.95)


def tall(a):
    """which building is that way, and how high it looks"""
    k = int(((a + math.tau) % math.tau) / math.tau * 16) % 16
    return k, (330, 250, 400, 290, 360, 230, 420, 310, 270, 390, 240, 350, 300, 410, 260, 340)[k]


HUES = 16


def hue_of(k):
    return (C, B, C, A)[k % 4]


def bean(w):
    w.part = "bean"
    rows = 40
    for j in range(rows):
        p = -math.pi / 2 + math.pi * (j + 0.5) / rows
        z = 196 * math.sin(p)
        r = 88 * max(0.04, math.cos(p)) ** 0.78
        n = max(6, int(math.tau * r / 13.4))

        def at2(a, zz, rr):
            y = 104 + 20 * math.cos(p) ** 2 + rr * 0.94 * math.cos(a)
            x = rr * 1.02 * math.sin(a)
            under = max(0.0, -math.cos(a)) ** 1.5
            return G(x, y + 62 * under * math.exp(-(zz / 92) ** 2), zz)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            c = at2(a, z, r)
            p2 = p + 0.03
            z2, r2 = 196 * math.sin(p2), 88 * max(0.04, math.cos(p2)) ** 0.78
            t1 = at2(a + 0.05, z, r) - at2(a - 0.05, z, r)
            t2 = at2(a, z2, r2) - c
            v = W.unit(np.cross(t1, t2))
            o = F * math.sin(a) + UP * math.cos(a)
            if v @ o < 0:
                v = -v
            up = 2 * math.asin(max(-1.0, min(1.0, v @ UP)))       # what you would see in it
            k, high = tall(math.atan2(v @ S, v @ F))
            sky_ = math.atan2(high, 400)
            if up > sky_:
                hue = W.BLUE if (i + 3 * j) % 9 else A
            elif up > -0.12:
                hue = hue_of(k)
            else:
                hue = A if (i // 2 + j // 2) % 2 else W.BLUE
            w.plate(c, v, W.unit(t1), (196 * math.pi / rows * max(0.32, abs(math.cos(p))) * 0.98 + 2, 6, math.tau * r / n * 0.98), hue)


def people(w):
    w.part = "man"
    for i in range(86):                                           # that one. No, that one
        a = 2.39996 * i
        r = 46 + 27 * math.sqrt(i)
        x, z = r * math.cos(a), r * math.sin(a) * 1.15
        if abs(x) < 62 and 66 < abs(z) < 168:
            continue
        to = W.unit(-F * x - S * z * 0.5 + UP * 0.0)
        person(w, G(x, 5, z), UP, to, (B, C, A)[i % 3], (C, A, W.BLUE)[i % 3], (2.8, 0.4) if i % 2 else (2.0, 2.0) if i % 3 == 0 else (0.4, 0.4), 0.72 if i % 5 else 0.44)
    w.part = "ladder"                                             # twice a day, with a soft cloth
    for e in (-1, 1):
        stick(w, G(152, 6, 40 + 12 * e), G(98, 150, 40 + 12 * e), 5, 5, W.BLUE)
    for i in range(8):
        t = (i + 0.5) / 8
        w.plate(G(152 - 54 * t, 6 + 144 * t, 40), UP, S, (5, 4, 22), W.BLUE)
    w.part = "man"
    person(w, G(118, 104, 40), UP, -F, W.BLUE, C, (2.4, 1.4), 0.66)


def city(w):
    for k in range(16):
        a = math.tau * (k + 0.5) / 16
        o = F * math.cos(a) + S * math.sin(a)
        t = -F * math.sin(a) + S * math.cos(a)
        high = tall(a)[1]
        c = G(0, 4, 0) + o * 432
        hue = hue_of(k)
        wide = 104 if k % 3 else 78
        w.part = "glass"
        for h in range(int(high / 34)):
            for g in (-1, 0, 1):
                w.plate(c - o * 41 + t * g * wide * 0.3 + UP * (24 + 34 * h), o, UP, (wide * 0.2, 5, 22), W.BLUE if (h + g + k) % 5 else A)
        w.part = "tower"
        for h in range(int(high / 34)):
            q = 1.0 if h < 8 else 0.74
            for g in (-1, 1):
                w.plate(c + o * 34 * g * q + UP * (22 + 34 * h), o, t, (32, 9, wide * q), hue)
                w.plate(c + t * (wide / 2 - 5) * g * q + UP * (22 + 34 * h), t, o, (32, 9, 56 * q), hue)
        w.part = "mast"
        if k % 2 == 0:
            w.plate(c + UP * (high + 40), o, UP, (7, 7, 80), W.BLUE)
    w.part = "tree"
    for i in range(32):
        a = math.tau * (i + 0.5) / 32
        q = G(0, 5, 0) + (F * math.cos(a) + S * math.sin(a)) * 338
        w.plate(q + UP * 16, F, UP, (7, 7, 30), W.BLUE)
        hoop(w, q + UP * 42, UP, F, 15, 6, 28, 8, (B, A), tilt=0.3)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.55

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (B, W.BLUE, C)[k % 3], (C, B, A)[k % 3], 1.15, 1 + k % 3, A)
    spread(w, 116, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("plaza", A if (i // 2 + h // 2) % 2 else W.BLUE, (i + h) % 5 == 0, 0)
        return ("streets", (B if d @ F > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(lat - 0.5 * math.sin(2 * q)) < 0.13 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    bean(w)
    city(w)
    country(w)
    core(w)
    air.fill(w, "crown", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="balloon")
    land.first(w, "hat", "man", "ladder", "bean", "mast", "glass", "tower", "tree", "window", "house", "roof", "plaza", "streets", "core", "core")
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
    "whole": look(F * 420 + S * 260 + UP * 940, UP * 580, 104, UP),
    "bean": look(G(262, 92, -60), G(0, 118, 0), 98, UP),
    "under": look(G(66, 34, 6), G(-30, 130, -4), 110, UP),
    "end": look(G(130, 120, 300), G(0, 110, 60), 96, UP),
    "over": look(G(-230, 320, 160), G(20, 90, 0), 100, UP),
    "far": look(-F * 740 - S * 560 + UP * 1000, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Lookup", "even"), "sky": "Aurora"}
FLORA = [
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Quetzal", "Mass", 4), ("Casuarius", "Time", 2), ("Buceros", "Space", 4), ("WeaverBird", "Charge", 4), ("Caprella", "Mass", 4))]
HIVES = []

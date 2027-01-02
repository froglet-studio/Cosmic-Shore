"""A flock of houses flying south for the winter, in the shape of an arrow.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyleaveinoctober"
SEED = 4579
NAME = "The Cottage at the Back Is Only Young"
DESCRIPTION = "You notice one evening that the roofs have started flapping. The next morning they are all up, twenty seven of them, going over the hill with their front paths hanging down behind, and the old farmhouse in front because it knows the way. Somebody has left a light on. The ground has square holes in it with the pipes sticking up, and one shed that did not want to go. Fly up through the middle of the arrow."
ORIGIN = {
    "maker": "the old farmhouse, because it knows the way",
    "today": "twenty seven roofs, all at the same time",
    "needs": "a window left open at the other end",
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
    return R + 8 + 11 * math.sin(5 * (d @ X) + 1) * math.cos(6 * (d @ Z)) + 8 * math.sin(9 * (d @ Y))


def seat(i, e):
    """where number i flies, on this side of the arrow"""
    a = 0.62 - 0.125 * i
    b = 0.098 * i * e
    d = W.unit((UP * math.cos(a) + F * math.sin(a)) * math.cos(b) + S * math.sin(b))
    return d, W.unit(F * math.cos(a) - UP * math.sin(a) - d * ((F * math.cos(a) - UP * math.sin(a)) @ d))


def flyer(w, d, f, r, k, hue, tile, flap, seed):
    s = np.cross(d, f)
    c = d * r

    def P(x, y, z):
        return c + (f * x + d * y + s * z) * k
    w.part = "house"
    for h in range(2):
        for e in (-1, 1):
            for i in range(2):
                win = (i + h + seed) % 2 == 0
                w.plate(P(-17 + 34 * i, 15 + 29 * h, 29 * e), s, f, (28 * k, 7, 33 * k), C if win and hue != C else A if win else hue)
                w.plate(P(38 * e, 15 + 29 * h, -14 + 28 * i), f, s, (28 * k, 7, 27 * k), hue if (i + h) % 2 else W.BLUE)
    w.plate(P(0, -2, 0), d, f, (62 * k, 8, 78 * k), W.BLUE)
    w.part = "wing"                                               # it is only the roof, but it does
    for e in (-1, 1):
        p = P(0, 78, 0)
        a = flap
        for j in range(4):
            o = s * e * math.cos(a) + d * math.sin(a)
            n = d * math.cos(a) - s * e * math.sin(a)
            L = (30, 27, 24, 20)[j] * k
            for i in range(3 - (j == 3)):
                g = (82 - 11 * j) * k / (3 - (j == 3))
                w.plate(p + o * L / 2 + f * g * (i - (2 - (j == 3)) / 2) - f * 5 * j * k, n, o, (g * 0.95, 7, L * 0.98), tile if (i + j) % 3 or j == 0 else W.BLUE)
            p = p + o * L
            a -= 0.33 + 0.1 * math.sin(seed)
    w.part = "gable"
    for e in (-1, 1):
        w.plate(P(36 * e, 64, 0), f, s, (15 * k, 7, 38 * k), hue)
    w.part = "chimney"
    w.plate(P(-22, 88, 0), d, f, (13 * k, 26 * k, 13 * k), B if hue != B else C)
    for j in range(4):
        g = (9 + 4 * j) * k
        w.plate(P(-36 - 21 * j, 106 + 6 * j, 5 * math.sin(j + seed)), W.unit(d + s * math.sin(j)), f, (g, g * 0.7, g), W.BLUE)
    w.part = "path"                                               # hanging down behind
    q = P(-44, -4, 0)
    a = 0.2
    for j in range(7):
        v = W.unit(-f * math.cos(a) - d * math.sin(a))
        q2 = q + v * 17 * k
        w.plate((q + q2) / 2, W.unit(d * math.cos(a) - f * math.sin(a)), v, (17 * k, 5, 15.5 * k), W.BLUE if j % 2 else C)
        q = q2
        a += 0.2 + 0.08 * math.sin(seed + j)
    for e in (-1, 1):
        w.plate(q + s * 10 * e * k, f, d, (5, 5, 22 * k), A)


def flock(w):
    flyer(w, *seat(0, 1), 806, 1.42, C, B, 0.62, 0)
    n = 0
    for i in range(1, 14):
        for e in (-1, 1):
            d, f = seat(i, e)
            n += 1
            k = 1.08 if i < 13 or e > 0 else 0.62                 # that one is only young
            flyer(w, d, f, 806 - 3 * i + 16 * math.sin(2.3 * n), k, (A, W.BLUE, C, W.BLUE)[n % 4], (B, C, B, A)[n % 4], 0.15 + 0.6 * math.sin(1.9 * i + e), n)


def field(w):
    holes = []
    for i in range(30):
        y = 0.72 - 1.35 * (i + 0.5) / 30
        q = 2.39996 * i
        holes.append(W.unit(UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - y * y)))
    for i, d in enumerate(holes):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * rise(d)
        if i == 11:                                               # the shed did not want to go
            w.part = "shed"
            for a, b in ((f, s), (s, -f), (-f, -s), (-s, f)):
                for h in range(2):
                    w.plate(c + a * 26 + d * (16 + 28 * h), a, b, (27, 6, 50), A if h else W.BLUE)
            for e in (-1, 1):
                w.plate(c + d * 70 + s * 15 * e, W.unit(d + s * 0.9 * e), f, (42, 7, 64), C)
            continue
        w.part = "hole"
        for a, b in ((f, s), (s, -f), (-f, -s), (-s, f)):
            w.plate(c + a * 43 + d * 6, a, b, (19, 13, 80), W.BLUE if i % 2 else A)
        w.plate(c - d * 1, d, f, (74, 6, 74), B)
        w.part = "pipe"
        for e in (-1, 1):
            w.plate(c + s * 17 * e + f * 12 + d * 25, f, d, (8, 8, 48), C)
        w.plate(c + s * 17 + f * 20 + d * 50, d, f, (8, 8, 26), C)
        if i % 3 == 0:
            w.part = "people"
            person(w, c + f * 78, d, W.unit(UP - d * (UP @ d)), (A, C, B)[i % 4 % 3], (C, B, A)[i % 4 % 3], (2.7, 0.4), 0.95)

    def clear(d, x, z):
        return any(o @ d > math.cos(0.15) for o in holes)

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * rise(d)
        w.part = "trunk"
        w.plate(c + d * 20, f, d, (12, 12, 38), W.BLUE)
        w.part = "leaf"
        hue = (C, C, B, A)[k % 4]
        for h in range(3):
            hoop(w, c + d * (50 + 22 * h), d, f, (24, 31, 16)[h], (6, 7, 5)[h], 25, 8, (hue, hue, W.BLUE), tilt=(-0.5, 0.2, 1.0)[h])
    spread(w, 130, clear, put)

    def paint(d, i, h):
        return ("field", (A, C, W.BLUE, B)[(int((d @ S + 1) * 4.2) + int((d @ X + 1) * 4.7)) % 4] if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(((q / math.tau * 5) % 1) - 0.5) < abs(lat) * 0.18 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    flock(w)
    field(w)
    core(w)
    air.fill(w, "house", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="feather")
    land.first(w, "path", "chimney", "gable", "house", "wing", "people", "pipe", "hole", "shed", "trunk", "leaf", "field", "core", "core")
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
    "whole": look(UP * 1090 - F * 240 + S * 60, UP * 560 + F * 120, 104, F),
    "behind": look(seat(12.4, 0)[0] * 900, seat(2, 0)[0] * 800, 104, seat(9, 0)[0]),
    "under": look(seat(7, 0.35)[0] * 610, seat(2.6, -0.4)[0] * 800, 108, seat(6, 0)[0]),
    "beside": look(seat(3.4, 2.4)[0] * 880, seat(1.6, 0.2)[0] * 830, 102, seat(3, 1)[0]),
    "left": look(W.unit(F * 0.9 - UP * 0.3) * 760, W.unit(F * 0.4 + UP * 0.8) * 640, 104, W.unit(F)),
    "far": look(F * 860 + UP * 700, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Mindthepiano", "cytoplasm": ("Oakfall", "streams"), "sky": "Masthead"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Kestrel", "Charge", 2), ("Wolf", "Space", 2), ("Hedgehog", "Mass", 2), ("Tipula", "Space", 4))]
HIVES = []

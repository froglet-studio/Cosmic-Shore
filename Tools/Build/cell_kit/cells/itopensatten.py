"""A flower made of steel, as high as a six floor house, in the middle of a pond in a city, opening because the sun has come up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itopensatten"
SEED = 4402
NAME = "It Is Shut on Windy Days"
DESCRIPTION = "It has six petals, and each of them weighs three tons. They are polished, so that when it is open you can see the whole city in it, the wrong way up, and yourself, very small. It takes twenty minutes. At night they shut and there is a red light left on inside. An architect gave it to everybody and then he paid for the electricity. Once it got stuck, and it was winter for ten years."
ORIGIN = {
    "maker": "an architect who gave it to everybody for a present",
    "today": "six petals and something to push them",
    "needs": "the sun, if it is not windy",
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


HEART = 118.0


def rise(d):
    return table(d, 330, 1.0)


def along(t, up):
    """down the middle of a petal, t from the bottom (0) to the tip (1). up is how far it is still shut"""
    a = 20 + 300 * math.sin(0.5 * math.pi * t) * (1 - 0.62 * up)
    y = 330 * (0.30 + 0.75 * up) * t ** (1.5 - 0.5 * up) - 26 * math.sin(math.pi * t) * (1 - up)
    return a, y


def petal(w, q, up):
    v = F * math.cos(q) + S * math.sin(q)
    s = np.cross(UP, v)
    n = 11
    for i in range(n):
        t = (i + 0.5) / n
        (a0, y0), (a1, y1) = along(t - 0.5 / n, up), along(t + 0.5 / n, up)
        run_ = W.unit(v * (a1 - a0) + UP * (y1 - y0))
        step = math.hypot(a1 - a0, y1 - y0)
        c = G(0, HEART, 0) + v * (a0 + a1) / 2 + UP * (y0 + y1) / 2
        wide = 104 * math.sin(math.pi * min(1.0, 0.10 + 0.86 * t)) ** 0.8 + 6
        n0 = W.unit(np.cross(s, run_))                            # out of the inside
        n0 = n0 if n0 @ (UP - v * 0.8) > 0 else -n0
        m = 6 if wide > 72 else 4 if wide > 36 else 2
        for j in range(m):
            b = 2 * ((j + 0.5) / m - 0.5)
            hollow = 30 * b * b * wide / 104
            p = c + s * b * wide + n0 * hollow
            e = W.unit(n0 - s * b * 0.55)
            w.part = "petal"
            w.plate(p, e, run_, (2 * wide / m * 0.94, 5, step * 0.94), W.BLUE if (i + j) % 3 else A)
            w.part = "behind"
            w.plate(p - e * 11, -e, run_, (2 * wide / m * 0.86, 5, step * 0.90), B)
        w.part = "edge"
        for g in (-1, 1):
            w.plate(c + s * g * (wide + 5) + n0 * (30 * wide / 104 + 2), W.unit(n0 - s * g * 0.6), run_, (7, 9, step * 0.96), C)
        w.part = "vein"
        w.plate(c + n0 * 8, n0, run_, (8, 7, step * 0.95), C)


def flower(w):
    for k in range(6):
        petal(w, math.tau * k / 6 + 0.2, (0.10, 0.02, 0.16, 0.06, 0.62, 0.10)[k])   # one of them is late
    w.part = "stamen"
    for k in range(4):
        q = math.tau * k / 4 + 0.6
        v = F * math.cos(q) + S * math.sin(q)
        p = G(0, HEART + 6, 0) + v * 20
        for h in range(5):
            e = W.unit(UP + v * 0.09 * h)
            stick(w, p, p + e * 40, 9 - h, 9 - h, W.BLUE)
            p = p + e * 41
        w.part = "anther"
        hoop(w, p + UP * 14, W.unit(UP + v * 0.5), v, 11, 7, 36, 6, (C,))
        w.part = "stamen"
    w.part = "red"                                                # they leave this one on
    for h in range(3):
        hoop(w, G(0, HEART + 12 + 15 * h, 0), UP, F, (22, 26, 17)[h], 9, 15, 7, (C,), tilt=(-0.3, 0.1, 0.8)[h], off=0.5 * (h % 2))
    w.part = "stem"
    for h in range(4):
        hoop(w, G(0, 14 + 26 * h, 0), UP, F, (62, 42, 31, 36)[h], (14, 11, 9, 9)[h], 25, 9, (B, W.BLUE), tilt=(0.5, 0.3, 0, -0.4)[h], off=0.5 * (h % 2))
    w.part = "ram"
    for k in range(6):
        q = math.tau * k / 6 + 0.2
        v = F * math.cos(q) + S * math.sin(q)
        stick(w, G(0, 52, 0) + v * 46, G(0, HEART - 22, 0) + v * 128, 13, 13, B)


def pond(w):
    w.part = "rim"
    for h in range(2):
        for k in range(30):
            q = math.tau * (k + 0.5 * h) / 30
            v = F * math.cos(q) + S * math.sin(q)
            w.plate(G(0, 9 + 13 * h, 0) + v * (252 + 16 * h), v if h == 0 else UP, np.cross(UP, v), ((18, 11, 50), (30, 9, 53))[h], C if (k + h) % 2 else W.BLUE)
    w.part = "city"                                               # the wrong way up
    for k in range(34):
        q = 2.399963 * k
        r = 92 + 24 * math.sqrt(k)
        x, z = r * math.cos(q), r * math.sin(q)
        if r > 226:
            continue
        w.plate(G(x, 8, z), UP, W.unit(F * x + S * z), (17, 4, 26 + 9 * (k % 3)), (B, C, W.BLUE)[k % 3])


def people(w):
    n = 0
    for k in range(34):
        q = 2.399963 * k
        r = 298 + 24 * math.sin(3 * k)
        v = F * math.cos(q) + S * math.sin(q)
        n += 1
        person(w, G(0, 4, 0) + v * r, UP, -v if k % 4 else np.cross(UP, v), (A, B, C, W.BLUE)[k % 4], (C, W.BLUE, B)[k % 3], ((0.4, 0.4), (0.4, 2.4), (1.6, 1.6), (0.3, 0.3))[k % 4], 0.58)
    for k in range(7):                                            # it is a nice day for it
        q = 0.4 + 0.9 * k
        v = F * math.cos(q) + S * math.sin(q)
        c = G(0, 4, 0) + v * 338
        s = np.cross(UP, v)
        w.part = "seat"
        w.plate(c + UP * 18, UP, s, (20, 5, 62), C)
        w.plate(c + UP * 34 + v * 12, v, s, (20, 5, 62), C)
        person(w, c + UP * 4 + s * 12, UP, -v, (A, B)[k % 2], W.BLUE, (1.0, 1.0), 0.52)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.55

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if k % 3 == 1:
            w.part = "tree"
            for h in range(3):
                hoop(w, c + d * (50 + 21 * h), d, f, (24, 31, 18)[h], 8, 23, 7, (A,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
            stick(w, c, c + d * 42, 10, 10, C)
            return
        tall = (4, 6, 3, 7, 5)[k % 5]
        hue = (B, W.BLUE, C)[k % 3 - (k % 3 == 2) + (k // 3) % 2]
        w.part = "tower"
        for h in range(tall):
            hoop(w, c + d * (17 + 33 * h), d, f, 27 - 4 * (h > 3), 4, 31, 7, (hue, W.BLUE) if h % 2 else (hue,), off=0.5)
        w.part = "roof"
        w.plate(c + d * (33 * tall + 5), d, W.unit(f + np.cross(d, f)), (44, 6, 44), C if hue != C else B)
    spread(w, 156, clear, put)


def park(w):
    def paint(d, i, h):
        p = d * rise(d)
        r = math.hypot(p @ F, p @ S)
        if d @ UP > 0.5 and r < 240:
            return ("land", A if (i + h) % 4 else W.BLUE, False, 0)
        if d @ UP > 0.55:
            return ("land", W.BLUE if (i + h) % 3 else B, False, 0)
        if d @ F > 0:
            return ("land", A, (i + h) % 2 == 0, 0)
        return ("land", C if d @ S > 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    flower(w)
    pond(w)
    people(w)
    town(w)
    park(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    flower(w)
    pond(w)
    people(w)
    town(w)
    park(w)
    core(w)
    air.fill(w, "flower", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "hat", "arm", "man", "anther", "red", "vein", "edge", "petal", "behind", "stamen", "stem", "ram", "city", "rim", "seat", "tree", "tower", "roof", "land", "core", "core")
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
    "whole": look(F * 420 + S * 1000 + UP * 1060, UP * 640, 104, UP),
    "in": look(G(-200, 300, 230), G(0, 170, 0), 104, UP),
    "under": look(G(150, 46, 250), G(0, 160, 0), 104, UP),
    "heart": look(G(60, 300, 60), G(0, 130, 0), 104, F),
    "side": look(G(400, 190, 60), G(0, 220, 0), 104, UP),
    "far": look(-F * 860 - S * 700 + UP * 760, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Chimneytops", "cytoplasm": ("Helix", "even"), "sky": "Settled"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gazelle", "Charge", 4), ("Goose", "Mass", 3), ("Bactrianus", "Time", 2), ("Cordylus", "Space", 4), ("Hedgehog", "Space", 2))]
HIVES = []

"""A roof made of grass going across a field on a hundred and thirty six legs.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlytheirlegs"
SEED = 4543
NAME = "Left a Bit, Said Somebody Outside"
DESCRIPTION = "The whole round roof of a big hut being carried from one side of a village to the other by everybody who fits under it, so that it has walked away on a hundred and thirty six legs, with an old lady outside telling it where to go. Fly underneath with the legs."
ORIGIN = {
    "maker": "four grandmothers and a drawing in the dust",
    "today": "sixty eight people who all said that they were lifting",
    "needs": "somebody who can see where they are going",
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
    return table(d, 420, 0.9)


EAVE = 96.0


def roof(w):
    w.part = "thatch"
    rows = 11
    for j in range(rows):
        t = (j + 0.5) / rows
        r = 262 * (1 - t) ** 0.94 + 9
        y = EAVE + 208 * t
        n = max(6, round(math.tau * r / 44))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            v = F * math.cos(a) + S * math.sin(a)
            nn = W.unit(UP + v * 0.80)
            w.plate(G(0, y, 0) + v * r, nn, np.cross(UP, v), (31, 10, math.tau * r / n * 0.92), (C if j % 3 else B) if (i + j) % 6 else W.BLUE)
    w.part = "fringe"
    for i in range(54):
        a = math.tau * i / 54
        v = F * math.cos(a) + S * math.sin(a)
        w.plate(G(0, EAVE - 6 + 5 * math.sin(3 * i), 0) + v * 268, W.unit(v + UP * 0.3), UP, (19, 7, 34), C)
    w.part = "pole"
    for i in range(12):
        a = math.tau * i / 12
        v = F * math.cos(a) + S * math.sin(a)
        for j in range(5):
            t = (j + 0.5) / 5
            w.plate(G(0, EAVE - 16 + 200 * t, 0) + v * (240 * (1 - t) + 10), W.unit(np.cross(UP, v)), W.unit(UP * 200 - v * 230), (9, 9, 56), W.BLUE)
    for r, m in ((78, 10), (152, 18), (226, 26)):
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            v = F * math.cos(a) + S * math.sin(a)
            w.plate(G(0, EAVE - 18 + 200 * (1 - r / 240) - 14, 0) + v * r, UP, np.cross(UP, v), (8, 8, math.tau * r / m * 0.9), A)
    w.part = "knot"
    for i in range(7):
        a = math.tau * i / 7
        v = F * math.cos(a) + S * math.sin(a)
        w.plate(G(0, 318, 0) + v * 9, W.unit(v + UP * 0.2), UP, (12, 7, 42), B)


def walkers(w):
    n = 0
    for r, m in ((52, 7), (104, 14), (156, 20), (210, 27)):       # a hundred of them, less some
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            n += 1
            p = G(r * math.cos(a), 4, r * math.sin(a))
            w.part = "leg"
            g = 1 if n % 2 else -1
            for e in (-1, 1):
                v = W.unit(UP + F * 0.36 * g * e)
                w.plate(p + S * 8 * e + UP * 21 - F * 8 * g * e, S, v, (9, 9, 40), (A, B, W.BLUE)[n % 3])
            w.part = "body"
            w.plate(p + UP * 55, F, UP, (25, 15, 26), (A, B, W.BLUE)[n % 3])
            if r < 200:
                w.part = "reach"
                for e in (-1, 1):
                    w.plate(p + UP * 82 + S * 14 * e, S, UP, (7, 7, 26), W.BLUE)


def village(w):
    person(w, G(348, 5, 40), UP, -F, B, C, (1.6, 2.5), 1.35)      # left a bit
    w.part = "stick"
    stick(w, G(330, 5, 12), G(338, 96, 16), 6, 6, W.BLUE)
    for i, (x, z) in enumerate(((330, 160), (354, -70), (300, -190), (366, -150))):
        person(w, G(x, 5, z), UP, W.unit(-F * x - S * z), (A, C, B)[i % 3], W.BLUE, (2.6, 0.3) if i % 2 else (1.5, 1.5), 0.62)
    w.part = "drumwall"                                           # and that is where it is going
    c = G(390, 0, 262)
    w.part = "goat"
    for i in range(6):
        p = G(-300 - 24 * (i % 3), 5, -150 + 62 * i)
        w.plate(p + UP * 30, S, F, (21, 18, 38), W.BLUE if i % 2 else C)
        w.plate(p + UP * 44 + F * 26, S, W.unit(F - UP * 0.4), (13, 12, 21), W.BLUE if i % 2 else C)
        for x in (-12, 12):
            w.plate(p + UP * 11 + F * x, F, UP, (17, 6, 20), B)

    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 5 == 4:                                            # food, on legs, with its own small hat
            w.part = "store"
            hoop(w, c + d * 46, d, f, 21, 6, 36, 8, (W.BLUE, B))
            w.part = "thatch"
            for h in range(3):
                hoop(w, c + d * (72 + 13 * h), d, f, 32 - 11 * h, 7 - h, 19, 7, (C,), tilt=0.85)
            w.part = "stilt"
            for e in (-1, 1):
                for g in (-1, 1):
                    w.plate(c + s * 14 * e + f * 14 * g + d * 14, s, d, (7, 7, 27), W.BLUE)
            return
        w.part = "hut"
        for h in range(2):
            hoop(w, c + d * (17 + 31 * h), d, f, 47, 11, 29, 9, (B, B, A) if h else (A, B, W.BLUE), off=0.3)
        w.part = "thatch"
        for h in range(4):
            hoop(w, c + d * (70 + 17 * h), d, f, 58 - 15 * h, max(5, 12 - 2 * h), 25, 8, (C, C, C, W.BLUE), tilt=0.85, off=0.3 * h)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.745:
            return ("dust", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("field", (A if d @ S > 0.1 else B) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(3 * q)) * math.cos(lat) > 0.7 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    walkers(w)
    roof(w)
    village(w)
    core(w)
    air.fill(w, "broom", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "hat", "arm", "man", "stick", "leg", "body", "reach", "pole", "knot", "fringe", "goat", "stilt", "store", "hut", "thatch", "dust", "field", "core", "core")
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
    "whole": look(F * 760 + S * 260 + UP * 960, UP * 600, 104, UP),
    "under": look(G(181, 46, 25), G(-160, 70, -20), 108, UP),
    "up": look(G(-77, 62, 14), G(40, 270, -10), 110, F),
    "told": look(G(400, 150, 150), G(60, 120, -10), 104, UP),
    "behind": look(G(-400, 160, -230), G(-20, 130, 0), 104, UP),
    "far": look(-F * 640 + S * 640 + UP * 780, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Riceterraces", "cytoplasm": ("Boxingmatch", "clumps"), "sky": "Edge"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ladybird", "Mass", 4), ("Squirrel", "Space", 2), ("Goose", "Time", 5), ("Gallus", "Charge", 4), ("SwordBill", "Charge", 4))]
HIVES = []

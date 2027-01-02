"""One very young man has been sitting on a blue sheet under the cherry trees since five in the morning, to keep the place for his whole office.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sincefiveinthemorning"
SEED = 4519
NAME = "He Has Been Keeping the Place Since Five"
DESCRIPTION = "A river between two rows of cherry trees in flower, with a blue sheet spread under every tree. On the biggest sheet, under the best tree, sits one young man by himself with forty pairs of slippers put out for people who finish work at six."
ORIGIN = {
    "maker": "the newest one in the office",
    "today": "a sheet, a book and nothing at all to do until six",
    "needs": "forty people to come",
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
    z = abs(d @ S)
    return R + 4 + 14 * smooth(0.14, 0.2, z) + 24 * smooth(0.6, 0.95, z)


def cherry(w, c, u, f, k, seed):
    """all flower, and not one leaf yet"""
    s = np.cross(u, f)
    w.part = "bough"
    w.plate(c + u * 34 * k, f, u, (20 * k, 20 * k, 64 * k), W.BLUE)
    for i in range(4):
        a = math.tau * i / 4 + seed
        v = f * math.cos(a) + s * math.sin(a)
        o = W.unit(u + v * 0.9)
        w.plate(c + u * 66 * k + o * 36 * k + v * 6 * k, np.cross(o, v), o, (10 * k, 10 * k, 52 * k), W.BLUE)
    w.part = "flower"
    for i in range(5):
        a = math.tau * i / 5 + seed + 0.4
        v = f * math.cos(a) + s * math.sin(a)
        o = c + (u * (118 + 9 * (i % 2)) + v * 56) * k
        for y, r, n, t in ((-9, 26, 7, -0.6), (10, 25, 7, 0.6)):
            hoop(w, o + u * y * k, u, v, r * k, n, 23 * k, 7 * k, (B, B, B, W.BLUE) if (i + (y > 0)) % 2 else (B,), tilt=t, off=0.2 * i)
    hoop(w, c + u * 158 * k, u, f, 30 * k, 8, 26 * k, 7 * k, (B,), tilt=0.7)
    w.plate(c + u * 172 * k, u, f, (32 * k, 7 * k, 32 * k), B)


def trees(w):
    n = 0
    for m in range(21):
        for g in (-1, 1):
            n += 1
            if m == 0 and g > 0:
                continue
            t = math.tau * m / 21 + (0.0 if g > 0 else 0.15)
            c, u, f, s = at_(t, 176 * g, 4)
            cherry(w, c, u, f, 1.0, n)
            w.part = "lantern"                                    # they will light those at six
            p, u, f, s = at_(t + 0.15, 118 * g, 112)
            hoop(w, p, u, f, 12, 6, 26, 6, (C,))
            w.plate(p + u * 24, f, u, (4, 4, 18), W.BLUE)


def sheet(w):
    # the best tree, and the biggest sheet, and him
    c, u, f, s = at_(0.0, 196, 4)
    cherry(w, c + s * 62, u, f, 1.75, 0.5)
    w.part = "sheet"
    for i in range(6):
        for h in range(4):
            p, uu, ff, ss = at_(0.095 * (i - 2.5), 112 + 45 * h, 14)
            w.plate(p, uu, ff, (43, 6, 45), A)
    p, u, f, s = at_(0.0, 146, 18)
    w.part = "him"
    k = 1.25
    v = -s
    w.plate(p + u * 34 * k, v, u, (30 * k, 17 * k, 42 * k), W.BLUE)
    w.plate(p + (u * 32 + v * 11) * k, v, u, (7 * k, 4 * k, 30 * k), C)
    w.plate(p + u * 66 * k, v, u, (18 * k, 18 * k, 19 * k), C)
    w.plate(p + u * 80 * k, u, v, (21 * k, 8 * k, 21 * k), B)
    for g in (-1, 1):
        w.plate(p + (f * 17 * g + u * 9 + v * 15) * k, u, W.unit(v * 0.5 - f * g), (13 * k, 12 * k, 36 * k), B)
        w.plate(p + (f * 21 * g + u * 32 + v * 9) * k, f, W.unit(u - v * 0.9), (8 * k, 8 * k, 32 * k), W.BLUE)
    w.part = "slipper"
    n = 0
    for i in range(20):                                           # one pair each
        for h in range(2):
            q, u, f, s = at_(-0.342 + 0.036 * i, 97 - 17 * h, 17)
            for e in (-1, 1):
                w.plate(q + f * 4.6 * e, u, s, (7, 6, 15), C if (i + h) % 3 else W.BLUE)
    w.part = "basket"
    for i in range(5):
        q, u, f, s = at_(0.10 + 0.045 * i, 205 - 18 * i, 18)
        w.plate(q + u * 12, u, f, (24, 20, 24), C if i % 2 else B)


def others(w):
    # they have only put a stone on each corner, which does not count
    for m in range(1, 21):
        for g in (-1, 1):
            t = math.tau * m / 21 + (0.0 if g > 0 else 0.15)
            w.part = "sheet"
            for i in range(2):
                for h in range(2):
                    p, u, f, s = at_(t + 0.075 * (i - 0.5) - 0.02, (116 + 34 * h) * g, 13)
                    w.plate(p, u, f, (32, 5, 34), A)
            w.part = "slipper"
            for i in (-1, 1):
                p, u, f, s = at_(t + 0.055 * i - 0.02, 104 * g, 20)
                w.plate(p, u, f, (10, 8, 10), W.BLUE)


def river(w):
    for k, t0 in enumerate((0.62, 2.7, 4.6)):                     # a red bridge like half a wheel
        w.part = "bridge"
        for i in range(13):
            x = i - 6
            a = x / 6.0
            c, u, f, s = at_(t0, 19 * x, 14 + 62 * (1 - a * a))
            v = W.unit(s - u * 1.05 * a)
            w.plate(c, np.cross(v, f) * -1, v, (58, 8, 22), C)
            for e in (-1, 1):
                if i % 2 == 0:
                    w.plate(c + f * 26 * e + u * 20, f, u, (6, 6, 30), C)
                else:
                    w.plate(c + f * 26 * e + u * 34, f, v, (6, 6, 34), B)
        person(w, at_(t0, 0, 82)[0], at_(t0)[1], at_(t0)[2] * (-1 if k == 0 else 1), (A, B, A)[k], W.BLUE, (0.5, 1.4), 0.8)
    for m in range(7):                                            # and two in a boat, who should be at work
        t = 0.30 + 0.86 * m
        c, u, f, s = at_(t, 26 * (-1) ** m, 6)
        w.part = "skiff"
        for i in range(7):
            x = i - 3
            w.plate(c + f * 18 * x + u * (1.4 * x * x), u, f, (34 - 6 * abs(x), 10, 17), W.BLUE if m % 2 else C)
        for e in (-1, 1):
            person(w, c + f * 20 * e + u * 2, u, -f * e, (A, B)[e > 0], (C, W.BLUE)[e > 0], (0.6, 0.6), 0.6)
    w.part = "petal"
    for m in range(150):                                          # the river has got some too
        c, u, f, s = at_(2.39996 * m, 62 * math.sin(7.3 * m), 5)
        w.plate(c, W.unit(u + s * 0.2 * math.sin(m)), W.unit(f + s * math.sin(3 * m)), (9, 4, 14), B)


def country(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.60

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        if k % 3:
            home(w, d, f, (W.BLUE, C, A)[k % 7 % 3], (A, B, C)[k % 7 % 3], 1.35, 1 + k % 2, C if k % 7 % 3 != 1 else A)
        else:
            cherry(w, d * (rise(d) + 4), d, f, 0.95, k)
    spread(w, 96, clear, put)

    def paint(d, i, h):
        z = abs(d @ S)
        if z < 0.15:
            return ("river", W.BLUE if (i + h) % 3 else A, (i + h) % 3 == 0, 0)
        return ("grass", (C if d @ S > 0 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B, 0) if math.sin(5 * q) * math.cos(lat) > 0.3 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sheet(w)
    trees(w)
    others(w)
    river(w)
    country(w)
    core(w)
    air.fill(w, "note", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="brolly")
    land.first(w, "him", "slipper", "basket", "lantern", "hat", "arm", "man", "bridge", "skiff", "bough", "flower", "petal", "sheet", "window", "house", "roof", "wall", "river", "grass", "core", "core")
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
    "whole": look(S * 660 + F * 420 + UP * 900, UP * 540, 104, UP),
    "him": look(at_(0.12, -30, 150)[0], at_(-0.01, 150, 50)[0], 104, at_(0.05)[1]),
    "river": look(at_(1.40, 4, 92)[0], at_(0.7, 0, 100)[0], 108, at_(1.0)[1]),
    "under": look(at_(-0.50, 112, 60)[0], at_(-0.1, 140, 80)[0], 108, at_(-0.3)[1]),
    "over": look(at_(-0.5, 0, 460)[0], at_(0.25, 60, 40)[0], 106, F),
    "far": look(-S * 680 + F * 640 + UP * 700, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Twentymattresses", "cytoplasm": ("Firstline", "even"), "sky": "Pleats"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Alucita", "Charge", 4), ("Wasp", "Mass", 4), ("Triturus", "Space", 4), ("Equus", "Time", 2), ("LeafInsect", "Time", 4))]
HIVES = []

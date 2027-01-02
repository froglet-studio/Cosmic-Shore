"""A bookshop in a town that floods, where all the books are kept in bathtubs and a boat.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thedogsleepsinthebath"
SEED = 4517
NAME = "The Top Shelf Is for Books We Like"
DESCRIPTION = "A bookshop in a town that floods every winter, with the books kept in bathtubs, barrels and one long black boat down the middle of the shop, and a stair made of old books at the back door for looking at the canal."
ORIGIN = {
    "maker": "the last big flood, and the one before it",
    "today": "a boat that nobody was using",
    "needs": "a towel",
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
    return table(d, 470, 1.0)


def pile(w, c, n, k, seed, hue=None):
    """books, the way that books end up"""
    y = 0.0
    for m in range(n):
        q = 0.5 * math.sin(3.1 * m + seed)
        v = F * math.cos(q) + S * math.sin(q)
        t = 9 + 4 * ((m * 5 + seed) % 3)
        w.plate(c + UP * (y + t / 2), UP, v, ((30 + 4 * (m % 3)) * k, t * 0.93, (42 - 5 * (m % 2)) * k), hue if hue is not None and m % 3 else (A, C, B, W.BLUE)[(m * 3 + seed) % 4])
        y += t
    return y


def walls(w):
    n = 0
    for g in (-1, 1):
        for h in range(7):
            w.part = "shelf"
            for i in range(10):
                w.plate(G(-396 + 88 * i, 8 + 62 * h, 268 * g), UP, F, (46, 7, 86), W.BLUE)
            if h == 6:
                continue
            w.part = "book"
            for i in range(34):                                   # by subject, more or less
                n += 1
                if (n * 7) % 23 == 0:
                    continue
                hue = (C, A, B)[((i // 7) + h + (g > 0)) % 3]
                t = 0.22 if (n * 5) % 17 == 0 else 0.0
                hi = 44 - 7 * ((n * 3) % 4 == 0)
                w.plate(G(-428 + 25.6 * i, 14 + hi / 2 + 62 * h, 262 * g), S * g, W.unit(UP + F * t), (20, 34, hi), hue if n % 6 else W.BLUE)
    w.part = "beam"
    for i in range(6):
        for m in range(6):
            w.plate(G(-380 + 152 * i, 462, -230 + 92 * m), UP, S, (20, 22, 90), C)
        for z in (-120, 120):                                     # a lamp
            w.plate(G(-380 + 152 * i, 420, z), F, UP, (4, 4, 56), W.BLUE)
            hoop(w, G(-380 + 152 * i, 382, z), UP, F, 21, 7, 22, 6, (A,), tilt=0.6)


def boat(w):
    # it is down the middle, and nobody has ever tried to take it out again
    n = 19
    w.part = "boat"
    for i in range(n):
        x = i - (n - 1) / 2
        e = abs(x) / ((n - 1) / 2)
        y = 14 + 130 * max(0.0, e - 0.5) ** 2 * 2
        wd = 50 * (1 - e ** 2.6) + 7
        c = G(33 * x, y, 0)
        f = W.unit(F + UP * (0.012 * x * abs(x) * 0.5 if e > 0.5 else 0))
        w.plate(c, np.cross(f, S), f, (2 * wd, 9, 32), B)
        for g in (-1, 1):
            w.plate(c + S * (wd + 7) * g + UP * 21, W.unit(S * g - UP * 0.35), f, (42, 8, 32), B if i % 6 else C)
    for m in range(6):                                            # the comb on the front of it
        w.plate(G(326 + 6 * m - 1.4 * m * m, 96 + 27 * m, 0), S, UP, (30 if m % 2 else 17, 8, 24), W.BLUE)
    w.part = "stock"
    for i in range(11):
        for g in (-1, 1):
            if abs(i - 5) > 4 and g > 0:
                continue
            pile(w, G(-215 + 43 * i, 22, 21 * g if abs(i - 5) < 5 else 0), 6 + (i * 5 + g) % 6, 0.84, i * 2 + (g > 0))


def tubs(w):
    for k in range(10):
        g = 1 if k % 2 else -1
        c = G(-330 + 150 * (k // 2), 0, 168 * g)
        w.part = "tub"
        for y, r, t in ((22, 0.80, -0.35), (44, 0.96, -0.2)):
            for m in range(14):
                a = math.tau * (m + 0.5 * (y > 30)) / 14
                v = F * math.cos(a) * 55 + S * math.sin(a) * 33
                q = W.unit(F * math.cos(a) * 33 + S * math.sin(a) * 55)
                w.plate(c + v * r + UP * y, W.unit(q + UP * t), W.unit(np.cross(UP, q)), (23, 6, 20), W.BLUE)
        for e in (-1, 1):
            for z in (-1, 1):
                w.plate(c + F * 30 * e + S * 17 * z + UP * 5, UP, F, (11, 11, 11), C)
        if k == 7:                                                # this one is taken
            w.part = "dog"
            for m in range(4):
                hoop(w, c + F * (24 * m - 38) + UP * 48, F, UP, 17 - 2 * (m == 0), 7, 23, 7, (C,))
            w.plate(c + F * 56 + UP * 66, UP, F, (25, 22, 30), C)
            w.plate(c + F * 77 + UP * 61, UP, F, (14, 13, 15), W.BLUE)
            for z in (-1, 1):
                w.plate(c + F * 52 + S * 16 * z + UP * 60, S, UP, (15, 5, 26), B)
            continue
        w.part = "stock"
        for m in range(3):
            pile(w, c + F * (30 * m - 30) + UP * 26, 5 + (k + 2 * m) % 5, 0.66, k + 3 * m, (A, C, B)[k % 3])


def stair(w):
    # these ones got wet, and now they are a stair
    w.part = "step"
    for m in range(6):
        for z in range(3):
            c = G(-352 - 24 * m, 0, -44 + 44 * z)
            for h in range(2 * m + 1):
                w.plate(c + UP * (7 + 13.4 * h), UP, S, (23, 12, 40 - 4 * ((h + z) % 2)), (C, A, B, W.BLUE)[(h + z * 2 + m) % 4])
    person(w, G(-472, 150, 6), UP, -F, W.BLUE, C, (0.5, 0.6), 0.9)


def readers(w):
    n = 0
    for x, z, v in ((-250, 96, -S), (-120, -100, S), (60, 96, F), (190, -104, S), (330, 100, -S), (390, -60, -F), (420, 150, -F), (-60, 236, S), (130, -236, -S), (260, 236, S)):
        n += 1
        person(w, G(x, 5, z), UP, v, (A, C, B)[n % 3], (W.BLUE, B, C)[n % 3], (1.3, 1.3), 0.95)
        w.part = "stock"
        w.plate(G(x, 66, z) + v * 34, W.unit(UP - v * 0.8), np.cross(UP, v), (24, 5, 34), W.BLUE)
    w.part = "cat"
    for k, (x, y, z) in enumerate(((-40, 136, -21), (150, 128, 21), (-396, 404, 250), (236, 404, -250))):
        w.plate(G(x, y, z), UP, F, (17, 16, 34), (C, B, C, A)[k])
        w.plate(G(x + 23, y + 13, z), UP, F, (15, 15, 15), (C, B, C, A)[k])
        for m in range(3):
            w.plate(G(x - 24 - 5 * m, y + 6 + 13 * m, z), S, UP, (6, 6, 14), (C, B, C, A)[k])


def canals(w):
    def clear(d, x, z):
        return d @ UP > 0.36

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 5 == 0:                                            # striped poles to tie a boat to
            w.part = "pole"
            s = np.cross(d, f)
            for e in (-1, 1):
                for m in range(4):
                    w.plate(d * (rise(d) + 18 + 27 * m) + s * 30 * e, f, d, (11, 11, 26), C if m % 2 else W.BLUE)
            c = d * (rise(d) + 6)
            for i in range(7):
                x = i - 3
                w.plate(c + f * 24 * x + d * (1.6 * x * x), d, f, (28 - 5 * abs(x), 9, 23), B)
            return
        home(w, d, f, (B, C, W.BLUE, C)[k % 4], (C, B, C)[k % 3], 1.45, 2 + k % 2, A)
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("floor", W.BLUE if (i + h) % 2 else C, False, 0)
        return ("water", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 8 * ((i + h) % 2))
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(9 * lat + math.sin(4 * q)) > 0.3 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boat(w)
    tubs(w)
    stair(w)
    readers(w)
    walls(w)
    canals(w)
    core(w)
    air.fill(w, "book", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="chair")
    land.first(w, "dog", "cat", "hat", "arm", "man", "tub", "stock", "boat", "step", "book", "beam", "shelf", "pole", "window", "house", "roof", "wall", "floor", "water", "core", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 1130, UP * 690, 104, UP),
    "down": look(G(450, 170, 40), G(-200, 110, -10), 110, UP),
    "boat": look(G(250, 180, -90), G(60, 60, 20), 106, UP),
    "dog": look(G(210, 130, 60), G(130, 40, 170), 104, UP),
    "stair": look(G(-150, 200, 90), G(-430, 90, -10), 106, UP),
    "far": look(-F * 820 - S * 440 + UP * 960, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Arkworks", "cytoplasm": ("Puddle", "layers"), "sky": "Shallows"}
FLORA = [
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dytiscus", "Charge", 4), ("Anhinga", "Mass", 4), ("Waterscorpion", "Time", 4), ("Macrochelys", "Space", 4), ("Sunbittern", "Mass", 4))]
HIVES = []

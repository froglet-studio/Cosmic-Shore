"""A garden in November, where all the statues are being put into wooden boxes until the spring.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theywouldcatchcold"
SEED = 4530
NAME = "They Would Only Catch Cold"
DESCRIPTION = "A great garden on the first cold day, with a gardener going down the long avenue putting every statue into its own small wooden house until the spring. Half of them are in already. One is still holding out an arm, and they have had to cut a hole for it."
ORIGIN = {
    "maker": "the first morning that you can see your breath",
    "today": "sixty little wooden houses and a wheelbarrow",
    "needs": "the spring",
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
    return R + 10 + 26 * smooth(0.62, 0.95, abs(d @ S))


def statue(w, c, u, f, m, k=1.0):
    """somebody from a long time ago, with not very much on"""
    s = np.cross(u, f)
    w.part = "statue"
    b = c + u * 46 * k
    for e in (-1, 1):
        w.plate(b + (u * 24 + s * 9 * e + f * (6 * e if m % 2 else 0)) * k, f, u, (14 * k, 15 * k, 46 * k), W.BLUE)
    w.plate(b + u * 58 * k, f, W.unit(u + s * 0.12 * (-1) ** m), (31 * k, 20 * k, 22 * k), W.BLUE)
    w.plate(b + u * 82 * k, f, W.unit(u - s * 0.1 * (-1) ** m), (35 * k, 21 * k, 28 * k), W.BLUE)
    w.plate(b + u * 108 * k, f, u, (17 * k, 18 * k, 21 * k), W.BLUE)
    for e, a in ((-1, (2.6, 0.5, 1.6, 2.2)[m % 4]), (1, (0.4, 1.7, 2.7, 0.9)[m % 4])):
        v = W.unit(s * e * math.sin(a) - u * math.cos(a) + f * 0.25)
        w.plate(b + (u * 90 + s * 22 * e) * k + v * 24 * k, W.unit(np.cross(v, f)), v, (10 * k, 10 * k, 46 * k), W.BLUE)
    if m % 4 == 0:                                                # with a bow
        w.plate(b + (u * 128 - s * 20) * k, f, W.unit(u + s * 0.5), (6 * k, 6 * k, 44 * k), C)
    elif m % 4 == 1:                                              # with a cloth, just about
        w.plate(b + (u * 44 + f * 13) * k, f, W.unit(s + u * 0.4), (15 * k, 7 * k, 48 * k), A)
    w.part = "plinth"
    w.plate(c + u * 22 * k, f, u, (44 * k, 40 * k, 38 * k), C)
    w.plate(c + u * 43 * k, u, f, (54 * k, 6 * k, 54 * k), W.BLUE)


def box(w, c, u, f, hue, arm):
    """a house for one"""
    s = np.cross(u, f)
    w.part = "arm_"
    if arm:                                                       # they had to cut a hole for it
        v = W.unit(s + u * 0.3)
        w.plate(c + u * 116 + s * 60, np.cross(v, f), v, (11, 11, 44), W.BLUE)
        w.plate(c + u * 125 + s * 88, np.cross(v, f), v, (13, 9, 16), W.BLUE)
    w.part = "box"
    for h in range(3):
        for e in (-1, 1):
            if not (arm and e == 1 and h == 2):
                w.plate(c + s * 37 * e + u * (27 + 50 * h), s, u, (66, 7, 48), hue)
            w.plate(c + f * 37 * e + u * (27 + 50 * h), f, u, (66, 7, 48), hue if h != 1 else W.BLUE)
    w.part = "lid"
    for e in (-1, 1):
        w.plate(c + s * 23 * e + u * 170, W.unit(u + s * e * 0.8), f, (60, 7, 92), C if hue != C else B)


def avenue(w):
    n = 0
    for m in range(26):
        t = math.tau * m / 26
        for g in (-1, 1):
            n += 1
            c, u, f, s = at_(t, 122 * g, 2)
            v = -s * g
            done = (m * 7 + (g > 0) * 3) % 13 < 7
            if m == 0 and g > 0:
                done = False
            if done:
                box(w, c, u, v, (B, C)[(m // 2) % 2], (m * 2 + (g > 0)) % 9 == 4)
            else:
                statue(w, c, u, v, n)
            c, u, f, s = at_(t + math.pi / 26, 118 * g, 0)        # hedges cut into shapes in between
            w.part = "hedge"
            if n % 2:
                for i in range(4):
                    hoop(w, c + u * (16 + 27 * i), u, f, 26 - 6 * i, 8 - i, 27, 8, (B if n % 4 == 1 else A,), tilt=0.22)
            else:
                for i, r in enumerate((26, 18, 11)):
                    hoop(w, c + u * (18 + 38 * i), u, f, r, 8 - i, 28, 8, (B if n % 4 == 2 else A,))


def gardener(w):
    c, u, f, s = at_(0.02, 24, 0)
    w.part = "barrow"                                             # next
    w.plate(c + u * 34 + f * 52, W.unit(u - f * 0.12), f, (48, 8, 92), C)
    for e in (-1, 1):
        w.plate(c + u * 47 + f * 52 + s * 27 * e, s, f, (26, 6, 90), C)
        w.plate(c + u * 42 - f * 14 + s * 21 * e, s, f, (6, 6, 52), W.BLUE)
    hoop(w, c + u * 15 + f * 92, s, u, 13, 8, 9, 7, (B,))
    w.part = "statue"                                             # her head is on his coat
    w.plate(c + u * 56 + f * 38, u, f, (28, 20, 48), W.BLUE)
    w.plate(c + u * 66 + f * 6, u, f, (17, 17, 20), W.BLUE)
    w.plate(c + u * 62 + f * 82, W.unit(u - f * 0.3), W.unit(f + u * 0.3), (24, 16, 42), W.BLUE)
    w.plate(c + u * 82 + f * 48 + s * 12, s, W.unit(u + f * 0.4), (9, 9, 44), W.BLUE)
    person(w, c - f * 46, W.unit(u + f * 0.12), f, B, A, (0.9, 0.9), 1.25)
    w.part = "barrow"
    for k, (x, z) in enumerate(((0.21, -36), (0.30, 30))):        # and two of them are carrying a lid
        q, u, f, s = at_(x, 0, 0)
        for e in (-1, 1):
            person(w, q + s * 52 * e, u, f, (A, C)[k], W.BLUE, (1.6, 1.6), 1.0)
        w.part = "barrow"
        w.plate(q + u * 62 + f * 14, W.unit(u + f * 0.2), s, (54, 7, 96), (B, W.BLUE)[k])


def palace(w):
    w.part = "leafheap"
    for m in range(24):
        c, u, f, s = at_(math.tau * (m + 0.3) / 24, 62 * (-1) ** m, 0)
        for i in range(2):
            hoop(w, c + u * (9 + 15 * i), u, f, 22 - 11 * i, 7 - 2 * i, 21, 9, (C,), tilt=0.9)

    def clear(d, x, z):
        return abs(d @ S) < 0.44

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        w.part = "trunk"
        w.plate(c + d * 34, f, d, (17, 17, 64), W.BLUE)
        for e in (-1, 1):
            w.plate(c + d * 86 + s * 17 * e, f, W.unit(d + s * 0.6 * e), (10, 10, 54), W.BLUE)
        w.part = "leaf"                                           # most of it has come down already
        hue = (C, B, C)[k % 3] if d @ S > 0 else (C, A, B)[k % 3]
        for i in range(12):
            a = 2.39996 * i + k
            v = f * math.cos(a) + s * math.sin(a)
            o = W.unit(v + d * (0.4 + 0.5 * math.sin(3 * i)))
            w.plate(c + d * 124 + o * (44 + 8 * (i % 2)), o, np.cross(o, v + d * 0.01) if abs(o @ v) < 0.99 else s, (24, 7, 24), hue)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        z = abs(d @ S)
        if z < 0.19:
            return ("gravel", W.BLUE if (i + h) % 3 else C, (i + h) % 3 == 0, 0)
        return ("lawn", (A if d @ S > 0 else B) if (i + h) % 4 else (C if (i + h) % 8 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(4 * q + 3 * lat) > 0.6 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    gardener(w)
    avenue(w)
    palace(w)
    core(w)
    air.fill(w, "tree", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "arm_", "hat", "arm", "man", "statue", "barrow", "box", "lid", "plinth", "hedge", "leafheap", "trunk", "leaf", "gravel", "lawn", "core", "core")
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
    "next": look(at_(0.36, -62, 150)[0], at_(0.0, 30, 60)[0], 104, at_(0.2)[1]),
    "avenue": look(at_(-0.66, 10, 110)[0], at_(0.1, 0, 90)[0], 108, at_(-0.3)[1]),
    "row": look(at_(1.10, 20, 120)[0], at_(1.75, 110, 90)[0], 106, at_(1.4)[1]),
    "over": look(at_(-0.5, 0, 420)[0], at_(0.25, 0, 30)[0], 106, F),
    "far": look(-S * 680 + F * 640 + UP * 700, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Nothingtowear", "cytoplasm": ("Oakfall", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoleCricket", "Charge", 4), ("Mantid", "Space", 4), ("Badger", "Mass", 4), ("Helix", "Time", 4), ("Ichneumon", "Mass", 4))]
HIVES = []

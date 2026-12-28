"""A town in the middle of the night, with everybody in it walking in their sleep along the tops of the roofs.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "donotwakethem"
SEED = 4479
NAME = "Whatever You Do, Do Not Say Good Evening"
DESCRIPTION = "It happens about twice a year and it is nearly always a Tuesday. At ten past two all of the skylights open, and out they come, in their nightshirts, with their arms out in front of them. The baker goes first. They go up one side of a roof and down the other and over to next door on a washing line, and not one of them has ever put a foot wrong, because it is only when you are awake that you can fall off. The policeman is the only one who does not do it. He stands at the bottom with his hat off and turns round slowly. The cats have given up and gone indoors."
ORIGIN = {
    "maker": "nobody, they were asleep",
    "today": "roofs, skylights, a washing line and a Tuesday",
    "needs": "one policeman with his hat off",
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


def rise(d):
    return R + 8 + 0 * (d @ UP)


def at_(t, z, h=0.0):
    q = z / (R + 60)
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    f = W.unit(f - d * (f @ d))
    return d * (R + 10 + h), d, f, np.cross(d, f)


def floors(i, j):
    return 2 + (i * 7 + j * 5 + 20) % 3


NT = 26
ROWS = (-250, -92, 92, 250)


def house_(w, i, j):
    t = math.tau * i / NT
    z = ROWS[j]
    c, d, f, s = at_(t, z)
    n = floors(i, j)
    hue = W.BLUE if (i + j) % 2 else (B if j in (0, 3) else C)
    tile = C if j in (0, 3) else B
    high = 46 * n
    LONG, DEEP = 100.0, 66.0
    for h in range(n):
        for g in (-1, 1):
            w.part = "wall"
            for e in (-1, 1):
                w.plate(c + s * DEEP / 2 * g + f * 36 * e + d * (24 + 46 * h), s, d, (22, 8, 44), hue)
            w.plate(c + s * DEEP / 2 * g + d * (24 + 46 * h), s, d, (16, 8, 44), hue)
            for e in (-1, 1):
                w.part = "window"
                w.plate(c + s * (DEEP / 2 + 1) * g + f * 17 * e + d * (26 + 46 * h), s, d, (14, 5, 26), A if (i + j + h + e) % 4 == 0 else W.BLUE)
            w.part = "wall"
            w.plate(c + f * LONG / 2 * g + d * (24 + 46 * h), f, d, (DEEP - 8, 8, 44), hue)
    w.part = "tile"
    for g in (-1, 1):
        for e in (-1, 0, 1):
            if e == (1 if (i + j) % 2 else -1) and g == (1 if i % 2 else -1):       # they came out here
                w.part = "skylight"
                p = c + s * 22 * g + f * 35 * e + d * (high + 18)
                u = W.unit(d + s * g * 0.75)
                v = W.unit(np.cross(f, u))
                for m in (-1, 1):
                    w.plate(p + f * 14 * m, u, v, (6, 8, 42), W.BLUE)
                w.plate(p + u * 20 - v * 8 * g, W.unit(f + u * 0.3), u, (28, 4, 32), A)
                w.part = "tile"
                continue
            w.plate(c + s * 21 * g + f * 35 * e + d * (high + 18), W.unit(d + s * g * 0.75), f, (52, 8, 33), tile)
    w.part = "chimney"
    e = -1 if (i * 3 + j) % 2 else 1
    w.plate(c + s * 22 * (-1) ** j + f * 40 * e + d * (high + 44), f, d, (15, 15, 40), W.BLUE)
    return high + 41


def walkers(w):
    n = 0
    for j in range(4):
        for i in range(NT):
            t = math.tau * i / NT
            h = 46 * floors(i, j) + 40
            g = 1 if j % 2 else -1
            for e in ((-0.032, 0.05) if (i + j) % 3 else (0.0,)):
                n += 1
                c, d, f, s = at_(t + e, ROWS[j], h)
                person(w, c, d, f * g, A, W.BLUE, (1.55, 1.55), 1.12)
                w.part = "nightshirt"                             # they are all wearing one
                w.plate(c + d * 32, f, d, (36, 19, 38), A)
            # over to next door, on a washing line
            t2 = math.tau * (i + 1) / NT
            h2 = 46 * floors(i + 1 if i + 1 < NT else 0, j) + 40
            a, b = at_(t + 54 / (R + 160), ROWS[j], h - 2)[0], at_(t2 - 54 / (R + 160), ROWS[j], h2 - 2)[0]
            w.part = "line"
            L = float(np.linalg.norm(b - a))
            m_ = max(1, int(L / 40))
            for m in range(m_):
                stick(w, a + (b - a) * (m + 0.05) / m_, a + (b - a) * (m + 0.95) / m_, 4, 4, C)
            if n % 3 == 0 and L > 30:
                c, d, f, s = at_((t + t2) / 2, ROWS[j], (h + h2) / 2)
                person(w, c, d, f * g, A, W.BLUE, (1.55, 1.55), 1.0)
            elif L > 30:
                w.part = "wash"
                c = (a + b) / 2
                d = W.unit(c)
                w.plate(c - d * 17, np.cross(W.unit(b - a), d), d, (min(24, L * 0.5), 4, 27), (A, B, C)[n % 3])


def houses(w):
    for j in range(4):
        for i in range(NT):
            house_(w, i, j)


def lamps(w):
    for i in range(18):
        c, d, f, s = at_(math.tau * (i + 0.5) / 18, 0)
        w.part = "lamp"
        for m in range(2):
            w.plate(c + d * (24 + 42 * m), f, d, (7, 7, 40), W.BLUE)
        w.plate(c + d * 98, d, f, (17, 20, 17), A)
        w.plate(c + d * 114, d, f, (24, 6, 24), W.BLUE)
    c, d, f, s = at_(0.10, -12, 3)                                # the only one who does not
    person(w, c, d, W.unit(f + s * 0.6), B, W.BLUE, (0.5, 1.4), 1.2)


def moon(w):
    c = UP * 1010 + S * 330 - F * 250
    v = W.unit(-c)
    s = W.unit(np.cross(v, UP))
    u = np.cross(s, v)
    w.part = "moon"
    for m in range(7):
        a = math.pi * (m + 0.5) / 7
        r = 62 * math.sin(a)
        hoop(w, c + u * 62 * math.cos(a), u, s, r, max(5, int(r / 5)), 26, 7, (A, A, W.BLUE), tilt=math.cos(a) * 1.2)


def ends(w):
    """the two cold ends, where there are only trees"""
    for v in W.fibonacci(90):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if abs(d @ S) < 0.70:
            continue
        w.part = "tree"
        c = d * (R + 10)
        f = turned(d, F)
        w.plate(c + d * 20, f, d, (11, 11, 40), W.BLUE)
        for m in range(4):
            hoop(w, c + d * (48 + 17 * m), d, f, (21, 28, 25, 13)[m], 7, 18, 9, (A,), tilt=(-0.3, 0, 0.3, 0.7)[m])

    def paint(d, i, h):
        z = math.asin(max(-1.0, min(1.0, d @ S))) * (R + 60)
        if abs(z) < 46 or 140 < abs(z) < 205:
            return ("street", W.BLUE if (i + h) % 3 else A, False, 0)
        if abs(z) < 300:
            return ("yard", W.BLUE, False, 0)
        return ("land", C if (i + h) % 4 else B, True, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat < 0.2 else (B, 0))


def build(w):
    walkers(w)
    lamps(w)
    moon(w)
    houses(w)
    ends(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    walkers(w)
    lamps(w)
    moon(w)
    houses(w)
    ends(w)
    core(w)
    land.first(w, "nightshirt", "hat", "arm", "man", "line", "wash", "skylight", "chimney", "lamp", "moon", "tile", "window", "wall", "tree", "street", "yard", "land", "core", "core")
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
    "whole": look(-S * 700 + F * 560 + UP * 960, UP * 160, 104, UP),
    "roofs": look(at_(-0.32, 0, 290)[0], at_(0.35, 30, 170)[0], 104, at_(0, 0)[1]),
    "with": look(at_(-0.20, -40, 280)[0], at_(0.16, -92, 200)[0], 104, at_(0, 0)[1]),
    "street": look(at_(-0.36, 10, 70)[0], at_(0.12, -10, 90)[0], 104, at_(-0.1, 0)[1]),
    "over": look(at_(1.20, 170, 330)[0], at_(1.62, -60, 150)[0], 104, at_(1.4, 0)[1]),
    "far": look(S * 780 + UP * 900 + F * 240, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Wrongwayround", "cytoplasm": ("Spore", "clumps"), "sky": "Soot"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Charge", 4), ("Actias", "Mass", 4), ("SeaAngel", "Space", 4), ("Wisp", "Time", 4), ("Quetzal", "Charge", 4))]
HIVES = []

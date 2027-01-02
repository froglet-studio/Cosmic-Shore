"""A mountain and a feather, or two villages, on a seesaw.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seasawhills"
SEED = 4820
NAME = "Everybody to This End"
DESCRIPTION = "There are two villages on one plank. When the baker opens on this side, everybody comes over, and that side goes up. Everybody to this end, says the mayor. The church has had to be nailed down. On Sundays they sit still and it is level, and then somebody sneezes."
ORIGIN = {
    "maker": "two mayors",
    "today": "one plank and two villages",
    "needs": "everybody to sit still",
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


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


def rise(d):
    return R + 12


TH = 0.23
V = S * math.cos(TH) - UP * math.sin(TH)
O = UP * math.cos(TH) + S * math.sin(TH)
HUB = UP * (R + 292)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def L(x, y, z=0):
    """on the plank: y is how far along it"""
    return HUB + V * y + F * x + O * (16 + z)


def plank(w):
    n = 28
    for i in range(n):
        y = 1180 * ((i + 0.5) / n - 0.5)
        for j in range(-2, 3):
            w.part = "plank"
            w.plate(HUB + V * y + F * 46 * j, O, V, (44, 15, 1180 / n * 0.97), (B if y < 0 else C) if (i + 2 * j) % 5 else W.BLUE)
        for e in (-1, 1):
            w.part = "rail"
            w.plate(HUB + V * y + F * 122 * e + O * 8, F, V, (34, 13, 1180 / n * 0.97), W.BLUE if i % 4 == 0 else A)
        if i % 2:
            w.part = "beam"
            w.plate(HUB + V * y - O * 26, V, F, (30, 14, 212), W.BLUE)
    for h in range(6):                                            # what it goes up and down on
        q = 1 - h / 6.4
        for e in (-1, 1):
            for j in range(-2, 3):
                w.part = "stand"
                w.plate(P(48 * j, 150 * q * e, 16 + 41 * h), W.unit(S * e + UP * 0.6), W.unit(UP - S * 0.6 * e), (46, 14, 46), A if (j + h) % 3 else W.BLUE)
    w.part = "axle"
    for e in (-1, 1):
        hoop(w, HUB - O * 46 + F * 146 * e, F, UP, 26, 8, 30, 13, (C, W.BLUE), tilt=0)


def church(w, c, u, f, hue, nails):
    s = np.cross(u, f)
    for h in range(4):
        for a, b in ((f, 1), (f, -1), (s, 1), (s, -1)):
            w.part = "church"
            w.plate(c + a * b * 27 + u * (22 + 41 * h), a * b, u, (43, 11, 39), hue if h % 2 else W.BLUE)
    for h in range(4):
        w.part = "church"
        hoop(w, c + u * (186 + 31 * h), u, f, 32 - 8 * h, max(5, 8 - h), 33, 11, (A, A, W.BLUE), tilt=0.24)
    if nails:
        for g in (-1, 1):
            for e in (-1, 1):
                w.part = "nail"
                w.plate(c + f * 47 * g + s * 47 * e + u * 17, f, u, (8, 8, 34), W.BLUE)
                w.plate(c + f * 47 * g + s * 47 * e + u * 38, u, f, (26, 7, 26), C)


def villages(w):
    for e in (-1, 1):                                             # the two of them are exactly the same
        church(w, L(-52, 470 * e, 0), O, F, B if e > 0 else C, e < 0)
        for k, (x, y) in enumerate(((58, 520), (62, 426), (-72, 366), (66, 332), (-70, 268), (58, 238))):
            hue = ((B, W.BLUE) if e > 0 else (C, W.BLUE))[k % 2]
            hs(w, L(x, y * e), O, -F if x > 0 else F, hue, A if k % 2 else (C if e > 0 else B), 1 + (k % 3 == 0), 0.80, A)
    for k in range(19):                                           # everybody to this end
        y = 200 + 19.5 * k
        x = (4, -20, 22)[k % 3]
        w.part = "folk"
        person(w, L(x, y), W.unit(O * 0.6 + UP * 0.6), W.unit(V + F * 0.2 * math.sin(k)), (A, W.BLUE, B)[k % 3], (B, C, A)[k % 3], (1.6, 0.6) if k % 2 else (2.6, 1.0), 0.72)
    for k in range(5):                                            # and some who have only just heard
        w.part = "folk"
        person(w, L((-20, 24)[k % 2], -520 + 128 * k), W.unit(O * 0.6 + UP * 0.6), V, (A, C)[k % 2], B, (2.6, 1.6), 0.72)
    c = L(12, 566)                                                # new bread
    for m in range(4):
        w.part = "bread"
        hoop(w, c + O * (12 + 13 * m) + F * 30 * (m % 2) - F * 40, F, O, 10, 6, 40, 8, (C, W.BLUE), tilt=0)


def rest(w):
    plank(w)
    villages(w)
    for e in (-1, 1):                                             # a pond at one side, for if it goes wrong
        c, d, f, s = at_(0.0, 330 * e, 0)
        for m, r in enumerate((24, 62, 100)):
            n = max(5, round(math.tau * r / 38))
            for i in range(n):
                a = math.tau * (i + 0.5 * m) / n
                o = f * math.cos(a) + s * math.sin(a)
                p = W.unit(c + o * r)
                w.part = "pond"
                w.plate(p * (R + 24), W.unit(p + o * 0.12), W.unit(np.cross(o, p)), (35, 9, math.tau * r / n * 0.95), A if m < 2 else W.BLUE)
    for k in range(18):                                           # they have come to see
        t = (0.52 + 0.17 * (k % 3)) * (1 if k % 2 else -1)
        c, d, f, s = at_(t, 74 * (k // 2 % 6) - 190, 0)
        w.part = "folk"
        person(w, c, d, W.unit(turned(d, UP)), (B, C, W.BLUE)[k % 3], (C, B, B)[k % 3], (0.5, 2.7) if k % 4 == 0 else (0.6, 0.6), 1.05)

    def clear(d, x, z):
        return d @ UP > 0.80 or d @ UP > 0.2 and abs(d @ F) < 0.42 or d @ UP > 0.4 and abs(d @ S) < 0.5

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3 == 0:                                            # small ones, for one person each end
            s = np.cross(d, f)
            v = W.unit(s + d * 0.3 * (1 if k % 2 else -1))
            o = W.unit(np.cross(v, f)) if np.cross(v, f) @ d > 0 else -W.unit(np.cross(v, f))
            for m in range(6):
                w.part = "plank"
                w.plate(c + d * 52 + v * 34 * (m - 2.5), o, v, (36, 9, 32), (B, C)[m > 2])
            w.part = "stand"
            for e in (-1, 1):
                w.plate(c + d * 22 + s * 14 * e, W.unit(s * e + d * 0.6), W.unit(d - s * 0.6 * e), (34, 9, 42), A)
            w.part = "folk"
            for e in (-1, 1):
                person(w, c + d * 57 + v * 78 * e, d, -s * e, (C, B)[e > 0], (B, C)[e > 0], (1.4, 1.4), 0.7)
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (C, W.BLUE)[k % 2], (B, C)[k % 2], 1 + k % 2, 1.05, A)
        else:
            for h, r in ((0, 38), (1, 30), (2, 18)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
    spread(w, 158, clear, put)
    ground(w, rise, 50, lambda d, i, h: ("land", ((B if d @ S < 0 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if q < math.pi else B) if int((lat + 1.6) * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "leaf", "steps", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="house")
    land.first(w, "folk", "nail", "bread", "church", "window", "door", "house", "roof", "axle", "beam", "rail", "plank", "stand", "pond", "tree", "land", "core", "core")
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
    "whole": look(P(900, 120, 420), P(0, 0, 260), 106, UP),
    "along": look(HUB - V * 640 + O * 130 + F * 20, HUB + V * 300 + O * 60, 108, UP),
    "baker": look(HUB + V * 90 + O * 150, HUB + V * 500 + O * 40, 106, O),
    "under": look(P(260, -330, 40), HUB + V * 180, 112, UP),
    "high": look(HUB - V * 700 + O * 60 + F * 260, HUB - V * 420 + O * 50, 104, UP),
    "down": look(HUB - V * 330 + O * 330, HUB + V * 380, 106, O),
}
PARTS = {"nucleus": "Peel", "membrane": "Oneofyoumustgetout", "cytoplasm": ("Meadow", "even"), "sky": "Itsnottheweight"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kudu", "Charge", 2), ("Ankylosaur", "Space", 2), ("Stegosaur", "Time", 2), ("Dimetrodon", "Mass", 2), ("Vulture", "Time", 2))]
HIVES = []

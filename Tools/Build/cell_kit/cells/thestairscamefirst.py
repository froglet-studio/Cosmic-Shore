"""A street where the stairs have been delivered and the houses have not.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thestairscamefirst"
SEED = 4642
NAME = "The House Is Coming on Thursday"
DESCRIPTION = "There are nineteen lots of stairs standing up in a field, all going up to nothing. People have moved in anyway and sleep on the landings. They say good night and go up, and then they stand about. One has a front door at the top. A postman goes up and down all of them and he is getting very strong. Somebody has hung a picture on the sky. When the wind gets up they all come down to the bottom step and hold hands. Fly between them as they turn, and off the top of the tallest."
ORIGIN = {
    "maker": "a firm that sends things as they are finished",
    "today": "nineteen lots of stairs",
    "needs": "the houses, on Thursday",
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
    return R + 9 + 11 * math.sin(5 * (d @ X)) * math.cos(5 * (d @ Z))


def turning(w, d, f, r0, r1, n, up, a0, turn, hue, tread, k):
    """round and round, with nothing in the middle"""
    s = np.cross(d, f)
    c = d * rise(d)
    for i in range(n):
        q = a0 + turn * i
        o = f * math.cos(q) + s * math.sin(q)
        t = np.cross(d, o) * (1 if turn > 0 else -1)
        y = 14 + up * i
        w.part = "tread"
        m = max(1, round((r1 - r0) / 44))
        for j in range(m):
            r = r0 + (r1 - r0) * (j + 0.5) / m
            w.plate(c + d * y + o * r, d, o, (abs(turn) * r * 0.97 + 4, 8, (r1 - r0) / m * 0.95), tread if (i + j) % 3 else W.BLUE)
        w.part = "riser"
        w.plate(c + d * (y - up / 2) + o * (r0 + r1) / 2 - t * abs(turn) * (r0 + r1) / 4, t, d, (r1 - r0 - 8, 5, max(8, up - 9)), hue)
        w.part = "string"
        w.plate(c + d * (y + 2) + o * (r1 + 9), o, W.unit(t * abs(turn) * r1 + d * up), (30, 9, math.hypot(turn * r1, up) * 0.97), hue)
        if i % 2 == 0:
            w.part = "rail"
            w.plate(c + d * (y + 42) + o * (r1 + 9), o, d, (6, 6, 42), W.BLUE)
        w.part = "rail"
        w.plate(c + d * (y + 69) + o * (r1 + 9), o, W.unit(t * abs(turn) * r1 + d * up), (9, 9, math.hypot(turn * r1, up) * 0.95), C if hue != C else B)
    q = a0 + turn * n
    o = f * math.cos(q) + s * math.sin(q)
    return c + d * (14 + up * n) + o * (r0 + r1) / 2, o, np.cross(d, o) * (1 if turn > 0 else -1)


def landing(w, p, d, g, i, hue):
    """they say good night, and go up, and then they stand about"""
    s = np.cross(d, g)
    w.part = "landing"
    for a in range(2):
        for b in range(2):
            w.plate(p + g * (40 * a + 6) + s * (38 * b - 19), d, g, (36, 9, 38), W.BLUE if (a + b) % 2 else hue)
    q = p + g * 62
    kind = i % 5
    if kind == 0:                                                 # it opens, too
        w.part = "door"
        for e in (-1, 1):
            w.plate(q + s * 29 * e + d * 52, g, d, (9, 11, 94), W.BLUE)
        w.plate(q + d * 104, g, s, (12, 12, 70), W.BLUE)
        w.plate(q + d * 50 + s * 1, g, d, (46, 7, 88), C if hue != C else B)
        w.part = "person"
        person(w, p + g * 18 + d * 5, d, g, A, B, (1.6, 0.4), 0.85)
    elif kind == 1:
        w.part = "bed"
        for a in range(3):
            w.plate(p + g * 26 + s * (27 * a - 27) + d * 25, d, s, (42, 10, 26), C if a else W.BLUE)
        w.plate(p + g * 26 - s * 44 + d * 36, s, d, (42, 7, 46), B)
        w.part = "person"
        person(w, p + g * 26 + s * 26 + d * 36, W.unit(-s), d, W.BLUE, A, (0.2, 0.2), 0.62)
    elif kind == 2:                                               # hung on the sky
        w.part = "door"
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            w.plate(q + d * (76 + 27 * a) + s * 32 * b, g, d if b else s, (8, 8, 54 if b else 72), C)
        w.plate(q + d * 76, g, s, (44, 5, 54), A)
        w.part = "person"
        person(w, p + g * 14 + d * 5, d, g, B, C, (2.4, 0.5), 0.85)
    elif kind == 3:
        w.part = "person"
        person(w, p + g * 30 + d * 5 - s * 16, d, -g, C, B, (0.5, 0.5), 0.85)
        person(w, p + g * 34 + d * 5 + s * 18, d, W.unit(-g + s), A, W.BLUE, (0.5, 1.9), 0.6)
    else:
        w.part = "bed"
        w.plate(p + g * 34 + d * 26, d, s, (38, 8, 52), C)
        w.plate(p + g * 34 + d * 12, g, d, (9, 9, 20), W.BLUE)
        w.part = "person"
        person(w, p + g * 8 + d * 5, d, g, B, A, (1.3, 1.3), 0.85)


def straight(w, d, f, n, wide, hue, tread, i):
    s = np.cross(d, f)
    c = d * rise(d)
    for k in range(n):
        p = c + f * (27 * k - 13 * n) + d * (13 + 23 * k)
        w.part = "tread"
        for j in (-1, 1):
            w.plate(p + s * wide / 4 * j, d, s, (29, 8, wide / 2 * 0.95), tread if (k + j) % 3 else W.BLUE)
        w.part = "riser"
        w.plate(p - f * 14 - d * 12, f, s, (14, 5, wide - 9), hue)
        w.part = "string"
        v = W.unit(f * 27 + d * 23)
        for e in (-1, 1):
            w.plate(p + s * (wide / 2 + 6) * e, s, v, (28, 8, 34), hue)
            w.part = "rail"
            if k % 2 == 0:
                w.plate(p + s * (wide / 2 + 6) * e + d * 40, s, d, (6, 6, 42), W.BLUE)
            w.plate(p + s * (wide / 2 + 6) * e + d * 67, s, v, (9, 9, 33), C if hue != C else B)
            w.part = "string"
    w.part = "leg"
    top = c + f * (27 * n - 13 * n) + d * (13 + 23 * n)
    for e in (-1, 1):
        m = max(2, int(23 * n / 45))
        for h in range(m):
            w.plate(top + f * 30 + s * wide * 0.33 * e - d * (23 * n + 6) * (h + 0.5) / m, f, d, (12, 12, (23 * n + 6) / m * 0.92), W.BLUE if h % 2 else B)
    landing(w, top, d, f, i, hue)


def field(w):
    d = UP                                                        # this one is for the town hall
    p, o, t = turning(w, d, F, 88, 178, 46, 11.5, 0.4, 0.31, B, C, 0)
    landing(w, p, d, t, 0, B)
    w.part = "person"
    for i in range(9):                                            # going up it to bed
        k = 4 + 4.6 * i
        q = 0.4 + 0.31 * k
        o = F * math.cos(q) + S * math.sin(q)
        person(w, UP * rise(UP) + UP * (20 + 11.5 * k) + o * 133, UP, np.cross(UP, o), (A, W.BLUE, C)[i % 3], (B, C, A)[i % 3], (2.6, 0.5) if i % 2 else (0.7, 0.7), 0.85)
    k = 0
    for i in range(18):                                           # and these are for the street
        y = 1 - 2 * (i + 1.9) / 19.5
        q = 2.39996 * i + 0.5
        d = W.unit(UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(max(0, 1 - y * y)))
        if d @ UP > 0.8:
            d = W.unit(d - UP * 0.45)
        k += 1
        f = turned(d, F * math.cos(2 * i) + S * math.sin(2 * i) + UP * 0.3)
        hue, tread = (A, C, B)[k % 3], (B, W.BLUE, A)[k % 3]
        if i % 2:
            n = 19 + (i * 5) % 13
            p, o, t = turning(w, d, f, 20, 72, n, 13, i, 0.44 * (-1) ** (i // 2), hue, tread, i)
            landing(w, p, d, t, i, hue)
        else:
            straight(w, d, f, 9 + (i * 3) % 6, 82, hue, tread, i)
        w.part = "person"
        s = np.cross(d, f)                                        # waiting for the van
        g = W.unit(d + f * 0.24 * (1 if i % 2 else 0.05) + s * 0.25)
        person(w, g * (rise(g) + 5), g, turned(g, -s), (B, C, A)[i % 3], (C, A, B)[i % 3], (0.5, 2.8) if i % 3 else (1.5, 1.5), 0.95)


def rest(w):
    def paint(d, i, h):
        k = (math.floor(4 * (d @ X) + 9) + math.floor(4 * (d @ Z) + 9)) % 3
        return ("land", (A, B, C)[k] if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)
    w.part = "peg"                                                # it says so on all of these
    n = 90
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        q = 2.39996 * i
        d = UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - y * y)
        if d @ UP > 0.92:
            continue
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        w.plate(c + d * 22, f, d, (7, 7, 38), W.BLUE)
        w.plate(c + d * 47, f, np.cross(d, f), (20, 6, 35), C if i % 2 else B)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, B, C, W.BLUE)[int(((q / math.tau + (lat + 1.6) / 3.2 * 2) % 1) * 8) % 4], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    field(w)
    rest(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "person", "door", "bed", "rail", "landing", "string", "tread", "riser", "leg", "peg", "land", "core", "core")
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
    "whole": look(F * 760 + S * 620 + UP * 760, UP * 420, 104, UP),
    "up": look(UP * 520 + F * 20, UP * 1010 - F * 20, 106, S),
    "over": look(UP * 1080 + F * 260, UP * 700, 104, S),
    "between": look(at_(0.75, 100, 150)[0], at_(0.1, 0, 260)[0], 106, at_(0.4)[1]),
    "under": look(at_(-0.7, -60, 120)[0], at_(-0.1, 0, 330)[0], 106, at_(-0.4)[1]),
    "far": look(-F * 900 - S * 420 - UP * 260, -UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Trellis", "cytoplasm": ("Workbench", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Charge", 2), ("Hedgehog", "Mass", 3), ("Drongo", "Space", 4), ("Gallus", "Time", 4), ("Fox", "Time", 2))]
HIVES = []

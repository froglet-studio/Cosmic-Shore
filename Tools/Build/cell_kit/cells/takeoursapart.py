"""A railway with one track, a hundred little trains made of bamboo, and no rule about who goes first, except one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "takeoursapart"
SEED = 4521
NAME = "The One with Fewer People Gets Taken to Bits"
DESCRIPTION = "A bamboo platform on two axles, with a little engine, going down one bent railway line through the rice. When two of them meet, everybody gets off the one with fewer passengers, takes it apart, puts it in the grass, and puts it together again after the other has gone by."
ORIGIN = {
    "maker": "a railway that everybody else had finished with",
    "today": "bamboo, two axles and the engine out of a pump",
    "needs": "fewer people than the other one",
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
    return R + 12 - 8 * smooth(0.10, 0.16, z) + 40 * smooth(0.6, 0.95, z)


def track(w):
    w.part = "rail"
    n = 96
    for m in range(n):
        t = math.tau * m / n
        wob = 4 * math.sin(m * 1.9)
        for g in (-1, 1):                                         # it was straight once
            p, u, f, s = at_(t, 25 * g + wob, 23)
            w.plate(p, u, W.unit(f + s * 0.12 * math.cos(m * 1.9)), (8, 9, (R + 28) * math.tau / n * 0.96), C)
        if m % 2 == 0:
            for e in (0, 1):
                p, u, f, s = at_(t + e * math.tau / n * 1.0 + 0.01, wob * 0.5, 13)
                w.plate(p, u, s, (13, 7, 86), W.BLUE)


def truck(w, t, load, hue, run=1):
    """a floor, two axles and an engine off something else"""
    p, u, f, s = at_(t, 0, 0)
    f = f * run
    s = np.cross(u, f)
    c = p + u * 63
    w.part = "wheel"
    for x in (-1, 1):
        for g in (-1, 1):
            hoop(w, p + u * 41 + f * 50 * x + s * 25 * g, s, f, 11, 7, 8, 7, (W.BLUE,))
        w.plate(p + u * 41 + f * 50 * x, u, s, (8, 8, 40), C)
    w.part = "floor_"
    for i in range(10):
        w.plate(c + f * (17 * (i - 4.5)), u, s, (15.4, 9, 98), hue if i % 5 else W.BLUE)
    w.part = "engine"
    w.plate(c + u * 18 - f * 68, u, s, (26, 24, 34), B if hue != B else A)
    hoop(w, c + u * 40 - f * 68, u, f, 7, 6, 18, 5, (W.BLUE,))
    for i in range(load):
        x = 58 - 34 * (i // 2)
        q = c + u * 5 + f * x + s * (24 if i % 2 else -24)
        w.part = "rider"                                          # sitting down, holding on to nothing
        hh = (C, W.BLUE, A, B)[(i * 3 + load) % 4]
        w.plate(q + u * 22, f, u, (24, 14, 34), hh if hh != hue else W.BLUE)
        w.plate(q + u * 9 + f * 17, u, f, (22, 11, 22), hh if hh != hue else W.BLUE)
        w.plate(q + u * 49, f, u, (14, 14, 15), W.BLUE)
        w.plate(q + u * 60, u, f, (25, 6, 25), C if hue != C else B)


def meeting(w):
    truck(w, 0.21, 6, A, -1)
    # and these ones have only got four on it, so they are taking theirs to bits
    p, u, f, s = at_(-0.14, 0, 0)
    w.part = "floor_"
    v = W.unit(u * 0.75 + s * 0.66)
    for i in range(10):
        q = at_(-0.14, 70, 38)[0] + f * 17 * (i - 4.5)
        w.plate(q, np.cross(v, f), v, (15.4, 9, 98), C if i % 5 else W.BLUE)
    w.part = "wheel"
    for x, z in ((-0.30, 112), (-0.34, 74)):
        q, u, f, s = at_(x, z, 16)
        w.plate(q, u, s, (8, 8, 40), C)
        for g in (-1, 1):
            hoop(w, q + s * 25 * g, s, f, 11, 7, 8, 7, (W.BLUE,))
    w.part = "engine"
    q, u, f, s = at_(-0.02, 104, 22)
    w.plate(q, u, s, (26, 24, 34), B)
    for x, z, to in ((-0.24, 32, 1), (-0.05, 30, 1), (-0.05, 128, -1), (-0.22, 134, -1), (0.06, 84, -1)):
        q, u, f, s = at_(x, z, 14)
        person(w, q, W.unit(u + s * to * 0.2), s * to, (B, C, A, B, C)[int(z) % 5], (C, W.BLUE)[int(z) % 2], (1.5, 1.5), 1.0)
    for k in range(9):                                            # and the rest of them, in both directions
        truck(w, 0.72 + 0.575 * k, (4, 8, 6, 2)[k % 4], (B, C, A)[k % 3], 1 if k % 2 else -1)


def rice(w):
    n = 0
    for m in range(26):                                           # palms along the line
        t = math.tau * m / 26 + 0.1
        g = 1 if m % 2 else -1
        if -0.45 < t < 0.3 and g > 0:
            continue
        c, u, f, s = at_(t, 172 * g, 0)
        w.part = "palm"
        for i in range(5):
            w.plate(c + u * (22 + 38 * i) + s * 1.7 * i * i * g, f, W.unit(u + s * g * 0.09 * i), (13, 13, 36), W.BLUE)
        top = c + u * 206 + s * 30 * g
        for i in range(9):
            a = math.tau * i / 9 + m
            v = f * math.cos(a) + s * math.sin(a)
            w.plate(top + v * 30 + u * 6, W.unit(u - v * 0.2), v, (17, 5, 44), B)
            w.plate(top + v * 68 - u * 10, W.unit(u + v * 0.7), W.unit(v - u * 0.7), (14, 5, 38), B)

    def clear(d, x, z):
        return abs(d @ S) < 0.44

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 4 == 0:
            home(w, d, f, (C, A)[k // 4 % 2], B, 1.25, 1, W.BLUE)
            return
        if k % 4 == 1:                                            # a buffalo, who has seen it all before
            w.part = "buffalo"
            w.plate(c + d * 34, d, f, (36, 34, 72), W.BLUE)
            w.plate(c + d * 40 + f * 48, d, f, (22, 22, 28), W.BLUE)
            for g in (-1, 1):
                w.plate(c + d * 54 + f * 44 + s * 24 * g, d, W.unit(s * g + d * 0.5 - f * 0.3), (7, 7, 34), C)
                for e in (-1, 1):
                    w.plate(c + d * 9 + f * 24 * e + s * 12 * g, f, d, (9, 9, 18), W.BLUE)
            return
        w.part = "rice"
        for i in range(-2, 3):
            for h in range(-1, 2):
                w.plate(c + f * 25 * i + s * 30 * h + d * 15, f, d, (20, 5, 30), C if k % 4 == 2 else B)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        z = abs(d @ S)
        if z < 0.11:
            return ("bank", W.BLUE if (i + h) % 3 else C, (i + h) % 3 == 0, 0)
        return ("paddy", (C if d @ S < -0.3 else B if d @ S > 0.62 else A) if (i + h) % 6 else W.BLUE, (i + h) % 2 == 0, 4)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.16 or abs(abs(lat) - 0.8) < 0.12 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    meeting(w)
    track(w)
    rice(w)
    core(w)
    air.fill(w, "parcel", "train", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="sheep")
    land.first(w, "rider", "engine", "wheel", "hat", "arm", "man", "floor_", "rail", "buffalo", "palm", "rice", "window", "house", "roof", "wall", "bank", "paddy", "core", "core")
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
    "whole": look(S * 640 + F * 420 + UP * 920, UP * 560, 104, UP),
    "meeting": look(at_(0.50, 96, 150)[0], at_(-0.02, 44, 50)[0], 104, at_(0.2)[1]),
    "along": look(at_(1.05, 0, 120)[0], at_(0.55, 0, 30)[0], 108, at_(0.8)[1]),
    "bits": look(at_(-0.50, 150, 110)[0], at_(-0.10, 50, 40)[0], 104, at_(-0.3)[1]),
    "over": look(at_(-0.5, 0, 430)[0], at_(0.25, 0, 30)[0], 106, F),
    "far": look(-S * 660 - F * 620 + UP * 700, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Viaduct", "cytoplasm": ("Grain", "streams"), "sky": "Longwaydown"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mantid", "Mass", 4), ("SwordBill", "Space", 4), ("Spirobranchus", "Time", 4), ("Badger", "Charge", 4), ("StagBeetle", "Time", 4))]
HIVES = []

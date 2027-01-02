"""Fifty-two gold boats going down a river in rows, with bird's heads as high as houses and two thousand men singing the stroke.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fiftytwoboats"
SEED = 4512
NAME = "Nobody Is to Splash the King"
DESCRIPTION = "They live in a shed, and they come out about once in every ten years. The one in the middle is a swan. Her neck is four storeys high, and there is a ball of glass hanging from her beak, and it was all cut out of one tree. In front of her there is one with seven snakes, and one with a big red bird, and there are two thousand men in red coats and they have all got the same oar. There is a man who sings a line, and then all of them sing a line, and on the last word the gold comes up out of the water. They hold it there. Not one drop. The king is looking."
ORIGIN = {
    "maker": "a king who likes things done properly",
    "today": "two thousand red coats and one song",
    "needs": "ten years to get over it",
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
    if abs(d @ S) < 0.44:
        return R + 6 + 5 * math.sin(14 * math.atan2(d @ F, d @ UP) + 5 * (d @ S))
    return R + 22


def at_(t, z=0.0, y=0.0):
    """t down the river, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def barge(w, t0, z, n, hue, head, k=1.0):
    """a long gold boat, bent round the world, with a bird's head as high as a house"""
    st = 25 * k / R
    for i in range(n):
        x = i - (n - 1) / 2
        e = abs(x) / ((n - 1) / 2)
        c, u, f, s = at_(t0 + st * x, z, 6 + 30 * k * max(0.0, e - 0.55) ** 1.6 * 2.2)
        wd = 17 * k * (1 - 0.55 * max(0.0, e - 0.5) * 2)
        w.part = "hull"
        w.plate(c, u, f, (2 * wd, 8, 24 * k), hue)
        for g in (-1, 1):
            w.plate(c + s * (wd + 3) * g + u * 11 * k, W.unit(s * g - u * 0.4), f, (18 * k, 7, 24.5 * k), hue if (i % 4) else W.BLUE)
        if 1 < i < n - 3:
            for g in (-1, 1):                                     # and they have all got the same oar
                w.part = "rower"
                w.plate(c + s * wd * 0.5 * g + u * 18 * k, f, u, (12 * k, 11 * k, 20 * k), C if hue != C else B)
                w.plate(c + s * wd * 0.5 * g + u * 34 * k, f, u, (9 * k, 9 * k, 9 * k), W.BLUE)
                w.part = "oar"
                v = W.unit(s * g + u * 0.42 - f * 0.12)           # they hold it there
                p = c + s * (wd + 4) * g + u * 24 * k
                w.plate(p + v * 24 * k, W.unit(np.cross(v, f)), v, (4.5, 4.5, 46 * k), C if hue != C else W.BLUE)
                w.plate(p + v * 58 * k, W.unit(np.cross(v, f)), v, (11 * k, 5, 22 * k), C if hue != C else W.BLUE)
    c, u, f, s = at_(t0 + st * (n / 2 + 0.1), z, 30 * k)
    w.part = "neck"
    if head == "swan":
        pts = [(0, 0), (18, 26), (26, 58), (20, 92), (6, 122), (4, 154), (20, 180), (46, 184)]
    else:
        pts = [(0, 0), (14, 24), (22, 52), (26, 82), (34, 108)]
    q = lambda p: c + (f * p[0] + u * p[1]) * k
    for a, b in zip(pts, pts[1:]):
        v = W.unit(q(b) - q(a))
        w.plate((q(a) + q(b)) / 2, s, v, (18 * k, 17 * k, float(np.linalg.norm(q(b) - q(a))) * 1.02), hue)
    h = q(pts[-1])
    w.plate(h + f * 15 * k, u, f, (20 * k, 20 * k, 30 * k), hue)
    w.plate(h + f * 40 * k - u * 5 * k, u, W.unit(f - u * 0.3), (12 * k, 9 * k, 26 * k), C if hue != C else W.BLUE)
    for g in (-1, 1):
        w.plate(h + f * 18 * k + s * 12 * k * g + u * 4 * k, s, f, (7 * k, 4, 9 * k), B if hue != B else W.BLUE)
    w.plate(h + u * 19 * k, s, W.unit(u - f * 0.4), (15 * k, 6, 26 * k), C if hue != C else B)
    if head == "swan":                                            # there is a ball of glass hanging from her beak
        for m in range(3):
            w.plate(h + f * 47 * k - u * (18 + 15 * m) * k, f, u, (4, 4, 14 * k), W.BLUE)
        hoop(w, h + f * 47 * k - u * 66 * k, u, f, 10 * k, 7, 20 * k, 6, (A,))
    elif head == "snakes":
        for g in (-3, -2, -1, 1, 2, 3):
            v = W.unit(u + s * 0.34 * g + f * 0.2)
            for m in range(3):
                w.plate(q(pts[2]) + v * (20 + 26 * m) * k, f, W.unit(v + f * 0.12 * m), (11 * k, 11 * k, 25 * k), hue)
            w.plate(q(pts[2]) + v * 94 * k + f * 14 * k, u, f, (12 * k, 11 * k, 24 * k), C if hue != C else B)
    elif head == "bird":
        for g in (-1, 1):
            for m in range(4):
                v = W.unit(s * g + u * (0.9 - 0.3 * m) - f * 0.5)
                w.plate(q(pts[1]) + v * 40 * k - f * 9 * m * k, W.unit(np.cross(v, f)), v, (15 * k, 5, 60 * k), B if hue != B else C)


def fleet(w):
    barge(w, 0.02, 0, 19, C, "swan", 1.5)                         # the one in the middle is a swan
    w.part = "pavilion"
    c, u, f, s = at_(-0.06, 0, 18)
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(c + f * 34 * e + s * 17 * g + u * 46, f, u, (6, 6, 72), W.BLUE)
    for m in range(4):
        w.plate(c + u * (88 + 17 * m), u, f, (58 - 13 * m, 13, 92 - 21 * m), B if m % 2 else A)
    w.plate(c + u * 168, f, u, (7, 7, 44), C)
    barge(w, 0.70, -92, 13, B, "snakes", 1.05)
    barge(w, 0.70, 92, 13, B, "bird", 1.05)
    barge(w, -0.74, -92, 13, A, "bird", 1.05)
    barge(w, -0.74, 92, 13, A, "snakes", 1.05)
    k = 0
    for m in range(7):                                            # in rows
        t = 1.46 + 0.56 * m
        for z in (-134, 0, 134):
            k += 1
            if t > 5.0:
                continue
            barge(w, t + (0.16 if z == 0 else 0), z, 9, (C, A, C, B)[(m + (z == 0)) % 4], "plain", 0.86)


def banks(w):
    n = 0
    for g in (-1, 1):
        for m in range(40):
            t = -1.5 + 3.0 * m / 39
            c, u, f, s = at_(t, 232 * g + 9 * math.sin(3 * m) * g, 14)
            n += 1
            person(w, c, u, -s * g, (B, A, W.BLUE)[n % 3], (C, W.BLUE)[n % 2], (0.5, 0.5) if n % 4 else (2.5, 2.5), 0.66)

    def clear(d, x, z):
        return abs(d @ S) < 0.60

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 2 == 0:                                            # a temple with a roof in three goes
            w.part = "temple"
            for m in range(3):
                w.plate(c + d * (20 + 34 * m), d, f, (74 - 20 * m, 22, 74 - 20 * m), W.BLUE)
                for g in (-1, 1):
                    w.plate(c + d * (44 + 34 * m) + s * (25 - 7 * m) * g, W.unit(d + s * g * 0.9), f, (60 - 15 * m, 7, 96 - 24 * m), C if m % 2 else A)
            for m in range(3):
                w.plate(c + d * (134 + 25 * m), f, d, (15 - 5 * m, 15 - 5 * m, 24), C)
        else:
            w.part = "bell"
            for m in range(6):
                hoop(w, c + d * (14 + 25 * m), d, f, (42, 40, 30, 20, 12, 6)[m], (10, 10, 8, 6, 5, 4)[m], 26, 8, (C if m % 2 else W.BLUE,), tilt=0.3)
    spread(w, 92, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.43:
            return ("river", A if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 8)
        return ("bank", (C if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 62, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(7 * lat) > 0 else (W.BLUE, 0))


def build(w):
    fleet(w)
    banks(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    fleet(w)
    banks(w)
    core(w)
    air.fill(w, "boat", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "neck", "rower", "oar", "hat", "arm", "man", "pavilion", "hull", "bell", "temple", "river", "bank", "core", "core")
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
    "whole": look(S * 640 + F * 420 + UP * 900, UP * 560, 104, UP),
    "head": look(at_(0.78, 40, 130)[0], at_(0.2, 0, 110)[0], 106, at_(0.5)[1]),
    "between": look(at_(1.02, 0, 60)[0], at_(0.4, 0, 90)[0], 108, at_(0.7)[1]),
    "oars": look(at_(-0.40, 118, 120)[0], at_(0.3, 30, 60)[0], 106, at_(0)[1]),
    "over": look(at_(-0.25, 0, 400)[0], at_(0.35, 0, 0)[0], 108, F),
    "far": look(-S * 700 - F * 560 + UP * 700, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lilypads", "cytoplasm": ("Backwardsonpurpose", "layers"), "sky": "Wasburied"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "CobraLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Agapornis", "Time", 4), ("Egret", "Mass", 4), ("Spoonbill", "Space", 5), ("Matamata", "Charge", 4), ("FlyingFrog", "Time", 3))]
HIVES = []

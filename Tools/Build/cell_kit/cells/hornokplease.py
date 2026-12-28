"""Lorries painted all over with peacocks and tigers, going up a pass with no edge to it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hornokplease"
SEED = 4555
NAME = "He Has Painted Everything but the Tyres"
DESCRIPTION = "A road cut into the side of a mountain, wide enough for one and a half lorries, and on it two hundred lorries carved, mirrored and painted from top to bottom with tigers, eyes, aeroplanes and lakes, all with a wooden crown on and chains with bells along the bottom. Fly up the pass along the outside."
ORIGIN = {
    "maker": "painters, carvers, and a man who only does eyes",
    "today": "two hundred lorries and one way up",
    "needs": "the one coming down to go back a bit",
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


HIGH = 128.0


def rise(d):
    z = math.asin(max(-1.0, min(1.0, d @ S))) * R
    t = math.atan2(d @ F, d @ UP)
    if z < -62:
        return R + HIGH + 14 * smooth(62, 260, -z) * math.sin(5 * t)
    if z < 64:
        return R + HIGH
    return R + 4 + (HIGH - 4) * (1 - smooth(64, 150, z)) + 44 * smooth(320, 620, z) * (1 + 0.4 * math.sin(6 * t))


def on_(t, z, y=0.0):
    """along the pass, across it, and up from the road"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    u = UP * math.cos(t) + F * math.sin(t)
    f = F * math.cos(t) - UP * math.sin(t)
    return u * ((R + HIGH + 7) + y) + S * z * (R + HIGH) / R, u, f


def lorry(w, t, z, way, n):
    c, u, f = on_(t, z)
    f = f * way
    s = np.cross(u, f)
    body, trim, third = ((C, A, B), (B, C, A), (A, B, C), (C, B, A))[n % 4]

    def L(x, y, q=0.0):
        return c + f * x + u * y + s * q
    w.part = "wheel"
    for x in (-38, -14, 40):
        for e in (-1, 1):
            hoop(w, L(x, 11, 19 * e), s, u, 8, 6, 9, 6, (W.BLUE,))
    w.part = "panel"                                              # every bit of it, and then a bit more
    for e in (-1, 1):
        for i in range(6):
            for h in range(5):
                edge = i in (0, 5) or h in (0, 4)
                eye = (i - 2.5) ** 2 + (h - 2) ** 2 < 1.0
                hue = trim if edge else third if eye else (body if (i + h + n) % 2 else W.BLUE)
                w.plate(L(-49 + 13 * i, 29 + 13 * h, 26 * e), s, f, (12.2, 6, 12.2), hue)
    for i in range(3):
        for h in range(5):
            w.plate(L(-58, 29 + 13 * h, 15 * (i - 1)), f, s, (12.2, 6, 14), third if i == 1 and 0 < h < 4 else trim)
    w.part = "sack"
    for i in range(6):
        for q in (-1, 1):
            w.plate(L(-46 + 13 * i, 92 + 6 * math.sin(i * 2 + n), 12 * q), W.unit(u + s * 0.3 * q), f, (22, 13, 12), W.BLUE if (i + q) % 3 else body)
    w.part = "cab"
    for e in (-1, 1):
        w.plate(L(40, 34, 25 * e), s, f, (27, 7, 30), body)
        w.plate(L(40, 74, 25 * e), s, f, (11, 7, 30), trim)
    w.plate(L(57, 32), f, s, (24, 7, 46), trim)
    w.plate(L(59, 24, 0), f, s, (9, 5, 50), W.BLUE)
    w.part = "crown"                                              # and a crown on, for the bridges to look out for
    for i in range(5):
        q = 13 * (i - 2)
        h = 34 - 4 * abs(i - 2)
        w.plate(L(50 + 9, 80 + h / 2, q), W.unit(f + u * 0.22), u, (12, 6, h), (trim, third, body, third, trim)[i])
        w.plate(L(64, 80 + h + 5, q), W.unit(f + u * 0.22), u, (8, 6, 8), A if trim is not A else C)
    w.plate(L(42, 86), u, s, (24, 6, 48), body)
    w.part = "bell"
    for i in range(9):
        w.plate(L(59, 12 + 2 * (i % 2), 6 * (i - 4)), f, u, (4, 4, 11), A if i % 2 else W.BLUE)
    for e in (-1, 1):
        for i in range(5):
            w.plate(L(-48 + 15 * i, 17 + 2 * (i % 2), 29 * e), s, u, (5, 4, 9), A if i % 2 else C)
    w.part = "man"
    if n % 3 == 0:                                                # his mate, on the roof
        person(w, L(12, 88, 0), u, f, (A, C)[n % 2], W.BLUE, (2.5, 0.4), 0.42)


def pass_(w):
    n = 0
    for i in range(24):
        t = math.tau * (i + 0.12 * math.sin(3 * i)) / 24
        if i in (7, 15):
            continue
        n += 1
        lorry(w, t, 24, 1, n)
        if i % 5 == 2:                                            # somebody will have to go back
            n += 1
            lorry(w, t + 0.02, -34, -1, n)
    w.part = "stone"
    for i in range(130):                                          # painted white, so that you know where it stops
        t = math.tau * i / 130
        c, u, f = on_(t, 62)
        w.plate(c + u * 5, S, f, (13, 9, 14), W.BLUE if i % 2 else C)


def cliff(w):
    w.part = "cliff"
    for h in range(9):
        r0 = R + HIGH + 16 + 30 * h
        n = int(math.tau * r0 / 47)
        for i in range(n):
            t = math.tau * (i + 0.5 * (h % 2)) / n
            top = 5.6 + 2.8 * math.sin(3 * t + 0.7) + 1.0 * math.sin(11 * t)
            if h > top:
                continue
            u = UP * math.cos(t) + F * math.sin(t)
            f = F * math.cos(t) - UP * math.sin(t)
            z = -(84 + 7 * h + 12 * math.sin(7 * t + h) + 5 * math.sin(23 * t))
            w.plate(u * r0 + S * z, W.unit(S + u * 0.3 + f * 0.35 * math.sin(5 * i + h)), f, (31, 12, 45), B if (2 * i + 3 * h) % 5 else W.BLUE)
    w.part = "fall"
    for t in (1.83, 3.93):                                        # it comes down on to the road, and is free
        u = UP * math.cos(t) + F * math.sin(t)
        f = F * math.cos(t) - UP * math.sin(t)
        for h in range(10):
            for g in (-1, 0, 1):
                w.plate(u * (R + HIGH + 18 + 26 * h) + S * (-58 - 6 * h) + f * 15 * g, W.unit(S + u * 0.25), u, (13, 5, 24), A if (h + g) % 3 else W.BLUE)
    w.part = "tea"
    for k, t in enumerate((1.98, 4.08)):
        c, u, f = on_(t, -52)
        for i in range(5):
            w.plate(c + u * 62 + f * (24 * (i - 2)), W.unit(u + S * 0.2), S, (22, 6, 44), (C, A)[i % 2])
            w.plate(c + u * 20 + f * 24 * (i - 2) + S * 14, S, f, (20, 7, 22), W.BLUE)
        for g in (-1, 1):
            stick(w, c + f * 54 * g + S * 18, c + f * 54 * g + S * 18 + u * 60, 6, 6, W.BLUE)
        w.part = "man"
        for i in range(4):
            person(w, c + f * (22 * (i - 1.5)) - S * 4, u, S, (A, C, B)[i % 3], (C, W.BLUE)[i % 2], (1.6, 0.4), 0.6)
        w.part = "tea"


def below(w):
    def clear(d, x, z):
        return z < 190

    def put(k, d, x, z):
        f = turned(d, S)
        if k % 5 == 0:
            home(w, d, f, (C, W.BLUE)[k % 2], B, 0.95, 1, A)
            return
        c = d * rise(d)
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (18 + 22 * h), d, f, (20, 14, 7)[h], (5, 5, 4)[h], 24, 7, ((C, B)[k % 3 == 0], W.BLUE) if h % 2 else ((C, B)[k % 3 == 0],), tilt=0.7)
    spread(w, 210, clear, put)
    w.part = "river"
    for i in range(110):
        t = math.tau * i / 110
        z = 172 + 12 * math.sin(4 * t)
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
        w.plate(d * (R + 14), d, F * math.cos(t) - UP * math.sin(t), (32, 6, 27), A)

    def paint(d, i, h):
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -78 < z < 70:
            return ("road", W.BLUE if (i + h) % 4 else C, False, 0)
        if z <= -78:
            return ("back", B if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("valley", C if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(6 * q)) < 0.35 and abs(math.sin(6 * lat)) > 0.4 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pass_(w)
    cliff(w)
    below(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, 18, 4, second="bell")
    land.first(w, "hat", "arm", "man", "bell", "wheel", "crown", "panel", "cab", "sack", "fall", "tea", "stone", "cliff", "river", "window", "house", "roof", "tree", "road", "back", "valley", "core", "core")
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
    "whole": look(F * 380 + S * 760 + UP * 860, UP * 420, 104, UP),
    "road": look(on_(-0.16, -6, 120)[0], on_(0.4, 10, 40)[0], 104, UP),
    "side": look(on_(0.9, 190, 60)[0], on_(1.08, 20, 50)[0], 104, on_(1.0, 0)[1]),
    "fall": look(on_(1.62, 70, 90)[0], on_(1.86, -50, 90)[0], 108, on_(1.74, 0)[1]),
    "down": look(on_(3.2, -40, 210)[0], on_(3.5, 60, -40)[0], 106, on_(3.3, 0)[1]),
    "far": look(-F * 600 + S * 780 + UP * 380, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Butterflies", "cytoplasm": ("Upstairswindows", "streams"), "sky": "Verylikeher"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Mass", 2), ("Hornet", "Charge", 4), ("Paradisaea", "Space", 4), ("FlyingFrog", "Time", 3), ("Salamander", "Charge", 4))]
HIVES = []

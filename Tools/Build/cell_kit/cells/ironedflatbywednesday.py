"""Mountains being ironed flat, with an iron as big as a ferry.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "ironedflatbywednesday"
SEED = 4608
NAME = "It Gets into the Corners"
DESCRIPTION = "A gentleman in Holland said how nice it would be. So they start at one end, with a damp cloth on, and it goes over the foothills with no trouble at all, and there is a lot of steam. It is the big ones that are difficult. They come up again behind you if you do not press. There are eleven people on the handle and one with a bottle of water, and a goat that has had to move four times. Fly along in front of the point of it, through the ones that are left."
ORIGIN = {
    "maker": "a gentleman in Holland",
    "today": "one iron, and a damp cloth",
    "needs": "somebody to do the collars",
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


PEAK = []
for i_ in range(26):
    t_ = 0.86 + 1.72 * ((i_ * 0.618) % 1)
    PEAK.append((t_, 330 * math.sin(2.4 * i_ + 0.4), 90 + 120 * ((i_ * 0.37) % 1), 64 + 40 * ((i_ * 0.29) % 1)))


def rise(d):
    return R + 10 + 3 * math.sin(9 * math.atan2(d @ F, d @ UP))


def mountains(w):
    """the ones that are left"""
    for k, (t, z, high, fat) in enumerate(PEAK):
        p, d, f, s = at_(t, z, 0)
        b = d * (R + 6)
        n = int(high / 33) + 3
        for h in range(n):
            r = fat * (1 - h / n) ** 0.85 + 5
            m = max(5, int(math.tau * r / 40))
            snow = h >= n - 2
            w.part = "snow" if snow else "rock"
            hoop(w, b + d * (17 + 33 * h) + f * 6 * math.sin(h + k), d, f, r, m, 38, 12, (W.BLUE, W.BLUE, A) if snow else ((B, B, W.BLUE), (C, B), (B, C, B, W.BLUE))[(h + k) % 3], tilt=0.55, off=0.5 * (h % 2) + 0.1 * k)


T0 = 0.18                                                         # where the middle of the iron is


def outline(x):
    """half the width of it, x from the back to the point"""
    return 128 * math.sqrt(max(0.0, 1 - max(0.0, (x + 90) / 300) ** 2))


def I(x, y, z):
    p, d, f, s = at_(T0, 0, 0)
    return d * (R + 58 + y) + f * x + s * z


def iron(w):
    p, d, f, s = at_(T0, 0, 0)
    w.part = "sole"
    for i in range(10):
        x = -194 + 42 * i
        half = outline(x)
        m = max(1, int(half / 42 + 0.5))
        for j in range(-m, m + 1):
            z = j * half / (m + 0.5)
            w.plate(I(x, 0, z), d, f, (half / (m + 0.5) * 0.97, 13, 41), W.BLUE if (i + j) % 4 else A)
    w.part = "body"
    for h in range(4):
        k = 0.95 - 0.1 * h - 0.05 * (h == 3)
        n = 26
        P = []
        for i in range(n + 1):
            a = -1 + 2 * i / n
            x = 210 - 408 * abs(a) ** 0.8 if abs(a) < 1 else -198
            P.append((x * k - 8 * h, outline(min(209, x)) * math.copysign(1, a) * k))
        for (x0, z0), (x1, z1) in zip(P, P[1:]):
            a, b = I(x0, 24 + 34 * h, z0), I(x1, 24 + 34 * h, z1)
            v = W.unit(b - a)
            o = np.cross(v, d)
            o = o if o @ ((a + b) / 2 - I(-40, 24, 0)) > 0 else -o
            w.plate((a + b) / 2, W.unit(o + d * 0.3), v, (33, 12, np.linalg.norm(b - a) * 0.97), (C, C, C, W.BLUE)[h] if h != 1 else A)
        for j in range(5):                                        # the back of it
            z = (j - 2) * 50 * k
            w.plate(I(-198 * k - 8 * h, 24 + 34 * h, z), f, s, (33, 12, 49 * k), C if h != 1 else A)
    w.part = "top"
    for i in range(7):
        x = -142 + 42 * i
        half = outline(x) * 0.62
        for j in (-1, 0, 1):
            w.plate(I(x, 157, j * half * 0.66), d, f, (half * 0.64, 11, 41), C if (i + j) % 3 else W.BLUE)
    w.part = "handle"
    for x in (-120, 60):
        for h in range(3):
            hoop(w, I(x, 176 + 33 * h, 0), d, f, 17, 7, 32, 8, (B, W.BLUE) if h % 2 else (B,))
    for i in range(8):
        hoop(w, I(-152 + 35 * i, 288, 0), f, d, 23, 8, 34, 9, (B, B, W.BLUE) if i % 3 == 0 else (B,), off=0.5 * (i % 2))
    w.part = "dial"
    hoop(w, I(118, 176, 0), d, f, 27, 9, 17, 9, (A, W.BLUE))
    w.part = "flex"                                               # it goes a long way back
    for i in range(46):
        a = (T0 - 0.4 - 0.05 * i)
        p0 = at_(a, 40 * math.sin(0.5 * i), 40 + 250 * math.exp(-i / 5))[0]
        p1 = at_(a - 0.05, 40 * math.sin(0.5 * (i + 1)), 40 + 250 * math.exp(-(i + 1) / 5))[0]
        stick(w, p0, p1, 13, 13, W.BLUE if i % 3 else C)


def crew(w):
    p, d, f, s = at_(T0, 0, 0)
    w.part = "presser"                                            # eleven on the handle
    for i in range(11):
        e = 1 if i % 2 else -1
        person(w, I(-132 + 24 * i, 164, 50 * e), d, -s * e, (A, W.BLUE, B)[i % 3], (B, C, A)[i % 3], (2.5, 2.5), 0.78)
    w.part = "sprayer"
    p, d, f, s = at_(T0 + 0.62, 60, 0)
    c = d * rise(d)
    person(w, c, d, f, B, C, (1.5, 1.5), 1.05)
    hoop(w, c + d * 74 + f * 44, d, f, 13, 7, 27, 6, (A, W.BLUE))
    w.part = "drop"
    for i in range(22):
        q = 2.4 * i
        w.plate(c + d * (92 + 30 * math.sin(q)) + f * (72 + 7 * i) + s * 34 * math.cos(q) * (i / 22), d, f, (6, 6, 13), A if i % 2 else W.BLUE)
    w.part = "goat"                                               # who has had to move four times
    p, d, f, s = at_(T0 + 0.56, -56, 0)
    c = d * rise(d)
    w.plate(c + d * 38, d, f, (22, 24, 50), W.BLUE)
    for x in (-17, 17):
        for e in (-1, 1):
            w.plate(c + f * x + s * 8 * e + d * 13, f, d, (7, 7, 25), W.BLUE)
    w.plate(c + f * 34 + d * 58, W.unit(f - d), W.unit(f * 0.8 + d), (14, 15, 34), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 34 + s * 7 * e + d * 86, f, W.unit(d - f * 0.5), (5, 5, 24), C)
    w.part = "steam"
    for i in range(17):
        q = math.tau * i / 17
        if math.cos(q) > 0.35 or i % 2:
            continue                                              # it comes out at the back
        x, z = -40 + 262 * math.cos(q), 172 * math.sin(q)
        dd = W.unit(I(x, 0, z))
        for h in range(3):
            g = 17 + 9 * h
            hoop(w, dd * (R + 44 + 46 * h + 14 * math.sin(3 * i)) + W.unit(turned(dd, f * math.cos(q) + s * math.sin(q))) * 21 * h, dd, f, g, 6 + h, g * 0.8, 6, (W.BLUE, A), tilt=0.5 * (-1) ** (i + h))


def flat_(w):
    """where it has been. There is one crease"""
    w.part = "crease"
    for i in range(24):
        p, d, f, s = at_(-0.45 - 0.075 * i, 118 + 20 * math.sin(0.6 * i), 12)
        w.plate(p, W.unit(d + s * 0.8), W.unit(f), (22, 6, 36), W.BLUE)
        w.plate(p + s * 15, W.unit(d - s * 0.8), W.unit(f), (22, 6, 36), C)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -0.5 < t < 2.75 or abs(z) < 60 or 90 < z < 170

    def put(k, d, x, z):                                          # it is lovely for the tulips, but it is a bit low
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 3 == 0:
            w.part = "mill"
            for h in range(4):
                hoop(w, c + d * (17 + 30 * h), d, f, 33 - 5 * h, 7, 29, 8, (B, W.BLUE) if h % 2 else (B,), tilt=0.15)
            hoop(w, c + d * 134, d, f, 17, 7, 20, 8, (C,), tilt=0.9)
            for j in range(4):
                a = math.pi * j / 2 + k
                v = d * math.cos(a) + s * math.sin(a)
                w.plate(c + d * 118 + f * 32 + v * 46, f, v, (18, 5, 70), W.BLUE if j % 2 else C)
            return
        w.part = "row"
        for j in range(4):
            for i in range(2):
                w.plate(c + s * (j - 1.5) * 24 + f * (i - 0.5) * 44 + d * 10, d, f, (15, 13, 40), (C, A, B, W.BLUE)[(j + k) % 4])
    spread(w, 150, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if t < 0.0 and t > -2.9:
            return ("cloth", (A if (i // 2 + h // 2) % 2 else W.BLUE), (i + h) % 2 == 0, 0)
        return ("land", (B, C, W.BLUE, B)[(i + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if int((lat + 2) * 5) % 3 == 0 else ((A if int(q * 6) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    iron(w)
    crew(w)
    mountains(w)
    flat_(w)
    core(w)
    air.fill(w, "sock", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "goat", "drop", "sprayer", "presser", "dial", "handle", "flex", "top", "body", "sole", "steam", "snow", "rock", "crease", "mill", "row", "cloth", "land", "core", "core")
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
    "whole": look(F * 640 + S * 860 + UP * 760, UP * 420, 104, UP),
    "point": look(at_(0.92, -130, 130)[0], at_(0.35, 0, 110)[0], 104, at_(0.7)[1]),
    "press": look(at_(-0.32, 160, 340)[0], at_(0.25, 0, 200)[0], 104, at_(0)[1]),
    "peaks": look(at_(1.05, -20, 190)[0], at_(1.8, 40, 90)[0], 104, at_(1.4)[1]),
    "behind": look(at_(-1.4, 60, 190)[0], at_(-0.2, 0, 130)[0], 104, at_(-0.8)[1]),
    "far": look(-F * 760 - S * 860 + UP * 560, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Thelastcleanone", "cytoplasm": ("Lookup", "streams"), "sky": "Whosnext"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PowderPuff", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phoenicopterus", "Time", 4), ("Sturgeon", "Charge", 4), ("Chelodina", "Space", 4), ("WaterBug", "Mass", 4), ("Jacana", "Charge", 4))]
HIVES = []

"""a queue going up a ladder to the moon, one at a time, to have a go on it
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonladderqueue"
SEED = 4803
NAME = "One at a Time, and Shoes Off"
DESCRIPTION = "You can have a go on the moon. It is one at a time and shoes off. There is a ladder, and a queue on the ladder, and it goes back past the church. You come down on the slide. It is only a small moon. It is like a bed. Mr Hale has been on it since Friday and he says that nobody told him how long."
ORIGIN = {
    "maker": "whoever left it so low",
    "today": "one small moon, and a ladder",
    "needs": "Mr Hale to come down",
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


Q = UP * 1010
M = 190


def moon(w):
    """like a bed"""
    n = 17
    for i in range(n):
        a = -1.42 + 2.84 * (i + 0.5) / n
        r = 14 + 60 * math.cos(a * 1.02) ** 0.9
        c = Q + (F * math.sin(a) - UP * math.cos(a)) * M
        v = F * math.cos(a) + UP * math.sin(a)
        slope = (0.9 * 60 * math.sin(a)) / M
        w.part = "moon"
        hoop(w, c, v, S, r, max(5, round(math.tau * r / 45)), 2.84 / n * (M + 26) * 0.93, 13, (C, C, C, W.BLUE) if i % 3 == 1 else (C,), tilt=-slope if a > 0 else -slope, off=i % 2)
    for e in (-1, 1):                                             # it has got a face, on the inside
        a = 0.62
        c = Q + (F * math.sin(a) - UP * math.cos(a)) * (M - 62) + S * 24 * e
        nn = W.unit(-F * math.sin(a) + UP * math.cos(a))
        t = F * math.cos(a) + UP * math.sin(a)
        w.part = "face"
        w.plate(c, nn, t, (22, 11, 26), W.BLUE)
        w.plate(c + nn * 10, nn, t, (10, 9, 12), B)
    p = Q - UP * (M - 78) - F * 46                                # since Friday
    w.part = "hale"
    u = W.unit(-F + UP * 0.25)
    g = W.unit(UP + F * 0.25)
    for m in range(2):
        w.plate(p + u * (18 + 34 * m), g, u, (44, 25, 33), A)
        for e in (-1, 1):
            w.plate(p - u * (16 + 32 * m) + S * 13 * e, g, u, (17, 17, 31), B)
    w.plate(p + u * 86, g, u, (28, 28, 28), W.BLUE)
    w.plate(p + u * 104 + g * 6, u, g, (40, 7, 36), B)
    for e in (-1, 1):
        w.plate(p + u * 74 + S * 34 * e, g, W.unit(u + S * 0.9 * e), (12, 12, 40), A)
    for k, (x, y) in enumerate(((96, 0), (74, 40), (72, -40))):   # they are being very nice about it
        q = Q + F * x - UP * (math.sqrt(max(1, M * M - x * x)) - 72)
        w.part = "folk"
        person(w, q + S * y * 0.8, W.unit(UP - F * x / M * 0.6), -F, (B, W.BLUE, A)[k], (W.BLUE, B, W.BLUE)[k], (1.3, 1.3), 0.75)


T1 = 0.50


def ladder(w):
    p = at_(T1, 0, 0)[0]
    q = Q + F * 128 - UP * 150 + UP * 0
    v = W.unit(q - p)
    L = float(np.linalg.norm(q - p))
    n = round(L / 40)
    x = S
    o = W.unit(np.cross(x, v))
    for i in range(n):
        for e in (-1, 1):
            w.part = "ladder"
            w.plate(p + v * L * (i + 0.5) / n + x * 30 * e, o, v, (13, 13, L / n * 0.96), B)
        w.plate(p + v * L * (i + 0.5) / n, o, x, (10, 11, 46), W.BLUE)
        if i % 3 == 1 and i < n - 1:
            w.part = "folk"
            g = W.unit(-F - v * (-F @ v))
            person(w, p + v * L * (i + 0.5) / n + o * (30 if o @ F > 0 else -30), v, g, (C, A, W.BLUE)[i // 3 % 3], (W.BLUE, C, A)[i // 3 % 3], (2.3, 1.7), 0.92)


def slide(w):
    """and this is how you come down"""
    n = 66
    top = Q - F * 176 - UP * 70

    def pt(u):
        a = math.pi + 6.6 * u
        r = 150 + 130 * math.sin(math.pi * min(1, u * 0.9)) + 40 * u
        z = float(top @ UP) - 62 - (float(top @ UP) - R - 170) * u
        c = F * math.cos(a) * r + S * math.sin(a) * r + UP * z
        k = smooth(0.0, 0.12, u)
        return top * (1 - k) + c * k
    for i in range(n):
        u = (i + 0.5) / n
        v = pt(u + 0.003) - pt(u - 0.003)
        L = float(np.linalg.norm(pt(u + 0.5 / n) - pt(u - 0.5 / n)))
        v = W.unit(v)
        s = W.unit(np.cross(UP, v))
        o = np.cross(v, s)
        c = pt(u)
        if o @ UP < 0:
            o = -o
        w.part = "slide"
        w.plate(c, o, v, (46, 10, L * 0.97), A if i % 6 else W.BLUE)
        for e in (-1, 1):
            w.plate(c + s * 30 * e + o * 13, W.unit(s * e + o * 0.4), v, (24, 8, L * 0.94), B if i % 2 else A)
        if i % 11 == 6:
            w.part = "folk"
            w.plate(c + o * 26, v, o, (28, 19, 34), C)
            w.plate(c + o * 54, v, o, (19, 19, 19), W.BLUE)
            for e in (-1, 1):
                w.plate(c + o * 14 + v * 28 + s * 9 * e, o, v, (12, 12, 36), B)
                w.plate(c + o * 52 + s * 24 * e, v, W.unit(o + s * 0.6 * e), (8, 8, 34), C)
        if i % 9 == 3:
            d = W.unit(c)
            H = float(np.linalg.norm(c)) - R - 24
            m = round(H / 46)
            for h in range(m):
                w.part = "post"
                w.plate(d * (R + 14 + H * (h + 0.5) / m), F, d, (11, 11, H / m * 0.95), B if h % 2 else W.BLUE)


def line(q):
    """back past the church, and round"""
    t = T1 + 0.10 + 2.0 * q
    y = 150 * math.sin(6.5 * q) * smooth(0, 0.12, q)
    return t, y


def queue(w):
    n = 40
    for k in range(n):
        t, y = line((k + 0.5) / n)
        t1, y1 = line((k + 0.3) / n)
        c, d, f, s = at_(t, y, 0)
        g = W.unit(turned(d, at_(t1, y1, 0)[0] - c))
        w.part = "folk"
        person(w, c, d, g, (B, A, W.BLUE, C)[k % 4], (C, W.BLUE, B, A)[k % 4], ((0.4, 0.4), (1.3, 1.3), (0.5, 2.5), (2.2, 0.4))[k % 4], 0.92 + 0.12 * (k % 3))
    for k in range(30):                                           # shoes off
        c, d, f, s = at_(T1 - 0.02 + 0.062 * (k // 5) , -62 - 25 * (k % 5), 0)
        for e in (-1, 1):
            w.part = "shoe"
            w.plate(c + d * 8 + s * 6 * e, d, f, (9, 9, 24), (C, B, W.BLUE)[k % 3])


def rest(w):
    slide(w)
    queue(w)
    c, d, f, s = at_(1.10, -236, 0)                               # the church
    for h in range(5):
        for e in (-1, 1):
            w.part = "church"
            w.plate(c + f * 40 * e + d * (24 + 46 * h), f, d, (66, 14, 44), C if h % 2 else W.BLUE)
            w.plate(c + s * 40 * e + d * (24 + 46 * h), s, d, (66, 14, 44), C)
    for h in range(4):
        w.part = "church"
        hoop(w, c + d * (258 + 38 * h), d, f, 48 - 11 * h, max(5, 8 - h), 40, 12, (B, B, W.BLUE), tilt=0.28)
    for i in range(3):
        for e in (-1, 1):
            for h in range(2):
                w.part = "church"
                w.plate(c + f * (72 + 44 * i) + s * 56 * e + d * (24 + 46 * h), s, d, (42, 13, 44), C if (i + h) % 3 else W.BLUE)
            w.plate(c + f * (72 + 44 * i) + s * 30 * e + d * 122, W.unit(d + s * 0.8 * e), f, (74, 11, 42), B)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return 0.35 < t < 2.75 and abs(y) < 220 or d @ UP > 0.80 or 0.95 < t < 1.5 and -330 < y < 0

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            for h, r in ((0, 32), (1, 25), (2, 15)):
                w.part = "tree"
                hoop(w, c + d * (38 + 30 * h), d, f, r, 7 - h, 32, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (B, C, C)[k % 3], 1 + k % 3, 1.0, A)
    spread(w, 166, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 0.55 < t < 2.7 and abs(y - 150 * math.sin(6.5 * (t - T1 - 0.10) / 2.0)) < 40:
            return ("land", W.BLUE, False, 0)
        return ("land", ((A if d @ UP > -0.1 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (((C if lat > 0 else B) if int(q * 6) % 3 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    moon(w)
    ladder(w)
    rest(w)
    core(w)
    air.fill(w, "star", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "face", "hale", "shoe", "folk", "ladder", "moon", "slide", "post", "church", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 760 + UP * 900 + S * 560, UP * 760, 106, UP),
    "moon": look(Q + S * 400 + F * 90 - UP * 30, Q - UP * 110, 104, UP),
    "ladder": look(at_(0.72, 90, 110)[0], Q - UP * 170 + F * 40, 112, UP),
    "slide": look(UP * 700 + F * 60 + S * 40, UP * 620 - F * 190 + S * 150, 112, UP),
    "queue": look(at_(1.75, 0, 190)[0], at_(1.05, 40, 80)[0], 108, at_(1.4)[1]),
    "down": look(Q - UP * 30 + F * 250, at_(0.45, 0, 60)[0], 108, -F),
}
PARTS = {"nucleus": "Peel", "membrane": "Secondcoat", "cytoplasm": ("Midnight", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StarMole", "Time", 4), ("BarnOwl", "Charge", 4), ("Flittermouse", "Space", 3), ("Actias", "Mass", 4), ("Comet", "Time", 4))]
HIVES = []

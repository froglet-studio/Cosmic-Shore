"""A ladder leant on the sky by somebody who has gone off for a cup of tea.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "skyladderlean"
SEED = 4808
NAME = "He Has Gone for His Tea"
DESCRIPTION = "The man who was mending the sky has gone for his tea. His ladder is still leaning on it, and there is a hole that goes right through, and a bucket. Two stars have already got out. A pigeon is holding the torch. He will not be long, says the pigeon, but he said that on Tuesday. Please do not put your head through."
ORIGIN = {
    "maker": "the man who mends the sky",
    "today": "a ladder, a bucket and a pigeon",
    "needs": "him back before it gets dark",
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


SKY = 1046                                                        # as high as it goes


def up_(t, y, z=0):
    d = W.unit(UP * math.cos(t) * math.cos(y / SKY) + F * math.sin(t) * math.cos(y / SKY) + S * math.sin(y / SKY))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (SKY - z), -d, f, np.cross(-d, f)


def star(w, c, n, u, r, hue, part="star"):
    s = np.cross(n, u)
    w.part = part
    w.plate(c, n, u, (r * 0.66, 15, r * 0.66), hue)
    for i in range(5):
        a = math.tau * i / 5
        o = u * math.cos(a) + s * math.sin(a)
        w.plate(c + o * r * 0.56, n, o, (r * 0.40, 12, r * 0.38), hue)
        w.plate(c + o * r * 0.90, n, o, (r * 0.20, 11, r * 0.28), hue)


def sky(w):
    for ring in range(15):
        q = 0.15 + 0.058 * ring
        r = SKY * math.sin(q)
        m = round(math.tau * r / 60)
        for i in range(m):
            a = math.tau * (i + 0.5 * (ring % 2)) / m
            if q < 0.185 + 0.045 * math.sin(5 * a + 1):           # this is the bit
                continue
            o = F * math.cos(a) + S * math.sin(a)
            d = W.unit(UP * math.cos(q) + o * math.sin(q))
            patch = abs(a - 2.2) < 0.34 and 4 < ring < 10          # an old one, done properly
            w.part = "sky"
            w.plate(d * SKY, d, W.unit(np.cross(o, UP)), (56, 14, math.tau * r / m * 0.95), C if patch else (W.BLUE if (3 * i + 5 * ring) % 7 == 0 else B))
    for ring in range(3):                                         # what is behind it
        for i in range(12 + 4 * ring):
            a = math.tau * (i + 0.3 * ring) / (12 + 4 * ring)
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "light"
            w.plate(UP * (SKY + 30 + 24 * ring) + o * (150 + 34 * ring), W.unit(np.cross(UP, o)), W.unit(o + UP * 0.6), (11, 9, 40), C if i % 3 else W.BLUE)
    for k in range(17):                                           # the ones that have stayed where they were put
        t = 0.32 + 0.52 * ((k * 0.618) % 1)
        a = 2.39996 * k
        d = W.unit(UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t))
        star(w, d * (SKY - 22), -d, W.unit(turned(d, UP)), 38 + 9 * (k % 3), C if k % 3 else A, "pinned")


def ladder(w):
    foot = at_(0.62, 0, 4)[0]
    top = up_(0.135, 0, -34)[0]
    v = W.unit(top - foot)
    L = float(np.linalg.norm(top - foot))
    n = W.unit(np.cross(S, v))
    m = 17
    for i in range(m):
        c = foot + v * L * (i + 0.5) / m
        for e in (-1, 1):
            w.part = "ladder"
            w.plate(c + S * 54 * e, n, v, (15, 15, L / m * 0.97), C)
        w.part = "rung"
        w.plate(c, n, S, (12, 16, 90), W.BLUE if i % 2 else C)
    c = foot + v * L * 12.5 / m + S * 90                          # the bucket
    w.part = "bucket"
    w.plate(c - UP * 8, F, UP, (6, 6, 34), W.BLUE)
    for h in range(2):
        hoop(w, c - UP * (48 + 27 * h), UP, F, 33 - 6 * h, 9, 26, 7, (A, A, W.BLUE), tilt=-0.22)
    w.part = "brush"
    w.plate(c - UP * 14 + F * 14, F, W.unit(UP + S * 0.4), (9, 9, 60), C)
    p = foot + v * L * 13.4 / m + n * 40 * (1 if n @ UP > 0 else -1)      # the pigeon, who is in charge
    u, f = UP, W.unit(-F + S * 0.5)
    s = np.cross(u, f)
    for k, (x, r) in enumerate(((-42, 20), (-20, 33), (4, 39), (28, 32))):
        w.part = "pigeon"
        hoop(w, p + u * (52 + 0.45 * x) + f * x, W.unit(f + u * 0.45), u, r, max(6, round(math.tau * r / 24)), 25, 9, (A, A, W.BLUE) if k % 2 else (A,), tilt=(-0.4, -0.2, 0.1, 0.4)[k])
    hoop(w, p + u * 96 + f * 46, u, f, 20, 7, 34, 9, (W.BLUE, A), tilt=0)
    w.plate(p + u * 116 + f * 46, u, f, (30, 9, 34), A)
    w.plate(p + u * 95 + f * 76, u, f, (10, 9, 24), C)
    for e in (-1, 1):
        w.plate(p + u * 100 + f * 50 + s * 25 * e, s, u, (10, 7, 10), C)
        w.plate(p + u * 48 - f * 8 + s * 46 * e, W.unit(s * e + u * 0.2), f, (34, 8, 74), B)
        w.plate(p + u * 8 + f * 6 + s * 14 * e, f, u, (7, 7, 24), C)
    w.plate(p + u * 30 - f * 76, W.unit(u - f * 0.3), f, (34, 9, 54), B)
    for h in range(4):                                            # and has the torch
        w.part = "torch"
        hoop(w, p + f * 92 + u * (112 + 25 * h), u, f, 9 + 6 * h, 6 + h, 21, 7, (C,) if h else (W.BLUE,), tilt=0.24)


def tea(w):
    c, d, f, s = at_(-0.56, 0, 0)
    g = -f
    w.part = "folk"
    person(w, c - s * 120, d, W.unit(s + g * 0.5), A, C, (1.7, 0.4), 2.1)
    q = c + s * 20
    for i in range(-2, 3):                                        # a proper table
        w.part = "table"
        w.plate(q + s * 34 * i + d * 104, d, f, (32, 10, 104), W.BLUE if i % 2 else C)
    for e in (-1, 1):
        for g2 in (-1, 1):
            w.plate(q + s * 66 * e + f * 38 * g2 + d * 49, f, d, (10, 10, 94), W.BLUE)
    for h, r in enumerate((44, 56, 58, 46)):                      # a proper pot
        w.part = "pot"
        hoop(w, q + s * 22 + d * (128 + 33 * h), d, f, r, max(8, round(math.tau * r / 31)), 32, 10, (C, C, W.BLUE) if h == 1 else (C,), tilt=(-0.45, -0.1, 0.12, 0.6)[h], off=h % 2)
    w.plate(q + s * 22 + d * 250, d, f, (64, 9, 64), C)
    w.plate(q + s * 22 + d * 266, f, d, (17, 17, 22), B)
    for m in range(4):
        w.plate(q + s * (22 - 74 - 13 * m) + d * (150 + 24 * m), W.unit(d - s * 1.4), W.unit(s * -0.5 + d), (22 - 2 * m, 17, 27), B)
    for m in range(5):
        a = -1.1 + 0.55 * m
        w.plate(q + s * (80 + 34 * math.cos(a)) + d * (182 + 42 * math.sin(a)), W.unit(s * math.cos(a) + d * math.sin(a)), W.unit(d * math.cos(a) - s * math.sin(a)), (16, 10, 25), B)
    for m in range(6):
        w.part = "steam"
        w.plate(q - s * (110 + 9 * math.sin(2 * m)) + d * (262 + 30 * m), g, W.unit(d + s * 0.5 * math.cos(2 * m)), (15, 8, 28), W.BLUE if m % 2 else A)


def rest(w):
    sky(w)
    ladder(w)
    tea(w)
    for k, (t, y, r) in enumerate(((0.28, -150, 74), (0.08, 215, 66))):   # two of them have got out
        c, d, f, s = at_(t, y, r * 0.95)
        n = W.unit(-c + UP * (c @ UP) + F * 0.4 * (1 if k == 0 else 1))
        n = W.unit(n - d * (n @ d))
        star(w, c, n, W.unit(d + np.cross(n, d) * 0.16), r, C, "loose")
        for e in (-1, 1):
            w.part = "eye"
            w.plate(c + n * 12 + np.cross(n, d) * 12 * e + d * 7, n, d, (10, 8, 15), B)
    for k in range(17):                                           # everybody has come out to look
        a = 2.39996 * k + 0.7
        q = 0.16 + 0.034 * k
        d = W.unit(UP * math.cos(q) + (F * math.cos(a) + S * math.sin(a)) * math.sin(q))
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        if abs(y) < 95 and 0.35 < t < 0.8 or abs(t + 0.56) < 0.24 and abs(y) < 210:
            continue
        w.part = "folk"
        person(w, d * rise(d), d, W.unit(turned(d, UP)), (B, C, W.BLUE)[k % 3], (W.BLUE, B, C)[k % 3], (0.4, 2.7) if k % 3 == 0 else (0.5, 0.5), 1.05)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.80 or abs(y) < 120 and 0.3 < t < 0.95 or abs(t + 0.56) < 0.36 and abs(y) < 250

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.2)
        hs(w, d * (rise(d) + 3), d, f, (C, W.BLUE, B)[k % 3], (B, C, C)[k % 3], 1 + k % 3, 1.04, A)
    spread(w, 160, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((A if d @ UP > 0.05 else C) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 5) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "eye", "torch", "pigeon", "rung", "ladder", "bucket", "brush", "loose", "pinned", "light", "steam", "pot", "table", "folk", "window", "door", "house", "roof", "sky", "land", "core", "core")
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
    "whole": look(F * 1010 + UP * 500 + S * 330, UP * 720, 106, UP),
    "up": look(at_(0.80, 46, 90)[0], up_(0.16, 0, 0)[0], 108, at_(0.6)[1]),
    "pigeon": look(up_(0.02, -190, 240)[0], up_(0.17, 0, 110)[0], 104, UP),
    "through": look(UP * 1150 + F * -30, at_(0.42, 0, 60)[0], 112, F),
    "tea": look(at_(-0.95, 60, 250)[0], at_(-0.5, 0, 130)[0], 106, at_(-0.7)[1]),
    "street": look(at_(-0.20, 250, 130)[0], at_(0.2, -110, 210)[0], 110, at_(0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Secondcoat", "cytoplasm": ("Pinewood", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pineapple", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Time", 4), ("Panda", "Space", 2), ("Macrotermes", "Mass", 4), ("Raphus", "Charge", 4), ("Babirusa", "Time", 4))]
HIVES = []

"""the seaside donkeys have a day out at the people
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donkeysday"
SEED = 4786
NAME = "It Is Their Day Off"
DESCRIPTION = "It is the donkeys' day off and they have come to the people. There is a row of nine uncles on the sand in straw hats with bells on. The donkeys have paid and they are going up as far as the pier and back. One of the uncles will not go. He has sat down. He has seen another uncle he does not like."
ORIGIN = {
    "maker": "the donkeys, who had saved up",
    "today": "nine uncles, in straw hats",
    "needs": "as far as the pier and back",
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


def donkey(w, c, d, f, hue, k=1.0, hat=None, sit=False):
    s = np.cross(d, f)
    b = 52
    w.part = "donkey"
    for i in range(2):
        hoop(w, c + d * b * k + f * (17 - 34 * i) * k, f, d, 24 * k, 8, 33 * k, 13, (hue, hue, W.BLUE), tilt=0)
    v = W.unit(f * 0.6 + d)
    for i in range(2):
        w.plate(c + (d * (b + 27) + f * 36) * k + v * (12 + 26 * i) * k, W.unit(np.cross(s, v)), v, (22 * k, 24 * k, 26 * k), hue)
    h = c + (d * (b + 74) + f * 72) * k
    w.plate(h, W.unit(d + f * 0.4), W.unit(f - d * 0.4), (24 * k, 27 * k, 48 * k), hue)
    w.plate(h + (f * 30 - d * 12) * k, W.unit(f - d * 0.3), s, (20 * k, 10 * k, 22 * k), W.BLUE)
    for e in (-1, 1):
        w.part = "ear"
        w.plate(h + (d * 38 - f * 14 + s * 10 * e) * k, W.unit(f + s * 0.2 * e), W.unit(d + s * 0.3 * e), (13 * k, 8 * k, 48 * k), hue)
        w.part = "eye"
        w.plate(h + (d * 6 + f * 6 + s * 17 * e) * k, s, d, (12 * k, 7, 12 * k), W.BLUE if hue != W.BLUE else B)
        for i in (-1, 1):                                         # legs, either side of him
            g = W.unit(-d + f * 0.35 * i + s * 0.42 * e)
            w.part = "hoof"
            w.plate(c + (d * (b - 14) + f * 24 * i + s * 20 * e) * k + g * 20 * k, W.unit(np.cross(g, s)), g, (12 * k, 12 * k, 38 * k), hue)
    if hat is not None:
        w.part = "brim"
        w.plate(h + (d * 22 + f * 2) * k, W.unit(d + f * 0.2), f, (44 * k, 6 * k, 44 * k), hat)
        w.plate(h + (d * 33 + f * 2) * k, W.unit(d + f * 0.2), f, (24 * k, 16 * k, 24 * k), hat)


def uncle(w, c, d, f, shirt, legs, k=2.2):
    """on his hands and knees, in a straw hat with a bell on"""
    s = np.cross(d, f)
    w.part = "uncle"
    for i in range(3):
        w.plate(c + (f * (20 * i - 22) + d * 44) * k, d, f, (34 * k, 20 * k, 19 * k), (shirt, W.BLUE, shirt)[i])
    h = c + (f * 42 + d * 52) * k
    w.plate(h, W.unit(f + d * 0.2), d, (21 * k, 20 * k, 22 * k), C if shirt != C else W.BLUE)
    for e in (-1, 1):
        w.plate(c + (f * 17 + s * 12 * e + d * 18) * k, f, d, (9 * k, 9 * k, 32 * k), shirt)
        w.plate(c + (f * 21 + s * 12 * e + d * 4) * k, d, f, (10 * k, 6 * k, 14 * k), C if shirt != C else W.BLUE)
        w.plate(c + (f * -22 + s * 11 * e + d * 18) * k, f, d, (13 * k, 12 * k, 32 * k), legs)
        w.plate(c + (f * -38 + s * 11 * e + d * 6) * k, d, f, (11 * k, 9 * k, 28 * k), legs)
        w.part = "eye"
        w.plate(h + (f * 13 + s * 6 * e + d * 3) * k, f, d, (4.5 * k, 8, 6 * k), B)
        w.part = "uncle"
    w.part = "brim"
    n = 9
    for i in range(n):
        a = math.tau * i / n
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(h + (d * 14 + o * 19) * k, W.unit(d + o * 0.1), o, (math.tau * 19 * k / n * 0.92, 7, 14 * k), C if i % 3 else W.BLUE)
    hoop(w, h + d * 21 * k, d, f, 11 * k, 7, 13 * k, 9, (C, B), tilt=0)
    for e in (-1, 1):                                             # ears through it, and a bell
        w.part = "bell"
        w.plate(h + (d * 32 + s * 13 * e) * k, f, W.unit(d + s * 0.35 * e), (7 * k, 8, 22 * k), W.BLUE)
    w.plate(h + (f * 6 - d * 16) * k, d, f, (9 * k, 10 * k, 9 * k), C)


def beach(w):
    for i in range(9):
        t = -0.98 + 0.265 * i
        if i == 6:                                                # and he will not go
            c, d, f, s = at_(t, -56, 0)
            w.part = "uncle"
            u = W.unit(d - f * 0.25)
            g = W.unit(f + d * 0.25)
            for h in range(2):
                w.plate(c + u * (34 + 48 * h), g, u, (72 - 8 * h, 42, 46), A if h else W.BLUE)
            w.plate(c + u * 134, g, u, (46, 44, 48), C)
            for e in (-1, 1):
                w.plate(c + f * 62 + s * 24 * e + d * 14, d, f, (27, 25, 82), B)
                w.plate(c + f * 108 + s * 24 * e + d * 25, f, d, (25, 13, 42), W.BLUE)
                w.plate(c + g * 30 + u * 70 + s * 9 * e, g, W.unit(s * e + u * 0.24 * e), (17, 17, 66), A)
                w.part = "eye"
                w.plate(c + u * 139 + g * 27 + s * 11 * e, g, u, (9, 8, 12), B)
                w.plate(c + u * 153 + g * 27 + s * 12 * e, g, W.unit(s * e + u * 0.5), (6, 8, 19), B)
                w.part = "uncle"
            w.part = "brim"
            for m in range(10):
                a = math.tau * m / 10
                o = g * math.cos(a) + s * math.sin(a)
                w.plate(c + u * 164 + o * 41, u, o, (24, 7, 31), C if m % 3 else W.BLUE)
            hoop(w, c + u * 180, u, g, 24, 8, 28, 9, (C, B), tilt=0)
            c, d, f, s = at_(t + 0.02, 78, 0)                     # and that one has paid
            donkey(w, c, d, W.unit(-s), B, 1.25, C)
            continue
        c, d, f, s = at_(t, 0, 0)
        c = c + d * 7 * (i % 2)
        uncle(w, c, d, f, (A, W.BLUE, B)[i % 3], (B, A, W.BLUE)[i % 3])
        donkey(w, c + d * 88 - f * 6, d, f, (B, C, A)[i % 3], 1.3, (C, W.BLUE, C)[i % 3] if i % 2 else None)
    for k in range(11):                                           # the queue; they have the right money
        c, d, f, s = at_(-0.86 + 0.12 * k, -196 - 12 * (k % 2), 0)
        donkey(w, c, d, W.unit(s * 0.5 + f), (B, A, C, B)[k % 4], 1.0, (None, C, W.BLUE)[k % 3])
    c, d, f, s = at_(-1.22, -130, 0)                              # a donkey with a leather bag
    donkey(w, c, d, W.unit(f + s), A, 1.7, C)
    w.part = "bell"
    w.plate(c + d * 66 + f * 44 - s * 32, W.unit(f + s), d, (44, 24, 38), C)


def pier(w):
    for i in range(13):
        for j in range(-2, 3):
            c, d, f, s = at_(1.50 + 0.036 * j, 40 - 52 * i + 130, 96)
            w.part = "pier"
            w.plate(c, d, s, (0.036 * (R + 110) * 0.96, 12, 52 * 1.18), W.BLUE if (i + j) % 3 else C)
        for e in (-1, 1):
            c, d, f, s = at_(1.50 + 0.082 * e, 40 - 52 * i + 130, 0)
            for h in range(2):
                w.part = "pier"
                w.plate(c + d * (22 + 44 * h), f, d, (13, 13, 43), C)
            w.plate(c + d * 126, f, s, (9, 8, 58), W.BLUE)
    c, d, f, s = at_(1.50, -530, 104)
    for h, r in ((0, 62), (1, 62), (2, 46), (3, 22)):
        w.part = "dome"
        hoop(w, c + d * (22 + 40 * h), d, f, r, (11, 11, 9, 6)[h], 40, 12, ((B, W.BLUE), (B,), (C,), (C,))[h], tilt=(0, 0, 0.6, 0.8)[h])


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.45 < t < 1.75 and -290 < y < 130 or 1.3 < t < 1.7 and y < 230

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if y < -300:                                              # in for a paddle
            donkey(w, c - d * 22, d, f, (C, B)[k % 2], 1.2, W.BLUE if k % 3 else C)
        elif k % 2:                                               # a deck chair, and one in it
            g = turned(d, -S)
            x1 = np.cross(d, g)
            for i in range(4):
                q = i / 3
                w.part = "deckchair"
                w.plate(c + g * (34 - 72 * q) + d * (24 + 64 * q * q), W.unit(d + g * (0.1 + 0.9 * q)), W.unit(-g + d * (0.2 + 1.3 * q)), (50, 8, 30), (C, W.BLUE, C, W.BLUE)[i] if k % 4 == 1 else (B, W.BLUE, B, W.BLUE)[i])
            w.part = "brolly"
            hoop(w, c + x1 * 56 + d * 158, d, g, 46, 9, 52, 9, ((A, W.BLUE), (B, W.BLUE), (C, W.BLUE))[k % 3], tilt=0.7)
            w.plate(c + x1 * 56 + d * 78, g, d, (8, 8, 150), W.BLUE)
        else:
            hs(w, c + d * 3, d, turned(d, -S), (C, W.BLUE, B)[k // 2 % 3], (B, C, A)[k // 2 % 3], 1 + k % 3, 0.95, A)
    spread(w, 178, clear, put)

    def paint(d, i, h):
        y = math.asin(max(-1.0, min(1.0, d @ S))) * R + 14 * math.sin(4 * math.atan2(d @ F, d @ UP))
        if y < -330:
            return ("sea", A if (i + h) % 4 else W.BLUE, False, 0)
        if y < -290:
            return ("foam", W.BLUE, False, 0)
        if y > 330:
            return ("land", B if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("sand", C if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat > -0.2 else (A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    beach(w)
    pier(w)
    rest(w)
    core(w)
    air.fill(w, "hat", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="trumpet")
    land.first(w, "eye", "bell", "ear", "hoof", "brim", "donkey", "uncle", "deckchair", "brolly", "dome", "pier", "window", "door", "house", "roof", "foam", "sand", "sea", "land", "core", "core")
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
    "whole": look(-S * 700 + UP * 980, UP * 380, 106, UP),
    "row": look(at_(-1.36, 76, 230)[0], at_(-0.5, 0, 110)[0], 106, at_(-1.0)[1]),
    "not": look(at_(1.02, -110, 190)[0], at_(0.60, -40, 100)[0], 104, at_(0.8)[1]),
    "low": look(at_(0.06, 130, 60)[0], at_(-0.42, 0, 90)[0], 108, at_(-0.2)[1]),
    "queue": look(at_(0.64, -250, 170)[0], at_(-0.3, -170, 60)[0], 106, at_(0.2)[1]),
    "pier": look(at_(1.05, -330, 260)[0], at_(1.5, -100, 110)[0], 106, at_(1.3)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Bunting", "cytoplasm": ("Seafront", "even"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Thunnus", "Space", 4), ("Chiton", "Mass", 4), ("Pagurus", "Time", 4), ("Solaster", "Charge", 4), ("Cyanea", "Mass", 4))]
HIVES = []

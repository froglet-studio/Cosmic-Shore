"""The place where the maps keep their here be dragons.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mapdragons"
SEED = 4689
NAME = "They Were Only Ever Told to Fill the Corner"
DESCRIPTION = "They stay round the edge because that is where they were drawn. Four of them hold a corner each and one has done his back in. A whale has got two spouts and is not proud of it. The wind is four fat boys with their cheeks out and they get relieved at six. Somebody sailed right up to the edge and it was a very nice wooden frame. The sea has got lines across it and they use them for hopping. As they find places the dragons have to budge up. There is one left on a bit that nobody has been to because the pen ran out. A ship is as big as Spain. Fly along the frame past the dragons, over the whale, between the four boys, and into the bit with nothing on it."
ORIGIN = {
    "maker": "a man with a pen, a long time ago",
    "today": "one map, and what goes round the outside",
    "needs": "somebody not to go there yet",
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


TT, ZZ = 0.98, 470.0                                              # the edge of it, that way and this way


def rise(d):
    return R + 10


def frame(w):
    """a very nice wooden one"""
    n = 24
    for e in (-1, 1):
        for i in range(n):
            t = TT * (2 * (i + 0.5) / n - 1)
            p, d, f, s = at_(t, (ZZ + 14) * e, 16)
            w.part = "frame"
            w.plate(p, W.unit(d + s * e * 0.25), f, (40, 34, 2 * TT / n * (R + 26) * math.cos(ZZ / R) * 0.98), C if i % 6 else W.BLUE)
        m = 20
        for i in range(m):
            z = ZZ * (2 * (i + 0.5) / m - 1)
            p, d, f, s = at_(TT * e + 0.028 * e, z, 16)
            w.plate(p, W.unit(d + f * e * 0.25), s, (40, 34, 2 * ZZ / m * 0.98), C if i % 5 else W.BLUE)


def dragon(w, t0, z0, a0, n, hue, seed, big=1.0):
    """in and out of the sea, because that is how he was drawn"""
    p0, d0, f0, s0 = at_(t0, z0, 0)
    v0 = f0 * math.cos(a0) + s0 * math.sin(a0)

    def g(q):
        c = p0 + v0 * (q - 0.5) * 340 * big + np.cross(d0, v0) * 30 * math.sin(5 * q + seed)
        d = W.unit(c)
        return d * (R + 12 + (64 * math.sin(3 * math.pi * q + 0.4) + (92 * smooth(0.78, 1.0, q))) * big)
    for i in range(n):
        p, q = g(i / n), g((i + 1) / n)
        c = (p + q) / 2
        d = W.unit(c)
        if c @ d < R + 4:
            continue
        v = W.unit(q - p)
        r = (9 + 17 * math.sin(math.pi * min(0.86, 0.1 + (i + 0.5) / n))) * big
        up = turned(v, d)
        s = np.cross(up, v)
        w.part = "dragon"
        for a in range(6):
            o = up * math.cos(a * math.pi / 3) + s * math.sin(a * math.pi / 3)
            w.plate(c + o * r, o, v, (r * 0.98, 7, float(np.linalg.norm(q - p)) * 0.92), hue if a not in (3,) else W.BLUE)
        w.part = "spike"
        if i % 2:
            w.plate(c + up * (r + 13), s, W.unit(up - v * 0.6), (15, 5, 21), C if hue != C else A)
    h = g(1.0)
    v = W.unit(W.unit(g(1.0) - g(0.96)) * 0.4 + v0)
    d = W.unit(h)
    s = W.unit(np.cross(d, v))
    w.part = "head"
    w.plate(h + v * 16 * big, d, v, (38 * big, 32 * big, 46 * big), hue)
    w.plate(h + v * 56 * big + d * 7 * big, d, v, (28 * big, 12 * big, 40 * big), hue)
    w.plate(h + v * 52 * big - d * 13 * big, W.unit(d - v * 0.3), v, (24 * big, 7 * big, 36 * big), hue)
    for i in range(3):
        w.plate(h + v * (86 + 22 * i) * big + s * 9 * (-1) ** i, d, W.unit(v + s * 0.6 * (-1) ** i), (9 + 4 * i, 5, 22), C if hue != C else A)
    for e in (-1, 1):
        w.plate(h + v * 24 * big + s * 20 * e * big + d * 14 * big, s, d, (11, 5, 13), W.BLUE)
        w.plate(h + d * 26 * big + s * 13 * e * big - v * 8, s, W.unit(d - v * 0.8), (8, 8, 28 * big), W.BLUE)


def dragons(w):
    for e in (-1, 1):                                             # four of them hold a corner each
        for g in (-1, 1):
            dragon(w, 0.62 * e, 330 * g, (0.6 if e * g > 0 else -0.6) + (0 if e > 0 else math.pi), 22, (C, B, B, C)[(e > 0) * 2 + (g > 0)], e + 2 * g, 1.05)
    dragon(w, 0.02, -372, 0.15, 18, A, 1.0, 0.8)
    dragon(w, -0.06, 372, math.pi - 0.1, 18, C, 2.0, 0.8)
    dragon(w, 2.55, 40, 0.8, 22, B, 0.5, 1.3)                     # and one where nobody has been


def whale(w):
    """it has got two spouts, and it is not proud of it"""
    p, d, f, s = at_(-0.46, -60, 0)
    v = W.unit(s - f * 0.3)
    m = np.cross(d, v)
    w.part = "whale"
    for i in range(7):
        r = (24, 42, 52, 52, 42, 28, 15)[i]
        for a in range(7):
            o = d * math.cos(0.5 * (a - 3)) + m * math.sin(0.5 * (a - 3))
            w.plate(p + v * (96 - 36 * i) + o * r, o, v, (r * 0.48, 8, 34), W.BLUE if (a + i) % 4 else B)
    for e in (-1, 1):
        w.plate(p - v * 156 + m * 23 * e + d * 30, d, W.unit(m * e - v * 0.6), (27, 7, 46), B)
        w.part = "spout"
        for h in range(5):
            w.plate(p + v * 50 + m * 13 * e + d * (68 + 20 * h) + m * e * 2.2 * h * h, m, W.unit(d + m * e * 0.24 * h), (9, 9, 18), A)
        w.part = "whale"


def winds(w):
    """four fat boys, and they get relieved at six"""
    for k, (e, g) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        p, d, f, s = at_((TT + 0.02) * e, (ZZ + 12) * g, 96)
        v = turned(d, at_(0, 0)[0] - p)
        v = W.unit(v - d * 0.25)
        u = turned(v, d)
        m = np.cross(u, v)
        w.part = "boy"
        for h, r in ((-1, 44), (0, 56), (1, 47)):
            hoop(w, p + u * 37 * h, u, v, r, 10, 35, 13, (B, B) if k % 2 else (C,), tilt=0.5 * h)
        for a in range(7):
            o = u * math.cos(0.55 * (a - 3)) + m * math.sin(0.55 * (a - 3))
            w.plate(p + o * 74 - v * 8, o, v, (30, 24, 34), W.BLUE)
        w.part = "face"
        for q in (-1, 1):
            w.plate(p + v * 58 + m * 33 * q - u * 14, W.unit(v + m * q * 0.4), u, (30, 20, 30), A)
            w.plate(p + v * 62 + m * 20 * q + u * 20, v, u, (11, 6, 13), W.BLUE)
        w.plate(p + v * 68 - u * 18, v, u, (17, 13, 17), W.BLUE)
        w.part = "puff"
        for i in range(6):
            for q in (-1, 0, 1):
                w.plate(p + v * (92 + 27 * i) + m * q * (7 + 7 * i) - u * (18 + 4 * i), u, W.unit(v + m * q * 0.25), (7, 5, 23), W.BLUE)


def ship(w):
    """it is as big as Spain"""
    p, d, f, s = at_(0.3, 30, 0)
    v = W.unit(-f + s * 0.25)
    m = np.cross(d, v)
    w.part = "ship"
    for i in range(7):
        wide = (15, 34, 44, 46, 45, 42, 38)[i]
        q = p + v * (123 - 41 * i)
        for e in (-1, 1):
            for h in range(2):
                w.plate(q + m * (wide - 8 + 8 * h) * e + d * (20 + 32 * h), W.unit(m * e - d * 0.25), v, (30, 9, 40), C if (i + h) % 4 else B)
        w.plate(q + d * 46, d, v, (wide * 1.5, 7, 39), W.BLUE)
    w.plate(p - v * 128 + d * 88, d, v, (84, 34, 46), C)
    w.part = "mast"
    for k, (x, tall) in enumerate(((74, 5), (-6, 7), (-86, 5))):
        for h in range(tall):
            w.plate(p + v * x + d * (64 + 34 * h), m, d, (9, 9, 32), W.BLUE)
        w.part = "sail"
        for h in range(tall - 2):
            for j in range(-2, 3):
                a = 0.24 * j
                w.plate(p + v * (x + 22 - 7 * abs(j)) + m * 25 * j * (1 - 0.1 * h) + d * (104 + 42 * h), W.unit(v + m * a), d, (23 * (1 - 0.1 * h), 5, 38), W.BLUE if j else B)
        w.part = "mast"
        w.plate(p + v * (x - 16) + d * (64 + 34 * tall), m, v, (15, 4, 34), C)


def lines(w):
    """they use them for hopping"""
    w.part = "line"
    for t in (-0.7, -0.24, 0.12, 0.72):
        for j in range(17):
            p, d, f, s = at_(t, 54 * (j - 8), 8)
            w.plate(p, d, s, (7, 6, 44), C if j % 2 else W.BLUE)
    for z in (-250, -130, 155, 260):
        for j in range(17):
            p, d, f, s = at_(0.115 * (j - 8), z, 8)
            w.plate(p, d, f, (7, 6, 40), C if j % 2 else W.BLUE)
    w.part = "rose"
    p, d, f, s = at_(-0.02, -190, 13)
    for k in range(8):
        a = math.pi * k / 4
        o = f * math.cos(a) + s * math.sin(a)
        L = 58 if k % 2 == 0 else 34
        for q in (0, 1):
            w.plate(p + o * (15 + L * (0.3 + 0.44 * q)), d, o, (17 - 9 * q, 10, L * 0.42), (B, C)[k % 2] if q else W.BLUE)


def desk(w):
    """the pen ran out"""
    c, d, f, s = at_(math.pi, -200, 0)
    w.part = "ink"
    for h in range(4):
        hoop(w, c + d * (22 + 34 * h), d, f, (66, 70, 66, 30)[h], (12, 12, 12, 8)[h], 32, 10, (A, W.BLUE), tilt=(0, 0, 0.7, 0)[h])
    c, d, f, s = at_(2.7, -170, 0)
    v = W.unit(d + f * 0.6 + s * 0.2)
    n = W.unit(np.cross(v, s))
    m = np.cross(n, v)
    w.part = "quill"
    for i in range(12):
        w.plate(c + v * (14 + 30 * i), n, v, (8, 8, 28), W.BLUE)
        if i > 3:
            for e in (-1, 1):
                w.plate(c + v * (22 + 30 * i) + m * e * 24, n, W.unit(m * e + v * 0.7), (24, 5, 42 - 2.5 * abs(i - 7)), C if (i % 4) else W.BLUE)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return True

    k = 0
    for v in W.fibonacci(230):                                    # Spain, and the rest of them
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(t) > TT - 0.12 or abs(z) > ZZ - 60 or not isle(t, z) or (abs(t - 0.3) < 0.36 and abs(z - 30) < 90):
            continue
        k += 1
        f = turned(d, F)
        if k % 2:
            w.part = "peak"
            for h in range(3):
                hoop(w, d * (R + 20 + 20 * h), d, f, 30 - 10 * h, 6, 22, 9, (W.BLUE,) if h == 2 else (B,), tilt=0.5)
        else:
            hs(w, d * (R + 13), d, f, (W.BLUE, C)[k // 2 % 2], B, 1 + k % 3 // 2, 0.62)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(t) < TT and abs(z) < ZZ:
            if isle(t, z):
                return ("land", (C, B, C, W.BLUE)[(i // 2 + h) % 4], (i + h) % 2 == 0, 0)
            return ("sea", A if (i + 3 * h) % 6 else W.BLUE, (i + h) % 4 == 0, 0)
        if t > 1.9 and z > -60:
            return ("paper", W.BLUE, (i + h) % 5 == 0, 0)         # nothing on it
        return ("wood", B if (i // 3 + h) % 3 else W.BLUE, (i + h) % 3 == 0, 0)
    ground(w, rise, 54, paint, S)


def isle(t, z):
    q = math.sin(3.6 * t + 1.1) * math.cos(z / 95 - 0.6) + 0.5 * math.sin(7 * t - z / 60) + 0.25 * math.cos(z / 33 + 9 * t)
    return q > 0.42


def core(w):
    """the whole of it, very small, and there is a mistake"""
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(3 * q + 1) + math.cos(4 * lat) > 0.7 else (A if int(q * 9 / math.pi) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    winds(w)
    dragons(w)
    ship(w)
    whale(w)
    lines(w)
    desk(w)
    frame(w)
    rest(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "face", "head", "spike", "dragon", "puff", "boy", "spout", "whale", "mast", "sail", "ship", "rose", "line", "quill", "ink", "frame", "window", "door", "house", "roof", "peak", "paper", "wood", "sea", "land", "core", "core")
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
    "whole": look(UP * 900 + S * 380 - F * 480, UP * 260, 104, UP),
    "edge": look(at_(-0.9, -300, 130)[0], at_(0.1, -370, 40)[0], 106, at_(-0.4)[1]),
    "ship": look(at_(-0.2, 150, 130)[0], at_(0.3, 20, 110)[0], 106, at_(0.1)[1]),
    "whale": look(at_(-0.95, 60, 150)[0], at_(-0.42, -50, 80)[0], 104, at_(-0.7)[1]),
    "boy": look(at_(0.5, 270, 190)[0], at_(TT, ZZ, 100)[0], 104, at_(0.8, 380)[1]),
    "nothing": look(at_(2.0, -60, 210)[0], at_(2.6, 30, 70)[0], 106, at_(2.3)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Tideline", "clumps"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Murex", "Time", 4), ("Heterocentrotus", "Charge", 4), ("Porpita", "Mass", 4), ("Cucumaria", "Space", 4), ("Fregata", "Time", 4))]
HIVES = []

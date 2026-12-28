"""A lake that has been buttoned up for the winter.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lakebuttons"
SEED = 4817
NAME = "Right Up to the Neck"
DESCRIPTION = "It is going to be cold, so the lake has been done up. There is a row of buttons down the middle, each as big as a barn door, and it is done right up to the neck. Somebody has done them up one out. The ducks are on top and they are not pleased."
ORIGIN = {
    "maker": "the people who do the lake up",
    "today": "eleven buttons, and one of them is over",
    "needs": "nobody to notice",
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


def front(d):
    """how far round it is, and how far down the front"""
    q = math.acos(max(-1.0, min(1.0, float(d @ UP))))
    a = math.atan2(d @ S, d @ F)
    return q, a


def rise(d):
    q, a = front(d)
    if q < 0.50:
        return R + 6
    pleat = 9 * math.sin(9 * a) * smooth(0.9, 1.4, q)
    over = 16 * (smooth(-0.02, 0.02, a * math.sin(q) - 0.12) if abs(a) < 0.6 else 0) * (1 if q < 2.7 else 0)
    return R + 22 + pleat + over * (1 - smooth(0.3, 0.6, a))


def dn(q, a):
    o = F * math.cos(a) + S * math.sin(a)
    d = UP * math.cos(q) + o * math.sin(q)
    f = -UP * math.sin(q) + o * math.cos(q)
    return d, f, np.cross(d, f)


def button(w, c, d, f, r, hue, tip):
    n = W.unit(d + f * tip)
    g = W.unit(f - n * (f @ n))
    s = np.cross(n, g)
    w.part = "button"
    for i in range(16):
        a = math.tau * i / 16
        o = g * math.cos(a) + s * math.sin(a)
        w.plate(c + o * r * 0.90 + n * 8, W.unit(n + o * 0.22), W.unit(np.cross(o, n)), (r * 0.24, 22, math.tau * r * 0.9 / 16 * 0.95), hue)
        if i % 2 == 0:
            w.plate(c + o * r * 0.60, n, W.unit(np.cross(o, n)), (r * 0.30, 14, math.tau * r * 0.6 / 8 * 0.92), hue)
    for e in (-1, 1):                                             # four holes, and the thread
        w.part = "thread"
        v = W.unit(g + s * e)
        w.plate(c + n * (15 + 5 * e), n, v, (9, 8, r * 0.74), W.BLUE)


def coat(w):
    for k in range(9):                                            # done up one out
        q = 0.80 + 0.232 * k
        d, f, s = dn(q, 0.0)
        c = d * (rise(d) + 26)
        button(w, c, d, f, 56, C, 0.0)
        d2, f2, s2 = dn(q + 0.10, 0.21 / max(0.45, math.sin(q)))
        for e in (-1, 1):                                         # the hole that it ought to be in
            w.part = "hole"
            w.plate(d2 * (rise(d2) + 12) + f2 * 9 * e, d2, s2, (8, 10, 74), W.BLUE)
    for i in range(46):                                           # the edge, and it is stitched
        q = 0.62 + 2.06 * (i + 0.5) / 46
        d, f, s = dn(q, 0.15 / max(0.3, math.sin(q)))
        w.part = "edge"
        w.plate(d * (rise(d) + 11), d, f, (17, 14, 2.06 * R / 46 * 0.97), W.BLUE if i % 2 else C)
    for lev in range(5):                                          # right up to the neck
        for i in range(44):
            a = 0.16 + (math.tau - 0.32) * (i + 0.5) / 44
            q = 0.50 + 0.012 * lev
            d, f, s = dn(q, a)
            r = R * math.sin(q) + 11 * lev + 1.6 * lev * lev
            o = F * math.cos(a) + S * math.sin(a)
            tall = 1 - 0.55 * smooth(0.75, 0.16, min(a, math.tau - a))
            c = o * r + UP * (R * math.cos(0.50) + 14 + 37 * lev * tall)
            w.part = "collar"
            w.plate(c, W.unit(o - UP * (0.28 + 0.1 * lev)), W.unit(UP + o * (0.28 + 0.1 * lev)), (r * (math.tau - 0.32) / 44 * 0.97, 14, 37 * tall), B if (i + lev) % 5 else W.BLUE)
            if lev == 4:
                w.part = "fur"
                w.plate(c + UP * 34 * tall + o * 12, W.unit(UP + o * 0.4), W.unit(np.cross(UP, o)), (34, 24, r * (math.tau - 0.32) / 44 * 0.93), C if i % 3 else W.BLUE)
    for e in (-1, 1):                                             # pockets, with a boat in
        d, f, s = dn(1.46, 1.02 * e)
        c = d * (rise(d) + 20)
        for i in range(-2, 3):
            for j in range(3):
                w.part = "pocket"
                p = W.unit(c + s * 42 * i + f * 42 * j)
                w.plate(p * (rise(p) + 20 + 9 * (2 - j)), W.unit(p - f * 0.22), f, (40, 13, 40), C if j == 0 else (A if (i + j) % 3 else W.BLUE))
        u = -f
        for m in range(4):
            for g in (-1, 1):
                w.part = "boat"
                w.plate(c + d * 28 + u * (34 + 4 * abs(m - 1.5)) + s * 36 * (m - 1.5) + d * 17 * g, W.unit(d * g - u * 0.4), s, (34, 9, 35), C)
        for m in range(3):
            w.part = "sail"
            w.plate(c + d * 28 + u * (72 + 32 * m), d, u, (74 - 20 * m, 8, 30), W.BLUE)


def duck(w, c, d, g, k=1.0):
    w.part = "duck"
    for x, r in ((-19, 14), (0, 21), (19, 15)):
        hoop(w, c + d * 24 * k + g * x * k, g, d, r * k, 7, 18 * k, 8, (A, W.BLUE) if x else (A,), tilt=0)
    hoop(w, c + d * 56 * k + g * 22 * k, d, g, 13 * k, 6, 25 * k, 7, (B, B, W.BLUE), tilt=0)
    w.plate(c + d * 58 * k + g * 42 * k, d, g, (15 * k, 7, 20 * k), C)


def rest(w):
    coat(w)
    for ring in range(5):                                         # what you can still see of it
        r = 26 + 38 * ring
        n = max(5, round(math.tau * r / 44))
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            e = W.unit(UP * R + o * r)
            w.part = "water"
            w.plate(e * (R + 20 + 5 * math.sin(1.3 * ring)), W.unit(e + o * 0.16 * math.cos(1.3 * ring)), W.unit(np.cross(o, e)), (36, 12, math.tau * r / n * 0.95), A if (i + ring) % 4 else W.BLUE)
    for k in range(7):                                            # and they are not pleased
        a = 0.9 * k + 0.4
        r = 60 + 90 * (k % 2)
        e = W.unit(UP * R + (F * math.cos(a) + S * math.sin(a)) * r)
        duck(w, e * (R + 30), e, W.unit(turned(e, F * math.cos(2.2 * k) + S * math.sin(2.2 * k))), 1.35)
    for k in range(9):                                            # it takes three to a button
        q = 0.80 + 0.232 * k
        for m in range(3):
            a = (-0.21, 0.40, -0.36)[m] / max(0.5, math.sin(q))
            d, f, s = dn(q + 0.05 * (m - 1), a)
            w.part = "folk"
            person(w, d * (rise(d) + 2), d, W.unit(turned(d, UP) if m == 2 else (s if m == 0 else -s)), (A, W.BLUE, A)[(k + m) % 3], (C, C, B)[(k + m) % 3], (1.6, 1.6) if m < 2 else (0.5, 2.7), 1.0)

    def clear(d, x, z):
        q, a = front(d)
        return q < 0.74 or abs(a) * math.sin(q) < 0.50 or abs(q - 1.42) < 0.36 and abs(abs(a) - 1.02) < 0.40

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3 == 0:                                            # it goes all the way round, and so does the snow
            for h, r in ((0, 40), (1, 32), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (44 + 33 * h), d, f, r, 8 - h, 35, 10, (W.BLUE, A), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (A, W.BLUE)[k % 2], (C, A)[k % 2], 1 + k % 2, 1.05, C)
        else:
            w.part = "folk"
            person(w, c, d, f, A, C, (2.5, 0.6), 1.1)
    spread(w, 178, clear, put)

    def paint(d, i, h):
        q, a = front(d)
        if q < 0.50:
            return None
        seam = abs(abs(a) - 2.0) * math.sin(q) < 0.06
        return ("coat", C if seam or q > 2.22 else (B if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="flake")
    land.first(w, "thread", "button", "hole", "duck", "folk", "edge", "fur", "collar", "pocket", "boat", "sail", "water", "window", "door", "house", "roof", "tree", "coat", "core", "core")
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
    "whole": look(F * 1010 + UP * 430 + S * 170, UP * 90, 100, UP),
    "neck": look(F * 620 + UP * 900 + S * -230, UP * 460, 104, UP),
    "buttons": look(at_(0.62, -100, 170)[0], at_(1.35, 0, 20)[0], 108, at_(0.9)[1]),
    "down": look(at_(1.05, 30, 250)[0], at_(2.0, 0, 0)[0], 106, at_(1.4)[1]),
    "ducks": look(UP * 640 - F * 190 + S * 40, UP * 510 + F * 60, 110, UP),
    "pocket": look(F * 560 + S * 700 + UP * 260, F * 270 + S * 420 + UP * 30, 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Pinewood", "layers"), "sky": "Frost"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelodina", "Mass", 4), ("Cygnus", "Space", 4), ("Aphrodita", "Time", 4), ("Gerris", "Charge", 4), ("Ailurus", "Space", 4))]
HIVES = []

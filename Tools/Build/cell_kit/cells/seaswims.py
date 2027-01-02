"""the sea learning to swim, in armbands, at the baths
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seaswims"
SEED = 4776
NAME = "It Will Not Put Its Face In"
DESCRIPTION = "The sea is learning to swim. It goes to the baths on a Tuesday in a rubber hat and two armbands. It is all up at the shallow end holding on to the rail, and there is no water in the pool except for it. The lady on the side has got a pole and a whistle. It will not put its face in."
ORIGIN = {
    "maker": "the sea, on a Tuesday",
    "today": "two armbands, and a rubber hat",
    "needs": "nobody to splash it",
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


LONG, HALF, DEEP = 0.98, 236, 108


def rise(d):
    return R + 12


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def pool(w):
    n = 21
    for e in (-1, 1):
        for i in range(n):
            t = -LONG + 2 * LONG * (i + 0.5) / n
            L = 2 * LONG / n * R
            for h in range(3):
                c, d, f, s = at_(t, HALF * e, 18 + 36 * h)
                w.part = "tiles"
                w.plate(c, s, d, (L * 0.99, 13, 35), W.BLUE if (i + h) % 2 else B)
            for m in range(2):
                c, d, f, s = at_(t, (HALF + 34 + 50 * m) * e, DEEP + 8)
                w.part = "side"
                w.plate(c, d, f, (48 * 1.2, 12, L * 1.18), C if (i + m) % 3 else W.BLUE)
        for j in range(-5, 6):
            for h in range(3):
                c, d, f, s = at_(LONG * e, 43 * j, 18 + 36 * h)
                w.part = "tiles"
                w.plate(c, f, d, (42 * 1.12, 13, 35), W.BLUE if (j + h) % 2 else B)
            for m in range(2):
                c, d, f, s = at_((LONG + 0.075 + 0.105 * m) * e, 43 * j, DEEP + 8)
                w.part = "side"
                w.plate(c, d, f, (42 * 1.2, 12, 46 * 1.2), C if (j + m) % 3 else W.BLUE)
        for i in range(14):                                       # the rail
            c, d, f, s = at_(-0.92 + 0.14 * i, (HALF - 22) * e, DEEP - 6)
            w.part = "rail"
            w.plate(c, s, f, (9, 9, 0.135 * (R + 114)), C)
    for j in (-2, -1, 0, 1, 2):                                   # the lanes are lying on the bottom
        for i in range(26):
            t = -0.93 + 0.064 * i
            c, d, f, s = at_(t, 80 * j + 11 * math.sin(3.3 * t + j), 9)
            w.part = "rope"
            w.plate(c, d, f, (13, 11, 23), (C, W.BLUE)[i % 2])


def sea(w):
    """all up at the shallow end"""
    c0, d, f, s = at_(-0.70, 0, 0)
    g = f                                                         # looks down the pool
    x = np.cross(d, g)
    for h in range(4):                                            # the lot of it
        r = (196, 178, 150, 112)[h]
        w.part = "sea"
        hoop(w, c0 + d * (24 + 42 * h), d, g, r, round(math.tau * r / 48), 43, 14, ((A, A, W.BLUE), (A,))[h % 2], tilt=0.25 + 0.14 * h)
    for i in range(16):                                           # it splashes a bit, round the edge
        a = math.tau * i / 16
        o = g * math.cos(a) + x * math.sin(a)
        w.part = "splash"
        w.plate(c0 + o * 214 + d * 22, W.unit(d + o * 0.4), W.unit(o - d * 0.6), (26, 9, 34), W.BLUE)
    c = c0 + d * 268
    orb(w, c, d, g, 96, ((A,), (A, A, W.BLUE)), "head", 8, 40)
    for k in range(4):                                            # a rubber hat
        r = (103, 94, 71, 36)[k]
        w.part = "hat"
        hoop(w, c + d * (28 + (0, 34, 64, 86)[k]) - g * 4, d, g, r, max(6, round(math.tau * r / 42)), 37, 13, (C, C, W.BLUE) if k % 2 else (C,), tilt=(0.1, 0.45, 0.8, 1.2)[k])
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + g * 101 + x * 34 * e + d * 4, g, d, (34, 12, 38), W.BLUE)
        w.plate(c + g * 110 + x * 34 * e - d * 7, g, d, (14, 10, 17), B)
        w.plate(c + g * 98 + x * 36 * e + d * 31, g, W.unit(x * e - d * 0.45), (10, 13, 38), B)
    for i in range(-2, 3):
        w.plate(c + g * 98 + x * 15 * i - d * (38 + 5 * (abs(i) % 2)), g, x, (9, 12, 15), B)
    for e in (-1, 1):                                             # arms, and armbands
        p = c0 + d * 178 + x * 108 * e
        v = W.unit(x * e - d * 0.42 + g * 0.55)
        for k in range(4):
            w.part = "arm"
            r = 24 - k
            if k == 1:
                w.part = "band"
                for m, rr in ((-1, 40), (0, 50), (1, 40)):
                    hoop(w, p + v * (54 + 17 * m), v, d, rr, 10, 16, 14, (C, C, B) if m else (C,), tilt=0.5 * m)
            else:
                hoop(w, p + v * (16 + 38 * k), v, d, r, 7, 34, 11, (A, A, W.BLUE), tilt=0)
        w.part = "band"
        w.plate(p + v * 162, W.unit(d + x * 0.2 * e), g, (30, 22, 44), A)


def people(w):
    c, d, f, s = at_(-0.30, -(HALF + 52), DEEP + 14)              # the lady on the side
    g = W.unit(s + f * -0.7)
    w.part = "folk"
    person(w, c, d, g, B, C, (1.5, 0.6), 1.9)
    p = c + d * 120
    for i in range(6):                                            # a pole
        v = W.unit(g - d * 0.05)
        w.part = "pole"
        w.plate(p + v * (34 + 36 * i), W.unit(np.cross(v, np.cross(d, v))), v, (9, 9, 35), W.BLUE)
    hoop(w, p + W.unit(g - d * 0.05) * 268, d, f, 25, 8, 12, 10, (C, W.BLUE), tilt=0)
    for k in range(10):                                           # small waves, waiting for their turn
        c, d, f, s = at_(0.02 + 0.088 * k, HALF + 58, DEEP + 14)
        g = W.unit(-s)
        x = np.cross(d, g)
        hue = (A, B, W.BLUE)[k % 3]
        w.part = "wavelet"
        for h in range(4):
            a = 0.4 + 0.66 * h
            for i in (-1, 1):
                w.plate(c + x * 9 * i + g * (20 * math.cos(a)) + d * (25 * math.sin(a) + 10), W.unit(g * math.cos(a) + d * math.sin(a)), x, (18, 9, 17), W.BLUE if h == 2 and hue != W.BLUE else hue)
    for k in range(6):                                            # cubicles
        for e in (-1, 1):
            c, d, f, s = at_(-0.72 + 0.29 * k, (HALF + 168) * e, 0)
            for h in range(4):
                w.part = "cubicle"
                w.plate(c - s * 30 * e + d * (24 + 45 * h), s, d, (104, 11, 44), (C, B, A)[(k + (e > 0)) % 3] if h in (1, 2) else W.BLUE)
                for m in (-1, 1):
                    w.plate(c + f * 57 * m + d * (24 + 45 * h), f, d, (52, 10, 44), W.BLUE)
    c, d, f, s = at_(LONG + 0.13, 0, DEEP)                        # the board
    for e in (-1, 1):
        for h in range(4):
            w.part = "rail"
            w.plate(c + s * 32 * e + d * (34 + 40 * h), f, d, (12, 12, 39), C)
    for i in range(6):
        w.part = "pole"
        w.plate(c + d * 196 - f * (36 * i - 34), d, f, (52, 11, 35), W.BLUE if i % 2 else A)
    w.part = "folk"
    person(w, c + d * 202 - f * 110, d, W.unit(-f), C, W.BLUE, (2.6, 2.6), 1.1)


def roof(w):
    """glass, over the lot"""
    for i in range(8):
        t = -1.02 + 0.292 * i
        n = 17
        for k in range(n):
            a = math.pi * (k + 0.5) / n
            y, z = 408 * math.cos(a), 178 + 286 * math.sin(a)
            c, d, f, s = at_(t, y, z)
            v = W.unit(-s * 408 * math.sin(a) + d * 286 * math.cos(a))
            w.part = "rib"
            w.plate(c, f, v, (22, 20, math.pi * 350 / n * 1.22), B if k % 4 else W.BLUE)
            if i < 7 and k % 4 == 0:
                c, d, f, s = at_(t + 0.146, y, z)
                w.plate(c, d, f, (13, 11, 0.27 * (R + z)), C)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(t) < 1.36 and abs(y) < 500

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 2 % 3], (B, C, A)[k // 2 % 3], 1 + k % 3, 0.95, A)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (58 + 27 * h), d, f, (24, 33, 21)[h], (6, 8, 6)[h], 27, 12, (A, A, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 23, f, d, (12, 12, 44), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(t) < LONG and abs(y) < HALF:
            return ("bottom", B if (i // 2) % 2 else W.BLUE, False, 0)
        return ("land", ((A if d @ UP < -0.2 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(4 * q)) < 0.4 else ((A if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sea(w)
    people(w)
    pool(w)
    roof(w)
    rest(w)
    core(w)
    air.fill(w, "duck", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="shell")
    land.first(w, "eye", "hat", "band", "arm", "head", "splash", "sea", "folk", "pole", "rope", "rail", "wavelet", "cubicle", "side", "tiles", "rib", "window", "door", "house", "roof", "tree", "bottom", "land", "core", "core")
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
    "whole": look(F * 760 + UP * 1010 + S * 180, UP * 420, 106, UP),
    "sea": look(at_(0.06, 40, 250)[0], at_(-0.68, 0, 210)[0], 106, at_(-0.3)[1]),
    "length": look(at_(0.86, -60, 260)[0], at_(-0.5, 0, 150)[0], 108, at_(0.3)[1]),
    "lady": look(at_(-0.16, 150, 330)[0], at_(-0.36, -230, 170)[0], 108, at_(-0.3)[1]),
    "board": look(at_(0.30, 130, 200)[0], at_(1.08, 0, 230)[0], 106, at_(0.7)[1]),
    "bottom": look(at_(-0.2, 100, 60)[0], at_(-0.7, -20, 230)[0], 108, at_(-0.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Neverputmuchin", "cytoplasm": ("Puddle", "streams"), "sky": "Onlyuptoyourknees"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpinyLobster", "Charge", 4), ("SpiderCrab", "Space", 4), ("Harlequin", "Time", 4), ("Torpedo", "Mass", 4), ("SeaDragon", "Mass", 4))]
HIVES = []

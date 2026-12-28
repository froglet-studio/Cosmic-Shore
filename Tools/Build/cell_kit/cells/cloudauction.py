"""An auction of clouds, and nobody dares to scratch his nose.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "cloudauction"
SEED = 4669
NAME = "Sold, to the Lady Who Was Waving"
DESCRIPTION = "They are led in one at a time on a string. The long flat one has never been any trouble. There is one that looks like a horse from the left and they are all sitting on the left. A farmer wants something that will rain, he does not mind what it looks like. The small one was not meant to be in the sale and has been crying on the carpet. There is a man at the back who buys fog. The hammer has got a dent in it from last year, when they sold the thunder. The ones who are sold go out through the roof. Fly in over the hats, round the one on the string, and out through the roof."
ORIGIN = {
    "maker": "an auctioneer, with a dent in his hammer",
    "today": "one cloud at a time, on a string",
    "needs": "nobody to scratch his nose",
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


HX, HZ, HY = 400.0, 330.0, 330.0                                  # the hall, and it has to be a high one


def rise(d):
    return table(d, 560, 0.36)


def puff(w, c, u, f, k, hue, seed, shape):
    """no two the same, and he will tell you so"""
    w.part = "cloud"
    s = np.cross(u, f)
    for i, (x, y, z, r) in enumerate(shape):
        q = c + (f * x + u * y + s * z) * k
        r *= k
        hoop(w, q, u, f, r * 0.82, 7, r * 0.8, r * 0.75, (hue, hue, W.BLUE), off=0.4 * i)
        w.plate(q + u * r * 0.52, u, f, (r * 1.05, 8, r * 1.05), hue if i % 2 else W.BLUE)
        w.plate(q - u * r * 0.52, u, f, (r * 1.05, 8, r * 1.05), hue)


ROUND = ((0, 0, 0, 40), (46, -6, 8, 30), (-46, -8, -6, 32), (8, 30, 10, 29), (-6, -4, 40, 28), (4, -6, -42, 28))
FLAT_ = tuple((54 * i - 162, 4 * math.sin(i), 6 * math.cos(2 * i), 30 - 1.5 * abs(i - 3)) for i in range(7))
HORSE = ((0, 0, 0, 34), (44, 4, 0, 33), (-42, 0, 0, 35), (76, 34, 0, 23), (96, 66, 0, 21), (124, 62, 0, 16), (50, -42, 11, 13), (52, -68, 11, 12), (-46, -42, -11, 13), (-50, -68, -11, 12), (-78, 12, 0, 13), (-94, -10, 0, 11))
SMALL = ((0, 0, 0, 27), (26, -4, 4, 19), (-25, -4, -4, 20))


def hall(w):
    for i in range(11):
        for j in range(9):
            x, z = -HX + 2 * HX * (i + 0.5) / 11, -HZ + 2 * HZ * (j + 0.5) / 9
            w.part = "floor"
            aisle = abs(z) < 50 or x > 190
            w.plate(G(x, 0, z), UP, F, (71, 9, 70), (C if (i + j) % 3 else W.BLUE) if aisle else (B if (i + j) % 2 else W.BLUE))
    for i in range(11):
        x = -HX + 2 * HX * (i + 0.5) / 11
        for e in (-1, 1):
            for h in range(4):
                w.part = "wall"
                if h == 2 and i % 2:
                    w.part = "pane"
                    w.plate(G(x, 38 + 72 * h, (HZ + 8) * e), S, UP, (56, 6, 66), C)
                else:
                    w.plate(G(x, 38 + 72 * h, (HZ + 8) * e), S, UP, (71, 10, 70), A if h % 2 == 0 or i % 3 else W.BLUE)
        for h in range(-4, 5):                                    # and some of it is open, for the ones who are sold
            a = 0.31 * h
            if abs(h) < 3 and 2 < i < 9:
                if i % 3 == 0:
                    w.part = "rib"
                    w.plate(G(x, 278 + 150 * math.cos(a) - 34, HZ * 1.02 * math.sin(a) / math.sin(1.24)), W.unit(UP * math.cos(a) + S * math.sin(a) * 0.5), W.unit(S * math.cos(a) - UP * math.sin(a) * 0.5), (14, 16, 104), C)
                continue
            w.part = "roofing"
            w.plate(G(x, 278 + 150 * math.cos(a) - 34, HZ * 1.02 * math.sin(a) / math.sin(1.24)), W.unit(UP * math.cos(a) + S * math.sin(a) * 0.5), F, (106, 9, 71), B if (i + h) % 4 else W.BLUE)
    for j in range(9):
        z = -HZ + 2 * HZ * (j + 0.5) / 9
        for h in range(4):
            w.part = "wall"
            w.plate(G(HX + 8, 38 + 72 * h, z), F, UP, (71, 10, 70), A if (j + h) % 4 else W.BLUE)
            if not (abs(z) < 90 and h < 3):                       # they are led in by here
                w.plate(G(-HX - 8, 38 + 72 * h, z), F, UP, (71, 10, 70), A if (j + h) % 4 else W.BLUE)


def sale(w):
    """sold, to the lady who was waving"""
    n = 0
    for i in range(6):
        for j in range(8):
            if j in (3, 4):
                continue
            x, z = -290 + 82 * i, 74 * (j - 3.5)
            n += 1
            w.part = "bench"
            w.plate(G(x - 13, 24, z), UP, S, (24, 7, 70), C)
            w.plate(G(x - 26, 44, z), F, S, (34, 7, 70), W.BLUE)
            if n % 6 == 5:
                continue
            w.part = "bidder"
            person(w, G(x - 6, 5, z), UP, F, (A, C, W.BLUE)[n % 3], (C, B, A)[n % 3], (2.8, 0.3) if n == 14 else (0.35, 0.35), 0.86)
    w.part = "desk"                                               # it has a dent, from the thunder
    for h in range(3):
        w.plate(G(300, 22 + 40 * h, -150), F, S, (39, 60, 92 - 6 * h), C if h % 2 else B)
    w.plate(G(294, 128, -150), W.unit(UP - F * 0.3), S, (70, 8, 96), W.BLUE)
    w.part = "man"
    person(w, G(340, 60, -150), UP, W.unit(-F + S * 0.3), W.BLUE, B, (2.5, 0.8), 1.35)
    w.part = "hammer"
    w.plate(G(306, 222, -132), F, UP, (9, 9, 52), C)
    for h in range(3):
        w.plate(G(306, 268, -152 + 20 * h), S, UP, (36, 18, 36), C if h != 1 else W.BLUE)
    w.part = "string"                                             # one at a time
    c = G(240, 176, 40)
    puff(w, c, UP, W.unit(-F * 0.25 + S), 1.0, W.BLUE, 1, HORSE)
    w.part = "string"
    for h in range(5):
        w.plate(c - UP * (54 + 24 * h) - F * 10 * h, F, UP, (5, 5, 22), C)
    w.part = "man"
    person(w, G(196, 5, 40), UP, F, C, A, (2.3, 0.4), 0.95)
    puff(w, G(136, 34, -36), UP, F, 0.9, A, 2, SMALL)             # it was not meant to be in the sale
    w.part = "tear"
    for h in range(5):
        w.plate(G(136 - 14 * h, 10, -10 + 7 * h), UP, F, (11, 5, 15), A)
    puff(w, G(-120, 430, 30), UP, F, 1.1, W.BLUE, 3, ROUND)       # those are sold
    puff(w, G(70, 505, -60), UP, S, 1.0, A, 4, ROUND)


def queue(w):
    """the next lot, please"""
    for i in range(9):
        t = -0.98 - 0.2 * i
        p, d, f, s = at_(t, 20 * math.sin(2 * i), 0)
        g = f
        c = d * (rise(d) + 128 + 22 * math.sin(1.3 * i))
        puff(w, c, d, g if i % 2 else turned(d, f + s * 0.3), 0.98, (W.BLUE, A, B, W.BLUE, C)[i % 5], i, (ROUND, FLAT_, ROUND, SMALL)[i % 4])
        w.part = "string"
        for h in range(3):
            w.plate(c - d * (52 + 24 * h) + f * 8 * h, f, d, (5, 5, 22), C)
        w.part = "man"
        q = W.unit(d * R + f * 34)
        person(w, q * (rise(q) + 4), q, turned(q, f), (C, B, A)[i % 3], (B, C, W.BLUE)[i % 3], (0.4, 2.0), 0.95)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.6 or (-2.8 < t < 0 and abs(z) < 170)

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * rise(d)
        if k % 4 == 0:                                            # he does not mind what it looks like
            w.part = "crop"
            for i in range(3):
                for j in (-1, 1):
                    w.plate(c + f * (31 * i - 31) + np.cross(d, f) * 22 * j + d * 14, f, d, (17, 8, 27), C if (i + j) % 2 else W.BLUE)
        elif k % 4 == 1:
            hs(w, c + d * 3, d, f, (W.BLUE, B, A)[k // 4 % 3], C, 1, 1.0)
        elif k % 4 == 2:
            puff(w, d * (rise(d) + 190 + 30 * (k % 3)), d, f, 0.95, (W.BLUE, A)[k // 4 % 2], k, (ROUND, SMALL)[k // 4 % 2])
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 31), (2, 19)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 110, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.5 and abs(d @ F) * BASE < (HX + 36) * (d @ UP) and abs(d @ S) * BASE < (HZ + 36) * (d @ UP):
            return None
        return ("land", (C, B, A, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE if int(q * 9) % 3 else A, 0) if lat > 0.2 * math.sin(4 * q) else ((C if int((lat + 2) * 5) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sale(w)
    queue(w)
    hall(w)
    rest(w)
    core(w)
    land.first(w, "tear", "hammer", "string", "man", "bidder", "desk", "bench", "cloud", "rib", "pane", "roofing", "wall", "floor", "window", "door", "house", "roof", "crop", "tree", "land", "core", "core")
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
    "whole": look(-F * 820 + UP * 1000 + S * 460, UP * 560, 104, UP),
    "in": look(G(-370, 130, 0), G(200, 130, 10), 108, UP),
    "horse": look(G(20, 190, 190), G(240, 170, 20), 104, UP),
    "floor": look(G(330, 250, 210), G(-160, 60, -20), 108, UP),
    "up": look(G(-250, 100, 20), G(0, 470, -10), 106, F),
    "queue": look(at_(-1.0, 190, 300)[0], at_(-1.7, 0, 110)[0], 104, at_(-1.35)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Puddle", "layers"), "sky": "Spiral"}
FLORA = [
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rhamphorhynchus", "Space", 4), ("Draco", "Mass", 4), ("Owlfly", "Charge", 4), ("Spoonwing", "Time", 4), ("Quetzalcoatlus", "Mass", 2))]
HIVES = []

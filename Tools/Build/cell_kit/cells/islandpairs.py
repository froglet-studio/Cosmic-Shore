"""Islands moored in pairs, like shoes outside a door.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "islandpairs"
SEED = 4819
NAME = "They Come in Pairs"
DESCRIPTION = "The islands come in pairs, a left one and a right one. The sea leaves them outside the door at night and somebody gives them a polish. Do not live on the left one if your mother is on the right one. They have been known to go out."
ORIGIN = {
    "maker": "the sea, last thing at night",
    "today": "a left one, a right one and a tin of polish",
    "needs": "them back outside by seven",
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


def outline(x, e):
    """half the width of a shoe, on each side, x from -1 (heel) to 1 (toe)"""
    if abs(x) >= 1:
        return 0, 0
    if x < -0.25:
        a = 0.40 * math.sqrt(max(0, 1 - ((x + 0.42) / 0.60) ** 2)) if x < -0.42 else 0.40 - 0.07 * smooth(-0.42, -0.1, x)
        return a, a
    big = 0.53 * math.sqrt(max(0, 1 - max(0, (x - 0.38) / 0.64) ** 2)) if x > 0.38 else 0.33 + 0.20 * smooth(-0.25, 0.38, x)
    small = 0.44 * math.sqrt(max(0, 1 - max(0, (x - 0.22) / 0.76) ** 2.4)) if x > 0.22 else 0.33 + 0.11 * smooth(-0.25, 0.22, x)
    return (big, small) if e > 0 else (small, big)


# where each of them has been left, toes pointing at the door: angle, sideways, size
PAIRS = ((0.44, 0, 1.42, 0.0), (1.30, -170, 0.62, 0.3), (1.42, 215, 0.56, -0.3), (2.15, 30, 0.66, 0.2), (-1.10, 190, 0.60, 0.4), (-1.28, -190, 0.62, -0.5), (-2.25, 60, 0.70, 0.1))


def shoes():
    for t, y, k, turn in PAIRS:
        c, d, f, s = at_(t, y, 0)
        g = W.unit(-f * math.cos(turn) + s * math.sin(turn))
        for e in (-1, 1):
            q = np.cross(d, g)
            m = W.unit(c + q * 124 * k * e)
            h = W.unit(g - m * (g @ m))
            yield m, h, np.cross(m, h), 215 * k, e, k


SHOES = list(shoes())


def rise(d):
    return R + 8 + 4 * math.sin(9 * float(d @ S) + 5 * float(d @ F))


def shoe(w, m, h, q, L, e, k):
    rows = max(7, round(2 * L / 44))
    for i in range(rows):
        x = -1 + 2 * (i + 0.5) / rows
        a, b = outline(x, e)
        lo, hi = -a * L, b * L
        n = max(1, round((hi - lo) / 42))
        for j in range(n):
            y = lo + (hi - lo) * (j + 0.5) / n
            tall = 26 + (k * 64 * math.exp(-((x - 0.62) / 0.26) ** 2) + k * 44 * math.exp(-((x + 0.62) / 0.24) ** 2)) * max(0, 1 - (2 * abs(y - (lo + hi) / 2) / (hi - lo + 1)) ** 2)
            p = W.unit(m * R + h * x * L + q * y)
            gx = (x - 0.62) / 0.26 ** 2 * math.exp(-((x - 0.62) / 0.26) ** 2) * 128 * k / L + (x + 0.62) / 0.24 ** 2 * math.exp(-((x + 0.62) / 0.24) ** 2) * 88 * k / L
            w.part = "island"
            w.plate(p * (R + 12 + tall), W.unit(p + h * gx * 0.7), W.unit(h - p * gx * 0.7), ((hi - lo) / n * 0.95, 14, 2 * L / rows * 0.95), (B if e < 0 else C) if (i + 2 * j) % 6 else W.BLUE)
        for g, y in ((-1, lo), (1, hi)):                          # the beach goes all the way round, like a sole
            p = W.unit(m * R + h * x * L + q * (y + 11 * g))
            w.part = "beach"
            w.plate(p * (R + 20), W.unit(q * g + p * 0.6), h, (34, 20, 2 * L / rows * 1.0), (C if e < 0 else B) if i % 5 else W.BLUE)
    for i in range(4):                                            # the road that laces it up
        x = 0.36 - 0.17 * i
        p = W.unit(m * R + h * x * L)
        for g in (-1, 1):
            w.part = "lace"
            v = W.unit(q * g + h * 0.45)
            w.plate(p * (R + 58 + 6 * g + 18 * k * (i < 2)), p, v, (16, 13, 0.62 * L), W.BLUE if g < 0 else A)
    for g in (-1, 1):
        p = W.unit(m * R + h * -0.22 * L + q * g * 0.17 * L)
        o = W.unit(q * g + h * 0.5)
        for a in range(8):
            t = math.tau * a / 8
            w.part = "lace"
            c = p * (R + 72) + o * 34 * k
            u = o * math.cos(t) * 34 * k + np.cross(p, o) * math.sin(t) * 17 * k
            v = W.unit(-o * math.sin(t) * 34 + np.cross(p, o) * math.cos(t) * 17)
            w.plate(c + u, p, v, (11, 10, 24 * k), W.BLUE if a % 2 else A)
    for i, (x, y) in enumerate(((-0.62, 0.05), (0.66, 0.12), (0.60, -0.20), (-0.76, -0.18), (0.80, -0.02), (-0.50, 0.24))[:4 if k > 0.9 else 2]):
        p = W.unit(m * R + h * x * L + q * y * L)
        tall = 26 + k * 60
        if i % 2 == 0:
            hs(w, p * (R + 8 + tall), p, h * (1 if i % 4 else -1), (C, W.BLUE)[i % 4 == 0], (A, C)[i % 4 == 0], 1, 0.66 + 0.2 * k, A)
        else:
            for a, r in ((0, 26), (1, 17)):
                w.part = "tree"
                hoop(w, p * (R + 8 + tall) + p * (22 + 30 * a), p, h, r, 6 - a, 31, 9, (A, A, W.BLUE), tilt=0.5)


def door(w):
    c, d, f, s = at_(-0.40, 0, 0)
    for h in range(13):
        for j in range(-3, 4):
            edge = abs(j) == 3 or h > 10
            z = 26 + 41 * h
            w.part = "frame" if edge else "door"
            pane = h in (7, 8, 9) and abs(j) in (1,)
            w.plate(c + d * z + s * 43 * j - f * (0 if edge else 12), f, d, (41, 26 if edge else 13, 39), C if edge else (W.BLUE if pane or (h in (0, 5, 10)) else A))
    w.part = "knob"
    hoop(w, c + d * 262 + s * 74 + f * 14, f, d, 14, 7, 20, 10, (C, W.BLUE), tilt=0)
    w.plate(c + d * 210 + f * 2, f, s, (18, 12, 70), C)           # the letter box
    for i in range(4):                                            # the mat
        for j in range(-4, 5):
            p = W.unit(at_(-0.33 + 0.078 * i, 0, 0)[0] + s * 44 * j)
            w.part = "mat"
            if i == 3:
                continue
            w.plate(p * (R + 22), p, turned(p, F), (41, 12, 35), C if (i + j) % 2 else W.BLUE)
    c, d, f, s = at_(0.40, -418, 0)                               # somebody gives them a polish
    w.part = "folk"
    g = W.unit(s)
    person(w, c + d * 8, d, g, C, B, (1.7, 1.2), 2.4)
    w.part = "brush"
    p = c + s * 108 + d * 128 + f * 20
    w.plate(p, d, f, (46, 22, 92), W.BLUE)
    for i in range(3):
        for j in (-1, 1):
            w.plate(p - d * 25 + f * 30 * (i - 1) + s * 12 * j, f, d, (18, 18, 25), A)
    c, d, f, s = at_(0.80, -400, 0)
    w.part = "tin"
    hoop(w, c + d * 34, d, f, 48, 11, 40, 9, (B, B, W.BLUE), tilt=0)
    w.plate(c + d * 52, d, f, (66, 9, 66), C)
    p = W.unit(c + f * 96)
    hoop(w, p * (R + 24), p, turned(p, F), 48, 11, 15, 9, (B, W.BLUE), tilt=0)


def rest(w):
    for a in SHOES:
        shoe(w, *a)
    door(w)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        if d @ UP > 0.55 or -0.8 < t < 1.0 and abs(y) < 420 and d @ UP > 0:
            return True
        return any(abs((d - m) @ h) * R < L + 70 and abs((d - m) @ q) * R < 0.55 * L + 62 and d @ m > 0 for m, h, q, L, e, k in SHOES)

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 2:                                                 # boats between them
            hue = (C, B)[k % 4 == 1]
            for i in range(4):
                g = (i - 1.5) / 1.5
                wide = 46 * (1 - 0.55 * max(0, g) ** 2)
                for e in (-1, 1):
                    w.part = "boat"
                    w.plate(c + f * 34 * (i - 1.5) + s * wide * 0.52 * e + d * 18, W.unit(s * e - d * 0.4 + f * 0.4 * max(0, g)), f, (34, 10, 33), hue)
            for h in range(4):
                w.part = "sail"
                w.plate(c + d * (52 + 33 * h) - f * 6, s, f, (31, 8, 86 - 20 * h), W.BLUE)
        else:
            for m in range(5):
                w.part = "wave"
                y = 40 * (m - 2)
                for h, (x0, z0, lean) in enumerate(((0, 14, 0.5), (12, 40, -0.2))):
                    w.plate(c + s * y + f * x0 + d * z0, W.unit(f - d * lean), W.unit(d + f * lean), (38, 9, 30), W.BLUE if h else A)
    spread(w, 165, clear, put)
    ground(w, rise, 50, lambda d, i, h: ("sea", ((A if d @ UP > -0.15 else (B if d @ S > -0.1 else C)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if lat > 0 else C) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "palm", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="islet")
    land.first(w, "knob", "folk", "brush", "tin", "lace", "window", "door", "house", "roof", "tree", "frame", "mat", "island", "beach", "boat", "sail", "wave", "sea", "core", "core")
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
    "whole": look(at_(0.86, 210, 720)[0], at_(0.22, 0, 60)[0], 100, at_(0)[1]),
    "pair": look(at_(0.72, 0, 540)[0], at_(0.34, 0, 40)[0], 100, at_(0.2)[1]),
    "door": look(at_(0.62, 20, 130)[0], at_(-0.3, 0, 230)[0], 108, at_(0.1)[1]),
    "polish": look(at_(1.02, -190, 330)[0], at_(0.40, -300, 90)[0], 106, at_(0.6)[1]),
    "between": look(at_(1.06, 0, 90)[0], at_(0.0, 0, 110)[0], 114, at_(0.4)[1]),
    "others": look(at_(2.05, 330, 420)[0], at_(1.35, 0, 20)[0], 106, at_(1.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lace", "cytoplasm": ("Seafront", "streams"), "sky": "Hush"}
FLORA = [
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MantisShrimp", "Time", 4), ("Enhydra", "Space", 4), ("SeaDragon", "Charge", 4), ("CoconutCrab", "Mass", 4), ("Firefish", "Charge", 4))]
HIVES = []

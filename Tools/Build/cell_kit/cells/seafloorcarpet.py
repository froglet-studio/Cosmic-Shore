"""The sea lifted up at one corner like a rug, and what has been swept under it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seafloorcarpet"
SEED = 4733
NAME = "It Was All Under There"
DESCRIPTION = "Somebody has lifted up one corner of the sea to sweep, and it was all under there. There is a street, eleven anchors, a bus, and everything anybody ever dropped off a pier. A whale has been moved onto the sofa while they do it. The broom is about the size of a cathedral."
ORIGIN = {
    "maker": "somebody with a broom about the size of a cathedral",
    "today": "the sea, held up by one corner",
    "needs": "whoever dropped all this off the pier",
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
    return R + 12 + 5 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def lifted(u, z):
    """only the one corner"""
    k = 0.42 + 0.58 * smooth(-330, 260, z)
    t = -0.62 + 1.15 * u - 0.16 * k * smooth(0.75, 1.0, u)
    y = 22 + 430 * k * u ** 1.9 + 8 * math.sin(9 * u + z / 70)
    return put_(t, z, y)[0]


def sea(w):
    n, m = 25, 19
    for i in range(n):
        for j in range(m):
            u, z = (i + 0.5) / n, 46 * (j - (m - 1) / 2)
            a, b = lifted(u - 0.5 / n, z), lifted(u + 0.5 / n, z)
            c = lifted(u, z)
            g = W.unit(b - a)
            x = W.unit(lifted(u, z + 20) - lifted(u, z - 20))
            d = np.cross(g, x)
            d = d if d @ c > 0 else -d
            w.part = "sheet"
            w.plate(c, d, g, (44 * max(0.8, float(np.linalg.norm(c)) / (R + 60) * 0.9), 13, float(np.linalg.norm(b - a)) * 1.03), W.BLUE if i == n - 1 or (i * 2 + j * 3) % 9 == 0 else A)
            if (i * 5 + j * 7) % 17 == 0 and u < 0.9:             # it is still doing it
                w.part = "wave"
                w.plate(c + d * 17, W.unit(d + g * 0.5), x, (20, 9, 40), W.BLUE)
    for e, z in ((1, 330), (1, 190)):                             # held up by one corner
        p = lifted(1.0, z)
        d = W.unit(p)
        f = turned(d, F)
        w.part = "hand"
        w.plate(p + d * 34 + f * 46, f, d, (76, 34, 58), C)
        for i in range(4):
            w.plate(p + d * 22 + f * 12 + S * 19 * (i - 1.5), d, f, (16, 17, 58), C)
        w.plate(p - d * 24 + f * 14, d, W.unit(f + S * 0.2), (22, 18, 56), C)
        for i in range(6):
            w.part = "sleeve"
            hoop(w, p + d * (38 + 9 * i) + f * (92 + 30 * i), W.unit(f + d * 0.3), S, 39 + 3 * i, 9, 29, 12, (B, B, W.BLUE), tilt=0)


def under(w):
    """it was all under there"""
    k = 0
    for i in range(5):                                            # there is a street
        for side in (-1, 1):
            t, z = 0.02 + 0.16 * i, 160 + 92 * side
            c, d, f, s = put_(t, z)
            hs(w, c + d * 3, d, -s * side, (B, C, W.BLUE)[k % 3], (C, B, C)[k % 3], 1 + (i > 1), 0.72, A)
            k += 1
    for i in range(11):                                           # eleven anchors
        c, d, f, s = put_(0.3 + 0.15 * (i % 4), -60 - 88 * (i // 4) - 20 * (i % 2), 0)
        v = W.unit(d + f * 0.5 * math.sin(2 * i) + s * 0.5 * math.cos(2 * i))
        x = W.unit(np.cross(v, f))
        for h in range(4):
            w.part = "anchor"
            w.plate(c + v * (20 + 24 * h), np.cross(x, v), v, (11, 11, 23), B)
        w.plate(c + v * 82, v, x, (9, 9, 46), C)
        for e in (-1, 1):
            for q in range(3):
                a = 0.35 + 0.42 * q
                w.plate(c + v * (44 - 36 * math.cos(a)) + x * 38 * math.sin(a) * e, W.unit(-v * math.cos(a) + x * math.sin(a) * e), W.unit(x * math.cos(a) * e + v * math.sin(a)), (11, 10, 17), B)
    c, d, f, s = put_(0.62, 160)                                  # a bus
    v = W.unit(d + s * 0.22)
    x = np.cross(v, f)
    for i in range(5):
        for h in range(3):
            for e in (-1, 1):
                w.part = "bus"
                w.plate(c + f * 27 * (i - 2) + x * 27 * e + v * (20 + 24 * h), x, v, (25, 10, 23), W.BLUE if h == 1 else C)
        w.plate(c + f * 27 * (i - 2) + v * 84, v, f, (62, 10, 25), C)
        w.plate(c + f * 27 * (i - 2) + v * 34, v, f, (40, 10, 25), B)
    for k in range(54):                                           # and everything anybody ever dropped off a pier
        c, d, f, s = put_(-0.18 + 1.35 * ((k * 0.618) % 1), 420 * math.sin(2.4 * k))
        a = 1.9 * k
        g = W.unit(f * math.cos(a) + s * math.sin(a))
        w.part = "bits"
        kind = k % 5
        if kind == 0:                                             # an umbrella
            hoop(w, c + d * 21, W.unit(d + g), g, 19, 7, 9, 22, (C, W.BLUE), tilt=0.35)
        elif kind == 1:                                           # a boot
            w.plate(c + d * 7, d, g, (15, 10, 33), B)
            w.plate(c + d * 23 - g * 9, g, d, (15, 14, 24), B)
        elif kind == 2:                                           # one oar
            w.plate(c + d * 7, d, g, (6, 6, 52), C)
            w.plate(c + d * 7 + g * 38, d, g, (17, 5, 24), W.BLUE)
        elif kind == 3:                                           # a ring
            hoop(w, c + d * 14, d, g, 19, 6, 11, 9, (C, B), tilt=0)
        else:
            w.plate(c + d * 13, W.unit(d + g * 0.3), W.unit(g - d * 0.3), (24, 22, 24), (B, W.BLUE)[k % 2])


def helpers(w):
    c, d, f, s = put_(1.42, -150)                                 # moved onto the sofa while they do it
    g = turned(d, -f + s * 0.4)
    x = np.cross(d, g)
    for i in range(5):
        for h in range(3):
            w.part = "sofa"
            w.plate(c - g * 62 + x * 58 * (i - 2) + d * (22 + 41 * h), g, d, (56, 30, 40), B)
        for j in range(2):
            w.plate(c + g * (44 * j - 14) + x * 58 * (i - 2) + d * 42, d, g, (56, 34, 42), B if (i + j) % 2 else C)
    for e in (-1, 1):
        for h in range(3):
            for j in range(2):
                w.plate(c + x * 164 * e + g * (44 * j - 20) + d * (18 + 31 * h), x, d, (43, 28, 30), B)
    for i in range(9):
        q = i / 8
        r = 56 * math.sin(math.pi * (0.16 + 0.8 * q)) ** 0.8 + 6
        w.part = "whale"
        hoop(w, c + x * (188 - 44 * i) + g * 10 + d * (118 + 26 * smooth(0.6, 1, q)), x, d, r, max(6, round(math.tau * r / 36)), 45, 13, (A, A, A, W.BLUE), tilt=0)
    p = c - x * 214 + d * 158 + g * 10
    for e in (-1, 1):
        w.plate(p - x * 8 + g * 34 * e, W.unit(d - x * 0.3), W.unit(g * e - x * 0.5), (34, 11, 56), A)
        w.part = "eye"
        w.plate(c + x * 158 + d * 128 + g * (10 + 50 * e), g * e, d, (15, 9, 17), C)
        w.part = "whale"
    c, d, f, s = put_(1.02, 250)                                  # the broom
    v = W.unit(d - f * 0.42 + s * 0.1)
    x = np.cross(v, S)
    for i in range(11):
        w.part = "broom"
        w.plate(c + v * (142 + 36 * i), x, v, (24, 24, 34), C if i % 3 else W.BLUE)
    for i in range(7):
        for j in range(2):
            w.plate(c + S * 32 * (i - 3) + x * 26 * (j - 0.5) + v * 118, x, v, (30, 24, 36), B)
            w.part = "bristle"
            for h in range(2):
                w.plate(c + S * (32 + 5 * (1 - h)) * (i - 3) + x * 26 * (j - 0.5) + v * (24 + 40 * h), x, W.unit(v - S * 0.07 * (i - 3)), (15, 13, 38), C if (i + j) % 2 else W.BLUE)
            w.part = "broom"


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -0.75 < t < 1.75 and abs(y) < 450

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        t = math.atan2(d @ F, d @ UP)
        if t < -0.5 or t > 3.0:
            w.part = "wave"
            for i in range(3):
                w.plate(c + f * (22 * i - 22) + d * (8 + 17 * (i == 1)), W.unit(d + f * 0.5 * (i - 1)), np.cross(d, f), (24, 8, 58), A if i else W.BLUE)
        elif k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k // 2 % 3], (C, B, B)[k // 2 % 3], 1 + k % 3 // 2, 0.95, A)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if t < -0.6 or t > 3.0:
            return ("sea", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        if t < 0.98:                                              # it wants doing properly
            return ("floor", B if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("sand", C if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if lat < 0.35 + 0.15 * math.sin(3 * q) else ((C if math.sin(6 * q) > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sea(w)
    under(w)
    helpers(w)
    rest(w)
    core(w)
    air.fill(w, "shell", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "eye", "bits", "anchor", "bus", "hand", "sleeve", "bristle", "broom", "whale", "sofa", "wave", "window", "door", "house", "roof", "tree", "sheet", "sea", "floor", "sand", "land", "core", "core")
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
    "whole": look(F * 820 + UP * 760 + S * 420, UP * 480 + F * 80, 104, UP),
    "in": look(at_(1.05, 60, 110)[0], at_(0.0, 130, 110)[0], 110, at_(0.5)[1]),
    "under": look(at_(0.5, -230, 130)[0], at_(0.2, 180, 110)[0], 108, at_(0.3)[1]),
    "broom": look(at_(1.5, 90, 270)[0], at_(0.7, 250, 230)[0], 106, at_(1.1)[1]),
    "sofa": look(at_(0.95, -330, 210)[0], at_(1.42, -150, 80)[0], 106, at_(1.2)[1]),
    "top": look(at_(-0.75, -120, 260)[0], at_(0.3, 160, 290)[0], 106, at_(-0.3)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Netting", "cytoplasm": ("Tideline", "clumps"), "sky": "Onthree"}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.24},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FanWorm", "Charge", 4), ("Amblyrhynchus", "Space", 4), ("Physalia", "Time", 4), ("Cowfish", "Mass", 4), ("Amphiprion", "Charge", 4))]
HIVES = []

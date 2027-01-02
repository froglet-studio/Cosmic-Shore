"""Old steam engines with brass poles and enormous wheels having a race round a field, at the speed of somebody walking.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wavedhimpast"
SEED = 4418
NAME = "A Man With a Pushchair Has Just Overtaken Them"
DESCRIPTION = "Seven steam engines with wheels taller than a door have come to see which is fastest. They weigh as much as a church each. They have been going since eleven and they are nearly at the first corner. Everybody is waving at them and they are waving back. Behind them there is an organ with drums that plays by itself, and somebody asleep underneath it."
ORIGIN = {
    "maker": "somebody who could not bear to see them scrapped",
    "today": "seven of them, forty tons of coal and a flag",
    "needs": "a quiet Sunday",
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


def rise(d):
    return table(d, 460, 1.0)


RING = 318.0


def engine(w, c, u, f, hue, trim, K=1.0, steam=1.0):
    s = np.cross(u, f)
    P = lambda a, y, b=0.0: c + (f * a + u * y + s * b) * K
    w.part = "brass"
    for g in (-1, 1):
        for x in (-86, 22):
            stick(w, P(x, 92, 31 * g), P(x, 172, 31 * g), 5 * K, 5 * K, trim)
    hoop(w, P(8, 122), u, f, 11 * K, 7, 26 * K, 4, (trim,), tilt=0.35)
    w.part = "wheel"
    for g in (-1, 1):
        for a, r, n in ((-42, 57, 16), (72, 34, 11)):
            hoop(w, P(a, r, 47 * g), s, u, r * K, n, 23 * K, 7, (trim, W.BLUE) if r > 50 else (trim,))
            for k in range(6 if r > 50 else 5):
                v = u * math.cos(math.tau * k / (6 if r > 50 else 5)) + f * math.sin(math.tau * k / (6 if r > 50 else 5))
                w.plate(P(a, r, 47 * g) + v * r * 0.52 * K, s, v, (6 * K, 6, r * 0.70 * K), W.BLUE)
    w.part = "fly"
    hoop(w, P(-2, 112, 47), s, u, 25 * K, 12, 9 * K, 7, (hue,))
    for k in range(3):
        v = u * math.cos(math.pi * k / 3) + f * math.sin(math.pi * k / 3)
        w.plate(P(-2, 112, 47), s, v, (5 * K, 5, 42 * K), hue)
    w.part = "boiler"
    for h in range(5):
        hoop(w, P(4 + 21 * h, 76), f, u, 26 * K, 10, 20 * K, 8, (trim,) if h == 3 else (hue,), off=0.5 * (h % 2))
    w.plate(P(108, 76), f, u, (34 * K, 6, 34 * K), trim)
    w.part = "stack"
    for h in range(3):
        hoop(w, P(88, 118 + 27 * h), u, f, (10 + 2.5 * h) * K, 8, 26 * K, 6, (W.BLUE,) if h < 2 else (trim,), tilt=-0.1 * h)
    w.part = "cabin"
    for g in (-1, 1):
        w.plate(P(-54, 78, 28 * g), s * g, f, (42 * K, 7, 62 * K), hue)
    w.plate(P(-86, 72), -f, s, (52 * K, 7, 58 * K), hue)
    w.plate(P(-55, 53), u, f, (54 * K, 7, 62 * K), W.BLUE)
    w.part = "canopy"
    for k in range(5):
        w.plate(P(-88 + 27 * k + 13, 176), u, f, (82 * K, 6, 25 * K), hue if k % 2 else trim)
    person(w, P(-52, 58, 10), u, f, W.BLUE, trim, (1.5, 2.7), 0.72 * K)
    w.part = "steam"
    for k in range(5):
        hoop(w, P(82 - 22 * k * steam, 200 + 17 * k), W.unit(u - f * 0.8), s, (11 + 4.5 * k) * K, 7, 13 * K, 5, (W.BLUE,), off=0.5 * (k % 2))


def race(w):
    for k in range(7):
        q = 0.35 + math.tau * k / 7 + 0.05 * math.sin(3 * k)
        v = F * math.cos(q) + S * math.sin(q)
        r = RING + (16 if k % 2 else -16)
        f = np.cross(UP, v)
        engine(w, G(0, 4, 0) + v * r, UP, W.unit(f), (C, A, C, A, C, A, C)[k], (A, C, B, C, A, B, B)[k], (1.04, 0.98, 0.90, 1.06, 0.96, 1.0, 0.92)[k])


def pushchair(w):
    """he is not even trying"""
    q = 0.35 + 0.34
    v = F * math.cos(q) + S * math.sin(q)
    f = np.cross(UP, v)
    c = G(0, 3, 0) + v * (RING - 104)
    person(w, c, UP, f, B, C, (1.3, 1.3), 1.0)
    w.part = "pram"
    o = c + f * 54
    for g in (-1, 1):
        stick(w, o + UP * 26 + v * 9 * g - f * 10, c + UP * 52 + v * 9 * g + f * 25, 4, 4, W.BLUE)
        for a in (-13, 13):
            hoop(w, o + UP * 8 + f * a + v * 14 * g, v, UP, 7, 6, 4, 3, (B,))
    w.plate(o + UP * 24, UP, f, (23, 13, 34), A)
    for h in range(3):
        w.plate(o + UP * (36 + 7 * h) - f * (17 - 7 * h), W.unit(UP * (0.2 + 0.5 * h) - f), v, (12, 4, 24), C)
    w.plate(o + UP * 36 + f * 3, UP, f, (10, 10, 10), W.BLUE)


def organ(w):
    """it does this by itself"""
    w.part = "pipe"
    for k in range(17):
        z = 11 * (k - 8)
        tall = 62 + 46 * abs(math.cos(k * math.pi / 8))
        w.plate(G(17, 92 + tall / 2, z), F, UP, (9, 9, tall), C if k % 2 else W.BLUE)
        w.plate(G(23, 98, z), F, UP, (6, 4, 7), B)
    w.part = "drum"
    for g in (-1, 1):
        c = G(24, 116, 128 * g)
        hoop(w, c, F, UP, 30, 12, 21, 6, (B, C))
        for k in range(3):
            v = UP * math.cos(math.pi * k / 3) + S * math.sin(math.pi * k / 3)
            w.plate(c + F * 9, F, v, (16, 3, 48), W.BLUE)
        for m in (-1, 1):
            stick(w, c + F * 16 + S * 9 * m + UP * 6, c + F * 25 + S * 26 * m + UP * 42, 4, 4, A)
    w.part = "scroll"
    for g in (-1, 1):
        for k in range(12):
            q = 0.5 * k
            r = 38 - 2.7 * k
            w.plate(G(18, 216, 118 * g) + UP * r * math.sin(q) + S * g * r * math.cos(q), F, UP * math.cos(q) - S * g * math.sin(q), (11, 8, r * 0.52 + 2), C)
    for k in range(9):
        q = math.pi * (k + 0.5) / 9
        w.plate(G(10, 214 + 44 * math.sin(q), 88 * math.cos(q)), UP * math.sin(q) + S * math.cos(q), F, (28, 9, 23), B if k % 2 else C)
    w.part = "case"
    for i in range(8):
        z = 42 * (i - 3.5)
        for h in range(4):
            if h in (2, 3) and abs(z) < 100:
                continue
            w.plate(G(8, 24 + 43 * h, z), F, UP, (39, 9, 41), A if (i + h) % 2 else W.BLUE)
            w.plate(G(-78, 24 + 43 * h, z), -F, UP, (39, 9, 41), A if (i + h) % 2 else B)
        w.plate(G(-34, 196, z), UP, F, (39, 9, 96), B if i % 2 else C)
        if abs(z) < 100:
            w.plate(G(-4, 148, z), F, UP, (39, 7, 96), B)
    for g in (-1, 1):
        for h in range(4):
            for m in range(2):
                w.plate(G(-14 - 42 * m, 24 + 43 * h, 172 * g), S * g, UP, (39, 8, 41), W.BLUE if (h + m) % 2 else A)
    for k in range(4):                                            # they turn their heads, too
        person(w, G(36, 60, 48 * (k - 1.5)), UP, F, (C, B)[k % 2], W.BLUE, ((1.6, 0.8), (0.8, 1.6))[k % 2], 0.56)
        w.part = "drum"
        hoop(w, G(36, 52, 48 * (k - 1.5)), UP, F, 16, 8, 12, 6, (C,))
    w.part = "asleep"                                             # not very well, now
    c = G(-128, 8, 60)
    w.plate(c, UP, S, (23, 14, 52), B)
    w.plate(c + S * 38, UP, S, (17, 15, 17), C)
    w.plate(c + S * 42 + UP * 11, UP, S, (28, 4, 28), A)
    for g in (-1, 1):
        w.plate(c - S * 46 + F * 8 * g, UP, S, (10, 10, 40), W.BLUE)


def fair(w):
    n = 0
    w.part = "fence"
    for k in range(40):
        q = math.tau * k / 40
        v = F * math.cos(q) + S * math.sin(q)
        for r in (RING - 124, RING + 124):
            if r < 200 and k % 2:
                continue
            c = G(0, 0, 0) + v * r
            w.plate(c + UP * 20, v, UP, (5, 5, 36), W.BLUE)
            w.plate(c + UP * 34, v, np.cross(UP, v), (6, 4, math.tau * r / (40 if r > 300 else 20) * 0.92), C)
    for k in range(38):
        q = math.tau * k / 38 + 0.05 * math.sin(5 * k)
        v = F * math.cos(q) + S * math.sin(q)
        n += 1
        person(w, G(0, 3, 0) + v * (RING + 146 + 9 * math.sin(3 * k)), UP, -v, (A, B, C)[n % 3], (C, W.BLUE)[n % 2], ((0.4, 2.7), (2.5, 0.4), (0.4, 0.4))[n % 3], 0.66)

    def clear(d, x, z):
        return d @ UP > 0.50

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 3 == 1:
            w.part = "tree"
            for h in range(3):
                hoop(w, c + d * (56 + 26 * h), d, f, (26, 34, 21)[h], 8, 27, 7, (A,) if d @ F < 0 else (B,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
            stick(w, c, c + d * 46, 11, 11, C)
            return
        w.part = "tent"
        hue = (B, C, A)[k % 7 % 3]
        hoop(w, c + d * 22, d, f, 39, 12, 42, 5, (hue, W.BLUE))
        hoop(w, c + d * 60, d, f, 24, 12, 48, 5, (hue, W.BLUE), tilt=0.95)
        stick(w, c + d * 80, c + d * 112, 5, 5, hue)
        w.plate(c + d * 105 + s * 13, f, s, (13, 3, 22), C if hue != C else A)
    spread(w, 122, clear, put)


def field(w):
    def paint(d, i, h):
        if d @ UP > 0.50:
            r = math.hypot(*flat(d))
            if abs(r - RING) < 78:
                return ("land", B if (i + h) % 5 else W.BLUE, False, 0)
            return ("land", A if (i + h) % 5 else W.BLUE, False, 0)
        return ("land", C if d @ F > 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    race(w)
    pushchair(w)
    organ(w)
    fair(w)
    field(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    race(w)
    pushchair(w)
    organ(w)
    fair(w)
    field(w)
    core(w)
    air.fill(w, "barrel", "train", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="wheel")
    land.first(w, "hat", "arm", "man", "pram", "asleep", "brass", "wheel", "fly", "boiler", "stack", "cabin", "canopy", "steam", "pipe", "drum", "scroll", "case", "fence", "tent", "tree", "land", "core", "core")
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
    "whole": look(F * 660 + S * 620 + UP * 1010, UP * 500, 104, UP),
    "engine": look(G(0, 130, 0) + (F * math.cos(0.92) + S * math.sin(0.92)) * 300, G(0, 90, 0) + (F * math.cos(0.35) + S * math.sin(0.35)) * 330, 104, UP),
    "side": look(G(470, 150, 60), G(200, 90, 110), 104, UP),
    "organ": look(G(180, 130, -40), G(0, 130, 0), 104, UP),
    "over": look(UP * (R + 560) - F * 60, UP * R, 104, F),
    "far": look(-F * 860 - S * 760 + UP * 760, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Windingthemoon", "cytoplasm": ("Cinders", "streams"), "sky": "Stillgoing"}
FLORA = [
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "CobraLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Theraphosa", "Charge", 4), ("Centrocercus", "Time", 4), ("Carnotaurus", "Mass", 2), ("Corythosaurus", "Space", 2), ("Tiger", "Charge", 2))]
HIVES = []

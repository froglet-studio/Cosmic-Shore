"""an avalanche that is tiptoeing past a village
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "tiptoeavalanche"
SEED = 4762
NAME = "Take Your Boots Off, Then"
DESCRIPTION = "An avalanche is trying to get past a village without waking anybody. It is on the tips of its toes and it has got its trees tucked under its arm. It has knocked over one milk bottle. Everybody is awake, and looking at each other, and nobody is going to say anything."
ORIGIN = {
    "maker": "an avalanche, that was very sorry to be so late",
    "today": "soft feet, and somebody to have left the milk out",
    "needs": "nobody to say anything",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


LUMPS = ((0.0, 0, 372, 150), (-0.22, -120, 330, 96), (-0.24, 116, 344, 100), (-0.42, 10, 330, 112), (-0.12, 0, 486, 108), (-0.62, -60, 268, 74), (-0.66, 78, 246, 64), (-0.80, 10, 206, 50))


def snow(w):
    """on the tips of its toes"""
    cs = []
    for t, z, y, r in LUMPS:
        c, d, f, s = at_(t, z * 0.7, y)
        cs.append((c, r))
    for k, (t, z, y, r) in enumerate(LUMPS):
        c = cs[k][0]
        d = W.unit(c)
        f = turned(d, F)
        n = max(5, round(math.pi * r / 44))
        s = np.cross(d, f)
        for i in range(n):
            a = -1.40 + 2.80 * i / (n - 1)
            rr = r * math.cos(a)
            m = max(5, round(math.tau * rr / 44))
            for j in range(m):
                b = math.tau * (j + 0.5 * (i % 2)) / m
                o = (f * math.cos(b) + s * math.sin(b)) * math.cos(a) + d * math.sin(a)
                p = c + o * r
                if any(float(np.linalg.norm(p - q)) < rq - 2 for h, (q, rq) in enumerate(cs) if h != k):
                    continue
                w.part = "snow"
                w.plate(p, o, W.unit(d * math.cos(a) - (f * math.cos(b) + s * math.sin(b)) * math.sin(a)), (math.tau * rr / m * 0.98, 14, 2.8 * r / (n - 1) * 0.95), W.BLUE if (i + 2 * j + k) % 4 else A)
    c, d, f, s = at_(0.0, 0, 372)
    g = W.unit(f * 0.96 - d * 0.2)
    u = turned(g, d)
    for e in (-1, 1):                                             # with its eyes on the windows
        w.part = "eye"
        p = c + g * 158 + s * 46 * e + u * 34
        w.plate(p, g, u, (42, 14, 50), B)
        w.plate(p + g * 11 + s * 9, g, u, (15, 9, 18), W.BLUE)
        w.plate(p + u * 46 - g * 8, g, W.unit(s * e + u * 0.5), (12, 15, 48), B)
    for i in range(8):
        a = math.tau * i / 8
        w.part = "eye"
        w.plate(c + g * 156 - u * 34 + (s * math.cos(a) + u * math.sin(a)) * 15, g, W.unit(-s * math.sin(a) + u * math.cos(a)), (9, 14, 11), B)
    p0 = c + s * 146 - u * 50 + g * 30                            # a finger up
    p1 = c + g * 190 + s * 96 - u * 96
    p2 = c + g * 186 + s * 12 - u * 46
    for a, b, r in ((p0, p1, 27), (p1, p2, 22)):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(2, round(L / 34))
        for i in range(n):
            w.part = "arm"
            hoop(w, a + v * L * (i + 0.5) / n, v, u, r, 8, L / n * 0.95, 13, (A, W.BLUE), tilt=0)
    w.part = "arm"
    w.plate(p2 + u * 26, g, u, (17, 17, 56), A)
    for e in (-1, 1):                                             # on its toes
        hip, _, _, _ = at_(-0.10, 62 * e, 250)
        t1 = 0.30 if e > 0 else -0.36
        knee = at_(0.16 if e > 0 else -0.16, 70 * e, 168)[0]
        ank = at_(t1, 66 * e, 78)[0]
        for a, b in ((hip, knee), (knee, ank)):
            v = W.unit(b - a)
            L = float(np.linalg.norm(b - a))
            n = max(2, round(L / 34))
            for i in range(n):
                w.part = "leg"
                hoop(w, a + v * L * (i + 0.5) / n, v, S, 27, 8, L / n * 0.95, 13, (A, A, W.BLUE), tilt=0)
        q, d2, f2, s2 = at_(t1, 66 * e, 0)
        v = W.unit(d2 - f2 * 0.35)
        w.part = "foot"
        for i in range(2):
            w.plate(q + v * (54 - 26 * i) + f2 * 10 * i, W.unit(f2 + d2 * 0.4), v, (52, 26, 30), A)
        for i in range(4):
            w.plate(q + f2 * 24 + s2 * 15 * (i - 1.5) + d2 * 9, d2, f2, (13, 14, 34), C)


def carried(w):
    """tucked under its arm"""
    for k in range(9):
        c, d, f, s = at_(-0.30 + 0.05 * (k % 3), -196 - 13 * (k // 3), 262 + 38 * (k // 3) + 9 * (k % 3))
        v = W.unit(f * 0.9 + d * 0.12 * (k % 3 - 1) + s * 0.1 * (k // 3 - 1))
        for h, r in ((0, 31), (1, 25), (2, 18), (3, 11)):
            w.part = "tree"
            hoop(w, c + v * (34 * h - 20), v, d, r, 8 - h, 34, 9, (B, B, W.BLUE), tilt=0.45)
        w.part = "trunk"
        w.plate(c - v * 66, d, v, (13, 13, 58), C)


def village(w):
    n = 0
    for i in range(-5, 7):
        for e in (-1, 1):
            c, d, f, s = at_(0.235 * i + 0.05 * e, 214 * e, 2)
            hs(w, c, d, W.unit(-s * e), (B, C, W.BLUE)[n % 3], (C, B, C)[n % 3], 1 + (n * 5 % 3 == 0), 1.05, A)
            if n % 2 == 0:                                        # looking at each other
                p = at_(0.235 * i + 0.05 * e + 0.09, 158 * e, 2)
                w.part = "folk"
                person(w, p[0], p[1], W.unit(-p[3] * e + p[2] * 0.3 * (-1) ** (n // 2)), (C, A, B)[n // 2 % 3], W.BLUE, (0.3, 2.2) if n % 4 else (0.2, 0.2), 0.95)
            n += 1
            for k in range(2):                                    # the milk
                p = at_(0.235 * i + 0.05 * e - 0.05 + 0.035 * k, 142 * e, 2)
                w.part = "milk"
                if (n + k) == 14:
                    hoop(w, p[0] + p[1] * 8 + p[2] * 12, p[2], p[1], 9, 5, 26, 6, (W.BLUE,), tilt=0)
                    continue
                hoop(w, p[0] + p[1] * 14, p[1], p[2], 9, 5, 26, 6, (W.BLUE,), tilt=0)
    c, d, f, s = at_(0.62, -128, 0)                               # one of them
    for k in range(9):
        a = 2.4 * k
        w.part = "milk"
        w.plate(c + (f * math.cos(a) + s * math.sin(a)) * (10 + 6 * k) + d * 9, d, f, (20, 7, 20), W.BLUE)
    for k in range(9):                                            # where it has been
        c, d, f, s = at_(-0.62 - 0.21 * k, 62 * (-1) ** k, 9)
        w.part = "print"
        w.plate(c, d, f, (46, 9, 34), A)
        for i in range(4):
            w.plate(c + f * 32 + s * 14 * (i - 1.5), d, f, (11, 9, 18), A)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(t) < 1.75 and abs(y) < 330 or -2.6 < t < -1.7 and abs(y) < 130

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:                                            # some of the others, asleep
            for h in range(5):
                q = (h + 0.5) / 5
                r = 84 * (1 - q) + 6
                w.part = "peak"
                hoop(w, c + d * (10 + 128 * q), d, f, r, max(5, round(math.tau * r / 42)), 34, 13, (W.BLUE,) if h > 2 else ((C, B)[k // 3 % 2], (C, B)[k // 3 % 2], W.BLUE), tilt=0.6)
        else:
            for h, r in ((0, 28), (1, 21), (2, 13)):
                w.part = "tree"
                hoop(w, c + d * (34 + 26 * h), d, f, r, 7 - h, 28, 9, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(y) < 128 and abs(t) < 2.7:
            return ("road", C if (i + h) % 5 else W.BLUE, False, 0)
        return ("land", ((B if d @ S > 0 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > 0.35 + 0.2 * math.sin(5 * q) else ((B if lat > -0.3 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    snow(w)
    carried(w)
    village(w)
    rest(w)
    core(w)
    air.fill(w, "snowman", "trail", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="house")
    land.first(w, "eye", "milk", "print", "foot", "arm", "trunk", "folk", "leg", "tree", "snow", "peak", "window", "door", "house", "roof", "road", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 820 + S * 380, UP * 600, 106, UP),
    "face": look(at_(0.86, -30, 330)[0], at_(0.04, 0, 372)[0], 104, at_(0.5)[1]),
    "feet": look(at_(0.74, 20, 70)[0], at_(-0.05, 0, 190)[0], 110, at_(0.3)[1]),
    "trees": look(at_(0.10, -470, 330)[0], at_(-0.20, -150, 300)[0], 102, at_(0.0, -200)[1]),
    "behind": look(at_(-1.55, 40, 270)[0], at_(-0.4, 0, 260)[0], 106, at_(-1.0)[1]),
    "street": look(at_(1.45, 0, 120)[0], at_(0.5, 0, 190)[0], 108, at_(1.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Pawprints", "cytoplasm": ("Pinewood", "even"), "sky": "Currents"}
FLORA = [
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Siskin", "Mass", 4), ("Megaloceros", "Charge", 2), ("Mammuthus", "Time", 2), ("Saiga", "Space", 4), ("Smilodon", "Time", 2))]
HIVES = []

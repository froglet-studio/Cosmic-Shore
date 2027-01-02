"""A glacier that has got a ladder in its tights.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "iceskirt"
SEED = 4845
NAME = "It Goes All the Way Up"
DESCRIPTION = "The glacier caught it on a rock. It goes all the way up. There are people on the edge with nail varnish, trying to stop it at the top, and one of them has fallen in and is quite comfortable."
ORIGIN = {
    "maker": "a glacier, on a rock",
    "today": "somebody with nail varnish",
    "needs": "nobody to point",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def rise(d):
    return R + 18 + 14 * abs(math.sin(6 * float(d @ F) + 2 * math.sin(4 * float(d @ S)))) * (1 - smooth(0.80, 0.90, float(d @ UP)))


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


TEAR = 0.42


def leg(w, y, x0, torn):
    """it is all one piece, or it was"""
    for h in range(12):
        z = 22 + 42 * h
        r = 62 + 34 * smooth(60, 190, z) - 14 * smooth(210, 290, z) + 34 * smooth(300, 480, z)
        c = P(x0 + 16 * math.sin(z / 110), y, z)
        n = max(9, round(math.tau * r / 39))
        gap = 0.20 + 0.16 * math.sin(math.pi * min(1, h / 11)) if torn else 0
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            if torn and abs((a - TEAR * 0 + math.pi) % math.tau - math.pi) < gap:
                continue
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "tights"
            w.plate(c + o * r, o, UP, (math.tau * r / n * 0.95, 13, 40), A if (i + h) % 6 else W.BLUE)
        if torn:                                                  # it goes all the way up
            for m in range(3):
                w.part = "rung"
                w.plate(c + F * (r - 4) + UP * 14 * (m - 1), F, S, (4.5, 6, 2 * r * math.sin(gap) + 10), W.BLUE if m % 2 else C)
            for e in (-1, 1):
                o = F * math.cos(gap) + S * math.sin(gap) * e
                w.part = "edge"
                w.plate(c + o * (r + 9), o, UP, (9, 9, 40), C)
            for m in range(2):                                    # you can see the rock through it
                w.part = "knee"
                w.plate(c + F * (r - 30) + UP * 21 * (m * 2 - 1) * 0.5, F, UP, (2 * r * math.sin(gap) * 0.9, 12, 19), B)
    c = P(x0, y, 0)
    d = W.unit(P(x0 + 60, y, 0))
    for m in range(5):                                            # a good shoe for ice
        for e in (-1, 1):
            w.part = "shoe"
            w.plate(P(x0 - 58 + 44 * m, y + (44 - 5 * max(0, m - 2) ** 1.6) * e, 8 - 7 * m), W.unit(S * e + UP * 0.25), F, (44 - 5 * m, 15, 43), B if m % 2 else C)
        w.plate(P(x0 - 58 + 44 * m, y, 34 - 13 * m if m > 1 else 4), W.unit(UP + F * 0.3), F, (78 - 12 * max(0, m - 2), 13, 42), C if m > 1 else B)


def rest(w):
    leg(w, -128, 0, False)
    leg(w, 128, 40, True)
    for h, (z, r) in enumerate(((548, 214), (520, 262), (484, 300), (446, 330))):       # a skirt of snow
        n = round(math.tau * r / 46)
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            fold = 17 * math.sin(9 * a)
            w.part = "skirt"
            w.plate(P(20, 0, z) + o * (r + fold), W.unit(o * 0.72 + UP), W.unit(o - UP * 0.72), (math.tau * r / n * 0.95, 13, 50), W.BLUE if h == 3 else (B if int(9 * a / math.pi) % 2 else C))
        if h == 3:
            for i in range(27):                                   # with a trim of icicles
                a = math.tau * i / 27
                o = F * math.cos(a) + S * math.sin(a)
                for m in range(2):
                    w.part = "icicle"
                    w.plate(P(20, 0, z - 34 - 30 * m) + o * (r + 22), o, UP, (17 - 7 * m, 11 - 3 * m, 30), A if i % 2 else W.BLUE)
    for m in range(3):
        w.part = "skirt"
        hoop(w, P(20, 0, 566 + 6 * m), UP, F, 176 - 48 * m, round(math.tau * (176 - 48 * m) / 46), 47, 13, (B, B, W.BLUE), tilt=1.35, off=m % 2)

    for k in range(6):                                            # they are trying to stop it at the top
        z = (18, 96, 180, 262, 344, 398)[k]
        e = 1 if k % 2 else -1
        r = 62 + 34 * smooth(60, 190, z) - 14 * smooth(210, 290, z) + 34 * smooth(300, 480, z)
        c = P(40 + 16 * math.sin(z / 110) + r + 34, 128 + 52 * e, z)
        w.part = "folk"
        person(w, c, UP, W.unit(-F - S * 0.7 * e), (C, B)[k % 2], (B, C)[k % 2], (2.2, 1.2), 0.86)
        w.part = "plank"
        w.plate(c - UP * 6, UP, S, (54, 9, 62), W.BLUE)
        for m in range(2):
            w.plate(c + S * 26 * (2 * m - 1) - UP * 24 - F * 14, F, W.unit(UP - F * 0.8), (8, 8, 40), W.BLUE)
        w.part = "varnish"                                        # it is the clear sort
        hoop(w, c + S * 40 * e + UP * 14, UP, F, 13, 6, 26, 8, (C,), tilt=0)
        w.plate(c + S * 40 * e + UP * 42, UP, F, (12, 28, 12), B)
    w.part = "folk"                                               # and one is quite comfortable
    person(w, P(112, 134, 214), W.unit(UP + S * 0.9), F, C, A, (1.8, 2.6), 0.62)
    for h in range(11):                                           # a proper ladder, for the ladder
        for e in (-1, 1):
            w.part = "plank"
            w.plate(P(262 - 11 * h, 128 + 24 * e, -40 + 40 * h), W.unit(F + UP * 0.27), W.unit(UP - F * 0.27), (10, 10, 41), C)
        w.plate(P(262 - 11 * h, 128, -40 + 40 * h), F, S, (9, 9, 46), W.BLUE)

    for i in range(7):                                            # the rest of the range has gone out bare
        t = 1.30 + 0.62 * i
        c, d, f, s = at_(t, 130 * (-1) ** i, 0)
        b = d * (rise(d) - 6)
        hue = (B, C)[i % 2]
        for h in range(7):
            r = 118 - 16 * h
            w.part = "rock"
            hoop(w, b + d * (18 + 39 * h), d, f, r, max(6, round(math.tau * r / 42)), 42, 14, (W.BLUE, W.BLUE, A) if h > 4 else (hue, hue, hue, W.BLUE), tilt=0.38, off=h % 2)
        for m in range(7):                                        # with one short sock
            a = -1.2 + 2.4 * m / 6
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "sock"
            w.plate(b + o * 142 + d * 24, W.unit(o + d * 0.3), W.unit(d - o * 0.3), (42, 12, 44), A if m % 2 else W.BLUE)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return d @ UP > 0.74 or any(abs(t - (1.30 + 0.62 * i)) < 0.34 and abs(y - 130 * (-1) ** i) < 158 for i in range(7))

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], (W.BLUE, C)[k % 2], 1 + k % 2, 0.92, C)
        elif k % 3 == 1:                                          # ice, standing about
            for m in range(5):
                a = 1.3 * m + k
                o = f * math.cos(a) + s * math.sin(a)
                v = W.unit(d + o * 0.4)
                w.part = "ice"
                w.plate(c + o * 22 + v * (24 + 8 * (m % 3)), o, v, (24, 21, 56 + 14 * (m % 3)), A if m % 3 else W.BLUE)
        else:                                                     # a bottle of the clear sort
            for h in range(3):
                w.part = "varnish"
                hoop(w, c + d * (16 + 26 * h), d, f, (30, 32, 22)[h], 8, 26, 11, ((C,), (B,))[k % 2] if h != 1 else (W.BLUE,), tilt=(0, 0, 0.7)[h], off=h % 2)
            w.plate(c + d * 112, d, f, (20, 62, 20), (B, C)[k % 2])
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("snow", ((A if (h // 3) % 2 else (B if d @ UP > 0 else C)) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "flake", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "rung", "varnish", "folk", "plank", "edge", "knee", "icicle", "shoe", "tights", "skirt", "sock", "window", "door", "house", "roof", "ice", "rock", "snow", "core", "core")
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
    "whole": look(P(840, -260, 330), P(0, 0, 270), 104, UP),
    "ladder": look(P(330, 90, 130), P(110, 128, 330), 104, UP),
    "up": look(P(190, 0, 20), P(20, 10, 420), 112, F),
    "skirt": look(P(-260, 40, 190), P(40, 0, 460), 110, UP),
    "comfortable": look(P(300, 60, 290), P(110, 130, 230), 98, UP),
    "range": look(at_(2.35, -20, 340)[0], at_(1.9, 0, 80)[0], 108, at_(2.1)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lace", "cytoplasm": ("Pinewood", "streams"), "sky": "Thelastoneup"}
FLORA = [
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mammuthus", "Charge", 2), ("Smilodon", "Space", 2), ("Siskin", "Mass", 4), ("Megaloceros", "Time", 2), ("Bison", "Space", 2))]
HIVES = []

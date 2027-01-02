"""A town built on the back of something that is asleep, and it has just moved one of its legs.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notduringthesermon"
SEED = 4613
NAME = "Nobody Mentions It on Sundays"
DESCRIPTION = "It has been nine hundred years. There is grass on it and a church, and the river goes round by the elbow, and if you put your ear to the floor of the pub you can hear it. It breathes twice a day. Everybody ties down the plates. Last Tuesday it turned one of its feet over, that is all, and four farms went for a ride, and the vicar said that it was the trains. There are no trains. Fly low along its neck, and round, and have a look at the eye."
ORIGIN = {
    "maker": "nobody has liked to ask",
    "today": "one town, and whatever it is on",
    "needs": "it not to get up",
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
    return R + 8 + 9 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z))


T0, T1 = -2.15, 1.5                                               # from the end of its tail to the back of its head


def mid(t):
    return 70 * math.sin(1.25 * t + 0.3)


def fat(t):
    """how big round it is just there"""
    u = (t - T0) / (T1 - T0)
    return 22 + 122 * smooth(0, 0.62, u) - 42 * smooth(0.8, 1.0, u)


def spine(t):
    p, d, f, s = at_(t, mid(t), 0)
    g = W.unit(at_(t + 0.02, mid(t + 0.02), 0)[0] - at_(t - 0.02, mid(t - 0.02), 0)[0])
    g = W.unit(g - d * (g @ d))
    return d * (R + 8 + 0.35 * fat(t)), d, g, np.cross(d, g)


def skin(t, q):
    """a place on it, and which way is out"""
    c, d, g, s = spine(t)
    o = d * math.cos(q) + s * math.sin(q)
    return c + o * fat(t), o, d, g, s


def body(w):
    n = 58
    for i in range(n):
        t = T0 + (T1 - T0) * (i + 0.5) / n
        r = fat(t)
        m = max(4, int(3.7 * r / 42))
        step = (T1 - T0) / n * (R + 8 + r)
        for j in range(m):
            q = -1.85 + 3.7 * (j + 0.5) / m
            p, o, d, g, s = skin(t, q)
            top = abs(q) < 0.72 and r > 60
            w.part = "grass" if top else "hide"
            hue = (A if (i + 2 * j) % 4 else W.BLUE) if top else (B if (2 * i + 3 * j) % 7 else (W.BLUE if i % 2 else C))
            w.plate(p, o, g, (3.7 * r / m * 0.95, 13, step * 0.95), hue)
        if i % 2 == 0 and (r < 100 or i > 48):                    # they have built round these
            p, o, d, g, s = skin(t, 0)
            w.part = "spike"
            k = 0.5 + r / 170
            for h in range(3):
                w.plate(p + d * (12 + 22 * h) * k - g * 7 * h * k, s, W.unit(d - g * 0.35), (9, (33 - 10 * h) * k, 21 * k) if False else ((33 - 10 * h) * k, 9, 21 * k), C)


def head(w):
    c0, d0, g0, s0 = spine(T1)
    c = c0 + g0 * 92 + d0 * 6
    d = W.unit(d0 - g0 * 0.16)
    f = W.unit(g0 - d * (g0 @ d))
    s = np.cross(d, f)
    w.part = "eye"                                                # it is open a bit
    for e in (-1, 1):
        o = W.unit(s * e + d * 0.55)
        p = c + f * 26 + s * 88 * e + d * 58
        hoop(w, p, o, f, 25, 9, 19, 9, (C, W.BLUE), flat=1)
        w.plate(p + o * 3, o, d, (10, 10, 34), C)
    w.part = "lid"
    for e in (-1, 1):
        o = W.unit(s * e + d * 0.75)
        for i in range(3):
            w.plate(c + f * (0 + 26 * i) + s * 90 * e + d * (88 - 5 * abs(i - 1)), o, f, (24, 11, 25), B)
    w.part = "head"
    for i in range(9):
        x = -64 + 34 * i
        r = (92, 104, 108, 100, 84, 72, 68, 66, 48)[i]
        m = int(4.4 * r / 42)
        for j in range(m):
            q = -2.2 + 4.4 * (j + 0.5) / m
            if i in (2, 3) and 0.7 < abs(q) < 1.35:
                continue
            o = d * math.cos(q) * (0.92 if i < 4 else 0.7) + s * math.sin(q)
            w.plate(c + f * x + o * r, W.unit(o + f * (0.1 if i < 7 else 0.6)), f, (4.4 * r / m * 0.93, 13, 33), B if (i + j) % 5 else W.BLUE)
    w.part = "nose"
    for e in (-1, 1):
        hoop(w, c + f * 206 + s * 27 * e + d * 47, W.unit(d + f * 0.6), f, 13, 7, 13, 9, (C, C, W.BLUE))
        for h in range(3):                                        # twice a day
            hoop(w, c + f * (238 + 33 * h) + s * (34 + 13 * h) * e + d * (72 + 27 * h), W.unit(f + d * 0.6), s, 12 + 7 * h, 7, 11 + 5 * h, 5, (W.BLUE, A), tilt=0.4)
        w.part = "ear"
        for h in range(3):
            w.plate(c - f * (62 + 25 * h) + s * (74 + 13 * h) * e + d * (84 + 23 * h), W.unit(s * e + d * 0.5), W.unit(d - f + s * 0.4 * e), (36 - 10 * h, 9, 35), C if h == 2 else B)
        w.part = "nose"
    w.part = "tooth"
    for i in range(5):
        for e in (-1, 1):
            w.plate(c + f * (98 + 25 * i) + s * 74 * e - d * 14, s, W.unit(d + s * 0.1 * e), (12, 8, 22), W.BLUE)


def legs(w):
    for t, e, lift in ((0.86, 1, 0), (0.86, -1, 0), (-0.62, 1, 1), (-0.62, -1, 0)):
        c, d, g, s = spine(t)
        a = c + s * e * fat(t) * 0.86 + d * 34
        k = c + s * e * (fat(t) + 92) + d * (78 + 60 * lift) + g * 34
        b = c + s * e * (fat(t) + 128) + g * (128 + 20 * lift)
        dd = W.unit(b)
        b = dd * (rise(dd) + 22 + 96 * lift)                      # it has just moved this one
        w.part = "leg"
        for p, q, r0, r1 in ((a, k, 54, 40), (k, b, 40, 29)):
            v = W.unit(q - p)
            n = int(np.linalg.norm(q - p) / 27) + 1
            for i in range(n):
                hoop(w, p + (q - p) * (i + 0.5) / n, v, W.unit(np.cross(v, s)), r0 + (r1 - r0) * i / n, 9, 27, 11, (B, B, W.BLUE), off=0.5 * (i % 2))
        u = W.unit(dd - g * 0.4 * lift)
        f = turned(u, g)
        q = np.cross(u, f)
        w.part = "foot"
        for i in range(-2, 3):
            for j in range(3):
                w.plate(b + f * (16 + 34 * j) + q * i * 25 * (1 + 0.12 * j) + u * 2, u, f, (24, 21, 32), B if (i + j) % 3 else W.BLUE)
            w.plate(b + f * 122 + q * i * 34 - u * 5, u, W.unit(f - u * 0.4), (15, 13, 31), C)
        if lift:                                                  # and four farms went for a ride
            for i in range(4):
                hs(w, b + f * (18 + 62 * (i % 2)) + q * (32 if i < 2 else -32) + u * 13, u, q if i < 2 else -q, (C, W.BLUE, A, C)[i], (B, C, C, A)[i], 1, 0.5)


def town(w):
    w.part = "church"
    p, o, d, g, s = skin(0.34, 0.0)
    for h in range(5):
        hoop(w, p + o * (20 + 33 * h), o, g, 27, 4, 33, 8, (W.BLUE, C) if h % 2 else (W.BLUE,), off=0.5)
    for h in range(4):
        hoop(w, p + o * (186 + 25 * h), o, g, 25 - 6.5 * h, 4, 26, 7, (C,), tilt=0.26, off=0.5)
    for e in (-1, 1):
        for i in range(3):
            w.plate(p - g * (52 + 33 * i) + s * 26 * e + o * 28, s, g, (54, 8, 32), W.BLUE if i % 2 else A)
        w.plate(p - g * 85 + s * 17 * e + o * 72, W.unit(o + s * e), g, (48, 8, 104), C)
    n = 0
    for i in range(23):
        t = -1.12 + 0.108 * i
        for q in (-0.62, -0.22, 0.22, 0.62):
            n += 1
            if abs(t - 0.26) < 0.2 and abs(q) < 0.4 or (i * 7 + int(q * 10)) % 5 == 0 or fat(t) < 92:
                continue
            p, o, d, g, s = skin(t, q)
            u = W.unit(o + d * 0.6)
            face = s if q < 0 else -s
            f = W.unit(face - u * (face @ u))
            if n % 5 == 0:
                w.part = "neighbour"
                person(w, p + o * 6, u, f, (C, B)[n % 2], (B, C)[n % 2], (0.4, 2.4) if n % 2 else (1.0, 0.6), 0.6)
                continue
            hs(w, p + o * 5, u, f, (W.BLUE, C, A, W.BLUE)[n % 4], (C, B, C, B)[n % 4], 1 + n % 3 % 2, 0.62)
    w.part = "river"                                              # it goes round by the elbow
    for i in range(30):
        t = -0.9 + 0.055 * i
        p, o, d, g, s = skin(t, 1.05 + 0.2 * math.sin(4 * t))
        w.plate(p + o * 8, o, W.unit(g + s * 0.2 * math.cos(4 * t)), (31, 7, 0.055 * (R + 130) * 0.95), A if i % 4 else W.BLUE)


def country(w):
    B0 = [(spine(T0 + (T1 - T0) * i / 40)[1], fat(T0 + (T1 - T0) * i / 40)) for i in range(41)]
    H = spine(T1 + 0.25)[1]

    def clear(d, x, z):
        return any(d @ b > math.cos((r + 64) / R) for b, r in B0) or d @ H > 0.82 or any(d @ spine(t)[1] > 0.8 for t in (0.95, -0.5))

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h in range(3):
            hoop(w, c + d * (36 + 23 * h), d, f, (25, 17, 8)[h], (7, 6, 4)[h], 25, 7, (A, A, W.BLUE) if k % 3 else (C, W.BLUE), tilt=0.75)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        return ("land", (C, A, W.BLUE, C, A)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.5 and abs(math.sin(q)) < 0.16 else (B if int((lat + 2) * 4) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    head(w)
    town(w)
    legs(w)
    body(w)
    country(w)
    core(w)
    air.fill(w, "trumpet", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "church", "neighbour", "window", "door", "roof", "house", "river", "eye", "lid", "tooth", "nose", "ear", "spike", "foot", "leg", "head", "grass", "hide", "tree", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 760 + F * 300, UP * 260, 104, UP),
    "town": look(at_(-0.35, mid(-0.35) + 20, 330)[0], at_(0.45, mid(0.45), 250)[0], 104, at_(0)[1]),
    "eye": look(at_(2.05, mid(1.7) + 240, 170)[0], at_(1.72, mid(1.7) + 50, 90)[0], 104, at_(1.8)[1]),
    "leg": look(at_(-0.02, mid(-0.5) + 350, 230)[0], at_(-0.45, mid(-0.5) + 200, 100)[0], 104, at_(-0.3)[1]),
    "nose": look(at_(2.55, mid(1.9), 190)[0], at_(1.8, mid(1.8), 80)[0], 104, at_(2.2)[1]),
    "far": look(-S * 980 + UP * 520 - F * 200, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Fronds", "cytoplasm": ("Bubbles", "clumps"), "sky": "Drifters"}
FLORA = [
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Time", 4), ("Meleagris", "Charge", 4), ("Micromys", "Space", 4), ("Helix", "Mass", 4), ("Equus", "Space", 2))]
HIVES = []

"""A mountain that has been handed somebody else's baby hill to hold.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillheldbaby"
SEED = 4700
NAME = "Support the Head"
DESCRIPTION = "It was only supposed to be for a minute. The big mountain has never held one before and is keeping completely still. The baby hill has got four trees and a very small sheep. Everybody in the valley has gone up to have a look and say who it takes after. It has a stream already. The mountain has cramp and would not move for the world. Fly up the big arm, round the little hill and in under the chin."
ORIGIN = {
    "maker": "somebody who only wanted to tie a lace",
    "today": "a big mountain, and a small hill",
    "needs": "one of them to wake up",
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
    """the big one is the world, and this is its lap"""
    u = d @ UP
    lap = smooth(0.86, 0.97, u)
    return R + 12 + 66 * smooth(0.25, 0.7, u) * (1 - lap * 0.8) + 9 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z))


BC = UP * (R + 178)                                               # the baby


def skin(w, c, r, up, look_, rows, fn, sq=1.0):
    s = W.unit(np.cross(up, look_))
    f = np.cross(s, up)
    for i in range(rows):
        la = -1.35 + 2.75 * i / (rows - 1)
        k = max(4, round(math.tau * r * math.cos(la) / (r * 2.75 / rows * 1.15)))
        for j in range(k):
            a = math.tau * (j + 0.5 * (i % 2)) / k
            o = (f * math.cos(a) + s * math.sin(a)) * math.cos(la) + up * math.sin(la) * sq
            got = fn(la, math.remainder(a, math.tau), i, j)
            if got:
                w.part = got[0]
                n = W.unit(o)
                w.plate(c + o * r, n, turned(n, up), (math.tau * r * max(math.cos(la), 0.1) / k * 0.93, 12, r * 2.75 / (rows - 1) * 0.9), got[1])


def mountain(w):
    """it is keeping completely still"""
    m = UP * (R + 330) - F * 372                                  # the head, leaning over
    lk = W.unit(F - UP * 0.62)
    up = W.unit(UP + F * 0.62)

    def fn(la, a, i, j):
        if la > 0.85 - 0.12 * math.sin(5 * a):
            return ("snow", W.BLUE)
        for e in (-1, 1):
            if math.hypot(a - 0.4 * e, (la - 0.1) * 1.2) < 0.17:
                return None
        if abs(a) < 0.34 and -0.62 < la < -0.36:
            return ("mouth", C)
        return ("rock", B if (i * 3 + j) % 5 else W.BLUE)
    skin(w, m, 176, up, lk, 13, fn, 1.12)
    s = W.unit(np.cross(up, lk))
    for e in (-1, 1):
        o = lk * math.cos(0.4) + s * math.sin(0.4) * e
        w.part = "eye"
        w.plate(m + W.unit(o + up * 0.1) * 170, W.unit(o), up, (32, 12, 32), C)
        w.part = "brow"
        for i in range(3):
            w.plate(m + W.unit(o + up * (0.42 + 0.1 * (i - 1) * -e * 1.0) + s * 0.13 * (i - 1)) * 196, W.unit(o + up * 0.4), W.unit(s - up * 0.6 * e), (17, 16, 25), W.BLUE)
    w.part = "nose"
    for i in range(3):
        w.plate(m + lk * (178 + 9 * i) + up * (6 - 22 * i), lk, up, (30 + 10 * i, 26, 22), B)
    for i in range(6):                                            # and a neck, and it goes all the way down
        c = m * (1 - i / 6 * 0.42) - F * 26 * i - up * 60
        w.part = "neck"
        hoop(w, c - UP * 74, W.unit(UP * 0.7 + F * 0.4), S, 128 + 17 * i, 17, 52, 14, (B, B, W.BLUE), tilt=0.25)
    for e in (-1, 1):                                             # support the head
        p0 = UP * (R + 210) - F * 330 + S * 226 * e
        p1 = UP * (R + 66) - F * 40 + S * 330 * e
        p2 = UP * (R + 74) + F * 176 + S * 52 * e
        n = 15
        last = None
        for i in range(n + 1):
            q = i / n
            c = p0 * (1 - q) ** 2 + p1 * 2 * q * (1 - q) + p2 * q * q
            c = c * max(1.0, (R + 92) / np.linalg.norm(c))
            if last is not None:
                v = c - last
                L = float(np.linalg.norm(v))
                r = 58 - 22 * q
                w.part = "sleeve"
                hoop(w, (c + last) / 2, v / L, UP, r, max(8, round(math.tau * r / 32)), L * 0.94, 12, (B,) if i % 3 else (B, W.BLUE), tilt=0.1)
            last = c
        w.part = "hand"
        for g in range(4):
            for i in range(3):
                c = p2 + S * e * (12 - 30 * i) + UP * (6 + 26 * g) + F * (24 - 9 * i)
                w.plate(c, W.unit(F + UP * 0.2), S, (22, 19, 28), B if i < 2 else W.BLUE)


def baby(w):
    """four trees and a very small sheep"""
    lk = W.unit(UP * 0.62 - F)
    up = W.unit(UP + F * 0.62)

    def fn(la, a, i, j):
        for e in (-1, 1):
            if math.hypot(a - 0.42 * e, (la - 0.06) * 1.2) < 0.16:
                return ("eye", W.BLUE)
        if abs(a) < 0.17 and -0.5 < la < -0.22:
            return ("mouth", C)
        if abs(a - 1.5 - 0.3 * math.sin(4 * la)) < 0.17:
            return ("stream", A)                                  # it has a stream already
        return ("grass", C if (i + j) % 4 else W.BLUE) if la < -0.42 else ("grass", A if (i * 2 + j) % 6 else W.BLUE)
    skin(w, BC, 104, up, lk, 10, fn, 0.95)
    s = W.unit(np.cross(up, lk))
    for k in range(4):
        a = 0.6 + 1.6 * k
        n = W.unit(up + (lk * math.cos(a) + s * math.sin(a)) * 0.42)
        c = BC + n * 103
        w.part = "tree"
        w.plate(c + n * 12, W.unit(turned(n, s)), n, (8, 8, 22), C)
        for h, r in ((0, 15), (1, 9)):
            hoop(w, c + n * (31 + 17 * h), n, turned(n, s), r, 6, 18, 8, (A,), tilt=0.4)
    n = W.unit(up + s * 0.1)
    c = BC + n * 104
    w.part = "sheep"
    f = turned(n, s)
    w.plate(c + n * 21, n, f, (19, 18, 27), W.BLUE)
    w.plate(c + n * 27 + f * 19, f, n, (11, 10, 12), C)
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(c + n * 6 + f * 9 * g + np.cross(n, f) * 6 * e, f, n, (5, 5, 12), C)


def visitors(w):
    """to say who it takes after"""
    for k in range(44):
        t = 0.52 + 0.043 * k
        p, d, f, s = at_(t, 28 * math.sin(2.6 * k) + 30 * (-1) ** k, 0)
        w.part = "caller"
        person(w, d * (rise(d) + 1), d, -f, (C, A, W.BLUE, C)[k % 4], (B, C, C, A)[k % 4], (2.4, 0.4) if k % 5 == 0 else (0.5, 1.5 if k % 3 else 0.4), 0.85 + 0.18 * ((k * 0.618) % 1))
        if k % 6 == 2:                                            # and something that somebody has knitted
            w.part = "present"
            c = d * (rise(d) + 40) - f * 32
            w.plate(c, d, f, (28, 24, 28), (A, B, C)[k // 6 % 3])
            w.plate(c + d * 15, d, f, (8, 7, 30), W.BLUE)
    for k in range(3):
        p, d, f, s = at_(0.62 + 0.36 * k, 118 * (-1) ** k, 0)
        c = d * rise(d)
        w.part = "pram"
        for h in range(3):
            w.plate(c + d * 34 + f * (24 * h - 24), d, f, (34, 26, 22), (A, C, A)[k])
        for g in (-1, 1):
            hoop(w, c + d * 14 + f * 24 * g + s * 22, s, f, 12, 7, 6, 6, (W.BLUE,), tilt=0)
        for i in range(3):
            a = 0.3 + 0.5 * i
            w.plate(c + d * (40 + 26 * math.sin(a)) - f * 30 * math.cos(a), W.unit(d * math.sin(a) - f * math.cos(a)), W.unit(d * math.cos(a) + f * math.sin(a)), (36, 6, 16), W.BLUE)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.6 or abs(z) < 150 and 0 < t < 2.5 or d @ -F > 0.5 and d @ UP > 0.2

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k // 3 % 3], (B, C, C)[k // 3 % 3], 1 + k % 2, 0.92)
        elif k % 3 == 1:                                          # aunts
            w.part = "hill"
            for h in range(3):
                hoop(w, c + d * (13 + 23 * h), d, f, 52 - 15 * h, 10 - 2 * h, 24, 10, ((A, C)[k // 3 % 2] if h < 2 else W.BLUE,), tilt=0.6)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 74 and 0.4 < t < 2.5:
            return ("path", W.BLUE, False, 0)
        if d @ UP > 0.55:
            return ("lap", B if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (C, A, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B, 0) if lat > 0.2 * math.sin(6 * q) else (A if int((q + 4) * 5) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    baby(w)
    mountain(w)
    visitors(w)
    rest(w)
    core(w)
    air.fill(w, "toy", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="duck")
    land.first(w, "sheep", "eye", "mouth", "brow", "nose", "stream", "grass", "hand", "present", "pram", "caller", "snow", "rock", "sleeve", "neck", "window", "door", "house", "roof", "hill", "tree", "path", "lap", "land", "core", "core")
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
    "whole": look(S * 820 + UP * 760 + F * 420, UP * 520, 104, UP),
    "over": look(UP * (R + 420) + F * 230 + S * 130, UP * (R + 170) - F * 60, 106, UP),
    "chin": look(UP * (R + 250) + F * 250 - S * 190, UP * (R + 310) - F * 300, 106, UP),
    "path": look(at_(1.35, 0, 190)[0], at_(0.35, 0, 200)[0], 106, at_(0.9)[1]),
    "arm": look(UP * (R + 210) + F * 90 + S * 420, UP * (R + 120) - F * 20, 106, UP),
    "back": look(UP * (R + 560) - F * 640 + S * 300, UP * (R + 180) - F * 100, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Onemorespoonful", "cytoplasm": ("Birdsong", "clumps"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ankylosaur", "Time", 2), ("Weta", "Space", 4), ("Tyrannosaurus", "Mass", 2), ("Badger", "Charge", 4), ("Kentrosaurus", "Charge", 2))]
HIVES = []

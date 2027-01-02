"""The sea standing up on both sides like two walls, while people from the village go along the bottom picking up shells.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlyuntilfouroclock"
SEED = 4605
NAME = "They Have Asked It to Wait Until Four"
DESCRIPTION = "Somebody asked it nicely. So it went and stood over there, and it is as high as a church, and you can see the fish in it going past and looking out. The children have been told not to poke it. There are wrecks lying about, and an old lady has found the ring that she threw in. There is one place where it has got a bit of a bulge. Fly down the middle with the water up on either side of you."
ORIGIN = {
    "maker": "somebody who asked it nicely",
    "today": "the sea, for one afternoon",
    "needs": "a watch that is right",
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


def way(t):
    """where the middle of the path goes"""
    return 62 * math.sin(1.7 * t + 0.5)


def half(t):
    return 128 + 22 * math.sin(2.6 * t)


A0, A1 = -1.95, 1.95                                              # from one beach to the other one


def rise(d):
    t = math.atan2(d @ F, d @ UP)
    return R + 8 + 6 * math.sin(6 * t) * math.cos(0.02 * R * (d @ S)) + 120 * smooth(2.0, 2.45, abs(t))


def bulge(t, h):
    return 62 * math.exp(-((t - 0.62) / 0.16) ** 2 - ((h - 150) / 90) ** 2)


def wall(w):
    HIGH = 9
    for e in (-1, 1):
        n = 66
        for i in range(n):
            t = A0 + (A1 - A0) * (i + 0.5) / n
            for h in range(HIGH):
                y = 18 + 37 * h
                z = way(t) + e * (half(t) + 7 * math.sin(7 * t + 0.02 * y)) - e * (0 if e < 0 else bulge(t, y)) + e * 9 * (h / HIGH) ** 2
                p, d, f, s = at_(t, z, y)
                if (i * 5 + h * 3 + (e > 0)) % 17 == 0:
                    continue                                      # it is quite thin just there
                hue = W.BLUE if h == HIGH - 1 else (B if h < 3 else A) if (i + 2 * h) % 5 else W.BLUE
                w.part = "sea"
                w.plate(p, W.unit(s * e + d * 0.08 * (h - 3)), f, (35, 9, (A1 - A0) * (R + 12 + y) / n * 0.97), hue)
            w.part = "crest"                                      # and the top wants to come over
            for k in range(3):
                a = 0.5 + 0.75 * k
                p, d, f, s = at_(t, way(t) + e * (half(t) + 12) - e * 29 * math.sin(a), 352 + 27 * (1 - math.cos(a)) + 6 * math.sin(9 * t))
                w.plate(p, W.unit(d * math.sin(a) + s * e * math.cos(a)), f, (26, 7, (A1 - A0) * (R + 360) / n * 0.95), W.BLUE if (i + k) % 3 else A)
    w.part = "top"                                                # and that is the sea, up there
    for e in (-1, 1):
        for i in range(44):
            t = A0 + (A1 - A0) * (i + 0.5) / 44
            for k in range(3):
                z = way(t) + e * (half(t) + 52 + 58 * k)
                p, d, f, s = at_(t, z, 372 + 9 * math.sin(6 * t + k))
                if (i + 3 * k) % 6 == 0:
                    continue
                w.plate(p, W.unit(d + f * 0.12 * math.cos(6 * t + k)), f, (52, 7, (A1 - A0) * (R + 380) / 44 * 0.95), A if (i + k) % 3 else B)


def fish(w, c, f, u, k, hue):
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    w.plate(c + f * 17 * k, s, f, (22 * k, 13 * k, 24 * k), hue)
    w.plate(c - f * 7 * k, s, f, (30 * k, 15 * k, 22 * k), W.BLUE)
    w.plate(c - f * 28 * k, s, f, (17 * k, 11 * k, 18 * k), hue)
    w.plate(c - f * 47 * k, s, u, (17 * k, 6 * k, 38 * k), hue)


def lookers(w):
    """you can see them going past, and looking out"""
    w.part = "fish"
    for i in range(46):
        t = A0 + 0.1 + (A1 - A0 - 0.2) * ((i * 0.618) % 1)
        e = 1 if i % 2 else -1
        y = 60 + 250 * ((43758.5 * math.sin(12.99 * i)) % 1)
        out = i % 5 == 0                                          # that one has come right up to it
        p, d, f, s = at_(t, way(t) + e * (half(t) + (24 if out else 58)), y)
        fish(w, p, W.unit(-s * e + f * 0.3) if out else W.unit(f * (1 if i % 3 else -1) + d * 0.15 * math.sin(i)), d, 0.8 + 0.6 * ((i * 0.37) % 1), (C, C, B)[i % 3])


def along(w):
    n = 0
    for i in range(34):
        t = A0 + 0.12 + (A1 - A0 - 0.24) * (i + 0.5) / 34
        z = way(t) + 78 * math.sin(2.4 * i)
        p, d, f, s = at_(t, z, 0)
        c = d * (rise(d) + 3)
        q = 1.9 * i
        g = f * math.cos(q) + s * math.sin(q)
        n += 1
        w.part = "walker"
        small = i % 4 == 0
        person(w, c, d, g, (C, B, A)[n % 3], (B, C, C)[n % 3], (1.3, 1.3) if i % 3 else (0.5, 1.9), 0.55 if small else 0.9)
        if i % 3 == 0:
            w.part = "bucket"
            hoop(w, c + g * 42 + d * 12, d, g, 11, 7, 22, 5, (A, C), tilt=-0.2)
    w.part = "shell"
    for i in range(44):
        t = A0 + 0.1 + (A1 - A0 - 0.2) * ((i * 0.618 + 0.3) % 1)
        z = way(t) + 104 * math.sin(3.7 * i)
        p, d, f, s = at_(t, z, 0)
        c = d * (rise(d) + 5)
        g = turned(d, f * math.cos(i) + s * math.sin(i))
        q = np.cross(d, g)
        if i % 2:                                                 # a fan of one
            for j in range(5):
                a = (j - 2) * 0.36
                v = g * math.cos(a) + q * math.sin(a)
                w.plate(c + v * 19 + d * 5, W.unit(d - v * 0.3), v, (9, 6, 25), C if j % 2 else W.BLUE)
        else:                                                     # and a pointed one
            for j in range(4):
                hoop(w, c + d * 8 + g * 11 * j, g, d, 13 - 3 * j, 6, 11, 5, (W.BLUE, A) if j % 2 else (C,), tilt=0.3)


def wreck(w):
    for t0, z0, k, lie in ((-0.95, -34, 1.35, 0.5), (1.2, 40, 1.1, -0.6)):
        p, d, f, s = at_(t0, way(t0) + z0, 0)
        c = d * (rise(d) + 24)
        u = W.unit(d + s * lie)
        g = W.unit(f + s * 0.3)
        g = W.unit(g - u * (g @ u))
        q = np.cross(u, g)
        w.part = "wreck"
        for i in range(8):                                        # the ribs of it
            x = (i - 3.5) * 27
            r = 46 * (1 - (abs(x) / 128) ** 2.4)
            for e in (-1, 1):
                for h in range(3):
                    a = 0.35 + 0.5 * h
                    if h == 2 and (i * 3 + (e > 0)) % 4 == 0:
                        continue
                    w.plate(c + (g * x + q * e * r * math.sin(a) + u * (r * (1 - math.cos(a)) * 1.3)) * k, g, W.unit(q * e * math.cos(a) + u * 1.3 * math.sin(a)), (9 * k, 9 * k, r * 0.58 * k + 4), C if h < 2 else W.BLUE)
            w.plate(c + (g * x - u * 7) * k, u, g, (15 * k, 11 * k, 26 * k), B)
        w.part = "mast"
        for h in range(3):
            w.plate(c + (g * 14 + u * (24 + 44 * h)) * k, g, u, (10 * k, 10 * k, 42 * k), W.BLUE)
        w.plate(c + (g * 14 + u * 112) * k, u, q, (8 * k, 8 * k, 78 * k), C)


def beach(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(t) < 2.12 and abs(z) < 400 or abs(d @ S) > 0.72

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 3:
            home(w, d, f, (B, C, W.BLUE)[k % 9 // 3], (C, A, C)[k % 9 // 3], 1.1, 1 + k % 3 % 2, C if k % 9 // 3 != 1 else A)
            return
        c = d * rise(d)
        w.part = "boat"                                           # on its side, waiting
        u = W.unit(d + np.cross(d, f) * 0.7)
        q = np.cross(u, f)
        for h in range(5):
            x = -58 + 29 * h
            r = 25 * (1 - (abs(x) / 84) ** 2.4)
            w.plate(c + d * 18 + f * x, u, f, (r * 1.5, 7, 28), W.BLUE)
            for g in (-1, 1):
                w.plate(c + d * 18 + f * x + q * g * r + u * 15, W.unit(q * g - u * 0.45), f, (26, 7, 28), (C, A)[k % 2])
    spread(w, 120, clear, put)
    w.part = "clock"                                              # until four
    p, d, f, s = at_(2.5, 0, 0)
    c = d * rise(d)
    for h in range(6):
        hoop(w, c + d * (20 + 38 * h), d, f, 30, 4, 37, 9, (B, W.BLUE, B, B) if h % 2 else (B,), off=0.5)
    for g in (-1, 1):
        hoop(w, c + d * 210 + f * 38 * g, f, d, 25, 10, 7, 8, (C,))
        for hh, a in ((13, 2.62 - 0.0), (19, -0.3)):
            o = d * math.cos(a) + np.cross(d, f * g) * math.sin(a)
            w.plate(c + d * 210 + f * 39 * g + o * hh / 2, f, o, (5, 4, hh), A)
    for h in range(3):
        hoop(w, c + d * (252 + 24 * h), d, f, 27 - 9 * h, 4, 28, 8, (C,), tilt=0.3, off=0.5)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(t) < 2.05 and abs(z - way(t)) > half(t) + 30:
            return ("deep", B if (i + 2 * h) % 4 else W.BLUE, False, 0)
        return ("sand", (C, W.BLUE, C, C, B)[(i + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.2 else (A if int(q * 4) % 2 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lookers(w)
    wreck(w)
    along(w)
    wall(w)
    beach(w)
    core(w)
    land.first(w, "walker", "bucket", "shell", "fish", "mast", "wreck", "crest", "sea", "top", "clock", "boat", "window", "house", "roof", "sand", "deep", "core", "core")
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
    "whole": look(F * 480 - S * 700 + UP * 1010, UP * 640, 104, UP),
    "down": look(at_(-1.2, way(-1.2), 150)[0], at_(-0.35, way(-0.35), 130)[0], 104, at_(-0.8)[1]),
    "bulge": look(at_(0.15, way(0.15), 110)[0], at_(0.75, way(0.75) + 40, 130)[0], 106, at_(0.45)[1]),
    "over": look(at_(0.95, way(0.95), 470)[0], at_(0.2, way(0.2), 60)[0], 104, at_(0.6)[1]),
    "beach": look(at_(2.35, -130, 330)[0], at_(1.6, way(1.6), 90)[0], 104, at_(2.0)[1]),
    "far": look(-F * 900 + S * 520 + UP * 620, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Vineyard", "cytoplasm": ("Tideline", "even"), "sky": "Trench"}
FLORA = [
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cyanea", "Space", 4), ("Shark", "Charge", 2), ("Parthenope", "Mass", 4), ("Zalophus", "Time", 2), ("SlipperLobster", "Space", 4))]
HIVES = []

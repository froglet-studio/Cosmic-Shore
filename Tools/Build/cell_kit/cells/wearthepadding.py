"""A town square up to the ankles in oranges, with people on tall horse carts throwing them down and everybody else throwing them back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wearthepadding"
SEED = 4438
NAME = "It Is Only Because of the Miller"
DESCRIPTION = "There was a miller, eight hundred years ago, and he was not nice, and somebody did something about it. So every winter they do it again, with oranges. The ones on the carts have leather helmets and cushions down their fronts. The ones on the ground have nothing on at all but a shirt, because that is braver. There are five hundred tons. If you do not want to play you wear a red hat, and then nobody will aim at you, though they are not very good shots."
ORIGIN = {
    "maker": "a miller who was not nice",
    "today": "five hundred tons of oranges and some horses",
    "needs": "a grudge eight hundred years old",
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


def horse(w, c, d, f, k, hue, trim, n, coat=None):
    # going as fast as it can
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "horse"
    for i in range(3):
        w.plate(at(-30 + 27 * i, 0, 60 + (2, 0, 3)[i]), d, f, ((24, 22, 25)[i] * k, (27, 25, 29)[i] * k, 26 * k), hue)
    w.plate(at(50, 0, 80), W.unit(f - d * 0.8), W.unit(d + f * 0.8), (16 * k, 19 * k, 40 * k), hue)
    w.plate(at(73, 0, 95), W.unit(d + f * 0.35), W.unit(f - d * 0.35), (14 * k, 15 * k, 34 * k), hue)
    w.part = "mane"
    w.plate(at(39, 0, 95), W.unit(d - f * 0.9), W.unit(d + f * 0.9), (6 * k, 10 * k, 38 * k), trim)
    w.plate(at(-58, 0, 63), W.unit(d + f * 0.4), W.unit(-f + d * 0.1), (8 * k, 8 * k, 36 * k), trim)
    w.part = "horse"
    a = (0.9, 0.5, -0.7, -1.0) if n % 2 else (-0.8, 1.0, 0.7, -0.5)
    for i, (x, z) in enumerate(((24, 8), (24, -8), (-32, 8), (-32, -8))):
        v = W.unit(-d * math.cos(a[i]) + f * math.sin(a[i]))
        p = at(x, z, 48)
        w.plate(p + v * 13 * k, np.cross(v, s), v, (9 * k, 10 * k, 25 * k), hue)
        g = W.unit(v - f * (0.9 if i < 2 else 0.2) * (1 if a[i] > 0 else 0.5))
        w.plate(p + (v * 26 + g * 12) * k, np.cross(g, s), g, (7 * k, 8 * k, 24 * k), trim)
    if coat is not None:                                          # it is wearing a tent
        w.part = "coat"
        for m in (-1, 1):
            for i in range(3):
                w.plate(at(-31 + 29 * i, m * 18, 49), W.unit(s * m + d * 0.15), f, (43 * k, 6 * k, 27.5 * k), coat if i % 2 == 0 else trim)


BEND = 22.0


def lane(t, z=0.0, h=0.0):
    u = UP * math.cos(t) + F * math.sin(t)
    b = BEND * math.sin(2 * t)
    f = W.unit(F * math.cos(t) - UP * math.sin(t) + S * 2 * BEND * math.cos(2 * t) / (R + 16))
    s = np.cross(u, f)
    return u * (R + 16 + h) + S * b + s * z, u, f, s


HALF_ = 214.0


def rise(d):
    return R + 4


def orange(w, c, k, size=15.0):
    a = np.array([math.sin(1.7 * k), math.cos(2.3 * k), math.sin(3.1 * k + 1)])
    b = np.array([math.cos(1.1 * k), math.sin(1.9 * k + 2), math.cos(0.7 * k)])
    w.plate(c, W.unit(a + 0.01), W.unit(np.cross(a, b) + 0.001), (size, size, size), C)


def carts(w):
    for k in range(5):
        t = 0.10 + math.tau * k / 5
        z0 = 36 * (-1) ** k
        c, u, f, s = lane(t, z0, 0)

        def P(x, y, z):
            e, v, g, q = lane(t + x / (R + 16), z0 + z, y)
            return e
        w.part = "cart"
        hue = (A, B)[k % 2]
        for i in range(4):
            for m in (-1, 1):
                w.plate(P(-66 + 44 * i, 92, 62 * m), s * m, f, (52, 9, 42), hue if i % 2 else W.BLUE)
            w.plate(P(-66 + 44 * i, 64, 0), u, s, (42, 9, 122), hue)
        for m in (-1, 1):
            w.plate(P(90 * m, 92, 0), f * m, s, (52, 9, 114), hue)
        w.part = "wheel"
        for x in (-58, 58):
            for m in (-1, 1):
                hoop(w, P(x, 32, 74 * m), s, u, 30, 11, 12, 9, (W.BLUE, W.BLUE, hue))
        w.part = "load"
        for m in range(26):
            orange(w, P(-70 + 28 * (m % 6), 82 + 13 * (m // 12), -46 + 30 * ((m * 5) % 4)), m + 7 * k, 17)
        for m in range(8):                                        # leather helmets, and cushions down their fronts
            x, z = -66 + 44 * (m % 4), 34 * (1 if m < 4 else -1)
            q = P(x, 70, z)
            out = s * (1 if m < 4 else -1)
            person(w, q, u, W.unit(out + f * 0.4 * math.sin(m)), hue, B if hue == A else A, ((2.8, 1.6), (1.6, 2.8), (2.9, 2.7))[m % 3], 0.95)
        for i in range(2):
            for m in (-1, 1):
                x = 186 + 128 * i
                e, v, g, q = lane(t + x / (R + 16), z0 + 34 * m, 0)
                horse(w, e, v, g, 1.05, W.BLUE, hue, i + m)


def crowd(w):
    n = 0
    for k in range(210):
        t = math.tau * ((k * 0.61803) % 1)
        z = -182 + 364 * ((k * 0.7549) % 1)
        near = min(abs((t - 0.10 - math.tau * m / 5 - 0.20 + math.pi) % math.tau - math.pi) for m in range(5))
        m = min(range(5), key=lambda j: abs((t - 0.10 - math.tau * j / 5 - 0.20 + math.pi) % math.tau - math.pi))
        z0 = 36 * (-1) ** m
        if near < 0.48 and abs(z - z0) < 96:
            continue
        n += 1
        c, u, f, s = lane(t, z, 2)
        b = (t - 0.10 - math.tau * m / 5 + math.pi) % math.tau - math.pi
        v = W.unit(-f * math.sin(b) * 2.2 + s * (z0 - z) / 120 + f * 0.02)
        person(w, c, u, v, (W.BLUE, B, A)[n % 3], C if n % 6 == 0 else (B, A, W.BLUE)[n % 3], ((2.9, 0.6), (0.6, 2.8), (2.4, 2.4), (1.7, 2.8))[n % 4], 0.80)
    w.part = "flying"
    for k in range(300):                                          # they are not very good shots
        j = k % 5
        t0 = 0.10 + math.tau * j / 5
        a = math.tau * ((k * 0.618) % 1)
        q = 0.10 + 0.9 * ((k * 0.414) % 1)
        x, z = 330 * q * math.cos(a), 210 * q * math.sin(a)
        if abs(36 * (-1) ** j + z) > 196:
            continue
        c, u, f, s = lane(t0 + x / (R + 16), 36 * (-1) ** j + z, 150 + 190 * q * (1 - q) * 4 * (0.4 + 0.6 * ((k * 0.29) % 1)) - 70 * q)
        orange(w, c, k)
    w.part = "fallen"
    for k in range(520):
        t = math.tau * ((k * 0.75488) % 1)
        z = -196 + 392 * ((k * 0.56984) % 1)
        c, u, f, s = lane(t, z, 7)
        orange(w, c, k, 14)


def square(w):
    n = 24
    for k in range(n):
        for g in (-1, 1):
            t = math.tau * (k + 0.5 * (g > 0)) / n
            c, u, f, s = lane(t, HALF_ * g)
            v = -s * g
            j = 2 * k + (g > 0)
            fl = 3 + (j * 3) % 3
            hue = (B, W.BLUE, A, B)[j % 4]
            for h in range(fl):
                o = c + u * (30 + 60 * h)
                w.part = "wall"
                for m in (-1, 1):
                    w.plate(o + f * 32 * m, v, u, (58, 10, 62), hue if (h + m) % 5 else W.BLUE)
                    w.plate(o + f * 64 * m - v * 30, f * m, v, (58, 9, 54), hue)
                w.part = "shutter"
                for m in (-1, 1):
                    w.plate(o + v * 8 + f * 31 * m, v, u, (28, 6, 36), (A if hue == B else B) if (j + h + m) % 3 else W.BLUE)
            w.part = "roof"
            for h in range(2):
                w.plate(c - v * (6 + 30 * h) + u * (60 * fl + 12 + 15 * h), W.unit(u + v * 0.5), f, (36, 9, 134), A if hue == B else B)
    w.part = "net"                                                # so that there are some windows next year
    for k in range(12):
        t = math.tau * (k + 0.25) / 12
        for g in (-1, 1):
            for m in range(4):
                c, u, f, s = lane(t + 0.035 * (m - 1.5), (HALF_ - 26) * g, 126)
                stick(w, c - u * 66, c + u * 66, 3, 3, W.BLUE)
            for h in range(4):
                a, u, f, s = lane(t - 0.06, (HALF_ - 22) * g, 72 + 36 * h)
                b, u, f, s = lane(t + 0.06, (HALF_ - 22) * g, 72 + 36 * h)
                stick(w, a, b, 3, 3, W.BLUE)
    w.part = "cobble"
    m = 60
    for k in range(m):
        t = math.tau * k / m
        for j in range(9):
            c, u, f, s = lane(t, 44 * (j - 4), -7)
            w.plate(c, u, f, (41, 8, 48), A if (k + j) % 4 else W.BLUE)

    def paint(d, i, h):
        if abs(d @ S) < 0.47:
            return None
        return ("land", C if d @ S > 0 else B, (i + h) % 2 == 0, 12 * ((i * 7 + h * 3) % 4))
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    carts(w)
    crowd(w)
    square(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    carts(w)
    crowd(w)
    square(w)
    core(w)
    air.fill(w, "crown", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "flying", "hat", "arm", "man", "mane", "horse", "load", "wheel", "cart", "fallen", "net", "shutter", "wall", "roof", "cobble", "land", "core", "core")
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
    "whole": look(S * 660 + F * 500 + UP * 960, UP * 380, 104, UP),
    "cart": look(lane(0.86, -70, 190)[0], lane(0.2, 20, 100)[0], 104, lane(0.5)[1]),
    "from": look(lane(-0.16, 36, 236)[0], lane(0.55, 10, 40)[0], 104, lane(0.1)[1]),
    "low": look(lane(2.05, 0, 150)[0], lane(2.7, 0, 110)[0], 104, lane(2.2)[1]),
    "street": look(lane(-0.75, -60, 250)[0], lane(-1.5, 0, 60)[0], 104, lane(-1.1)[1]),
    "far": look(-S * 800 - F * 560 + UP * 520, UP * 120, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "PaperChains", "cytoplasm": ("Upstairswindows", "even"), "sky": "Jugglers"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("ViolinBeetle", "Mass", 4), ("PeacockSpider", "Time", 4), ("Agapornis", "Charge", 4), ("Paradisaea", "Space", 4), ("Cacatua", "Mass", 4))]
HIVES = []

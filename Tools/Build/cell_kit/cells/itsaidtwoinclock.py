"""A road that goes under the sea twice a day, a car that is still on it, and somebody sitting on the roof of the car.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itsaidtwoinclock"
SEED = 4527
NAME = "The Sign Did Say"
DESCRIPTION = "A road across the sand to an island, with poles along the side, and the sea coming in over it from both sides. There is a car in the middle with its owner sitting on the roof in good shoes, a little hut on legs that he should have gone to, and a lifeboat on its way again."
ORIGIN = {
    "maker": "a notice that was quite clear",
    "today": "a road, a tide and somebody who knew better",
    "needs": "a lifeboat, again",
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


IS = 1.85                                                       # that is how far round the island is


def up_(t):
    return W.unit(UP * math.cos(t) + F * math.sin(t))


def rise(d):
    a = math.acos(max(-1.0, min(1.0, d @ up_(IS))))
    b = math.acos(max(-1.0, min(1.0, d @ up_(-IS))))
    sea = R + 4 + 4 * math.sin(11 * math.atan2(d @ F, d @ UP) + 6 * (d @ S))
    return sea + 66 * smooth(0.60, 0.20, a) + 40 * smooth(0.66, 0.40, b)


def road(w):
    w.part = "road"
    for m in range(66):
        t = -1.42 + 2.84 * m / 65
        d = up_(t)
        lift = rise(d) - R - 4
        for g in (-1, 1):
            c, u, f, s = at_(t, 17 * g, 6 + max(0, lift) - 6 * smooth(0.5, 0.1, abs(t)))
            w.plate(c, u, f, (32, 8, 20.5), B if m % 3 else W.BLUE)
    w.part = "pole"                                               # they show you where it was
    for m in range(26):
        t = -1.25 + 2.5 * m / 25
        for g in (-1, 1):
            if (m + (g > 0)) % 2:
                continue
            for i in range(3):
                c, u, f, s = at_(t, 56 * g, 22 + 31 * i)
                w.plate(c, f, u, (9, 9, 30), C if i % 2 else W.BLUE)
    w.part = "foam"                                               # and here it comes, from both sides
    for m in range(9):
        for g in (-1, 1):
            t0 = -0.86 + 0.215 * m
            for i in range(9):
                a = -1.2 + 0.3 * i
                c, u, f, s = at_(t0 + 0.13 * math.sin(a), (142 - 86 * math.cos(a) - 9 * (m % 2)) * g, 7 + 5 * (i % 2))
                w.plate(c, W.unit(u - s * g * 0.4), W.unit(f * math.cos(a) + s * g * math.sin(a)), (20, 7, 27), W.BLUE)


def car(w):
    c, u, f, s = at_(0.0, 0, 12)
    k = 1.5
    w.part = "car"
    for g in (-1, 1):
        w.plate(c + (s * 27 * g + u * 25) * k, s, f, (24 * k, 6 * k, 118 * k), C)
        w.plate(c + (s * 25 * g + u * 49 - f * 6) * k, s, f, (20 * k, 5 * k, 56 * k), W.BLUE)
        for e in (-1, 1):
            hoop(w, c + (s * 31 * g + u * 11 + f * 37 * e) * k, s, f, 11 * k, 7, 6 * k, 7 * k, (B,))
            w.plate(c + (f * 60 * e + s * 17 * g + u * 27) * k, f, u, (10 * k, 6 * k, 10 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(c + (f * 57 * e + u * 24) * k, f, s, (24 * k, 6 * k, 46 * k), C)
    w.plate(c + (f * 41 + u * 39) * k, u, f, (50 * k, 5 * k, 34 * k), C)
    w.plate(c + (f * -46 + u * 39) * k, u, f, (50 * k, 5 * k, 22 * k), C)
    w.plate(c + (f * -6 + u * 62) * k, u, f, (50 * k, 5 * k, 58 * k), C)
    w.part = "owner"                                              # good shoes, too
    o = c + (u * 66 - f * 4) * k
    q = 1.25
    w.plate(o + u * 26 * q, s, u, (28 * q, 16 * q, 40 * q), W.BLUE)
    w.plate(o + u * 56 * q, s, u, (16 * q, 16 * q, 18 * q), W.BLUE)
    w.plate(o + u * 69 * q, u, f, (26 * q, 9 * q, 26 * q), A)
    for e in (-1, 1):
        w.plate(o + (f * 8 * e + u * 7 + s * 18) * q, u, s, (11 * q, 10 * q, 36 * q), A)
        w.plate(o + (f * 8 * e - u * 9 + s * 36) * q, s, u, (10 * q, 9 * q, 30 * q), A)
    w.plate(o + (f * 22 + u * 58) * q, s, W.unit(u + f * 0.5), (8 * q, 8 * q, 38 * q), W.BLUE)
    w.plate(o + (f * 34 + u * 84) * q, s, u, (20 * q, 4 * q, 16 * q), B)


def hut(w):
    c, u, f, s = at_(-0.46, 92, 0)                                # he went past this
    w.part = "leg"
    for e in (-1, 1):
        for g in (-1, 1):
            for i in range(3):
                w.plate(c + f * 34 * e + s * 34 * g + u * (24 + 42 * i), f, u, (10, 10, 40), W.BLUE)
    w.part = "hut"
    for i in range(3):
        w.plate(c + u * 148 + f * 30 * (i - 1), u, s, (28.5, 8, 104), W.BLUE)
    for g in (-1, 1):
        w.plate(c + u * 186 + s * 38 * g, s, f, (64, 8, 82), C)
        w.plate(c + u * 186 + f * 38 * g, f, s, (64, 8, 66), C)
        w.plate(c + u * 232 + s * 23 * g, W.unit(u + s * g * 0.6), f, (56, 8, 96), B)
    w.part = "ladder"
    for i in range(8):
        w.plate(c - s * 58 + u * (16 + 17 * i), u, f, (9, 6, 28), C)


def lifeboat(w):
    c, u, f, s = at_(0.42, 178, 14)
    v = W.unit(-f - s * 0.45)
    q = np.cross(u, v)
    w.part = "lifeboat"
    for i in range(9):
        x = i - 4
        wd = 38 - 1.5 * max(0, x) ** 2
        p = c + v * 25 * x + u * (1.8 * max(0, x) ** 2)
        w.plate(p, u, v, (2 * wd - 12, 9, 24), B)
        for g in (-1, 1):
            w.plate(p + q * wd * g + u * 14, W.unit(q * g - u * 0.3), v, (30, 9, 24.5), C if i % 4 else W.BLUE)
    for g in (-1, 1):
        w.plate(c + u * 42 + q * 21 * g - v * 14, q, v, (40, 7, 66), C)
    w.plate(c + u * 66 - v * 14, u, v, (52, 7, 74), B)
    for e in (-1, 1):                                             # they know him
        person(w, c + v * (62 if e > 0 else -76) + u * 6, u, v, B, C, (0.6, 0.6) if e > 0 else (0.3, 0.3), 0.9)
    w.part = "foam"
    for i in range(6):
        for g in (-1, 1):
            w.plate(c - v * (90 + 30 * i) + q * (28 + 13 * i) * g - u * 6, W.unit(u + q * g * 0.3), W.unit(v - q * g * 0.4), (15, 6, 32), W.BLUE)


def island(w):
    d0 = up_(IS)
    f = turned(d0, UP)
    s = np.cross(d0, f)
    b = d0 * (rise(d0) + 6)
    w.part = "castle"
    for h in range(4):
        for i in range(10):
            a = math.tau * (i + 0.5 * (h % 2)) / 10
            v = f * math.cos(a) + s * math.sin(a)
            w.plate(b + v * 62 + d0 * (18 + 36 * h), v, d0, (36, 11, 34), C if h < 3 or i % 2 else W.BLUE)
    for g in (-1, 1):
        for m in range(4):
            hoop(w, b + s * 88 * g + d0 * (18 + 35 * m), d0, f, 27, 8, 34, 9, (W.BLUE, C))
        for m in range(3):
            hoop(w, b + s * 88 * g + d0 * (158 + 23 * m), d0, f, 25 - 9 * m, 8 - 2 * m, 26, 8, (B,), tilt=0.4)
    n = 0
    for side in (IS, -IS):
        for m in range(17):
            a = math.tau * m / 17 + 0.25
            q = 0.36 + 0.09 * (m % 2)
            d1 = up_(side)
            e1, e2 = W.unit(turned(d1, UP)), S
            if abs(math.atan2(math.sin(a), math.cos(a))) < 0.24:
                continue
            d = W.unit(d1 * math.cos(q) + (e1 * math.cos(a) + e2 * math.sin(a)) * math.sin(q))
            n += 1
            home(w, d, turned(d, UP), (B, C, W.BLUE)[n % 3], (C, B, B)[n % 3], 1.15, 1 + n % 2, A)


def sea(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.44 and d @ UP > -0.5 or d @ up_(IS) > 0.78 or d @ up_(-IS) > 0.75

    def put(k, d, x, z):
        c = d * (rise(d) + 6)
        f = turned(d, F)
        s = np.cross(d, f)
        if k % 3 == 0:                                            # seals, on what is left of the sand
            w.part = "sand"
            hoop(w, c, d, f, 40, 9, 12, 26, (C,), tilt=1.2)
            w.plate(c + d * 4, d, f, (44, 12, 44), C)
            w.part = "seal"
            for i in range(4):
                w.plate(c + d * (22 + 3 * (i - 1.5) ** 2 * 2) + f * 24 * (i - 1.5), d, f, ((14, 24, 26, 18)[i], (10, 18, 21, 17)[i], 24), W.BLUE)
        else:
            w.part = "foam"
            for i in range(-3, 4):
                w.plate(c + s * 27 * i - f * 2.4 * i * i, W.unit(d - f * 0.5), W.unit(s - f * 0.18 * i), (26, 7, 26), W.BLUE if k % 2 else B)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ up_(IS) > 0.84 or d @ up_(-IS) > 0.80:
            return ("land_", (C if d @ F > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        if abs(d @ S) < 0.30 and d @ UP > 0:
            return ("wet", (C if (i + h) % 3 else A) if abs(d @ S) < 0.2 else A, False, 0)
        return ("sea", (A if d @ S > -0.5 else B) if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if lat < 0.25 * math.sin(5 * q) else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    car(w)
    hut(w)
    lifeboat(w)
    road(w)
    island(w)
    sea(w)
    core(w)
    air.fill(w, "car", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "owner", "car", "ladder", "hut", "hat", "arm", "man", "lifeboat", "leg", "pole", "road", "foam", "castle", "seal", "sand", "window", "house", "roof", "wall", "wet", "land_", "sea", "core", "core")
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
    "whole": look(S * 660 + F * 360 + UP * 900, UP * 540, 104, UP),
    "car": look(at_(0.34, 100, 150)[0], at_(-0.02, 0, 100)[0], 104, at_(0.1)[1]),
    "road": look(at_(-1.02, 0, 100)[0], at_(-0.3, 0, 60)[0], 108, at_(-0.7)[1]),
    "hut": look(at_(-0.80, 40, 190)[0], at_(-0.40, 80, 120)[0], 104, at_(-0.5)[1]),
    "island": look(at_(1.0, -60, 210)[0], at_(1.85, 0, 110)[0], 104, at_(1.3)[1]),
    "far": look(-S * 720 - F * 420 + UP * 700, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Telegraph", "cytoplasm": ("Tideline", "streams"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Flounder", "Space", 4), ("Hammerhead", "Mass", 2), ("Cucumaria", "Charge", 4), ("HorseshoeCrab", "Time", 4), ("Hapalochlaena", "Charge", 4))]
HIVES = []

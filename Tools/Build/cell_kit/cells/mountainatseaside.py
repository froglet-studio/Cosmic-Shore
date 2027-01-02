"""A mountain that has never seen the sea has been taken there for the day, on wheels.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountainatseaside"
SEED = 4640
NAME = "It Is Only for the Day, It Has to Be Back by Six"
DESCRIPTION = "It took two hundred horses and it has still got its snow on. They have put a deckchair out, but only to be polite. It has a hat, and the hat is a marquee. The goats have come too and do not think much of it. Four children are going up it instead of on the sand. The tide has gone out to have a proper look. There is a gap at home where it was, and the wind comes in. Fly up from the pier, between the wheels, and round by the snow."
ORIGIN = {
    "maker": "two hundred horses, who are having a sit down",
    "today": "one mountain, on its holidays",
    "needs": "somebody to be back by six",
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


def rise(d):
    return table(d, 330, 0.8) + 7 * smooth(0.8, 0.6, d @ UP) * math.sin(9 * (d @ X)) * math.cos(8 * (d @ Z))


FLOOR = 116                                                       # so high up are the boards


def crag(q, u):
    """how far out the side is, u from the foot (0) to the top (1)"""
    r = 214 * (1 - u) ** 0.86 + 12
    return r * (1 + 0.15 * math.sin(3 * q + 2.6 * u) + 0.09 * math.sin(7 * q - 4 * u))


def mountain(w):
    TALL, n = 416, 13
    P = lambda q, u: G(0, FLOOR + 8 + TALL * u, 0) + (F * math.cos(q) + S * math.sin(q)) * crag(q, u)
    for i in range(n):
        u = (i + 0.5) / n
        m = max(6, int(math.tau * 214 * (1 - u) ** 0.86 / 43))
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            a = P(q + 0.05, u) - P(q - 0.05, u)
            b = P(q, min(1, u + 0.02)) - P(q, u - 0.02)
            nn = W.unit(np.cross(a, b))
            o = F * math.cos(q) + S * math.sin(q)
            nn = nn if nn @ o > 0 else -nn
            snow = u > 0.60 + 0.1 * math.sin(4 * q)
            w.part = "snow" if snow else "crag"
            w.plate(P(q, u) + nn * (7 if snow else 0), nn, W.unit(b - nn * (b @ nn)), (math.tau * crag(q, u) / m * 0.98, 13, TALL / n * 1.1), W.BLUE if snow else (B, B, A, C)[(i // 2 + int(q * 3)) % 4])
    w.part = "hat"                                                # it is a marquee
    top = G(0, FLOOR + TALL + 4, 0)
    ring = W.unit(UP + S * 0.16)
    for j in range(12):
        q = math.tau * j / 12
        o = turned(ring, F) * math.cos(q) + np.cross(ring, turned(ring, F)) * math.sin(q)
        w.plate(top + o * 74, W.unit(ring + o * 0.35), o, (36, 8, 48), C if j % 2 else W.BLUE)
        w.plate(top + o * 37 + ring * 44, W.unit(o + ring * 0.45), W.unit(ring - o * 0.45), (19, 8, 66), C if j % 2 else B)
    for h in range(3):
        w.plate(top + ring * (92 + 24 * h), F, ring, (7, 7, 23), W.BLUE)
    w.plate(top + ring * 156 + F * 20, S, F, (22, 5, 36), C)
    w.part = "fir"                                                # it has kept these on
    for i in range(24):
        q, u = 2.4 * i, 0.08 + 0.4 * ((i * 0.618) % 1)
        p = P(q, u) + (F * math.cos(q) + S * math.sin(q)) * 14
        for h in range(3):
            hoop(w, p + UP * (12 + 15 * h), UP, F, 14 - 4 * h, 5, 15, 6, (A, A, W.BLUE), tilt=0.7)
    w.part = "goat"                                               # and they do not think much of it
    for i in range(9):
        q, u = 0.7 + 2.4 * i, 0.2 + 0.5 * ((i * 0.37) % 1)
        o = F * math.cos(q) + S * math.sin(q)
        p = P(q, u) + o * 19 + UP * 14
        g = np.cross(UP, o) * (-1) ** i
        w.plate(p, UP, g, (12, 13, 26), W.BLUE)
        w.plate(p + g * 19 + UP * 13, UP, g, (9, 11, 15), W.BLUE)
        w.plate(p + g * 14 + UP * 25, o, W.unit(UP - g * 0.7), (8, 4, 15), C)


def cart(w):
    w.part = "board"
    for i in range(10):
        for j in range(10):
            x, z = -207 + 46 * i, -207 + 46 * j
            w.plate(G(x, FLOOR - 8, z), UP, F, (44, 12, 44), C if (i + j) % 2 else W.BLUE)
    w.part = "wheel"
    for x in (-160, 0, 160):
        for e in (-1, 1):
            c = G(x, 58, 252 * e)
            hoop(w, c, S, F, 49, 13, 17, 15, (B, B, W.BLUE))
            for k in range(6):
                q = math.tau * k / 6
                o = F * math.cos(q) + UP * math.sin(q)
                w.plate(c + o * 24, S, o, (9, 9, 33), C)
            w.plate(c - S * 21 * e, S, UP, (15, 24, 15), W.BLUE)
    w.part = "horse"                                              # they are having a sit down
    for i in range(14):
        x, z = -300 - 40 * (i // 5) * 0.0 + 0, 0
        d = W.unit(at_(-0.78 - 0.17 * (i // 4), 62 * (i % 4) - 93 + 12 * (i // 4 % 2))[0])
        f = turned(d, -F + S * 0.3 * math.sin(2 * i))
        s = np.cross(d, f)
        c = d * (rise(d) + 5)
        hue = (B, W.BLUE, C)[i % 3]
        for h in range(3):
            w.plate(c + d * (17 + 10 * h) + f * (17 * h - 24), s, W.unit(f + d * 0.55), (24, 21, 25), hue)
        w.plate(c + d * 58 + f * 27, s, W.unit(d + f * 0.4), (15, 11, 31), hue)
        w.plate(c + d * 72 + f * 44, s, W.unit(f - d * 0.4), (12, 10, 25), hue)
        for e in (-1, 1):
            w.plate(c + d * 8 + f * 26 + s * 12 * e, s, f, (8, 8, 30), W.BLUE if hue != W.BLUE else B)


def polite(w):
    """a deckchair, but nobody thinks it will"""
    c = G(296, 6, -238)
    g = W.unit(F * 0.8 + S * 0.55)
    s = np.cross(UP, g)
    w.part = "chair"
    for e in (-1, 1):
        w.plate(c + s * 51 * e + UP * 58 - g * 14, s, W.unit(UP - g * 0.75), (11, 9, 158), W.BLUE)
        w.plate(c + s * 62 * e + UP * 42 + g * 2, s, W.unit(UP + g * 1.1), (11, 9, 126), C)
    for h in range(6):
        u = h / 5
        w.plate(c - g * (66 * u - 34) + UP * (32 + 78 * u - 26 * math.sin(math.pi * u)), W.unit(UP * 0.7 + g), s, (26, 6, 88), C if h % 2 else W.BLUE)


def front(w):
    """a pier, and the tide has gone out to have a proper look"""
    for i in range(13):
        t = 0.98 + 0.095 * i
        p, d, f, s = at_(t, 30, 0)
        w.part = "pier"
        for j in range(3):
            w.plate(p + d * 92 + s * (40 * j - 40), d, s, (50, 8, 38), C if (i + j) % 2 else W.BLUE)
        if i % 2 == 0:
            for e in (-1, 1):
                for h in range(2):
                    w.plate(d * (rise(d) + 22 + 40 * h) + s * 54 * e, f, d, (11, 11, 39), B)
        if i % 3 == 1:
            w.part = "person"
            person(w, p + d * 97 + s * 24 * (-1) ** i, d, W.unit(-f + s * 0.2), (A, B, C)[i % 3], (C, A, B)[i % 3], (0.6, 2.7), 0.8)
    p, d, f, s = at_(2.24, 30, 92)
    w.part = "dome"
    for h in range(3):
        hoop(w, p + d * (24 + 31 * h), d, f, 62 - 8 * h * h, 11, 32, 9, (B, W.BLUE, C), tilt=(0, 0.25, 0.8)[h])
    w.part = "person"
    for i in range(26):                                           # children, going up it instead
        if i < 7:
            q = -0.5 + 0.24 * i
            u = 0.06 + 0.075 * i
            o = F * math.cos(q) + S * math.sin(q)
            person(w, G(0, FLOOR + 8 + 416 * u, 0) + o * (crag(q, u) + 16), UP, -o, (C, B, A)[i % 3], (B, C, C)[i % 3], (2.4, 1.2), 0.5)
            continue
        t, z = 0.72 + 0.33 * ((i * 0.618) % 1), 420 * ((i * 0.37) % 1) - 210
        if abs(z - 30) < 60 or z < -150 and t < 0.85:
            continue
        p, d, f, s = at_(t, z, 0)
        person(w, d * (rise(d) + 5), d, -f, (A, B, C)[i % 3], (C, A, B)[i % 3], (0.6, 2.8) if i % 2 else (1.6, 1.6), 0.8)
        if i % 3 == 0:
            w.part = "shade"
            c = d * rise(d) + s * 44
            for h in range(2):
                w.plate(c + d * (22 + 42 * h), f, d, (6, 6, 41), W.BLUE)
            for k in range(6):
                q = math.tau * k / 6
                o = f * math.cos(q) + s * math.sin(q)
                w.plate(c + d * 92 + o * 25, W.unit(d + o * 0.5), o, (26, 6, 38), C if k % 2 else B)
            w.part = "person"


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.62 or d @ F > 0.72 and abs(z - 30) < 110

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if d @ F > 0.62:                                          # out here
            w.part = "wave"
            for i in range(4):
                w.plate(c + s * (34 * i - 51) + d * (15 + 5 * (i % 2)), W.unit(d - f * 0.7), s, (24, 8, 33), W.BLUE if i in (1, 2) else A)
        elif k % 3 == 0:
            home(w, d, f, (W.BLUE, C, B)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1.0, 1 + k % 2, C if k // 3 % 3 != 1 else A)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 30), (2, 18)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        a = d @ F + 0.04 * math.sin(7 * math.atan2(d @ S, d @ UP))
        if a > 0.72:
            return ("sea", W.BLUE if a < 0.75 or (i + 3 * h) % 6 == 0 else A, (i + h) % 3 == 0, 0)
        if a > 0.1 and d @ UP > -0.5:
            return ("sand", C if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("land", (A, B, A, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat > 0.7 else ((A, 0) if int((lat + 2) * 5) % 2 else (W.BLUE, 0)))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    polite(w)
    cart(w)
    mountain(w)
    front(w)
    rest(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "person", "goat", "fir", "chair", "horse", "shade", "hat", "snow", "wheel", "board", "crag", "dome", "pier", "wave", "window", "door", "house", "roof", "tree", "sea", "sand", "land", "core", "core")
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
    "whole": look(F * 760 + S * 640 + UP * 900, UP * 640, 104, UP),
    "pier": look(at_(1.4, 0, 230)[0], G(0, 300, 0), 106, at_(0.6)[1]),
    "wheels": look(G(-330, 60, 160), G(200, 60, 215), 104, UP),
    "snow": look(G(250, 480, 180), G(0, 400, 0), 104, UP),
    "chair": look(G(420, 130, -330), G(200, 130, -120), 104, UP),
    "far": look(-F * 900 + S * 380 + UP * 640, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bunting", "cytoplasm": ("Seafront", "clumps"), "sky": "Onlyuptoyourknees"}
FLORA = [
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Skua", "Time", 4), ("Albatross", "Mass", 1), ("Flyingfish", "Charge", 5), ("SlipperLobster", "Space", 4), ("SandDollar", "Charge", 4))]
HIVES = []

"""A desert that has been put on wrong, with the camels underneath.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thesmallprint"
SEED = 4628
NAME = "This Way Up"
DESCRIPTION = "You can see that somebody was in a hurry. All of the sand is on the top, held up by nothing, and it hangs down in points where the hills ought to be, and the sun has been put in the well. The camels are used to it. They walk along underneath and look at their feet. There is a man with a rug who has written to complain. He says that it does not say anywhere which way up it goes. It does, but it is under the sand. Fly along below the hills that hang down, over the tops of the palms."
ORIGIN = {
    "maker": "somebody who was in a hurry",
    "today": "one desert, the wrong way up",
    "needs": "somebody to read the label",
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
    return R + 8 + 4 * math.sin(9 * (d @ X)) * math.cos(8 * (d @ Z))


def hang(a, q):
    """how far down the hills come, a from the top of the sky, q round it"""
    x, z = a * math.cos(q) * 5.2, a * math.sin(q) * 5.2
    ridge = 1 - abs(math.sin(0.9 * x + 0.8 * math.sin(0.7 * z)))
    small = 1 - abs(math.sin(1.9 * z + 1.1 * math.sin(1.3 * x) + 0.6))
    return 168 * ridge ** 1.7 + 52 * small ** 2


def under(a, q, off=0.0):
    d = W.unit(UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a))
    return d * (952 - hang(a, q) - off), d


def sand(w):
    w.part = "sand"
    A1, n = 1.24, 24
    for i in range(n):
        a = A1 * (i + 0.5) / n
        m = max(5, int(math.tau * math.sin(a) * 900 / 50))
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            p, d = under(a, q)
            u = under(a + 0.02, q)[0] - under(a - 0.02, q)[0]
            v = under(a, q + 0.03)[0] - under(a, q - 0.03)[0]
            nn = W.unit(np.cross(u, v))
            nn = nn if nn @ d > 0 else -nn
            v = W.unit(v - nn * (v @ nn))
            k = min(1.5, 1 / max(0.6, nn @ d))
            h = hang(a, q)
            w.plate(p, nn, v, (47 * k, 11, 47 * min(1.25, k)), W.BLUE if h > 172 else (C if (i + 2 * j) % 4 else (B if h < 60 else W.BLUE)))
    w.part = "spill"                                              # it does come down a bit, on Fridays
    for i in range(11):
        a, q = 0.18 + 0.09 * i, 2.4 * i
        best = max(((hang(a + 0.03 * x, q + 0.06 * y), a + 0.03 * x, q + 0.06 * y) for x in range(-3, 4) for y in range(-3, 4)))
        p, d = under(best[1], best[2], 14)
        for h in range(7):
            if (h + i) % 5 != 4:
                w.plate(p - d * 30 * h, turned(d, F), d, (7, 6, 25), C if h % 2 else W.BLUE)


def monument(w):
    """these were put in after"""
    for a, q, k in ((0.34, 0.5, 1.0), (0.62, 2.7, 0.75), (0.7, 4.6, 0.85)):
        d = under(a, q)[1]
        base = d * (952 - 120)
        f = turned(d, F)
        s = np.cross(d, f)
        w.part = "pyramid"
        for h in range(7):
            half = (118 - 16.5 * h) * k
            m = max(1, int(half * 2 / 42))
            for o, v in ((f, s), (s, f), (-f, s), (-s, f)):
                for j in range(m):
                    w.plate(base - d * (30 * h + 12) * k + o * half + v * (j - (m - 1) / 2) * 2 * half / m, W.unit(o - d * 0.55), v, (33 * k, 11, 2 * half / m * 0.93), (A if (h + j) % 3 else W.BLUE) if h < 6 else B)


def camel(w, c, d, f, k, hue, legs=1):
    s = np.cross(d, f)
    P = lambda x, y, z: c + (f * x + d * y + s * z) * k
    for x in (-18, 8):
        hoop(w, P(x, 62, 0), f, d, 18 * k, 8, 26 * k, 8, (hue, hue, W.BLUE))
    for x, y in ((-20, 88), (8, 88)):
        w.plate(P(x, y, 0), f, d, (17 * k, 17 * k, 21 * k), hue)
    for x in (-26, 18):
        for e in (-1, 1):
            w.plate(P(x, 24, 9 * e), f, d, (9 * k, 9 * k, 44 * k), hue)
    w.plate(P(34, 70, 0), s, W.unit(f + d * 0.4), (13 * k, 11 * k, 28 * k), hue)
    w.plate(P(52, 92, 0), s, W.unit(d + f * 0.2), (12 * k, 11 * k, 32 * k), hue)
    w.plate(P(64, 106, 0), d, W.unit(f - d * 0.5), (12 * k, 12 * k, 25 * k), hue)


def caravan(w):
    n = 0
    for i in range(13):                                           # they look at their feet
        t = -1.15 + 0.19 * i
        z = 64 * math.sin(2.1 * t)
        p, d, f, s = at_(t, z, 0)
        c = d * (rise(d) + 2)
        n += 1
        w.part = "camel"
        camel(w, c, d, f, 0.98, B)
        w.part = "load"
        if i % 3 == 1:
            person(w, c + d * 90 - f * 6, d, f, A, C, (0.9, 0.9), 0.68)
        else:
            for e in (-1, 1):
                w.plate(c + d * 62 + s * 28 * e - f * 5, s, f, (26, 15, 34), C if i % 2 else A)
        if i < 12:
            w.part = "rope"
            q, d2, f2, s2 = at_(t + 0.19, 64 * math.sin(2.1 * (t + 0.19)), 0)
            stick(w, c + d * 86 + f * 58, d2 * (rise(d2) + 66) - f2 * 42, 5, 5, W.BLUE)
    w.part = "man"                                                # who has written to complain
    p, d, f, s = at_(-0.35, 160, 0)
    c = d * rise(d)
    for i in range(3):
        for j in range(4):
            w.plate(c + d * 7 + f * (30 * i - 30) + s * (30 * j - 45), d, f, (28, 5, 28), (A, C, B)[(i + j) % 3])
    person(w, c + d * 10, d, W.unit(-s + f * 0.4), W.BLUE, C, (0.7, 2.8), 1.1)


def well(w):
    p, d, f, s = at_(0.12, -170, 0)                               # the sun has been put in this
    c = d * rise(d)
    w.part = "sun"
    for a in (-1, 0, 1):
        hoop(w, c + d * (58 + 19 * a), d, f, 31 if a == 0 else 21, 9 if a == 0 else 7, 19, 9, (C,), tilt=0.7 * a)
    for j in range(9):
        q = math.tau * j / 9
        o = W.unit(f * math.cos(q) + s * math.sin(q) + d * 0.5)
        w.plate(c + d * 60 + o * 62, turned(o, d), o, (12, 7, 32), C if j % 2 else W.BLUE)
    w.part = "well"
    for h in range(2):
        hoop(w, c + d * (13 + 24 * h), d, f, 54, 12, 23, 14, (W.BLUE, B), off=0.5 * h)
    for e in (-1, 1):
        for h in range(3):
            w.plate(c + s * 68 * e + d * (24 + 44 * h), f, d, (12, 12, 42), C)
    for i in range(4):
        w.plate(c + s * (42 * i - 63) + d * 152, d, s, (16, 16, 40), C)
    for i, (t, z) in enumerate(((-0.75, -150), (0.62, 170), (1.35, -120), (-1.5, 150), (2.4, 60), (-2.3, -80))):
        p, d, f, s = at_(t, z, 0)                                 # it does say
        c = d * rise(d)
        w.part = "post"
        for h in range(4):
            w.plate(c + d * (22 + 42 * h), f, d, (15, 15, 40), W.BLUE if h % 2 else C)
        w.part = "arrow"
        q = c + d * 214
        for a in range(3):
            w.plate(q + s * 34 * (a - 1), f, d, (31, 9, 66), W.BLUE)
        w.plate(q - d * 10 + f * 9, f, d, (13, 6, 40), B)
        for e in (-1, 1):
            w.plate(q + d * 11 + s * 11 * e + f * 9, f, W.unit(d - s * e), (12, 6, 32), B)


def palms(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -1.35 < t < 1.6 and abs(z - 64 * math.sin(2.1 * t)) < 70 or d @ at_(0.12, -170)[1] > 0.965 or d @ at_(-0.35, 160)[1] > 0.985

    def put(k, d, x, z):
        f = turned(d, UP * math.cos(k) + F * math.sin(k) + S * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 5 == 4:
            home(w, d, f, (W.BLUE, B)[k % 2], C, 0.95, 1, C)
            return
        n = 3 + k % 3
        w.part = "trunk"
        for h in range(n):
            w.plate(c + d * (16 + 32 * h) + f * 2.4 * h * h, s, W.unit(d + f * 0.15 * h), (11, 11, 31), B if h % 2 else C)
        top = c + d * (10 + 32 * n) + f * 2.4 * n * n
        w.part = "frond"
        for j in range(6):
            a = math.tau * j / 6 + k
            o = f * math.cos(a) + s * math.sin(a)
            for h in range(2):
                w.plate(top + o * (18 + 27 * h) - d * 12 * h, W.unit(d + o * 0.5 * h), W.unit(o - d * 0.4 * h), (19 - 6 * h, 6, 28), A)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if abs(d @ S * R - 64 * math.sin(2.1 * t)) < 50:
            return ("road", W.BLUE if (i + h) % 2 else A, False, 0)
        return ("land", (A, B, W.BLUE, A, B)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if lat > 0.35 + 0.16 * math.sin(4 * q) else (A if int((lat + 2) * 5) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    caravan(w)
    well(w)
    palms(w)
    monument(w)
    sand(w)
    core(w)
    land.first(w, "man", "load", "rope", "arrow", "sun", "camel", "well", "post", "spill", "pyramid", "sand", "frond", "trunk", "window", "door", "house", "roof", "road", "land", "core", "core")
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
    "whole": look(F * 1090 + UP * 330 + S * 120, UP * 480, 104, UP),
    "caravan": look(at_(-1.4, -40, 150)[0], at_(-0.35, 0, 160)[0], 106, at_(-0.9)[1]),
    "up": look(at_(0.14, 62, 107)[0], at_(-0.1, 0, 420)[0], 108, at_(0)[1]),
    "well": look(at_(0.5, -60, 170)[0], at_(0.12, -170, 60)[0], 104, at_(0.3)[1]),
    "between": look(at_(0.57, 97, 233)[0], at_(-0.35, 0, 300)[0], 108, at_(0)[1]),
    "far": look(-F * 960 - S * 420 - UP * 200, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Grain", "streams"), "sky": "Nothingbutcoppers"}
FLORA = [
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phrynosoma", "Space", 4), ("Armadillo", "Mass", 4), ("DesertLocust", "Charge", 4), ("Heloderma", "Time", 4), ("Upupa", "Space", 4))]
HIVES = []

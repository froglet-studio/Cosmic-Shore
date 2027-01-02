"""A town that was built in the pocket of a very large coat, by people who thought it was a valley.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thatisourshoe"
SEED = 4597
NAME = "It Does Get Dark When He Sits Down"
DESCRIPTION = "It was warm and it was out of the wind, so they stayed. The street lamps are hung off the stitches, and there is a big brown button up there where the sun ought to be, and they get their water from a peppermint. Nobody had been to the end of it until last year, and there is a hole, and through the hole you can see an enormous shoe going up and down. Fly up out of the top of the pocket and look at who it is."
ORIGIN = {
    "maker": "people who thought that it was a valley",
    "today": "one coat, one pocket",
    "needs": "somebody to mend the hole",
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
    return R + 10


HY = 134                                                          # the bottom of the pocket
LONG, DEEP, HIGH = 430, 210, 330


def lean(y):
    return DEEP * (0.52 + 0.62 * smooth(0, HIGH, y))              # it gets wider at the top


def cloth(w):
    """two sides, and the bottom is where they meet"""
    for e in (-1, 1):
        for i in range(17):
            for j in range(7):
                x, y = -LONG + 27 + 50.4 * i, 26 + 47 * j
                if e > 0 and j == 6 and abs(x) > 330:
                    continue
                z = e * (lean(y) + 9 * math.sin(0.02 * x + 1.1 * j))
                q = abs(x) / LONG
                z *= math.sqrt(max(0.06, 1 - q ** 5))
                n = W.unit(S * e - UP * 0.25 + F * 0.5 * (x / LONG) ** 5)
                w.part = "cloth"
                hue = B if (i + j) % 2 else (W.BLUE if (i // 2 + j) % 4 else C)     # it is a check
                w.plate(G(x, HY + y, z), n, UP, (48, 10, 45), hue)
        w.part = "hem"
        for i in range(17):
            x = -LONG + 27 + 50.4 * i
            z = e * (lean(HIGH) + 12) * math.sqrt(max(0.06, 1 - (abs(x) / LONG) ** 5))
            w.plate(G(x, HY + HIGH + 26, z), S, F, (34, 19, 48), C if e < 0 else W.BLUE)
            w.part = "stitch"
            w.plate(G(x, HY + HIGH + 26, z - e * 14), S, F, (6, 6, 30), A)
            w.part = "hem"
    w.part = "floor"
    for i in range(17):
        for j in range(5):
            x, z = -LONG + 27 + 50.4 * i, (j - 2) * 45
            if math.hypot(x - 236, z * 1.3) < 74:                 # and there is a hole
                continue
            w.plate(G(x, HY + 4 * math.sin(i + 2 * j), z), UP, F, (43, 11, 48), B if (i + j) % 2 else W.BLUE)
    w.part = "thread"                                             # where it has gone
    for k in range(18):
        q = math.tau * k / 18
        o = F * math.cos(q) + S * math.sin(q) * 0.78
        p = G(236, HY - 6, 0) + o * 78
        for h in range(3):
            v = W.unit(-UP - o * 0.3 + np.cross(UP, o) * 0.5 * math.sin(2 * k + h))
            w.plate(p + v * 14, o, v, (5, 5, 27), C if k % 2 else A)
            p = p + v * 27


def town(w):
    n = 0
    for x in (-350, -272, -190, -108, -26, 58, 330):
        for e in (-1, 1):
            n += 1
            f = -S * e
            k = 0.86
            fl = 1 + n % 3
            c = G(x, HY + 8, e * 74)
            s = np.cross(UP, f)
            hue = (W.BLUE, C, A)[n % 3]
            w.part = "window"
            for h in range(fl):
                for g in (-1, 1):
                    w.plate(c + (f * 37 + s * g * 19 + UP * (28 + 46 * h)) * k, f, UP, (15 * k, 5, 22 * k), C if hue != C else A)
            w.part = "house"
            for h in range(fl):
                for g in (-1, 1):
                    w.plate(c + (f * g * 28 + UP * (24 + 46 * h)) * k, f, s, (44 * k, 9 * k, 80 * k), hue)
                    w.plate(c + (s * g * 38 + UP * (24 + 46 * h)) * k, s, f, (44 * k, 9 * k, 46 * k), hue)
            w.part = "roof"
            for g in (-1, 1):
                w.plate(c + (f * g * 22 + UP * (46 * fl + 16)) * k, W.unit(UP + f * g * 0.7), s, (54 * k, 9 * k, 92 * k), (C, A, B)[n % 3])
    w.part = "lamp"                                               # hung off the stitches
    for i in range(8):
        for e in (-1, 1):
            x = -370 + 105 * i
            y = 196 + 40 * (i % 2)
            z = e * (lean(y) - 20)
            for h in range(2):
                w.plate(G(x, HY + y + 40 - 25 * h, z - e * 14), F, UP, (5, 5, 24), A)
            hoop(w, G(x, HY + y - 6, z - e * 14), UP, F, 12, 6, 23, 6, (C,))
            hoop(w, G(x, HY + y + 9, z - e * 14), UP, F, 10, 6, 14, 5, (A,), tilt=1.6)
    w.part = "towner"
    for i, (x, z, q) in enumerate(((-310, 0, 0), (-230, 12, 3), (-150, -10, 0.3), (-66, 8, 3.2), (16, -8, 0), (92, 12, 0.2), (146, -52, 0.6), (146, 50, 5.6), (318, 0, 3.1), (300, -40, 2.7))):
        person(w, G(x, HY + 7, z), UP, F * math.cos(q) + S * math.sin(q), (A, C, B)[i % 3], (C, B, A)[i % 3], (0.4, 0.8 if i < 6 else 2.2), 0.62)


def lost(w):
    """the big things, that were there already"""
    c = G(-60, HY + 196, 0)
    w.part = "mint"                                               # they get their water from it
    v = W.unit(S * 0.25 + F * 0.2 + UP)
    c = G(-392, HY + 74, 0)
    v = W.unit(F + UP * 0.5)
    for h in (-1, 0, 1):
        hoop(w, c + v * 15 * h, v, S, 62 - 7 * abs(h), 14, 15, 11, (W.BLUE, C) if h == 0 else (W.BLUE,), tilt=0.6 * h)
    for r, m in ((21, 6), (43, 12)):
        for j in range(m):
            q = math.tau * j / m + r * 0.02
            o = S * math.cos(q) + np.cross(v, S) * math.sin(q)
            w.plate(c + v * 23 + o * r, v, W.unit(o + np.cross(v, o) * 0.5), (math.tau * r / m * 0.9, 7, 20), C if j % 2 else W.BLUE)
    w.part = "button"                                             # where the sun ought to be
    b = G(0, HY + HIGH + 36, -lean(HIGH) - 34)
    n = W.unit(S + UP * -0.2)
    for r, m, hue in ((26, 6, C), (54, 12, C), (84, 18, C)):
        for j in range(m):
            if r == 26 and j % 3 != 0:
                pass
            q = math.tau * j / m
            o = F * math.cos(q) + np.cross(n, F) * math.sin(q)
            w.plate(b + o * r + n * (7 if r == 84 else 0), n, o, (math.tau * r / m * 0.94, 15 if r == 84 else 10, 27), hue if r != 26 or j % 3 else W.BLUE)
    w.part = "coat"                                               # and it goes on up
    for i in range(9):
        for j in range(2):
            x, y = -240 + 60 * i, HIGH + 52 + 52 * j
            w.plate(G(x, HY + y, -lean(HIGH) - 58 - 16 * j), W.unit(S + UP * 0.3), UP, (57, 10, 50), B if (i + j) % 2 else (W.BLUE if (i // 2 + j) % 3 else C))
    w.part = "pencil"
    a, z = G(128, HY + 20, -70), G(240, HY + 285, -112)
    v = W.unit(z - a)
    for i in range(9):
        hoop(w, a + v * (17 + 31 * i), v, F, 19 if i < 8 else 11, 6, 30, 9, (A,) if i < 8 else (W.BLUE,), tilt=0 if i < 8 else 0.5)
    w.part = "ticket"                                             # for a bus
    for i in range(3):
        for j in range(4):
            w.plate(G(392 - 5 * j, HY + 40 + 44 * j, (i - 1) * 45), W.unit(F - UP * 0.12), UP, (43, 5, 42), W.BLUE if (i + j) % 3 else A)
    w.part = "fluff"
    for k, (x, y, zz) in enumerate(((-250, 250, 20), (60, 270, -10), (-90, 235, 30), (260, 240, 40))):
        for j in range(5):
            q = 1.3 * j
            hoop(w, G(x + 30 * math.cos(q), HY + y + 13 * math.sin(2 * j), zz + 24 * math.sin(q)), W.unit(UP + F * math.cos(j) * 0.7), F, 23 + 4 * (j % 3), 7, 13, 6, (W.BLUE, A), tilt=0.4 * (-1) ** j)


def shoes(w):
    """through the hole"""
    for t, z, up in ((0.5, -60, 0), (0.92, 150, 34)):
        p, d, f, s = at_(t, z, up)
        w.part = "shoe"
        for h in range(7):                                        # from the heel to the toe
            x = -108 + 36 * h
            r = (43, 46, 45, 43, 47, 46, 30)[h]
            hoop(w, p + f * x + d * (r * 0.95 + 13), W.unit(f), d, r, 11, 35, 12, (C, C, C, W.BLUE) if h == 6 else (C,), tilt=0 if h < 6 else 0.6, off=0.5 * (h % 2), flat=0.95)
        for h in range(3):
            hoop(w, p - f * 62 + d * (108 + 25 * h), d, f, 43 + 2 * h, 11, 24, 9, (C,) if h < 1 else (A, W.BLUE))
        w.part = "lace"
        for h in range(4):
            for e in (-1, 1):
                w.plate(p + f * (-4 + 25 * h) + d * (108 - 4 * h), d, W.unit(s * e + f * 0.5), (7, 6, 40), W.BLUE if e > 0 else A)
        w.part = "sole"
        for h in range(8):
            w.plate(p + f * (-116 + 34 * h) + d * 3, d, f, (72 if h < 7 else 46, 10, 32), B)

    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):                                          # it is only a pavement
        f = turned(d, UP + F * 0.3)
        s = np.cross(d, f)
        c = d * (R + 14)
        if k % 4 == 0:
            w.part = "leaf"
            for e in (-1, 1):
                for i in range(3):
                    w.plate(c + d * 14 + f * (i - 1) * 27 + s * e * 13, W.unit(d + s * e * 0.5), W.unit(f + s * e * (0.3 - 0.3 * i)), (26 - 5 * abs(i - 1), 5, 29), C if i % 2 else A)
        elif k % 4 == 1:
            w.part = "match"
            w.plate(c + d * 9, d, f, (10, 10, 96), W.BLUE)
            hoop(w, c + d * 11 + f * 56, f, d, 10, 6, 19, 6, (A,))
        elif k % 4 == 2:
            w.part = "pebble"
            for h in range(2):
                hoop(w, c + d * (10 + 19 * h), d, f, 30 - 11 * h, 8, 21, 9, (B, W.BLUE), tilt=0.3 + 0.7 * h)
        else:
            w.part = "grass"
            for i in range(5):
                a = math.tau * i / 5 + k
                v = W.unit(d + (f * math.cos(a) + s * math.sin(a)) * 0.3)
                w.plate(c + v * 42, W.unit(np.cross(v, f)), v, (9, 5, 78), A)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        return ("pavement", (B, C, W.BLUE, A, B)[(i // 3 + h // 3) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(3 * q)) < 0.14 else (B if int((lat + 2) * 5) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lost(w)
    town(w)
    cloth(w)
    shoes(w)
    core(w)
    air.fill(w, "button", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boot")
    land.first(w, "towner", "lamp", "button", "mint", "pencil", "ticket", "stitch", "thread", "fluff", "window", "house", "roof", "sole", "lace", "shoe", "hem", "cloth", "coat", "floor", "leaf", "match", "pebble", "grass", "pavement", "core", "core")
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
    "whole": look(F * 640 + S * 860 + UP * 1010, UP * 740, 104, UP),
    "street": look(G(-300, HY + 130, 10), G(200, HY + 90, 0), 104, UP),
    "hole": look(G(236, HY - 34, 20), at_(0.62, 20, 20)[0], 110, F),
    "up": look(G(-20, HY + 60, 20), G(20, HY + 430, -160), 110, F),
    "shoe": look(at_(1.35, -160, 90)[0], at_(0.6, 20, 80)[0], 104, at_(1.0)[1]),
    "far": look(-F * 820 + S * 480 + UP * 900, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Mindthepiano", "cytoplasm": ("Pockets", "even"), "sky": "Well"}
FLORA = [
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "PowderPuff", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pseudobiceros", "Charge", 4), ("Peafowl", "Mass", 4), ("Argusianus", "Time", 4), ("Pteridophora", "Space", 4), ("AntLion", "Space", 4))]
HIVES = []

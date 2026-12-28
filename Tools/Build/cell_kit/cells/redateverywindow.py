"""A village up a mountain where every balcony has red flowers on it, on the day that the judges come.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "redateverywindow"
SEED = 4413
NAME = "The Judges Come on Thursday"
DESCRIPTION = "Every window in the village has got a box, and every box is full of red flowers, all the way up to the roof. On Thursday three people are coming up from the valley with a book to say which house is best. Nobody is speaking to anybody. Last night somebody went round with a pair of scissors, but only to number eleven."
ORIGIN = {
    "maker": "somebody's grandmother, who started it",
    "today": "one window box",
    "needs": "somebody across the road, who got two",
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


def hill(th):
    return 236 * math.exp(-(th / 0.66) ** 2.6)


def rise(d):
    th = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 8 + hill(th) + (24 * math.sin(5 * (d @ F) + 1) * math.sin(4 * (d @ S)) if d @ UP < 0.3 else 0)


def where(th, q):
    """on the hill: a place, up, and the way down"""
    v = F * math.cos(q) + S * math.sin(q)
    d = UP * math.cos(th) + v * math.sin(th)
    u = W.unit(d + UP * 0.5)
    down = W.unit(v - u * (v @ u))
    return d * rise(d), u, down


def chalet(w, c, u, f, k, flowers=True, K=1.0):
    s = np.cross(u, f)
    P = lambda a, y, b: c + (f * a + u * y + s * b) * K
    floors = 3 + k % 2
    top = 38 * floors
    w.part = "flower"
    for h in range(floors):
        y = 38 * h
        if h == 0:
            for g in (-1, 1):
                for m in range(2):
                    if flowers:
                        w.plate(P(50, y + 15, 26 * g + 11 * (m - 0.5)), W.unit(f + u * 0.7), s, (13 * K, 11 * K, 10 * K), C)
            continue
        for m in range(7):
            if flowers:
                w.plate(P(65 + 2 * (m % 2), y + 18 + 3 * (m % 2), 14.5 * (m - 3)), W.unit(f + u * 0.8), s, (17 * K, 12 * K, 12.5 * K), C)
                if m % 2:
                    w.plate(P(68, y + 4, 14.5 * (m - 3)), W.unit(f), u, (9 * K, 5 * K, 13 * K), A)
            else:
                w.plate(P(63, y + 17, 14.5 * (m - 3)), f, u, (3 * K, 3 * K, 14 * K), A)      # oh dear
    w.part = "balcony"
    for h in range(1, floors):
        y = 38 * h
        w.plate(P(51, y, 0), u, s, (25 * K, 6 * K, 108 * K), B)
        w.plate(P(61, y + 9, 0), f, s, (13 * K, 4 * K, 108 * K), B)
    w.part = "shutter"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(P(43, 38 * h + 21, 25 * g), f, u, (15 * K, 4 * K, 21 * K), C if h == 0 and not flowers else W.BLUE)
            for m in (-1, 1):
                w.plate(P(43, 38 * h + 21, 25 * g + 12 * m), f, u, (7 * K, 5 * K, 22 * K), A)
    w.plate(P(43, 17, 0), f, u, (17 * K, 5 * K, 31 * K), A)
    w.part = "wall"
    for h in range(floors):
        hue = W.BLUE if h == 0 else B
        y = 38 * h + 19
        w.plate(P(38, y, 0), f, s, (35 * K, 7 * K, 90 * K), hue)
        w.plate(P(-38, y, 0), -f, s, (35 * K, 7 * K, 90 * K), hue)
        for g in (-1, 1):
            w.plate(P(0, y, 46 * g), s * g, f, (35 * K, 7 * K, 72 * K), hue)
    w.plate(P(38, top + 9, 0), f, s, (18 * K, 7 * K, 62 * K), B)
    w.plate(P(38, top + 25, 0), f, s, (13 * K, 7 * K, 30 * K), B)
    w.part = "roof"
    for g in (-1, 1):
        for i in range(3):
            for h in range(2):
                t = (h + 0.5) / 2
                w.plate(P(12 + 42 * (i - 1), top + 1 + 43 * t, 72 * g * (1 - t) + 2 * g), W.unit(s * g * 0.6 + u), f, (39 * K, 7 * K, 40 * K), (A, W.BLUE)[(i + h) % 4 == 3])
    for m in range(5):                                            # stones, so that it stays on
        w.plate(P(-24 + 19 * m, top + 31, 34 * (-1) ** m), W.unit(s * (-1) ** m * 0.6 + u), f, (10 * K, 8 * K, 10 * K), W.BLUE)
    w.part = "chimney"
    w.plate(P(-22, top + 48, 20), f, u, (14 * K, 14 * K, 34 * K), W.BLUE)


def village(w):
    n = 0
    for th, num, off in ((0.36, 5, 0.3), (0.64, 9, 0.0), (0.93, 13, 0.24)):
        for k in range(num):
            q = math.tau * k / num + off
            n += 1
            c, u, f = where(th, q)
            chalet(w, c - u * 9, u, f, n, n != 11, (0.86, 0.96, 1.05)[(0.36, 0.64, 0.93).index(th)])
            if n % 3 == 0:                                        # they are not speaking
                person(w, c + (f * 94 + np.cross(u, f) * 34) * 0.95, u, (np.cross(u, f)), (C, A)[n % 2], W.BLUE, (0.9, 0.9), 0.72)
            if n == 11:
                s = np.cross(u, f)
                person(w, c + f * 104, u, -f, B, C, (2.6, 2.6), 0.9)
                p, u2, f2 = where(th + 0.13, q + 0.30)            # and she is not looking at all
                person(w, p, u2, np.cross(u2, f2), A, C, (1.5, 0.4), 0.9)
                w.part = "scissors"
                o = p + u2 * 48 + np.cross(u2, f2) * 34
                for g in (-1, 1):
                    e = W.unit(np.cross(u2, f2) + u2 * 0.4 * g)
                    stick(w, o - e * 15, o + e * 25, 5, 4, W.BLUE)
                    hoop(w, o - e * 22, f2, u2, 7, 6, 4, 3, (C,))


def church(w):
    c = UP * (R + 8 + hill(0))
    w.part = "church"
    for h in range(4):
        for v in (F, -F, S, -S):
            w.plate(c + UP * (22 + 43 * h) + v * 29, v, UP, (60, 8, 41), W.BLUE)
    for v in (F, -F, S, -S):
        w.part = "dial"
        hoop(w, c + UP * 150 + v * 35, v, UP, 15, 8, 5, 4, (C,))
        stick(w, c + UP * 150 + v * 36, c + UP * 162 + v * 36, 4, 3, C)
        w.part = "church"
    w.part = "spire"
    for h in range(4):
        hoop(w, c + UP * (190 + 35 * h), UP, F, 38 - 9.5 * h, 8, 34, 7, (A,) if h % 2 else (B,), tilt=0.27)
    stick(w, c + UP * 322, c + UP * 352, 6, 6, C)
    w.part = "swallow"
    for k in range(13):
        q = 2.4 * k
        v = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, v)
        o = c + UP * (170 + 13 * k) + v * (92 + 6 * k)
        for g in (-1, 1):
            w.plate(o + v * 8 * g, W.unit(UP + v * 0.5 * g), W.unit(v * g - t * 0.5), (6, 3, 18), B)


def road(w):
    w.part = "road"
    n = 46
    for k in range(n):                                            # it goes round and round, and up
        t = k / n
        c, u, f = where(1.12 - 0.36 * t - 0.0 * t, math.tau * 0.2 + 5.2 * t)
        if k % 2:
            continue
        s = np.cross(u, f)
        w.plate(c + u * 5, u, s, (30, 5, 40), C)
    for m in range(3):                                            # here they are
        c, u, f = where(1.10, math.tau * 0.2 + 0.11 * m)
        s = np.cross(u, f)
        person(w, c + u * 6, u, s, B, (A, C, W.BLUE)[m], ((0.4, 1.5), (1.5, 1.5), (0.4, 0.4))[m], 1.0)
        if m == 1:
            w.part = "book"
            for g in (-1, 1):
                w.plate(c + u * 62 + s * 34 + f * 10 * g, W.unit(u - s * 0.4 + f * -0.3 * g), s, (18, 3, 25), W.BLUE)
    w.part = "cow"
    for k in range(8):
        c, u, f = where(1.36, 0.5 + 0.76 * k)
        s = np.cross(u, f) * (-1) ** k
        w.plate(c + u * 34, u, s, (24, 26, 56), C if k % 2 else B)
        w.plate(c + u * 47 + s * 37, s, u, (16, 22, 18), W.BLUE)
        for a in (-20, 20):
            for g in (-1, 1):
                w.plate(c + u * 11 + s * a + f * 8 * g, s, u, (7, 7, 20), W.BLUE)


def alp(w):
    def clear(d, x, z):
        return d @ UP > 0.14

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 5 == 0:                                            # and these are the neighbours
            w.part = "peak"
            for h in range(4):
                hoop(w, c + d * (24 + 48 * h), d, f, 74 - 17 * h, 9, 52, 9, (W.BLUE,) if h > 1 else (B, B, W.BLUE), tilt=0.36, off=0.5 * (h % 2))
            return
        w.part = "fir"
        for h in range(3):
            hoop(w, c + d * (38 + 27 * h), d, f, 27 - 7 * h, 8, 30, 6, (A,), tilt=0.42, off=0.5 * (h % 2))
        stick(w, c, c + d * 24, 9, 9, B)
    spread(w, 132, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.14:
            return ("land", A if (i + h) % 6 else W.BLUE, (i + h) % 4 == 0 and d @ UP < 0.4, 0)
        return ("land", C if d @ S < 0.2 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    church(w)
    village(w)
    road(w)
    alp(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    church(w)
    village(w)
    road(w)
    alp(w)
    core(w)
    air.fill(w, "pot", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "hat", "arm", "man", "scissors", "book", "flower", "balcony", "shutter", "wall", "roof", "chimney", "dial", "spire", "church", "swallow", "cow", "road", "fir", "peak", "land", "core", "core")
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
    "whole": look(F * 860 + S * 660 + UP * 760, UP * 480, 104, UP),
    "lane": look(where(0.80, 0.30)[0] + UP * 150, where(0.62, 1.05)[0] + UP * 70, 104, UP),
    "front": look(where(1.16, 0.75)[0] + where(1.16, 0.75)[1] * 190, where(0.72, 0.62)[0] + UP * 70, 104, UP),
    "church": look(UP * (R + 430) + F * 250 - S * 90, UP * (R + 330), 104, UP),
    "over": look(UP * (R + 620) + S * 160 - F * 60, UP * (R + 180) - S * 60, 104, -S),
    "far": look(-F * 860 - S * 760 + UP * 560, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Youmissedthecorner", "cytoplasm": ("Highpasture", "streams"), "sky": "Countingonit"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Time", 4), ("Gallus", "Space", 4), ("Fox", "Time", 2), ("Hedgehog", "Mass", 2), ("Stegosaur", "Charge", 2))]
HIVES = []

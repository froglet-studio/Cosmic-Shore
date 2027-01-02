"""The sun with stage fright, behind the curtain
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sunstagefright"
SEED = 4888
NAME = "They Are All Out There"
DESCRIPTION = "The sun is behind the curtain in its costume. It has had a look through the gap and they are all out there. Somebody is holding a bucket. It is on in two minutes."
ORIGIN = {
    "maker": "the sun, in its costume",
    "today": "a curtain, with a gap",
    "needs": "two minutes",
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



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def rise(d):
    return R + 12


def rest(w):
    for i in range(15):                                           # a stage, and F is the audience
        for j in range(12):
            x, y = 50 * (i - 8), 52 * (j - 5.5)
            w.part = "stage"
            w.plate(P(x, y, 34), UP, F, (51, 15, 49), B if j % 3 else W.BLUE)
    n = 40                                                        # the curtain, and it has a gap
    for i in range(n):
        y = 16.4 * (i - (n - 1) / 2)
        if abs(y) < 14:
            continue
        for h in range(10):
            z = 64 + 47 * h
            open_ = 30 * math.exp(-((z - 250) / 70) ** 2) * (1 if y > 0 else -1) * math.exp(-abs(y) / 60)
            fold = 21 * math.sin(1.57 * i)
            sl = 1.57 * math.cos(1.57 * i) * 21 / 16.4
            nn = W.unit(F - S * sl * 0.8)
            w.part = "curtain"
            w.plate(P(130 + fold, y + open_, z), nn, UP, (25, 8, 46), W.BLUE if h == 0 else C)
    for j in range(13):                                           # and a pelmet
        y = 54 * (j - 6)
        for h in range(3 if j % 2 else 2):
            w.part = "pelmet"
            w.plate(P(168, y, 548 - 38 * h), F, UP, (52, 11, 37), A if h != 1 else W.BLUE)
    for e in (-1, 1):                                             # an arch, with all of the trimmings
        for h in range(12):
            w.part = "arch"
            w.plate(P(172, 372 * e, 30 + 48 * h), F, UP, (62, 52, 46), B if h % 4 else W.BLUE)
            if h % 2:
                hoop(w, P(204, 372 * e, 30 + 48 * h), F, UP, 18, 6, 9, 9, (A,), tilt=0)
    for j in range(15):
        w.part = "arch"
        w.plate(P(172, 50 * (j - 7), 604 - 0.9 * abs(j - 7) ** 1.6), F, S, (58, 52, 49), B if j % 4 else W.BLUE)
    k = P(-70, 0, 236)                                            # it has had a look, and they are all out there
    orb(w, k, UP, F, 132, ((C, C, C, W.BLUE), (C, C, C)), "sun", 11, 40)
    for i in range(18):
        a = math.tau * i / 18
        v = UP * math.cos(a) + S * math.sin(a)
        for m in range(3 if i % 2 else 2):
            droop = 0.28 * m
            w.part = "ray"
            u1 = W.unit(v - UP * droop)
            w.plate(k + v * 158 + u1 * 40 * m - F * 16, F, u1, (31 - 9 * m, 13, 39), C if i % 2 else B)
    for e in (-1, 1):
        w.part = "face"
        w.plate(k + W.unit(F + S * 0.32 * e + UP * 0.2) * 144, F, UP, (31, 13, 42), W.BLUE)
        w.plate(k + W.unit(F + S * 0.32 * e + UP * 0.2) * 154, F, UP, (13, 9, 17), B)
        w.plate(k + W.unit(F + S * 0.34 * e + UP * 0.58) * 145, W.unit(F + UP * 0.5), W.unit(S * e - UP * 0.5), (10, 11, 37), B)
        for m in range(3):
            w.plate(k + W.unit(F + S * 0.09 * (2 * m + 1) * e - UP * (0.42 + 0.05 * (m % 2))) * 145, F, W.unit(S * e + UP * (0.6 if m % 2 else -0.6)), (9, 11, 25), B)
        for m in range(3):                                        # it is in tights
            w.part = "tights"
            w.plate(k - UP * (163 + 11 * m) + S * 44 * e, F, UP, (30, 30, 10), A if m % 2 else W.BLUE)
        w.plate(P(-46, 44 * e, 48), UP, F, (38, 15, 74), B)
        tube(w, [k + S * 128 * e - UP * 20, k + S * 186 * e - UP * 74 + F * 40, k + S * 66 * e - UP * 112 + F * 146], 14, (C, W.BLUE), "tights", 18)
    for i in range(22):                                           # and a ruff
        a = math.tau * i / 22
        v = F * math.cos(a) + S * math.sin(a)
        w.part = "ruff"
        w.plate(k - UP * 118 + v * 98 + UP * 7 * (-1) ** i, W.unit(UP + np.cross(UP, v) * 0.7 * (-1) ** i), v, (26, 6, 54), W.BLUE)
    p = P(-60, -236, 30)                                          # somebody is holding a bucket
    w.part = "crew"
    person(w, p + UP * 12, UP, W.unit(S + F * 0.2), B, A, (1.7, 1.7), 2.0)
    for h in range(3):
        w.part = "bucket"
        hoop(w, P(-46, -152, 136 + 21 * h), UP, F, 27 + 4 * h, 9, 20, 8, (A, W.BLUE) if h == 1 else (A,), tilt=-0.2, off=h % 2)
    w.part = "crew"
    person(w, P(-150, 236, 42), UP, W.unit(-S + F * 0.6), A, B, (2.9, 0.4), 1.9)     # two minutes
    for i, y in ((0, -300), (1, -250), (2, 250), (3, 300)):       # the moon is on after, and it is being very nice about it
        for h in range(8):
            w.part = "wing"
            w.plate(P(-90 - 70 * (i % 2), y, 66 + 48 * h), F, UP, (94, 9, 46), (A, B)[i % 2] if h % 3 else W.BLUE)
    m0 = P(-250, 96, 190)
    for h in range(9):
        a = 0.36 * (h - 4)
        for j in range(2):
            w.part = "moon"
            r = 88
            c = m0 + UP * math.sin(a) * r + S * math.cos(a) * r
            w.plate(c + F * 15 * (j * 2 - 1), W.unit(UP * math.sin(a) + S * math.cos(a)), W.unit(UP * math.cos(a) - S * math.sin(a)), (29, 46 - 4 * abs(h - 4), 31), W.BLUE)
    for i in range(13):                                           # ropes
        for h in range(3):
            w.part = "ropes"
            w.plate(P(-200 - 40 * (i % 3), 47 * (i - 6), 420 + 44 * h), F, UP, (6, 6, 42), B if i % 2 else W.BLUE)
    for r in range(9):                                            # and they are all out there
        t = 0.66 + 0.115 * r
        for i in range(9 - (r % 2)):
            y = 74 * (i - (8 - r % 2) / 2)
            c, d, f1, s1 = at_(t, y, 0)
            g = turned(d, -f1)
            q = d * (R + 14)
            hue = (A, B, W.BLUE)[(i + 2 * r) % 3]
            w.part = "seat"
            w.plate(q + d * 26, d, g, (54, 13, 40), C)
            w.plate(q + d * 48 - g * 22, g, d, (54, 11, 54), C)
            w.part = "crowd"
            w.plate(q + d * 58, g, d, (33, 19, 40), hue)
            w.plate(q + d * 92, g, d, (23, 23, 24), W.BLUE if hue != W.BLUE else C)
            if (i + r) % 4 == 0:
                w.plate(q + d * 110, d, g, (36, 7, 36), (B, A)[r % 2])
    for e in (-1, 1):                                             # boxes, up at the sides
        for i in range(3):
            t = 0.74 + 0.27 * i
            c, d, f1, s1 = at_(t, 372 * e, 0)
            g = turned(d, -s1 * e - f1 * 0.4)
            q1 = np.cross(d, g)
            for h in range(7):
                for a in (-1, 1):
                    w.part = "arch"
                    w.plate(d * (R + 34 + 45 * h) + q1 * 58 * a, g, d, (19, 24, 43), B)
            for fl in range(2):
                for a in (-1, 0, 1):
                    w.part = "box"
                    w.plate(d * (R + 126 + 138 * fl) + q1 * 40 * a + g * 34, g, d, (39, 11, 42), C if a else A)
                    w.plate(d * (R + 104 + 138 * fl) + q1 * 40 * a, d, g, (39, 10, 66), W.BLUE)
                w.part = "crowd"
                w.plate(d * (R + 162 + 138 * fl) + q1 * 14, g, d, (30, 18, 42), (A, W.BLUE)[fl])
                w.plate(d * (R + 197 + 138 * fl) + q1 * 14, g, d, (22, 22, 24), (W.BLUE, C)[fl])

    def clear(d, x, z):
        return d @ UP > 0.44 or d @ F > 0.5 and d @ UP > -0.3 or abs(d @ S) < 0.14

    def put(k, d, x, z):                                          # everybody else gets up when it does
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 3 // 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 118, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (C if d @ F > 0.5 and d @ UP > -0.3 and abs(d @ S) < 0.1 else (A if (h // 3) % 2 else B)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 6) % 2 else A) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "flower", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "face", "ruff", "bucket", "crew", "tights", "ray", "sun", "moon", "ropes", "pelmet", "curtain", "wing", "arch", "box", "crowd", "seat", "stage", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(840, -120, 330), P(120, 0, 230), 110, UP),
    "behind": look(P(-340, -90, 330), P(60, 20, 230), 112, UP),
    "face": look(P(77, -143, 351), P(-60, 0, 240), 108, UP),
    "gap": look(P(300, 0, 260), P(0, 0, 246), 104, UP),
    "house": look(P(250, 0, 420), at_(0.92, 0, 60)[0], 112, UP),
    "bucket": look(P(60, -300, 200), P(-60, -110, 160), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Dryingweather", "cytoplasm": ("Parade", "clumps"), "sky": "Edge"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Giraffe", "Space", 2), ("Warthog", "Time", 4), ("Sidewinder", "Time", 3), ("Geococcyx", "Mass", 4), ("AntLion", "Charge", 4))]
HIVES = []

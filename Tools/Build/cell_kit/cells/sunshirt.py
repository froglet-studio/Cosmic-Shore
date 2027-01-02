"""A sun that has gone behind a cloud to change its shirt
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sunshirt"
SEED = 4930
NAME = "You Can Come Out Now"
DESCRIPTION = "The sun has gone behind a cloud to change its shirt. Everybody on the beach has turned round and is not looking. You can come out now, says the beach."
ORIGIN = {
    "maker": "a sun, with something down its front",
    "today": "a cloud, to stand behind",
    "needs": "a clean one, off the line",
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
    sc = P(-120, 0, 372)                                          # it had soup
    orb(w, sc, UP, F, 138, ((C, C, C, W.BLUE), (C,)), "sun", 10, 40)
    for i in range(18):
        a = math.tau * i / 18
        o = S * math.cos(a) + UP * math.sin(a)
        if math.sin(a) < -0.55:
            continue
        for m in range(2):
            w.part = "ray"
            w.plate(sc - F * 24 + o * (172 + 30 * m), F, o, (24 - 9 * m, 13, 29), C)
    for e in (-1, 1):                                             # it is looking to see if anybody is looking
        w.part = "face"
        w.plate(sc + W.unit(F + S * (0.30 * e + 0.08) + UP * 0.34) * 152, F, UP, (32, 13, 30), W.BLUE)
        w.plate(sc + W.unit(F + S * (0.30 * e + 0.17) + UP * 0.32) * 161, F, UP, (14, 11, 17), B)
        w.plate(sc + W.unit(F + S * (0.32 * e + 0.08) + UP * 0.62) * 152, F, W.unit(S * e + UP * 0.35), (9, 13, 42), B)
    w.part = "face"
    w.plate(sc + W.unit(F + S * 0.08 + UP * 0.02) * 152, F, S, (11, 13, 30), B)
    for e in (-1, 1):                                             # one arm is in
        q = [sc + S * 128 * e - UP * 20, sc + S * 212 * e + UP * (62 if e > 0 else -30) + F * 20, sc + S * (232 if e > 0 else 262) * e + UP * (160 if e > 0 else 60) + F * 40]
        tube(w, q, 19, (C, W.BLUE), "sun", 26)
    top = sc + S * 236 + UP * 176 + F * 40                        # and this is the clean one
    for i in range(6):
        for h in range(6):
            y = 34 * (i - 2.5)
            if h == 0 and i in (2, 3):
                continue
            w.part = "shirt"
            v = W.unit(-UP + S * 0.25 + F * 0.2)
            x = W.unit(np.cross(F, v))
            c = top + v * (33 * h - 14) + x * y + F * 14 * math.sin(1.1 * h + 0.8 * i)
            w.plate(c, W.unit(F - v * 0.3 * math.cos(1.1 * h + 0.8 * i)), v, (33, 9, 33), A if h % 2 else W.BLUE)
            if h < 2 and i in (0, 5):
                for m in range(3):
                    g = x * (1 if i else -1)
                    w.plate(c + g * 33 * (m + 1) + v * 12 * (m + 1), F, W.unit(g + v * 0.4), (32, 9, 33), A if m % 2 else W.BLUE)
    for m in range(4):
        w.part = "button"
        v = W.unit(-UP + S * 0.25 + F * 0.2)
        w.plate(top + v * (33 * m + 22) + F * 28, F, v, (10, 9, 10), C)
    for i, (y, z, r, x) in enumerate(((0, 214, 84, 44), (-100, 226, 78, 36), (102, 220, 80, 36), (-196, 202, 66, 24), (196, 204, 66, 24), (-50, 150, 66, 60), (56, 148, 66, 60), (-278, 184, 50, 10), (276, 186, 50, 10), (-146, 150, 56, 44), (150, 152, 56, 44))):
        orb(w, P(x, y, z), UP, F, r, ((W.BLUE,), (W.BLUE, W.BLUE, B)), "cloud", 0, 34)
    for i in range(4):                                            # the old one is over the end of it
        for h in range(5):
            w.part = "shirt"
            a = 0.62 * (h - 1.4)
            n = W.unit(UP * math.cos(a) + F * math.sin(a))
            w.plate(P(28, -196, 208) + n * 82 + S * 33 * (i - 1.5), n, S, (33, 9, 45), (B if h != 3 else C) if (i + h) % 4 else W.BLUE)
    n = 0
    for i in range(7):                                            # nobody is looking, they are all looking at the sea
        for j in range(9):
            t = 0.36 + 0.125 * i
            y = 62 * (j - 4) + 24 * (i % 2)
            p, d, f, s = at_(t, y, 12)
            if (i * 5 + j * 3) % 4 == 0:
                w.part = "chair"
                w.plate(p + d * 24 + f * 4, W.unit(d - f * 0.3), f, (32, 8, 42), (A, B)[(i + j) % 2])
                w.plate(p + d * 46 - f * 26, W.unit(f + d * 0.5), W.unit(d - f * 0.5), (32, 8, 40), (A, B)[(i + j) % 2])
            if (i * 2 + j) % 7 == 3:
                for m in range(3):
                    w.part = "parasol"
                    w.plate(p + s * 26 + d * (20 + 36 * m), f, d, (7, 7, 35), W.BLUE)
                for h in range(2):
                    w.part = "parasol"
                    hoop(w, p + s * 26 + d * (122 + 14 * h), d, f, 44 - 27 * h, 8 - 3 * h, 30, 8, (B, W.BLUE), tilt=1.15)
            if (i + j) % 2 == 0:
                w.part = "folk"
                person(w, p - f * 6, d, turned(d, f + s * 0.12 * math.sin(3 * i + j)), (A, B, W.BLUE, B)[n % 4], (C, W.BLUE, A)[n % 3], ((0.4, 0.4), (2.4, 2.4), (0.7, 0.7))[n % 3], 1.05)
                n += 1
    for i in range(15):                                           # the sea has got its back turned too
        for j in range(17):
            t = 1.36 + 0.092 * i
            y = 40 * (j - 8) * math.sqrt(max(0.1, 1 - (0.055 * (i - 7)) ** 2))
            if abs(y) > 380:
                continue
            d = W.unit(at_(t, 0, 0)[1] + S * y / R)
            f = turned(d, at_(t, 0, 0)[2])
            z = 24 + 30 * max(0, math.sin(1.35 * i + 0.3 * math.sin(j)))
            w.part = "sea"
            w.plate(d * (R + z), W.unit(d - f * 0.5 * math.cos(1.35 * i)), f, (39, 11, 42), A if (i + j) % 6 else W.BLUE)
    for i in range(5):                                            # and the crab
        p, d, f, s = at_(1.24, 74 * (i - 2) + 12, 14)
        w.part = "crab"
        hoop(w, p + d * 12, d, f, 14, 6, 17, 9, (C,), tilt=1.0)
        for e in (-1, 1):
            w.plate(p + s * 21 * e + f * 13 + d * 14, d, W.unit(f - s * e * 0.7), (9, 9, 21), C)
            w.plate(p + s * 7 * e + f * 15 + d * 26, f, s, (12, 7, 12), C)
            for m in range(2):
                w.plate(p + s * 24 * e - f * (4 + 11 * m) + d * 5, d, s, (6, 7, 19), C)
    for m in range(17):                                           # the line that it came off
        y = 44 * (m - 8)
        d = W.unit(UP * 0.62 - F * 0.78 + S * y / R)
        f = turned(d, S)
        zz = 176 - 26 * math.sin(math.pi * m / 16)
        w.part = "line"
        w.plate(d * (R + zz), d, f, (6, 6, 44), W.BLUE)
        if m in (0, 8, 16):
            for h in range(5):
                w.part = "line"
                w.plate(d * (R + 26 + 34 * h), f, d, (12, 12, 33), C if h % 2 else W.BLUE)
        elif m % 4 != 1:                                          # it has got one for every day, and a spare
            s = np.cross(d, f)
            for h in range(3):
                for e in (-1, 1):
                    w.part = "shirt"
                    w.plate(d * (R + zz - 24 - 31 * h) + f * 15 * e + s * 5 * math.sin(m + h), s, d, (30, 7, 30), ((A, W.BLUE), (B, W.BLUE), (C, B))[m % 3][h % 2])
                    if h == 0:
                        w.plate(d * (R + zz - 32) + f * 41 * e, s, W.unit(f * e - d * 0.4), (22, 7, 24), (A, B, C)[m % 3])

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        return d1 @ UP > 0.62 or 0.2 < t < 2.75 and abs(float(d1 @ S)) < 0.86 or d1 @ W.unit(UP * 0.62 - F * 0.78) > 0.72 and abs(math.atan2(-float(d1 @ F), float(d1 @ UP)) - 0.9) < 0.2

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 110, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if d1 @ F > -0.1 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "cloud", "washing", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="button")
    land.first(w, "face", "button", "crab", "folk", "shirt", "cloud", "sun", "ray", "chair", "parasol", "line", "sea", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(640, -480, 420), P(0, 0, 170), 108, UP),
    "behind": look(P(-420, 330, 400), P(-60, 30, 300), 106, UP),
    "sun": look(P(330, 60, 380), P(-80, 30, 350), 106, UP),
    "beach": look(at_(0.30, 40, 330)[0], at_(1.2, 0, 0)[0], 112, at_(0.7)[1]),
    "backs": look(at_(1.35, 90, 170)[0], at_(0.5, 0, 90)[0], 110, at_(1.0)[1]),
    "washing": look(P(-640, -230, 330), P(-420, 40, 20), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Dryingweather", "cytoplasm": ("Seafront", "even"), "sky": "Horizon"}
FLORA = [
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Stapelia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lycosa", "Space", 4), ("Armadillo", "Time", 4), ("Fregata", "Charge", 4), ("Phrynosoma", "Mass", 4), ("Watusi", "Mass", 2))]
HIVES = []

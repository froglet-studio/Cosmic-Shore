"""a harbour town where the fog is being unravelled from one end into balls of wool
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fogjumper"
SEED = 4806
NAME = "Somebody Has Found the End of It"
DESCRIPTION = "The fog is only knitted. Somebody has found the end of it. They are pulling, all down the harbour, and it is coming off the town in one long bit, and they wind it round the chairs. There is a church in there after all. The harbour master wants it back by November. It will make eleven thousand hats."
ORIGIN = {
    "maker": "whoever knitted the fog",
    "today": "a harbour, and one loose end",
    "needs": "it back by November",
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



def rise(d):
    return R + 12


TE = 0.02                                                         # how far they have got


def high(t, y):
    return 205 + 30 * math.sin(3.1 * t + 0.4) * math.cos(y / 170) + 22 * math.sin(y / 90 + 2 * t) - 150 * smooth(330, 470, abs(y)) - 120 * smooth(-1.55, -1.95, t)


def fog(w):
    """it is only knitted"""
    rows, cols = 38, 24
    for i in range(rows):
        t = TE - 1.92 * (i + 0.5) / rows
        for j in range(cols):
            y = 452 * (2 * (j + 0.5) / cols - 1)
            if i == 0 and j > 14:                                 # this row has gone already
                continue
            z = high(t, y)
            p, d, f, s = at_(t, y, z)
            a = at_(t + 0.01, y, high(t + 0.01, y))[0] - at_(t - 0.01, y, high(t - 0.01, y))[0]
            b = at_(t, y + 5, high(t, y + 5))[0] - at_(t, y - 5, high(t, y - 5))[0]
            o = W.unit(np.cross(a, b))
            a, b = W.unit(a), W.unit(b - a * 0)
            k = (R + 12 + z) / R
            band = (i // 3) % 4
            hue = (A, W.BLUE, A, B)[band]
            for m in (-1, 1):                                     # a stitch is a V
                v = W.unit(a + b * 0.50 * m)
                w.part = "stitch"
                w.plate(p + b * 9.4 * k * m, W.unit(o - v * (o @ v)), v, (15 * k, 13, 34 * k), hue)
    for j in range(15):                                           # loops along the edge
        y = 452 * (2 * (j + 0.5) / cols - 1)
        p, d, f, s = at_(TE + 0.035, y, high(TE, y))
        w.part = "loop"
        hoop(w, p, d, f, 18, 6, 11, 9, (C, W.BLUE), tilt=0)


def strand(w, pts, part="wool", hue=C):
    for a, b in zip(pts, pts[1:]):
        L = float(np.linalg.norm(b - a))
        if L < 1:
            continue
        v = W.unit(b - a)
        n = max(1, round(L / 38))
        o = W.unit(np.cross(v, S) if abs(v @ S) < 0.9 else np.cross(v, F))
        for i in range(n):
            w.part = part
            w.plate(a + v * L * (i + 0.5) / n, o, v, (13, 13, L / n * 0.98), hue)


def pulling(w):
    y0 = 452 * (2 * 14.6 / 24 - 1)
    pts = [at_(TE + 0.02, y0, high(TE, y0) - 6)[0]]
    n = 16
    for k in range(1, n + 1):                                     # all down the harbour
        q = k / n
        t = TE + 1.35 * q
        y = y0 * (1 - q) + 54 * math.sin(7 * q)
        z = 78 + (high(TE, y0) - 88) * (1 - smooth(0, 0.42, q)) + 5 * math.sin(9 * q)
        pts.append(at_(t, y, z)[0])
    strand(w, pts)
    for k in range(6, n):
        p = (pts[k] + pts[k + 1]) / 2
        d = W.unit(p)
        g = W.unit(turned(d, pts[k] - pts[k + 1]))
        s = np.cross(d, g)
        e = 1 if k % 2 else -1
        w.part = "folk"
        person(w, d * rise(d) + s * 32 * e - g * 8, W.unit(d - g * 0.28), g, (B, A, W.BLUE)[k % 3], (W.BLUE, B, A)[k % 3], (1.6, 1.6), 1.15)
    last = pts[-1]
    for k, (t, y, r, hue) in enumerate(((1.62, 40, 88, C), (1.50, -196, 66, A), (1.98, -120, 74, B), (2.02, 130, 58, C), (1.30, 236, 54, B))):    # round the chairs, and into balls
        c, d, f, s = at_(t, y, r + 2)
        u = W.unit(d * math.cos(k) + s * math.sin(k) + f * 0.4)
        orb(w, c, u, W.unit(np.cross(u, f)), r, ((hue,), (hue, hue, W.BLUE)), "ball", 0, 27)
        if k == 0:
            strand(w, (last, c - f * (r + 14) * 0.7 + d * r * 0.8))
    for k in range(5):
        c, d, f, s = at_(1.16 + 0.17 * k, -92 - 18 * (k % 2), 0)
        w.part = "chair"
        w.plate(c + d * 40, d, f, (46, 9, 46), B)
        for e in (-1, 1):
            w.plate(c + d * 66 + f * 21 * e, f, d, (46, 8, 50), B if e > 0 else W.BLUE)
            w.plate(c + d * 18 + s * 19 * e, s, d, (40, 6, 34), W.BLUE)
        for h in range(3):
            w.part = "wool"
            w.plate(c + d * (62 + 14 * h) + f * 31, f, s, (12, 9, 54), C)
            w.plate(c + d * (62 + 14 * h) - f * 31, f, s, (12, 9, 54), C)


def town(w):
    c, d, f, s = at_(-0.34, 118, 0)                               # there is a church in there after all
    for h in range(6):
        for e in (-1, 1):
            w.part = "church"
            w.plate(c + f * 36 * e + d * (24 + 46 * h), f, d, (58, 13, 44), C if h % 2 else W.BLUE)
            w.plate(c + s * 36 * e + d * (24 + 46 * h), s, d, (58, 13, 44), C)
    for h in range(5):
        w.part = "church"
        hoop(w, c + d * (302 + 38 * h), d, f, 45 - 8.5 * h, max(5, 8 - h), 40, 12, (B, B, W.BLUE), tilt=0.22)
    for i in range(8):
        for e in (-1, 1):
            c, d, f, s = at_(-1.72 + 0.205 * i, (72 if e < 0 else 66) * e + (92 * e if i == 6 and e > 0 else 0), 0)
            if i == 6 and e > 0:
                continue
            w.part = "lamp"
            for h in range(3):
                w.plate(c + d * (20 + 38 * h), f, d, (8, 8, 36), W.BLUE)
            hoop(w, c + d * 130, d, f, 15, 6, 24, 9, (C, W.BLUE), tilt=0.2)
        c, d, f, s = at_(-1.62 + 0.205 * i, 14 * math.sin(5 * i), 0)
        w.part = "folk"
        person(w, c, d, W.unit(f + s * 0.5 * math.sin(3 * i)), (C, W.BLUE, B)[i % 3], (B, C, C)[i % 3], (1.5, 0.5) if i % 2 else (2.6, 0.5), 1.05)
        for e in (-1, 1):
            for m in range(2):
                y = (150 + 118 * m) * e
                if abs(i - 6) < 1.5 and e > 0 and m == 0:
                    continue
                c, d, f, s = at_(-1.70 + 0.205 * i + 0.05 * m, y, 0)
                hs(w, c + d * 3, d, -s * e, (C, B, W.BLUE)[(i + m) % 3], (B, C, C)[(i + m) % 3], 1 + (i + m) % 2, 0.92, A)


def rest(w):
    fog(w)
    town(w)
    pulling(w)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return t < 0.10 and abs(y) < 460 and t > -2.0 or abs(y) < 190 and -0.1 < t < 2.2 or 1.2 < t < 2.1 and abs(y) < 300

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4)
        c = d * rise(d)
        s = np.cross(d, f)
        t = math.atan2(d @ F, d @ UP)
        hue = (B, C, W.BLUE)[k % 3]
        for i in range(4):
            q = (i - 1.5) / 1.5
            wide = 46 * (1 - 0.55 * max(0, q) ** 2)
            for e in (-1, 1):
                w.part = "boat"
                w.plate(c + f * 34 * (i - 1.5) + s * wide * 0.52 * e + d * 18, W.unit(s * e - d * 0.4 + f * 0.4 * max(0, q)), f, (34, 10, 33), hue)
        for h in range(3):
            w.part = "mast"
            w.plate(c + d * (50 + 40 * h), f, d, (9, 9, 38), W.BLUE)
        w.plate(c + d * 92 - f * 22, s, W.unit(f - d * 0.3), (34, 7, 50), C if hue != C else B)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if t < 0.05 and t > -2.0 and abs(y) < 470:
            return ("land", B if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        if abs(y) < 175 and -0.1 < t < 2.25 or 1.15 < t < 2.2 and abs(y) < 300:
            return ("land", C if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("sea", (A if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 4) % 2 else W.BLUE) if q < math.pi else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "loop", "wool", "folk", "lamp", "chair", "ball", "church", "stitch", "window", "door", "mast", "boat", "house", "roof", "sea", "land", "core", "core")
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
    "whole": look(F * 760 + UP * 960 + S * 420, UP * 560, 106, UP),
    "end": look(at_(0.72, -90, 230)[0], at_(-0.1, 60, 190)[0], 108, at_(0.3)[1]),
    "under": look(at_(-0.40, 48, 127)[0], at_(-1.1, 0, 120)[0], 112, at_(-0.6)[1]),
    "pulling": look(at_(1.02, -120, 170)[0], at_(0.45, 30, 100)[0], 106, at_(0.7)[1]),
    "wool": look(at_(1.18, 60, 260)[0], at_(1.72, -30, 60)[0], 108, at_(1.4)[1]),
    "top": look(at_(0.24, 300, 560)[0], at_(-0.5, 0, 200)[0], 106, at_(0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Onelegtogo", "cytoplasm": ("Seafront", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cotylorhiza", "Space", 4), ("Shark", "Mass", 2), ("Tipula", "Charge", 4), ("Tapejara", "Time", 2), ("Chiton", "Space", 4))]
HIVES = []

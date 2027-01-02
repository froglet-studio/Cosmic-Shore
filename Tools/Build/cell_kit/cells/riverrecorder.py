"""A river practising the recorder and all the towns along it have shut their windows.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverrecorder"
SEED = 4849
NAME = "It Only Knows the One"
DESCRIPTION = "The river has got a recorder. It only knows the one. All of the towns have shut the windows, one after another, down as far as the sea, and the sea has got its fingers in its ears. Lovely, dear, says the lake."
ORIGIN = {
    "maker": "a river, after school",
    "today": "a recorder, and one tune",
    "needs": "everybody to be kind",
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


def bed(t):
    return 118 * math.sin(2.2 * t) * smooth(0.6, 1.2, t)


def rise(d):
    t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
    if t > 5.4:
        return R + 30
    q = abs(y - bed(t))
    return R + 32 - 20 * (1 - smooth(52, 100, q)) * smooth(0.5, 0.8, t)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def rest(w):
    a, b = P(-120, 0, 336), P(400, 0, 214)                        # a recorder
    v = W.unit(b - a)
    up = np.cross(S, v)
    if up @ UP < 0:
        up = -up
    L = float(np.linalg.norm(b - a))
    n = 14
    for i in range(n):
        q = (i + 0.5) / n
        r = 44 + 13 * smooth(0.78, 1, q) - 12 * (1 - smooth(0, 0.14, q)) + (7 if i in (3, 11) else 0)
        w.part = "recorder"
        hoop(w, a + v * L * q, v, up, r, max(8, round(math.tau * r / 32)), L / n * 0.96, 14, (W.BLUE,) if i in (3, 11) else (C, C, C, W.BLUE) if i % 4 == 2 else (C,), tilt=0.12 if i > 11 else 0, off=i % 2)
    for i in range(6):                                            # the holes
        p = a + v * L * (0.30 + 0.085 * i) + up * 55
        w.part = "hole"
        hoop(w, p, up, v, 11, 7, 8, 7, (B,), tilt=0)
    w.part = "hole"
    w.plate(a + v * L * 0.12 + up * 44, up, v, (32, 11, 26), B)
    for e in (-1, 1):                                             # fingers, all wrong
        for m in range(4):
            p = a + v * L * ((0.32 if e < 0 else 0.55) + 0.075 * m)
            for h in range(3):
                g = 0.55 + 0.62 * h
                w.part = "finger"
                w.plate(p + S * 72 * e * math.sin(1.9 - g * 0.9) + up * (74 * math.cos(1.9 - g * 0.9) + (22 if (m + e) % 3 == 0 else 0)), W.unit(S * e * math.sin(1.9 - g * 0.9) + up * math.cos(1.9 - g * 0.9)), W.unit(S * e * -math.cos(1.9 - g * 0.9) + up * math.sin(1.9 - g * 0.9)), (27, 17, 42), A if h else W.BLUE)
        el = P(20 + 70 * e, 176 * e, 170)
        tube(w, [P(-226, 98 * e, 196), el, a + v * L * (0.40 if e < 0 else 0.64) + S * 80 * e], 27, (A, W.BLUE), "river", 30)
    hd = P(-226, 0, 356)
    orb(w, hd, UP, F, 104, ((A,), (A, A, W.BLUE)), "river", 0, 38)
    for e in (-1, 1):                                             # with its cheeks out
        w.part = "face"
        w.plate(hd + W.unit(F + S * 0.42 * e + UP * 0.34) * 110, W.unit(F + S * 0.42 * e + UP * 0.34), W.unit(S * e - UP * 0.35), (12, 12, 38), B)
        w.plate(hd + W.unit(F + S * 0.42 * e + UP * 0.62) * 112, W.unit(F + S * 0.4 * e + UP * 0.6), W.unit(S * e + UP * 0.3), (11, 12, 40), B)
        orb(w, hd + F * 82 + S * 48 * e - UP * 20, F, UP, 30, ((C,), (C, W.BLUE)), "face", 4, 22)
        for m in range(4):                                        # and it has got bunches
            w.part = "river"
            w.plate(hd + S * (108 + 18 * m) * e - UP * (4 + 26 * m), S, W.unit(UP - S * 0.5 * e), (34 - 4 * m, 28, 36), A if m % 2 else W.BLUE)
    for h in range(6):
        w.part = "river"
        r = 86 + 5 * h
        hoop(w, P(-236, 0, 240 - 42 * h), UP, F, r, round(math.tau * r / 40), 41, 14, (A, A, A, W.BLUE), tilt=-0.08, off=h % 2)
    for i in range(16):                                           # it only knows the one
        q = i / 15
        c = b + v * (54 + 24 * i) * 0.8 + UP * (40 * math.sin(2.4 * i) + 11 * i) + S * (46 * math.sin(1.7 * i))
        if np.linalg.norm(c) > 1120:
            continue
        w.part = "note"
        hue = (C, B)[i % 2]
        w.plate(c, S, W.unit(F + UP * 0.35), (20, 14, 28), hue)
        w.plate(c + F * 13 + UP * 30, S, UP, (6, 6, 52), hue)
        w.plate(c + F * 24 + UP * 50, S, W.unit(F - UP * 0.6), (9, 6, 27), hue)

    for i in range(88):                                           # the rest of it goes round to the sea
        t = 0.52 + 2.62 * i / 87
        c, d, f, s = at_(t, bed(t), 0)
        g = W.unit(at_(t + 0.02, bed(t + 0.02), 0)[0] - c)
        q = np.cross(d, g)
        for j in range(3):
            w.part = "stream"
            w.plate(d * (rise(d) + 12) + q * 33 * (j - 1), d, g, (31, 9, 14), A if (i // 2 + j) % 5 else W.BLUE)
    k = 0
    for i in range(15):                                           # all of the towns have shut the windows
        t = 0.76 + 0.155 * i
        for e in (-1, 1):
            c, d, f, s = at_(t, bed(t) + 146 * e, 0)
            c = d * rise(d)
            hs(w, c + d * 2, d, -s * e, (W.BLUE, B)[k % 2], (C, C, B)[k % 3] if k % 2 == 0 else C, 1 + (k % 3 == 1), 1.0, B if k % 2 == 0 else A)
            if k % 4 == 0:                                        # some of them with a cushion
                w.part = "cushion"
                w.plate(c - s * 44 * e + d * 46, -s * e, d, (44, 16, 34), A)
            k += 1
    c, d, f, s = at_(3.52, bed(3.14) * 0.6, 0)                    # the sea has got its fingers in its ears
    b = d * (R + 30)
    for h, r in enumerate((150, 136, 116, 92)):
        w.part = "sea"
        hoop(w, b + d * (16 + 40 * h), d, f, r, round(math.tau * r / 42), 42, 14, (B, B, W.BLUE), tilt=0.35, off=h % 2)
    hd = b + d * 226
    orb(w, hd, d, -f, 78, ((B,), (B, B, W.BLUE)), "sea", 0, 34)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd - f * 82 + s * 27 * e + d * 14, -f, W.unit(s * e - d * 0.5), (10, 11, 29), C)
        w.plate(hd - f * 80 + s * 14 * e - d * 24, -f, W.unit(s * e - d * 0.4), (10, 11, 25), C)
        tube(w, [b + s * 128 * e + d * 96, b + s * 196 * e + d * 160, hd + s * 104 * e], 21, (B, W.BLUE), "sea", 25)
        w.part = "face"
        w.plate(hd + s * 88 * e, d, s, (12, 12, 32), W.BLUE)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return d @ UP > 0.72 or 0.5 < t < 3.2 and abs(y - bed(t)) < 205 or abs(t - 3.52) < 0.5 and abs(y - bed(3.14) * 0.6) < 250

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 6 == 0:                                            # the lake is being kind
            for m in range(7):
                a = math.tau * m / 7
                o = f * math.cos(a) + s * math.sin(a)
                w.part = "lake"
                w.plate(c + o * 46 + d * 9, d, o, (42, 9, 58), A if m % 3 else W.BLUE)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((C, C, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((C if (h // 3) % 2 else (B if d @ UP < 0.3 else C)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "trumpet", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="note")
    land.first(w, "hole", "face", "finger", "note", "recorder", "cushion", "window", "door", "house", "roof", "river", "sea", "stream", "lake", "tree", "land", "core", "core")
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
    "whole": look(P(740, -430, 420), P(20, 0, 200), 104, UP),
    "play": look(P(420, 190, 400), P(-160, 0, 310), 102, UP),
    "along": look(P(560, -60, 330), P(-226, 0, 330), 98, UP),
    "behind": look(P(-420, 330, 470), P(60, 0, 270), 104, UP),
    "towns": look(at_(0.95, 60, 250)[0], at_(1.6, 0, 20)[0], 108, at_(1.3)[1]),
    "ears": look(at_(2.82, 40, 230)[0], at_(3.5, -10, 180)[0], 102, at_(3.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Score", "cytoplasm": ("Birdsong", "streams"), "sky": "Twilight"}
FLORA = [
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tadpole", "Time", 4), ("Gharial", "Mass", 2), ("Macrochelys", "Space", 4), ("Apalone", "Charge", 4), ("Jacana", "Charge", 4))]
HIVES = []

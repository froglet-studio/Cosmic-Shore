"""A queue of mountains waiting to have their photograph taken.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyallwantthewindow"
SEED = 4617
NAME = "Could the Tall Ones Go to the Back"
DESCRIPTION = "It is for the front of a calendar. They have been told to look natural. The big one has got snow on for it, and it is August, and the little one at the front keeps moving, and somebody has put a village on in case it helps. The man goes under his cloth, and holds up his hand, and says a thousand years, please, nice and still. Then a cloud comes. They have been at it since before there were any cameras. Fly between them, along the row, and look at the man."
ORIGIN = {
    "maker": "the front of a calendar",
    "today": "twenty-two mountains, and one cloth",
    "needs": "them all to look the same way",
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


def rise(d):
    return table(d, 430, 1.1)


#   x along towards the camera, z across, how high, how fat, which hue
ROW = [(-300, -300, 330, 104, 0), (-320, -100, 430, 122, 1), (-316, 118, 470, 128, 2), (-290, 312, 350, 104, 0),
       (-120, -240, 210, 84, 2), (-126, -62, 250, 88, 0), (-122, 112, 226, 86, 1), (-112, 276, 190, 78, 2),
       (24, -168, 112, 56, 1), (20, 40, 124, 60, 2), (30, 196, 96, 52, 0)]


def mountain(w, c, u, high, fat, kind, lean, k):
    f = W.unit(F - u * (F @ u))
    n = max(3, int(high / 37))
    for h in range(n):
        r = fat * (1 - h / n) ** 0.8 + 6
        m = max(5, int(math.tau * r / 42))
        snow = h >= n - 1 - n // 4
        w.part = "snow" if snow else "rock"
        y = high * (h + 0.5) / n
        hoop(w, c + u * y + lean * y * y / max(1, high) + f * 5 * math.sin(2 * h + k), u, f, r, m, high / n * 1.12, 13, (W.BLUE, W.BLUE, A) if snow else ((B, B, W.BLUE), (C, C, B), (A, A, B))[kind], tilt=0.5, off=0.5 * (h % 2) + 0.13 * k)


def sitters(w):
    for k, (x, z, high, fat, kind) in enumerate(ROW):
        mountain(w, G(x, 0, z), UP, high, fat, kind, S * 0.0, k)
    w.part = "tie"                                                # they have been told to look natural
    for x, z, high, fat, kind in ROW[4:8]:
        c = G(x + fat * 0.72 + 22, high * 0.42, z)
        for e in (-1, 1):
            w.plate(c + S * 15 * e, F, W.unit(S * e + UP * 0.35), (17, 7, 24), C if kind != 1 else A)
            w.plate(c + S * 15 * e - UP * 4 * 0, W.unit(F + UP * 0.01), W.unit(S * e - UP * 0.35), (17, 6, 24), W.BLUE)
        w.plate(c + F * 5, F, UP, (10, 9, 10), W.BLUE)
    w.part = "comb"                                               # somebody is doing the snow
    for x, z, high, fat, kind in ROW[1:3]:
        p = G(x + 66, high * 0.83, z + 20)
        person(w, p, UP, -F, B, C, (2.5, 1.2), 0.8)
        w.plate(p + UP * 104 - F * 22, F, S, (12, 6, 36), C)
        for i in range(5):
            w.plate(p + UP * 92 - F * 22 + S * (i - 2) * 7, F, UP, (4, 4, 13), C)
    c = G(*(ROW[5][0], 0, ROW[5][1]))                             # a village, in case it helps
    for i in range(6):
        q = -0.95 + 0.38 * i
        o = F * math.cos(q) + S * math.sin(q)
        r = 78 - 12 * (i % 2)
        hs(w, c + o * r + UP * (42 + 48 * (i % 2)), W.unit(UP + o * 0.2), W.unit(o - UP * 0.2), (C, W.BLUE, A)[i % 3], (B, C, C)[i % 3], 1, 0.42)
    w.part = "ghost"                                              # and that one keeps moving
    x, z, high, fat, kind = ROW[8]
    for g in (-2, -1, 1, 2):
        for h in range(3):
            y = high * (h + 0.5) / 3
            r = fat * (1 - h / 3) ** 0.8 + 6
            for j in range(3):
                q = -0.7 + 0.7 * j
                o = S * math.copysign(1, g) * math.cos(q) + F * math.sin(q)
                w.plate(G(x, y, z) + S * 27 * g + o * r, W.unit(o + UP * 0.5), UP, (22, 4, 30), W.BLUE if g % 2 else A)


def photographer(w):
    c = G(318, 0, 0)
    w.part = "leg"
    for j in range(3):
        q = math.tau * j / 3
        o = F * math.cos(q) + S * math.sin(q)
        for h in range(4):
            a, b = c + UP * 172 + o * 14, c + o * 84 + UP * 3
            stick(w, a + (b - a) * h / 4, a + (b - a) * (h + 1) / 4, 12, 12, C if h % 2 else W.BLUE)
    b = c + UP * 226
    w.part = "lens"
    for h in range(3):
        hoop(w, b - F * (114 + 21 * h), F, UP, 26 - 2 * h, 9, 20, 7, (C, W.BLUE) if h == 2 else (C,))
    w.part = "camera"
    for e in (-1, 1):
        for i in range(2):
            w.plate(b - F * 92 + S * (49 * e) * (0.5 + 0.0 * i) + UP * (i - 0.5) * 50, F, S, (48, 11, 47), C)
            w.plate(b + F * 58 + S * 24.5 * e + UP * (i - 0.5) * 50, F, S, (48, 11, 47), C)
    w.part = "bellows"
    for i in range(7):
        r = 44 - 5 * (i % 2)
        for a, q in ((UP, S), (S, UP)):
            for e in (-1, 1):
                w.plate(b + F * (-78 + 21 * i) + a * r * e, W.unit(a * e + F * 0.45 * (-1) ** i), q, (22, 6, 2 * r * 0.9), B if i % 2 else W.BLUE)
    w.part = "cloth"                                              # he goes under it
    for i in range(5):
        x = 74 + 27 * i
        y = 58 - 5 * i * i * 0.55
        w.plate(b + F * x + UP * y, W.unit(UP + F * 0.13 * i), F, (76, 6, 30), B)
        for e in (-1, 1):
            for h in range(3):
                w.plate(b + F * x + S * e * (43 + 3 * math.sin(2 * i + h)) + UP * (y - 24 - 34 * h), W.unit(S * e + UP * 0.1), UP, (26, 6, 33), B if (i + h) % 4 else W.BLUE)
    w.part = "man"
    person(w, c + F * 148 + UP * 6, W.unit(UP - F * 0.2), -F, A, C, (0.4, 2.9), 1.7)
    w.part = "steps"
    for h in range(3):
        w.plate(c + F * (150 + 26 * h) + S * 74 + UP * (62 - 21 * h), UP, S, (27, 8, 62), C)
        for e in (-1, 1):
            w.plate(c + F * (150 + 26 * h) + S * (74 + 26 * e) + UP * (28 - 11 * h), F, UP, (9, 8, 54 - 19 * h), W.BLUE)
    w.part = "bird"                                               # watch that
    p = b - F * 118 + UP * 92
    for h in range(2):
        w.plate(b - F * 100 + UP * (58 + 13 * h), F, UP, (5, 5, 13), W.BLUE)
    w.plate(p, UP, S, (12, 12, 26), C)
    for e in (-1, 1):
        w.plate(p + F * 13 * e + UP * 8, W.unit(UP - F * e * 0.5), F, (13, 4, 22), W.BLUE)
    for e in (-1, 1):                                             # one light on each side
        w.part = "lamp"
        q = G(214, 0, 268 * e)
        for h in range(5):
            w.plate(q + UP * (20 + 38 * h), F, UP, (8, 8, 36), C)
        v = W.unit(-F - S * e * 0.7 + UP * 0.2)
        hoop(w, q + UP * 216, v, UP, 38, 9, 48, 6, (W.BLUE, C), tilt=1.0)
        hoop(w, q + UP * 216 + v * 16, v, UP, 11, 6, 18, 9, (A,))
        w.part = "man"
        person(w, q + F * 46 + UP * 4, UP, -F, (A, B)[e > 0], C, (1.8, 1.8), 0.95)


def late(w):
    w.part = "cloud"                                              # then a cloud comes
    for i in range(6):
        c = G(-150 + 46 * i, 420 + 13 * math.sin(2 * i), -330 + 66 * i)
        g = 46 + 13 * math.sin(1.9 * i + 1)
        for h in (-1, 0, 1):
            hoop(w, c + UP * g * 0.56 * h, UP, F, g * (1 if h == 0 else 0.68), 9, g * 0.55, 8, (W.BLUE, W.BLUE, A) if h > -1 else (B, W.BLUE), tilt=0.75 * h)
    n = [0]

    def clear(d, x, z):
        return d @ UP > 0.55

    def put(k, d, x, z):                                          # the rest of them are waiting
        f = turned(d, UP + F * 0.2)
        if k % 4 == 1:
            c = d * (rise(d) - 5)
            mountain(w, c, d, 92 + 60 * ((k * 0.37) % 1), 52 + 12 * (k % 2), k % 3, S * 0.0, k)
            w.part = "ticket"
            w.plate(c + d * 62 + f * 58, W.unit(f + d * 0.6), np.cross(d, f), (22, 5, 34), W.BLUE if k % 3 else C)
        elif k % 4 == 3:
            home(w, d, f, (B, C, W.BLUE)[k // 4 % 3], (C, A, C)[k // 4 % 3], 0.9, 1, C if k // 4 % 3 != 1 else A)
        else:
            c = d * rise(d)
            w.part = "tree"
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
            for h in range(3):
                hoop(w, c + d * (31 + 20 * h), d, f, (21, 14, 7)[h], (7, 6, 4)[h], 21, 6, (A, A, W.BLUE), tilt=0.75)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.7:
            z = (d @ S) / (d @ UP)
            x = (d @ F) / (d @ UP)
            if x > 0.1 and abs(z) < 0.16:
                return ("mat", C if (i + h) % 2 else W.BLUE, False, 0)
            return ("land", (A, W.BLUE, A, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
        return ("land", (C, A, W.BLUE, C, B)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(abs(lat) - 0.35) < 0.14 else (C if abs(lat) < 0.22 else (B if int(q * 5) % 2 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    photographer(w)
    sitters(w)
    late(w)
    core(w)
    air.fill(w, "hat", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "man", "bird", "lens", "camera", "bellows", "cloth", "steps", "leg", "lamp", "tie", "comb", "window", "door", "roof", "house", "ticket", "snow", "rock", "ghost", "cloud", "tree", "mat", "land", "core", "core")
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
    "whole": look(F * 900 + S * 420 + UP * 860, UP * 640, 104, UP),
    "row": look(G(250, 260, -60), G(-160, 190, 20), 106, UP),
    "man": look(G(-20, 230, -210), G(330, 200, 10), 104, UP),
    "between": look(G(-210, 170, -250), G(-210, 170, 160), 106, UP),
    "cloth": look(G(560, 330, -230), G(280, 190, 0), 104, UP),
    "far": look(-F * 940 + S * 300 + UP * 860, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Youmissedthecorner", "cytoplasm": ("Confetti", "layers"), "sky": "Hedoeswave"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Groundsel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Latimeria", "Space", 4), ("Anteater", "Mass", 4), ("Uroplatus", "Time", 4), ("Manis", "Charge", 4), ("Hylobates", "Charge", 4))]
HIVES = []

"""Twelve moons are sitting in a row to decide something.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonjury"
SEED = 4715
NAME = "We Find That It Was Behind a Cloud"
DESCRIPTION = "They have been sent for from all the planets round here. One is not all there, it is only a quarter. The question is who was meant to be shining last Thursday. There is a poacher who fell over something. The lamp has been in the box all morning and keeps going out. A dog is a witness. Jupiter has sent eleven and they talk among themselves. The judge is an old comet who can only come every seventy six years. He would like it done today. Fly in past the box with the lamp, along the row of moons, up in front of the comet, and out where the dog is waiting."
ORIGIN = {
    "maker": "a poacher, who fell over something",
    "today": "a court room, and twelve moons",
    "needs": "somebody to say where it was last Thursday",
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
    return table(d, 458, 0.44)


def moon(w, c, u, f, r, lit, rows, hue):
    """one is not all there"""
    s = np.cross(u, f)
    for i in range(rows):
        la = -1.35 + 2.7 * i / (rows - 1)
        n = max(4, round(math.tau * r * math.cos(la) / (r * 2.7 / (rows - 1) * 1.05)))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = (f * math.cos(a) + s * math.sin(a)) * math.cos(la) + u * math.sin(la)
            b = math.remainder(a, math.tau)
            if any(math.hypot(b - 0.42 * e, (la - 0.2) * 1.2) < 0.2 for e in (-1, 1)):
                w.part = "eye"
                w.plate(c + o * r * 0.97, o, turned(o, u), (r * 0.17, 9, r * 0.25), A)
                continue
            if o @ W.unit(s * math.cos(lit) + f * math.sin(lit)) < -0.12 if lit is not None else False:
                if (i + j) % 2:
                    continue
                w.part = "dark"
                w.plate(c + o * r, W.unit(o), turned(o, u), (9, 8, r * 2.7 / (rows - 1) * 0.8), W.BLUE)
                continue
            w.part = "moon"
            w.plate(c + o * r, W.unit(o), turned(o, u), (math.tau * r * max(math.cos(la), 0.12) / n * 0.93, 11, r * 2.7 / (rows - 1) * 0.9), hue if (i * 3 + j) % 7 else W.BLUE)


def jury(w):
    """they talk among themselves"""
    for k in range(12):
        row, i = k // 6, k % 6
        r = (54, 49, 58, 46, 55, 51, 47, 57, 44, 53, 60, 48)[k]
        c = G(-222 + 88 * 1.02 * i + 44 * row, 118 + 108 * row, -246 - 96 * row)
        moon(w, c + UP * 14, UP, W.unit(S + F * 0.25 * math.sin(3 * k)), r * 0.86, (None, 0.1, None, 2.6, None, 0.7, None, 3.0, None, None, 0.3, None)[k], 8, C if k != 4 else W.BLUE)
    for row in range(2):
        for i in range(13):
            for h in range(2 + 2 * row):
                w.part = "bench"
                w.plate(G(-270 + 46 * i, 20 + 38 * h, -194 - 96 * row), S, F, (36, 14, 43), B if (i + h) % 5 else W.BLUE)
            w.part = "rail"
            w.plate(G(-270 + 46 * i, 42 + 76 * row, -194 - 96 * row), UP, F, (31, 11, 44), W.BLUE)


def judge(w):
    """who can only come every seventy six years"""
    for i in range(-3, 4):
        for h in range(5):
            w.part = "bench"
            w.plate(G(-318, 22 + 41 * h, 44 * i), F, S, (39, 18, 42), B if abs(i) == 3 or h == 4 else (W.BLUE if (i + h) % 3 == 0 else B))
        w.part = "rail"
        w.plate(G(-318, 214, 44 * i), UP, S, (54, 12, 43), W.BLUE)
    m = G(-352, 292, 0)
    for la in (-1.1, -0.5, 0.1, 0.7, 1.25):
        n = max(5, round(math.tau * 62 * math.cos(la) / 30))
        for j in range(n):
            a = math.tau * j / n
            o = (F * math.cos(a) + S * math.sin(a)) * math.cos(la) + UP * math.sin(la)
            if any(math.hypot(math.remainder(a, math.tau) - 0.4 * e, la - 0.1) < 0.24 for e in (-1, 1)):
                continue
            w.part = "comet"
            w.plate(m + o * 62, o, turned(o, UP), (math.tau * 62 * math.cos(la) / n * 0.93, 12, 35), A)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(m + F * 57 + S * 24 * e + UP * 5, F, UP, (17, 9, 21), W.BLUE)
    w.part = "tail"                                               # and it is a wig
    for g in range(7):
        for i in range(9):
            q = i / 8
            z = (g - 3) * (17 + 24 * q)
            w.plate(m - F * (52 + 27 * i) + S * z + UP * (30 + 74 * q - 5 * abs(g - 3)), W.unit(UP + F * 0.5), W.unit(-F + UP * 0.34 + S * 0.13 * (g - 3)), (15, 9, 25), W.BLUE if (g + i) % 3 else A)
    w.part = "gavel"
    c = G(-286, 262, 96)
    v = W.unit(F + UP * 0.8)
    for i in range(3):
        w.plate(c + v * 24 * i, S, v, (8, 8, 23), C)
    w.plate(c + v * 74, v, W.unit(np.cross(S, v)), (24, 24, 50), C)


def witnesses(w):
    c = G(96, 0, 236)                                             # keeps going out
    for h in range(3):
        for i in range(4):
            a = math.pi / 2 * i
            o = F * math.cos(a) + S * math.sin(a)
            for g in (-1, 1):
                w.part = "box"
                w.plate(c + UP * (20 + 38 * h) + o * 58 + np.cross(UP, o) * 29 * g, o, UP, (56, 11, 36), B if h != 2 else W.BLUE)
    w.part = "lamp"
    for h, r in ((0, 26), (1, 12), (2, 12), (3, 34), (4, 42), (5, 34), (6, 18)):
        hoop(w, c + UP * (92 + 26 * h), UP, F, r, 8 if r > 15 else 6, 26, 9, (C,) if h in (0, 1, 2, 6) else (W.BLUE,), tilt=0.1 * (h - 4) if h > 2 else 0)
    w.part = "flame"
    for i in range(3):
        w.plate(c + UP * (176 + 20 * i), F, W.unit(UP + S * 0.25 * (-1) ** i), (17 - 4 * i, 14 - 4 * i, 21), C)
    w.part = "man"                                                # the one who fell over something
    person(w, G(6, 0, 208), UP, W.unit(-F - S * 0.4), A, C, (0.5, 1.9), 1.15)
    for k in range(5):
        person(w, G(-190 + 62 * k, 0, 262), UP, W.unit(-S), (W.BLUE, B, A)[k % 3], W.BLUE, (0.6, 0.6), 1.0)
        w.part = "desk"
        for h in range(2):
            w.plate(G(-190 + 62 * k, 24 + 34 * h, 214), S, F, (32, 11, 55), C if h else W.BLUE)
        w.part = "man"
    q = G(212, 0, 60)                                             # is a witness
    w.part = "dog"
    f = W.unit(-F - S * 0.2)
    s = np.cross(UP, f)
    w.plate(q + UP * 34 - f * 9, W.unit(f + UP * 0.8), W.unit(UP - f * 0.8), (25, 23, 52), C)
    w.plate(q + UP * 68 + f * 16, f, UP, (25, 24, 25), C)
    w.plate(q + UP * 63 + f * 34, f, UP, (13, 14, 14), W.BLUE)
    for e in (-1, 1):
        w.plate(q + UP * 77 + f * 12 + s * 18 * e, s, W.unit(UP - s * 0.3 * e), (15, 6, 23), B)
        w.plate(q + UP * 14 + f * 12 + s * 9 * e, f, UP, (8, 8, 28), C)
        w.plate(q + UP * 9 - f * 25 + s * 13 * e, UP, f, (13, 15, 27), C)
    for i in range(4):
        w.plate(q + UP * (9 + 12 * i) - f * (47 + 9 * math.sin(i)), s, UP, (7, 7, 13), C)


def hall(w):
    for e in (-1, 1):                                             # tall windows, for looking down through
        for i in range(8):
            for h in range(9):
                if i % 2 and 2 < h < 8 and e > 0:
                    continue
                if e < 0 and h > 7:
                    continue
                w.part = "wall"
                w.plate(G(-330 + 92 * i * 0.99, 24 + 47 * h, 376 * e if e > 0 else -412), S, UP, (88, 14, 45), B if (i + h) % 4 else W.BLUE)
    for i in range(7):                                            # and nothing on the roof but beams
        w.part = "beam"
        for g in range(9):
            q = (g - 4) / 4
            w.plate(G(-330 + 105 * i, 448 + 62 * (1 - q * q), -18 + 394 * q), W.unit(UP + S * 0.32 * q), W.unit(S - UP * 0.32 * q), (26, 24, 94), C if (g + i) % 4 else W.BLUE)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.5

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (A, W.BLUE, C)[k // 2 % 3], (C, A, A)[k // 2 % 3], 1 + k % 3 // 2, 0.95)
        else:                                                     # it was behind a cloud
            w.part = "cloud"
            for i in range(3):
                hoop(w, c + d * (52 + 11 * (i == 1)) + f * 33 * (i - 1), d, f, 27, 8, 25, 10, (A, A, W.BLUE), tilt=0.5)
                w.plate(c + d * (68 + 11 * (i == 1)) + f * 33 * (i - 1), d, f, (32, 10, 32), A)
    spread(w, 160, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.6:
            return ("floor", W.BLUE if (i + h) % 2 else A, False, 0)
        return ("night", (B, C, W.BLUE, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(q) * math.cos(lat) > -0.35 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    witnesses(w)
    judge(w)
    jury(w)
    hall(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "eye", "flame", "dog", "gavel", "man", "desk", "lamp", "box", "comet", "tail", "moon", "dark", "rail", "bench", "beam", "wall", "window", "door", "house", "roof", "cloud", "floor", "night", "core", "core")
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
    "whole": look(F * 800 + UP * 940 + S * 420, UP * 600, 104, UP),
    "jury": look(G(20, 262, 130), G(-20, 180, -260), 108, UP),
    "judge": look(G(210, 150, -40), G(-330, 230, 0), 106, UP),
    "lamp": look(G(-150, 140, -100), G(90, 170, 236), 106, UP),
    "above": look(G(330, 370, 120), G(-160, 130, -60), 106, UP),
    "dog": look(G(330, 84, 170), G(120, 110, -60), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Orbits", "cytoplasm": ("Birdsong", "layers"), "sky": "Colony"}
FLORA = [
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Mass", 4), ("Bathypterois", "Charge", 4), ("Lemur", "Mass", 3), ("StarMole", "Space", 4), ("Caligo", "Time", 4))]
HIVES = []

"""A lighthouse has been asked to dinner and nobody knows where to look.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lighthousetodinner"
SEED = 4677
NAME = "Could You Turn It Down a Little"
DESCRIPTION = "It came as soon as it had a night off. It keeps going round. Everybody at the table is lit up in turn, just as they have got something in their mouth. They have put it next to the vicar. It eats very slowly and it does not say much, only the one thing. The moths have come too. Two boats have turned up at the front gate. They have had to take the ceiling up. It has brought a jar of something from the rock. A child has worked it out and is telling a story one bit at a time. Fly down the table with the beam, round the top of it, and out by the gate with the boats."
ORIGIN = {
    "maker": "the rock, it has the night off",
    "today": "one lighthouse, and somebody has to sit by it",
    "needs": "the ceiling back, some time",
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


LX, WZ, ROOF = 392.0, 196.0, 176.0
LH = (40.0, 96.0)                                                 # it is next to the vicar


def rise(d):
    return table(d, 450, 0.42)


def lighthouse(w):
    """it came as soon as it could"""
    c = G(LH[0], 0, LH[1])
    n = 13
    for i in range(n):
        y = 34 + 27 * i
        r = 40 - 1.35 * i
        w.part = "tower"
        hoop(w, c + UP * y, UP, F, r, 10, 26, 9, ((C,) if i // 2 % 2 == 0 else (W.BLUE,)), tilt=0, off=0.3 * (i % 2))
    top = c + UP * (34 + 27 * n)
    w.part = "gallery"
    hoop(w, top + UP * 2, UP, F, 40, 12, 8, 21, (W.BLUE,), tilt=9)
    hoop(w, top + UP * 22, UP, F, 47, 12, 9, 5, (B,), tilt=0)
    w.part = "lamp"
    w.plate(top + UP * 34, F, UP, (22, 22, 40), C)
    for i in range(6):
        a = math.tau * i / 6
        o = F * math.cos(a) + S * math.sin(a)
        w.plate(top + UP * 34 + o * 27, o, UP, (7, 6, 50), W.BLUE)
    for i, r in enumerate((26, 15)):
        hoop(w, top + UP * (68 + 15 * i), UP, F, r, 8, 19, 8, (C,), tilt=0.9)
    w.part = "napkin"
    w.plate(c + UP * 168 - S * 34, S, UP, (40, 6, 52), W.BLUE)
    for e in (-1, 1):                                             # and a knife and fork
        w.plate(c + UP * 122 - S * 38 + F * 34 * e, F, W.unit(-S + UP * 0.4), (10, 10, 44), W.BLUE)
        w.plate(c + UP * 142 - S * 64 + F * 34 * e, F, W.unit(-S * 0.3 + UP), (9, 5, 40), A)
    w.part = "beam"                                               # it only says the one thing
    for e, v in ((1, W.unit(-F * 1.0 - S * 0.17 - UP * 0.33)), (-1, W.unit(F * 1.0 + S * 0.26 + UP * 0.42))):
        s = W.unit(np.cross(UP, v))
        for i in range(8):
            q = 56 + 45 * i
            ww = 15 + 10 * i
            for g in (-1, 1):
                w.plate(top + UP * 34 + v * q + s * ww * 0.5 * g, np.cross(v, s), v, (ww * 0.92, 5, 41), C if (i + (g > 0)) % 3 else W.BLUE)


def dinner(w):
    w.part = "cloth"
    for i in range(15):
        for j in (-1, 1):
            w.plate(G(-322 + 46 * i, 60, 23 * j), UP, F, (43, 8, 43), W.BLUE)
        for j in (-1, 1):
            if i % 2:
                w.plate(G(-322 + 46 * i, 40, 49 * j), S, F, (30, 6, 42), W.BLUE)
    for i in range(15):
        x = -322 + 46 * i
        w.part = "dish"
        for j in (-1, 1):
            w.plate(G(x, 67, 31 * j), UP, F, (22, 4, 22), A if i % 2 else B)
        if i % 3 == 1:
            w.part = "candle"
            w.plate(G(x, 80, 0), F, UP, (8, 8, 30), C)
            w.plate(G(x, 104, 0), F, UP, (6, 6, 13), C)
        elif i % 3 == 0:
            hoop(w, G(x, 74, 0), UP, F, 13, 7, 12, 5, (C, A), tilt=0.5)
    n = 0
    for i in range(10):
        for e in (-1, 1):
            x, z = -300 + 66 * i, 88 * e
            if e > 0 and abs(x - LH[0]) < 62:
                continue
            n += 1
            w.part = "chair"
            w.plate(G(x, 26, z), UP, F, (32, 8, 32), B)
            w.plate(G(x, 62, z + 21 * e), S, UP, (32, 7, 74), B if n % 3 else C)
            w.part = "guest"
            hat = (C, B, A, W.BLUE)[n % 4]
            arms = ((0.5, 0.5), (1.6, 2.7), (1.3, 1.3))[n % 3]
            person(w, G(x, 8, z - 4 * e), UP, -S * e, (A, C, B)[n % 3], hat, arms, 0.98)
    w.part = "guest"                                              # and she has worked it out
    person(w, G(LX - 66, 32, 0), UP, -F, C, A, (2.8, 1.9), 0.9)
    w.part = "chair"
    w.plate(G(LX - 66, 26, 0), UP, F, (36, 8, 36), B)
    w.part = "jar"                                                # it brought this
    hoop(w, G(LH[0], 79, 6), UP, F, 11, 7, 20, 5, (A,), tilt=0)


def walls(w):
    for i in range(17):
        x = -LX + 24.5 + 49 * i
        if x > LX:
            break
        for e in (-1, 1):
            for h in range(4):
                if h in (1, 2) and i % 4 in (1, 2):
                    w.part = "glass"
                    if h == 1 and i % 4 == 1:
                        w.plate(G(x + 24, 88, WZ * e), S, UP, (7, 8, 84), W.BLUE)
                    continue
                w.part = "wall"
                w.plate(G(x, 22 + 44 * h, WZ * e), S, F, (41, 10, 46), B if (i + h) % 5 else W.BLUE)
    for j in range(8):
        z = 49 * (j - 3.5)
        for h in range(4):
            w.part = "wall"
            w.plate(G(-LX - 4, 22 + 44 * h, z), F, S, (41, 10, 46), B if (j + h) % 5 else W.BLUE)
            if j not in (3, 4) or h > 2:
                w.plate(G(LX + 4, 22 + 44 * h, z), F, S, (41, 10, 46), B if (j + h) % 5 else W.BLUE)
    w.part = "ceiling"                                            # they have had to take it up
    for i in range(6):
        for j in range(4):
            v = W.unit(UP * 0.86 + S * 0.5)
            n_ = W.unit(-S * 0.86 + UP * 0.5)
            w.plate(G(-190 + 62 * i, 196, -WZ - 2) + v * (22 + 44 * j) * 1 - S * 0 + (-S) * 2 * 0, n_, F, (41, 9, 58), A if (i + j) % 4 else W.BLUE)


def moths(w):
    top = G(LH[0], 34 + 27 * 13 + 34, LH[1])
    for k in range(26):
        a, h = 2.4 * k, 62 * math.sin(1.7 * k)
        o = F * math.cos(a) + S * math.sin(a)
        c = top + o * (74 + 5 * (k % 7) * 2.4) + UP * (h + 14)
        w.part = "moth"
        for e in (-1, 1):
            t = np.cross(UP, o)
            w.plate(c + t * 9 * e, W.unit(UP + t * 0.6 * e), o, (17, 4, 20), A if k % 3 else W.BLUE)


def boats(w):
    for k, (t, z) in enumerate(((0.95, -52), (1.12, 66))):        # they just saw the light
        p, d, f, s = at_(t, z, 0)
        f = -f
        w.part = "boat"
        for i in range(5):
            wide = (17, 30, 34, 32, 26)[i]
            q = p + f * (92 - 42 * i)
            for e in (-1, 1):
                w.plate(q + s * wide * e + d * 26, W.unit(s * e - d * 0.35), f, (38, 8, 42), (C, A)[k])
            w.plate(q + d * 40, d, f, (wide * 1.6, 7, 40), W.BLUE)
        w.part = "sail"
        for h in range(5):
            w.plate(p + d * (62 + 34 * h), f, d, (9, 9, 32), W.BLUE)
            if h:
                w.plate(p + d * (62 + 34 * h) + s * 5 - f * (34 - 5 * h), s, f, (31, 5, 56 - 10 * h), B)
        w.part = "guest"
        person(w, p + d * 44 + f * 40, d, f, B, C, (2.9, 0.4), 0.9)
    w.part = "gate"
    for e in (-1, 1):
        p, d, f, s = at_(0.86, 92 * e, 0)
        for h in range(3):
            w.plate(p + d * (22 + 34 * h), f, d, (26, 26, 32), C if h % 2 else W.BLUE)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.62 or (0.6 < t < 1.5 and abs(z) < 150)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if d @ F < -0.35:                                         # and this is where it is meant to be
            if k % 3 == 0:
                w.part = "rock"
                for h in range(3):
                    hoop(w, c + d * (12 + 20 * h), d, f, 34 - 10 * h, 6, 23, 14, (B, W.BLUE), tilt=0.5)
            return
        if k % 2:
            hs(w, c + d * 3, d, f, (W.BLUE, A, B)[k // 2 % 3], (B, C, C)[k // 2 % 3], 1 + k % 3 // 2, 1.0)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if d @ UP > 0.62 and rise(d) * (d @ UP) > BASE - 1:
            return ("floor", (B, W.BLUE)[(i // 2 + h) % 2], False, 0)
        if d @ F < -0.35:
            return ("sea", A if (i + 3 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        if abs(z) < 46 and t > 0:
            return ("road", W.BLUE, False, 0)
        return ("land", (C, B, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(q)) > 0.62 else ((B if int((lat + 2) * 5) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lighthouse(w)
    dinner(w)
    walls(w)
    moths(w)
    boats(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "napkin", "lamp", "jar", "candle", "dish", "beam", "guest", "gallery", "tower", "cloth", "chair", "moth", "glass", "ceiling", "wall", "sail", "boat", "gate", "rock", "window", "door", "house", "roof", "tree", "road", "floor", "sea", "land", "core", "core")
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
    "whole": look(F * 760 + S * -560 + UP * 960, UP * 600, 102, UP),
    "table": look(G(-364, 128, 0), G(120, 96, 0), 108, UP),
    "tower": look(G(-120, 90, -130), G(40, 240, 96), 108, UP),
    "light": look(G(300, 470, 250), G(20, 330, 80), 104, UP),
    "child": look(G(150, 116, -26), G(330, 78, 0), 100, UP),
    "boats": look(at_(1.5, 0, 150)[0], at_(0.9, 6, 70)[0], 104, at_(1.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Butterflies", "cytoplasm": ("Kitchen", "layers"), "sky": "Murk"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Space", 4), ("Cyanea", "Time", 4), ("Eunice", "Mass", 4), ("Murex", "Charge", 4), ("Chimaera", "Space", 4))]
HIVES = []

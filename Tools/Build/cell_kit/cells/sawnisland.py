"""An island being sawn in half because two people cannot agree.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sawnisland"
SEED = 4743
NAME = "You Can Have the Half with the Tree"
DESCRIPTION = "Two people cannot agree about an island, so it is being sawn in half. It is a very long saw and they have to be polite to do it. The line goes through the middle of a teapot. The palm tree has moved over twice. The crab is staying on the half with the crab on it."
ORIGIN = {
    "maker": "two people, who were given it by the same aunt",
    "today": "an island, and it used to be one",
    "needs": "the crab, to say which half",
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


CUT = 50
DEEP = 62


def rise(d):
    return R + 12


def put_(x, z, y=0.0):
    """so far this way and so far that way from the top"""
    d = W.unit(UP * (R + 12) + F * x + S * z)
    return d * (R + 12 + y), d, turned(d, F), None


def tall(x, z):
    q = math.hypot(x / 330, z / 290) * (1 + 0.07 * math.sin(3 * math.atan2(z, x)))
    return 236 * max(0.0, 1 - q * q) ** 0.75 + 14 * math.sin(x / 60) * math.cos(z / 70) * (q < 0.8)


def place(x, z, up=0.0):
    """on the island, and the halves have moved apart a little"""
    e = 1 if z > 0 else -1
    c, d, f, _ = put_(x, z + e * CUT, tall(x, z) + up)
    return c + S * e * 0.05 * up, W.unit(d + S * 0.05 * e), f


def island(w):
    P = 43
    for i in range(-8, 9):
        for j in range(-8, 8):
            x, z = P * i, P * (j + 0.5)
            h = tall(x, z)
            if h < 9:
                continue
            c, d, f = place(x, z)
            a = place(x + 12, z)[0] - place(x - 12, z)[0]
            b = place(x, z + 9)[0] - place(x, z - 9)[0]
            g, s = W.unit(a), W.unit(b)
            n = np.cross(g, s)
            n = n if n @ d > 0 else -n
            shore = h < 74
            w.part = "island"
            w.plate(c, n, g, (P * 0.97 * float(np.linalg.norm(b)) / 18, 15, P * 0.97 * float(np.linalg.norm(a)) / 24), (W.BLUE if (i + j) % 3 else C) if shore else ((B if z > 0 else C) if (i * 2 + j) % 5 else W.BLUE))
    for e in (-1, 1):                                             # what it looks like inside
        for i in range(-15, 16):
            x = 21.5 * i
            h = tall(x, 1.0)
            y = 10
            k = 0
            while y < h - 12:
                c, d, f, _ = put_(x, e * CUT, y + 9)
                w.part = "inside"
                w.plate(c, S * e, d, (20.5, 11, 18), (C, W.BLUE, B, A)[(k + int(1.3 * math.sin(x / 70) + 3)) % 4])
                y += 19
                k += 1


SAWY = 208


def saw(w):
    """a very long one, and they have to be polite to do it"""
    n = 25
    for i in range(n):
        x = 39 * (i - 12) + 16
        y = SAWY + 0.00016 * x * x
        for h in range(3):
            c = UP * (R + 12 + y + 24 * h) + F * x
            w.part = "blade"
            w.plate(c, S, F, (23, 9, 38), W.BLUE if (i + h) % 3 else A)
        for k in (-1, 1):
            w.part = "tooth"
            w.plate(UP * (R + 12 + y - 19) + F * (x + 9.5 * k), S, W.unit(-UP + F * 0.35 * k), (13, 8, 20), A)
    for e in (-1, 1):
        p = UP * (R + 12 + SAWY + 0.00016 * 484 ** 2) + F * e * 510
        for h in range(4):
            w.part = "handle"
            w.plate(p + UP * (32 * h - 26), F, UP, (24, 24, 30), C)
        d = W.unit(UP * (R + 40) + F * e * 610)                   # they are up to here in it
        c = d * (R + 12)
        g = turned(d, -F * e)
        u = W.unit(d * 0.8 + UP * 0.6)
        g = turned(u, -F * e)
        s = np.cross(u, g)
        for h in range(5):
            for i in (-1, 0, 1):
                for a in (-1, 1):
                    w.part = "giant"
                    w.plate(c + u * (22 + 41 * h) + s * 43 * i + g * 36 * a, g, u, (41, 22, 40), (B if e > 0 else C) if (h + i) % 4 else W.BLUE)
        for i in range(5):
            a = -1.1 + 2.2 * i / 4
            w.part = "head"
            hoop(w, c + u * (266 + 50 * math.sin(a)), u, g, 52 * math.cos(a) + 5, 10, 29, 12, (A if e > 0 else W.BLUE,), tilt=-a * 0.8)
        w.part = "eye"
        for k in (-1, 1):
            w.plate(c + u * 274 + g * 58 + s * 20 * k, g, u, (15, 10, 19), B if e < 0 else W.BLUE)
            w.plate(c + u * 298 + g * 58 + s * 20 * k, g, W.unit(s - u * 0.4 * k), (8, 10, 27), C)
        for k in (-1, 1):
            q0 = c + u * 196 + s * 74 * k
            q1 = p + UP * (24 * k + 20) + s * 6 * k
            v = W.unit(q1 - q0)
            L = float(np.linalg.norm(q1 - q0))
            for i in range(5):
                w.part = "arm"
                w.plate(q0 + v * L * (i + 0.5) / 5, W.unit(np.cross(v, s)), v, (27, 25, L / 5 * 0.95), W.BLUE if i == 4 else (B if e > 0 else C))
    for k in range(26):
        a = 2.4 * k
        w.part = "dust"
        w.plate(UP * (R + 40 + 150 * ((k * 0.618) % 1)) + F * 150 * math.sin(a) + S * 9 * math.cos(3 * k), W.unit(UP + F * math.sin(k)), F, (8, 8, 8), C)


def things(w):
    for e in (-1, 1):                                             # through the middle of a teapot
        c, d, f = place(0, e * 1.0, 3)
        c = c + S * e * 5
        for h in range(5):
            r = (32, 44, 47, 40, 24)[h]
            for j in range(7):
                a = math.pi * (j + 0.5) / 7
                o = F * math.cos(a) + S * e * math.sin(a)
                w.part = "teapot"
                w.plate(c + d * (54 + 20 * h) + o * r, W.unit(o + d * 0.3 * (h - 2)), d, (math.pi * r / 7 * 0.95, 10, 20), A if (h + j) % 4 else W.BLUE)
        for x in (-1, 1):
            w.part = "leg"
            w.plate(c + F * 50 * x + S * e * 34 + d * 16, F, d, (9, 9, 30), W.BLUE)
        for j in range(3):
            for i in range(-1, 2):
                w.part = "table"
                w.plate(c + F * 41 * i + S * e * (13 + 24 * j) + d * 36, d, F, (22, 10, 39), C if e > 0 else B)
    c, d, f = place(-118, 128, 4)                                 # has moved over twice
    s = np.cross(d, f)
    p = c
    for i in range(9):
        a = 0.5 * math.sin(0.35 * i)
        v = W.unit(d + S * a)
        w.part = "trunk"
        hoop(w, p + v * 13, v, f, 14 - 0.6 * i, 6, 25, 9, (C, W.BLUE) if i % 2 else (C,), tilt=0.15)
        p = p + v * 26
    for k in range(9):
        b = math.tau * k / 9
        o = f * math.cos(b) + s * math.sin(b)
        q = p
        for i in range(4):
            v = W.unit(o + d * (0.7 - 0.62 * i))
            w.part = "frond"
            w.plate(q + v * 19, W.unit(d - o * (0.7 - 0.62 * i)), v, (25 - 4 * i, 8, 37), B if (k + i) % 4 else W.BLUE)
            q = q + v * 37
    for m in (0, 1):
        c, d, f = place(-118 - 6 * m, 128 - 56 * (m + 1) + 26, 6)
        w.part = "leg"
        hoop(w, c, d, f, 14, 6, 9, 8, (A,), tilt=0.8)
    c, d, f = place(120, -128, 4)                                 # the half with the crab on it
    s = np.cross(d, f)
    for i in range(-1, 2):
        w.part = "crab"
        w.plate(c + s * 26 * i + d * (32 - 5 * abs(i)), W.unit(d + s * 0.3 * i), f, (28, 22, 44), B)
        w.plate(c + s * 26 * i + d * 20 + f * 22, f, s, (17, 8, 25), B)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + s * 13 * e + f * 21 + d * 55, f, d, (10, 9, 21), W.BLUE)
        for i in range(3):
            w.part = "crab"
            w.plate(c + s * 54 * e + f * (16 * i - 16) + d * 16, f, W.unit(s * e - d * 0.9), (8, 8, 32), A)
        w.plate(c + s * 60 * e + f * 36 + d * 44, s, W.unit(f + d), (13, 13, 32), B)
        for i in (-1, 1):
            w.plate(c + s * (60 * e + 8 * i) + f * 56 + d * (66 + 3 * i), s, W.unit(f * 0.4 + d + s * 0.35 * i), (9, 14, 28), B)
    c, d, f = place(-150, -140, 0)
    hs(w, c, d, f, W.BLUE, A, 1, 0.9, C)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.42 and abs(d @ S) < 0.75

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 7 == 0:                                            # people have come out to watch
            for i in range(3):
                for e in (-1, 1):
                    w.part = "boat"
                    w.plate(c + f * 27 * (i - 1) + s * (19 - 7 * abs(i - 1)) * e + d * 13, W.unit(s * e - d * 0.5), f, (25, 8, 26), C if k % 2 else B)
            w.part = "folk"
            person(w, c + d * 8, d, f, B, W.BLUE, (0.4, 0.4), 0.55)
        else:
            w.part = "wave"
            for i in range(3):
                w.plate(c + f * (22 * i - 22) + d * (8 + 17 * (i == 1)), W.unit(d + f * 0.5 * (i - 1)), s, (24, 8, 58), A if i else W.BLUE)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        x, z = d @ F * (R + 12) / max(0.2, d @ UP), d @ S * (R + 12) / max(0.2, d @ UP)
        if d @ UP > 0.6 and tall(x, z) > 24 and abs(z) > 60:
            return None
        return ("sea", ((A if d @ UP > 0.35 else C if d @ UP > -0.6 else B) if (i + h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(q)) < 0.14 else ((B if math.sin(q) > 0 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    island(w)
    saw(w)
    things(w)
    rest(w)
    core(w)
    air.fill(w, "islet", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "eye", "dust", "tooth", "teapot", "table", "leg", "frond", "trunk", "crab", "handle", "blade", "arm", "folk", "head", "giant", "boat", "inside", "island", "wave", "window", "door", "house", "roof", "tree", "sea", "land", "core", "core")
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
    "whole": look(S * 760 + UP * 960 + F * 240, UP * 580, 104, UP),
    "cut": look(UP * (R + 86) + F * 420, UP * (R + 130), 108, UP),
    "saw": look(UP * (R + 420) + F * 300 + S * 190, UP * (R + 230) - F * 160, 106, UP),
    "teapot": look(UP * (R + 400) + F * 150 - S * 130, UP * (R + 300), 106, UP),
    "giant": look(UP * (R + 250) + F * 210 - S * 150, UP * (R + 130) + F * 540, 106, UP),
    "crab": look(place(250, -190, 130)[0], place(120, -128, 40)[0], 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Rigging", "cytoplasm": ("Tideline", "clumps"), "sky": "Didntfeelathing"}
FLORA = [
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lybia", "Time", 4), ("Amphiprion", "Space", 4), ("Chiton", "Charge", 4), ("EagleRay", "Mass", 2), ("Hymenocera", "Charge", 4))]
HIVES = []

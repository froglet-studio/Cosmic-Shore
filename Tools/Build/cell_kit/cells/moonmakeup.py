"""The moon being made up in a dressing room, for which phase it is.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonmakeup"
SEED = 4834
NAME = "Just the Left Side Tonight"
DESCRIPTION = "The moon is in the chair with a towel round its neck. Just the left side tonight, it says. They do it with a very big powder puff, and there are bulbs all round the mirror. Full moons take four hours. For the new one it just stays in the chair and has a sandwich."
ORIGIN = {
    "maker": "somebody with a powder puff",
    "today": "a mirror with bulbs all round it",
    "needs": "it to keep its chin up",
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
    return R + 14


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def moon(w, c, u, f, r, lit, tile, part="moon", dark=B, bright=C):
    """lit(o) says if it has been done yet"""
    s = np.cross(u, f)
    n = max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.44 + 2.88 * i / (n - 1)
        rr = max(10, r * math.cos(a))
        m = max(5, round(math.tau * rr / tile))
        for j in range(m):
            b = math.tau * (j + 0.5 * (i % 2)) / m
            h = f * math.cos(b) + s * math.sin(b)
            o = h * math.cos(a) + u * math.sin(a)
            w.part = part
            w.plate(c + o * r, o, W.unit(u * math.cos(a) - h * math.sin(a)), (math.tau * rr / m * 0.95, 13, 2.88 * r / (n - 1) * 0.94), (bright if (3 * i + j) % 9 else W.BLUE) if lit(h @ s, h @ f) else (dark if (i + 2 * j) % 7 else W.BLUE))


def chair(w, c, u, f, k, hue):
    s = np.cross(u, f)
    for h in range(3):
        w.part = "chair"
        hoop(w, c + u * (12 + 32 * h) * k, u, f, (62, 22, 22)[h] * k, (10, 7, 7)[h], (16, 31, 31)[h] * k, 12, (W.BLUE,) if h else (hue,), tilt=0)
    for i in range(3):
        for j in range(3):
            w.part = "chair"
            w.plate(c + u * 104 * k + (f * (i - 1) + s * (j - 1)) * 46 * k, u, f, (44 * k, 16, 44 * k), hue)
    for j in range(3):
        for h in range(3):
            w.part = "chair"
            w.plate(c + u * (134 + 44 * h) * k - f * (78 + 8 * h) * k + s * 46 * k * (j - 1), W.unit(f + u * 0.18), W.unit(u - f * 0.18), (44 * k, 14, 43 * k), hue if h != 1 else W.BLUE)


def rest(w):
    m0 = P(-150, 0, 346)
    moon(w, m0, UP, F, 164, lambda q, x: q > 0.02, 44)
    chair(w, P(-150, 0, -26), UP, F, 1.72, A)
    for e in (-1, 1):                                             # its face
        o = W.unit(F + S * 0.36 * e + UP * 0.14)
        w.part = "face"
        hoop(w, m0 + o * 172, o, UP, 27, 10, 10, 11, (W.BLUE,), tilt=0)
        w.plate(m0 + o * 175, o, UP, (26, 12, 30), A)
        for h in range(3):                                        # it has got lashes on, one side
            if e > 0:
                g = W.unit(UP + S * 0.6 * (h - 1))
                w.plate(m0 + o * 181 + g * 39, o, g, (7, 7, 22), A)
    for i in range(5):
        o = W.unit(F + S * 0.13 * (i - 2) - UP * (0.36 - 0.035 * (i - 2) ** 2))
        w.part = "face"
        w.plate(m0 + o * 176, o, W.unit(S + UP * 0.28 * (i - 2)), (17, 13, 24), A)
    for m in range(18):                                           # the towel
        a = math.tau * m / 18
        o = F * math.cos(a) + S * math.sin(a)
        for h in range(2):
            w.part = "towel"
            w.plate(m0 + o * (126 + 34 * h) - UP * (134 + 25 * h), W.unit(o * 0.7 + UP), W.unit(o - UP * 0.7), (43 + 8 * h, 14, 42), A if (m + h) % 3 else W.BLUE)
    c = P(262, 0, 300)                                            # the mirror
    wide, high = 252, 226
    for i in range(12):
        for e in (-1, 1):
            w.part = "frame"
            w.plate(c + S * 42 * (i - 5.5) + UP * high * e, F, S, (44, 26, 40), A if i % 4 else W.BLUE)
        if i < 10:
            for e in (-1, 1):
                w.plate(c + S * wide * e + UP * 42 * (i - 4.5), F, UP, (44, 26, 40), A if i % 4 else W.BLUE)
    for i in range(22):                                           # there are bulbs all round it
        q = 4 * i / 22
        k, x = int(q), 2 * (q - int(q)) - 1
        at = (S * wide * x + UP * high, S * wide - UP * high * x, -S * wide * x - UP * high, -S * wide + UP * high * x)[k]
        w.part = "bulb"
        for g in range(3):
            a = math.pi * g / 3
            w.plate(c + at - F * (32 + 5 * g), F, UP * math.cos(a) + S * math.sin(a), (17, 14, 36), C)
    for m in range(5):                                            # it needs a wipe
        w.part = "glass"
        w.plate(c + S * (-150 + 66 * m) + UP * (70 - 50 * (m % 3)), F, W.unit(UP + S * 0.8), (6, 4, 90), W.BLUE)
    for i in range(2):                                            # and the table under it
        for j in range(11):
            w.part = "table"
            w.plate(P(196 + 48 * i, 50 * (j - 5), 34), UP, F, (47, 15, 45), B if (i + j) % 4 else W.BLUE)
    for k in range(7):
        y, r = 72 * (k - 3), (19, 26, 16, 22, 28, 18, 24)[k]
        for h in range(2 + k % 2):
            w.part = "pot"
            hoop(w, P(188, y, 58 + 28 * h), UP, F, r, 8, 27, 9, ((C,), (A,), (C, W.BLUE))[k % 3], tilt=0, off=h % 2)
    b = P(-40, 292, 0)                                            # a very big powder puff
    d = W.unit(b)
    g = W.unit(turned(UP, m0 - b))
    for k in range(9):
        w.part = "ladder"
        w.plate(P(-40, 330 - 9 * k, -70 + 40 * k), W.unit(S + UP * 0.2), F, (10, 10, 58), W.BLUE)
        for e in (-1, 1):
            w.plate(P(-40 + 30 * e, 330 - 9 * k, -70 + 40 * k), W.unit(S + UP * 0.2), W.unit(UP - S * 0.22), (11, 11, 40), A)
    at = P(-40, 262, 262)
    w.part = "folk"
    person(w, at, UP, W.unit(-S - F * 0.45), B, A, (1.6, 1.6), 1.75)
    orb(w, at - S * 76 - F * 36 + UP * 118, W.unit(S + F * 0.45), UP, 44, ((C,), (W.BLUE,)), "puff", 0, 27)
    for k in range(20):
        a = 2.4 * k
        w.part = "dust"
        w.plate(at - S * (76 + 5 * k) * 0.9 - F * 36 + UP * (118 + 34 * math.sin(a) + 3 * k) + F * 60 * math.cos(a), UP, F * math.cos(a) + S * math.sin(a), (9, 7, 15), C if k % 2 else W.BLUE)
    w.part = "folk"
    person(w, P(120, -230, -34), UP, W.unit(S - F * 0.8), C, B, (1.5, 2.6), 1.25)

    n = 9                                                         # the rest of the month is waiting
    for k in range(n):
        t = 0.98 + (math.tau - 1.96) * k / (n - 1)
        c, d, f, s = at_(t, 92 * (-1) ** k, 0)
        g = W.unit(turned(d, UP * 0.4 + S * (-1) ** (k + 1)))
        c = d * R + d * 18
        chair(w, c, d, g, 0.86, (A, B)[k % 2])
        ph = -0.95 + 1.9 * k / (n - 1)
        moon(w, c + d * 182, d, g, 82, (lambda q, x, ph=ph: q > ph), 35, "moonlet", B if k % 2 == 0 else A)
        for e in (-1, 1):
            o = W.unit(g + np.cross(d, g) * 0.36 * e + d * 0.14)
            w.part = "face"
            w.plate(c + d * 182 + o * 91, o, d, (13, 11, 19), A if k % 2 == 0 else B)
        w.plate(c + d * 182 + W.unit(g - d * 0.32) * 91, g, np.cross(d, g), (12, 11, 32), A if k % 2 == 0 else B)
        if k == 0:                                                # and has a sandwich
            for m in range(3):
                w.part = "pot"
                w.plate(c + d * (104 + 13 * m) + g * 104, d, g, (52, 11, 40), W.BLUE if m != 1 else C)

    def clear(d, x, z):
        y = (d @ S) * R
        return d @ UP > 0.66 or abs(y) < 205

    def put(k, d, x, z):                                          # a rail of frocks, and stars putting theirs on
        f = turned(d, UP + S * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 3 == 0:
            for i in range(5):
                w.part = "rail"
                w.plate(c + d * 134 + f * 34 * (i - 2), d, f, (8, 8, 33), W.BLUE)
                for h in range(3):
                    w.part = "frock"
                    w.plate(c + d * (112 - 34 * h) + f * 34 * (i - 2), W.unit(s + d * 0.1), d, (17 + 7 * h, 11, 33), (C, B, A)[(i + k) % 3] if h != 1 else W.BLUE)
            for e in (-1, 1):
                for h in range(3):
                    w.part = "rail"
                    w.plate(c + d * (24 + 40 * h) + f * 88 * e, f, d, (10, 10, 39), W.BLUE)
        else:
            for m in range(5):
                a = math.tau * m / 5
                o = d * math.cos(a) + s * math.sin(a)
                w.part = "star"
                w.plate(c + d * 66 + o * 26, f, o, (26, 14, 46), C if k % 2 else A)
            w.part = "star"
            w.plate(c + d * 66 + f * 12, f, d, (22, 10, 22), W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 54, lambda d, i, h: ("board", (((A if (i // 2) % 3 == 0 else B) if d @ UP > 0.1 else (C if (i // 2) % 3 else B)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if q < math.pi else B) if int((lat + 1.6) * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "comb", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="moon")
    land.first(w, "face", "bulb", "pot", "puff", "dust", "glass", "folk", "ladder", "towel", "moonlet", "moon", "frame", "table", "chair", "star", "frock", "rail", "board", "core", "core")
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
    "whole": look(P(620, 640, 480), P(0, 0, 250), 104, UP),
    "mirror": look(P(520, -30, 320), P(-150, 0, 330), 104, UP),
    "puff": look(P(130, 330, 440), P(-120, 60, 330), 104, UP),
    "chair": look(P(-190, -480, 330), P(20, 0, 260), 106, UP),
    "month": look(at_(2.3, 330, 330)[0], at_(1.7, 0, 130)[0], 108, at_(2.0)[1]),
    "crescent": look(at_(1.25, -230, 240)[0], at_(0.98, 92, 190)[0], 102, at_(1.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lampions", "cytoplasm": ("Pockets", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Acherontia", "Charge", 4), ("Chauliodus", "Time", 4), ("Bathypterois", "Mass", 4), ("Wisp", "Space", 4), ("Actias", "Space", 4))]
HIVES = []

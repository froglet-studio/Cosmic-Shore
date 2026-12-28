"""A pit stop where a river gets its bends changed in under three seconds
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverpitstop"
SEED = 4954
NAME = "And She Is Away"
DESCRIPTION = "The river has come in to have its bends changed. There are fourteen people and a jack. Four new ones, they shout, and she is away."
ORIGIN = {
    "maker": "a river, on lap nine",
    "today": "fourteen people, who have practised",
    "needs": "a jack",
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


def bend(w, c, u, a, b, r, hue, part, wide=3, lift=0.0):
    """one bend, in the box it came in: it opens along b"""
    n = 9
    for i in range(n):
        t = -math.pi / 2 + math.pi * i / (n - 1)
        o = a * math.cos(t) + b * math.sin(t)
        v = b * math.cos(t) - a * math.sin(t)
        for j in range(wide):
            q = r + 30 * (j - (wide - 1) / 2)
            w.part = part
            w.plate(c + o * q + u * lift, u, v, (28, 18, math.pi * q / (n - 1) * 0.96), hue if (i + j) % 4 else W.BLUE)
        w.part = "bank"
        for e in (-1, 1):
            q = r + e * (15 * wide + 10)
            w.plate(c + o * q + u * (lift + 13), o, v, (27, 13, math.pi * q / (n - 1) * 0.94), W.BLUE if i % 3 == 0 else B)


def rest(w):
    def water(t, y, h, part="river"):
        for j in range(3):
            p, d, f, s = at_(t, y + 30 * (j - 1), h)
            w.part = part
            w.plate(p, d, f, (28, 16, 40), A if (round(t * 90) + j) % 5 else W.BLUE)
        for e in (-1, 1):
            p, d, f, s = at_(t, y + 55 * e, h + 12)
            w.part = "bank"
            w.plate(p, s * e, d, (39, 12, 27), B if round(t * 30) % 3 else W.BLUE)
    for i in range(73):                                           # she goes all the way round
        t = -math.pi + math.tau * i / 73
        if abs(t) < 0.60:
            continue
        water(t, 88 * math.sin(3 * t) * min(1, (abs(t) - 0.6) * 1.4), 16)
    Z = 96
    for i in range(16):                                           # up on the jack
        x = -300 + 40 * i
        for j in range(3):
            w.part = "river"
            w.plate(P(x, 30 * (j - 1), Z - 0.00042 * x * x), W.unit(UP + F * 0.0008 * x), F, (28, 18, 38), A if (i + j) % 5 else W.BLUE)
        if abs(x) < 40 or abs(abs(x) - 170) > 60:
            for e in (-1, 1):
                w.part = "bank"
                w.plate(P(x, 55 * e, Z + 13 - 0.00042 * x * x), S * e, UP, (38, 12, 28), B if i % 3 else W.BLUE)
    for x in (-170, 170):                                         # four new ones
        for e in (-1, 1):
            off = 0 if (x > 0) == (e > 0) else 46                 # those two are not quite on
            bend(w, P(x, (72 + off) * e, Z + 4), UP, S * e, F, 84, A, "bend")
            o = P(x * 1.2, 330 * e, low(abs(x) * 1.2, 330) + 6)   # the old ones, they had gone quite flat
            ou = W.unit(o)
            aa = W.unit(S * e - ou * float(S * e @ ou))
            bend(w, o, ou, aa, W.unit(np.cross(ou, aa)), 66, C, "old", 2)
            for m in range(3):                                    # with a gun each
                a = -1.0 + 1.0 * m
                q = P(x + 178 * math.sin(a), (92 + off + 150 * math.cos(a)) * e, 0)
                xx, yy = float(q @ F), float(q @ S)
                g = W.unit(P(xx, yy, low(min(440, abs(xx)), min(330, abs(yy)))))
                ff = turned(g, -S * e * math.cos(a) - F * math.sin(a))
                w.part = "folk"
                person(w, g * (R + 16), g, ff, (C, C, B)[m], (C, B, C)[m], (1.4, 1.4), 1.15)
                w.part = "gun"
                w.plate(g * (R + 84) + ff * 48, g, ff, (13, 17, 43), W.BLUE)
    for e in (-1, 1):                                             # the jack
        for m in range(5):
            w.part = "jack"
            w.plate(P(e * 24 * (1 if m % 2 else -1) * 0.6, 0, 18 + 15 * m), F, W.unit(S + UP * 0.34 * e * (-1) ** m), (15, 14, 88), C)
    for m in range(9):
        w.part = "jack"
        w.plate(P(330, 0, low(330, 0) + 24 + 26 * m) + F * 9 * m, F, UP, (14, 14, 27), C if m % 2 else W.BLUE)
    p, d, f, s = at_(1.02, 0, 14)                                 # with a lollipop: not yet
    w.part = "folk"
    person(w, p + s * 96, d, -f, B, C, (2.4, 1.2), 1.3)
    for m in range(7):
        w.part = "sign"
        w.plate(p + s * 40 + d * (24 + 31 * m), f, d, (11, 11, 30), W.BLUE)
    hoop(w, p + s * 40 + d * 288, f, d, 22, 7, 14, 41, (C,), tilt=0)
    hoop(w, p + s * 40 + d * 288, f, d, 55, 14, 15, 23, (W.BLUE, C), tilt=0)
    for i in range(9):                                            # the wall, with everybody's sums on
        for h in range(3):
            g = W.unit(P(44 * (i - 4), -402, low(abs(44 * (i - 4)), 402)))
            w.part = "wall"
            w.plate(g * (R + 24 + 37 * h), W.unit(S - g * float(S @ g)), g, (42, 13, 35), (B, W.BLUE, C)[h] if (i + h) % 4 else A)
    for r in range(4):                                            # everybody else is up here
        for i in range(12):
            t = -0.62 + 1.24 * i / 11
            g = W.unit(UP * math.cos(t) * 0.50 + F * math.sin(t) * 0.62 + S * (0.80 + 0.12 * r))
            p = g * (R + 24 + 40 * r)
            sd = W.unit(F - g * float(F @ g))
            w.part = "stand"
            w.plate(p, g, sd, (43, 14, 50), B if (i + r) % 3 else W.BLUE)
            w.plate(p + g * 25, W.unit(np.cross(sd, g)), g, (22, 20, 33), (C, A, W.BLUE)[(i * 5 + r) % 3])
            w.plate(p + g * 50, W.unit(np.cross(sd, g)), g, (16, 16, 17), (W.BLUE, C, B)[(i + r) % 3])
    p, d, f, s = at_(-1.0, 0, 14)                                 # that is for afterwards
    for m in range(8):
        w.part = "sign"
        w.plate(p - s * 118 + d * (20 + 32 * m), f, d, (10, 10, 31), W.BLUE)
    for m in range(6):
        for j in range(4):
            w.part = "flag"
            w.plate(p + s * (-92 + 29 * m) + d * (258 - 29 * j + 9 * math.sin(1.1 * m)), W.unit(f + s * 0.4 * math.cos(1.1 * m)), d, (27, 9, 27), W.BLUE if (m + j) % 2 else C)

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        y = float(d1 @ S) * R
        return d1 @ UP > 0.34 or abs(y - 88 * math.sin(3 * t)) < 105 or d1 @ S > 0.72 and d1 @ UP > -0.05

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if k % 3 == 0:                                            # tyres, only they are not
            for h in range(3):
                w.part = "tyre"
                hoop(w, c1 + d1 * (15 + 25 * h), d1, f1, 37, 9, 23, 21, (C, C, W.BLUE) if h % 2 else (B, B, W.BLUE), tilt=0, off=h % 2)
        else:
            d, f, c = d1, f1, c1
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 100, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if (h // 3) % 2 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "cog", "flags", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "gun", "sign", "folk", "flag", "bend", "river", "old", "bank", "jack", "wall", "stand", "tyre", "tree", "land", "core", "core")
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
    "whole": look(P(560, -640, 560), P(0, 0, 60), 104, UP),
    "jack": look(P(330, 150, 220), P(0, 0, 80), 108, UP),
    "crew": look(P(-30, -400, 230), P(130, -100, 70), 106, UP),
    "over": look(P(0, -20, 640), P(0, 0, 60), 104, F),
    "sign": look(P(60, -40, 230), at_(1.02, 40, 170)[0], 104, UP),
    "flag": look(at_(-1.75, 70, 250)[0], at_(-0.9, 0, 130)[0], 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bunting", "cytoplasm": ("Workbench", "streams"), "sky": "Neighbour"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []

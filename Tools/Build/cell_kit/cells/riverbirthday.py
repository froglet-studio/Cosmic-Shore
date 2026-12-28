"""A river's thousandth birthday, and every bridge it has ever had has come back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverbirthday"
SEED = 4841
NAME = "They Have All Come Back for It"
DESCRIPTION = "The river is a thousand today and all of its bridges have come, the ones that fell down as well. The first one was only a tree and is very proud. The two halves of the wooden one still do not speak. There is a cake, and the river can not blow."
ORIGIN = {
    "maker": "a river, for a thousand years",
    "today": "all of its bridges",
    "needs": "the two halves to sit apart",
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



def bed(t):
    return 40 * math.sin(3 * t)


def rise(d):
    t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
    return R + 20 + 24 * smooth(96, 150, abs(y - bed(t)))


def spot(t, y, z):
    c, d, f, s = at_(t, bed(t) + y, 0)
    return d * (R + 44 + z), d, f, s


def eyes(w, p, o, u, k, hue, shut=False):
    q = np.cross(u, o)
    for e in (-1, 1):
        w.part = "face"
        if shut:
            w.plate(p + q * 26 * e * k, o, q, (8 * k, 12, 29 * k), hue)
        else:
            w.plate(p + q * 26 * e * k, o, u, (24 * k, 11, 26 * k), W.BLUE)
            w.plate(p + q * 26 * e * k + o * 8, o, u, (11 * k, 9, 13 * k), hue)
    for m in range(3):
        w.plate(p + q * 14 * (m - 1) * k - u * (31 - 4 * abs(m - 1)) * k, o, W.unit(q + u * 0.25 * (m - 1)), (9 * k, 11, 15 * k), hue)


def mat(w, t, y, hue):
    for i in range(3):
        for j in range(3):
            c, d, f, s = spot(t + 0.075 * (i - 1), y + 44 * (j - 1), 6)
            w.part = "cloth"
            w.plate(c, d, f, (42, 9, 34), hue if (i + j) % 2 else W.BLUE)


def stone(w, t, hue, k=1.0):
    """an arch, with its back up"""
    c, d, f, s = spot(t, 0, 0)
    n = 17
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        o = s * math.cos(a) + d * math.sin(a) * 1.12
        for h in range(2):
            for g in (-1, 1):
                r = (150 + 41 * h) * k
                w.part = "bridge"
                w.plate(c + o * r + f * 26 * g - d * 6, W.unit(o), f, (math.pi * r / n * 0.98, 38, 50), hue if (i + h) % 4 else W.BLUE)
    for i in range(9):                                            # the road over it
        a = math.pi * (i + 1.5) / 11
        o = s * math.cos(a) + d * math.sin(a) * 1.12
        for g in (-1, 1):
            w.part = "bridge"
            w.plate(c + o * 222 * k + f * 45 * g, f, W.unit(np.cross(o, f)), (24, 13, 52), W.BLUE if i % 2 else hue)
    eyes(w, c + d * 190 * 1.12 * k - f * 58, -f, d, 1.0, B if hue != B else C, True)
    hat(w, c + d * 268 * k, d, f, 1.25, A if hue != A else B)
    for e in (-1, 1):
        mat(w, t, 170 * k * e, A if hue != A else B)


def hat(w, c, d, f, k, hue):
    for h, q in enumerate((24, 16, 7)):
        w.part = "hat"
        hoop(w, c + d * (14 + 27 * h) * k, d, f, q * k, max(5, 8 - h), 28 * k, 9, (hue, W.BLUE) if h != 1 else (hue,), tilt=0.28, off=h % 2)
    w.plate(c + d * 92 * k, d, f, (17 * k, 17 * k, 17 * k), W.BLUE)


def cables(w, t, hue):
    """the new one"""
    c, d, f, s = spot(t, 0, 0)
    for i in range(11):
        for g in (-1, 1):
            w.part = "bridge"
            w.plate(c + s * 42 * (i - 5) + d * (96 - 0.0011 * (42 * (i - 5)) ** 2) + f * 24 * g, d, s, (46, 15, 41), hue if i % 4 else W.BLUE)
    for e in (-1, 1):
        for g in (-1, 1):
            for h in range(7):
                w.part = "bridge"
                w.plate(c + s * 128 * e + f * (62 - 5 * h) * g + d * (20 + 44 * h), f, d, (28, 24, 43), hue if h % 3 else W.BLUE)
            top = c + s * 128 * e + f * 34 * g + d * 306
            for m in range(4):
                for q in (-1, 1):
                    end = c + s * (128 * e + 36 * (m + 0.8) * q) + f * 45 * g + d * 100
                    v = W.unit(end - top)
                    L = float(np.linalg.norm(end - top))
                    n = max(1, round(L / 70))
                    for z in range(n):
                        w.part = "cable"
                        w.plate(top + v * L * (z + 0.5) / n, f, v, (5, 5, L / n * 0.97), C if hue != C else A)
        w.part = "bridge"
        w.plate(c + s * 128 * e + d * 296, d, f, (32, 24, 90), hue)
        hat(w, c + s * 128 * e + d * 312, d, f, 0.9, C if hue != C else A)
        mat(w, t, 196 * e, C if hue != C else A)
    eyes(w, c + s * 128 - f * 72 + d * 232, -f, d, 0.72, B if hue != B else C)


def draw(w, t, hue, up=1.12):
    """it does this at every party"""
    c, d, f, s = spot(t, 0, 0)
    for e in (-1, 1):
        for h in range(4):
            for g in (-1, 1):
                w.part = "bridge"
                w.plate(c + s * 178 * e + f * 48 * g + d * (12 + 44 * h), f, d, (76, 22, 43), hue if (h + g) % 3 else W.BLUE)
                w.plate(c + s * (178 + 38 * g) * e + d * (12 + 44 * h), s, d, (76, 13, 43), hue)
        for h in range(2):
            w.part = "roof"
            hoop(w, c + s * 178 * e + d * (204 + 36 * h), d, f, 54 - 25 * h, 8 - 2 * h, 42, 13, (C if hue != C else B, W.BLUE), tilt=0.6)
        v = W.unit(-s * e * math.cos(up) + d * math.sin(up))
        for i in range(5):
            for g in (-1, 1):
                w.part = "leaf"
                w.plate(c + s * 128 * e + d * 84 + v * (20 + 41 * i) + f * 24 * g, np.cross(v, f), v, (46, 14, 40), (B if hue != B else A) if i % 2 else W.BLUE)
        mat(w, t, 236 * e, B if hue != B else C)
        eyes(w, c + s * 178 * e - f * 66 + d * 122, -f, d, 0.72, B if hue != B else C)


def trying(w, t, hue):
    """the two halves do not speak"""
    c, d, f, s = spot(t, 0, 0)
    for e, n in ((-1, 5), (1, 3)):
        for i in range(n):
            for g in (-1, 1):
                w.part = "bridge"
                w.plate(c + s * e * (176 - 40 * i) + d * (92 + 7 * i) + f * 22 * g, W.unit(d + s * e * 0.12), s, (42, 15, 39), hue if i % 3 else W.BLUE)
        for h in range(3):
            w.part = "bridge"
            hoop(w, c + s * e * 176 + d * (4 + 34 * h), d, f, 38, 8, 33, 12, (hue, hue, W.BLUE), tilt=0, off=h % 2)
        for m in range(4):                                        # fingers
            w.part = "leaf"
            w.plate(c + s * e * (176 - 40 * n + 2) + d * (92 + 7 * n) + f * 14 * (m - 1.5), d, s, (10, 12, 34), W.BLUE)
        eyes(w, c + s * e * 176 - f * 46 + d * 58, -f, d, 0.62, B if hue != B else C)
        hat(w, c + s * e * 176 + d * 112, d, f, 0.9, A if hue != A else C)
        mat(w, t, 206 * e, A if hue != A else C)


def rest(w):
    kinds = ((0.0, stone, C, 1.12), (0.56, cables, B, 0), (1.12, draw, A, 0), (1.68, stone, B, 1.0), (2.24, trying, C, 0), (2.80, cables, A, 0), (3.36, stone, C, 1.0),
             (3.92, draw, B, 0), (4.48, trying, A, 0), (5.04, stone, A, 1.0), (5.72, trying, B, 0))
    for t, fn, hue, k in kinds:
        fn(w, t, hue, k) if k else fn(w, t, hue)
    c, d, f, s = at_(-0.30, bed(-0.30), 0)                        # there is a cake, on a raft
    b = d * (R + 52)
    for h, r in enumerate((92, 68, 44)):
        for m in range(2):
            w.part = "cake"
            hoop(w, b + d * (14 + 26 * m + 54 * h), d, f, r, round(math.tau * r / 36), 25, 13, (C,) if m == 0 else (W.BLUE, B), tilt=0, off=m)
        n = max(5, round(math.tau * r * 0.72 / 36))
        for j in range(n):
            a = math.tau * j / n
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "cake"
            w.plate(b + d * (56 + 54 * h) + o * r * 0.74, d, o, (33, 9, r * 0.50), W.BLUE if j % 3 else C)
    for m in range(9):                                            # and the river can not blow
        a = math.tau * m / 9
        o = f * math.cos(a) + s * math.sin(a)
        r = 30 if m % 3 == 0 else 58 if m % 3 == 1 else 82
        z = 168 if r == 30 else 114 if r == 58 else 60
        w.part = "candle"
        w.plate(b + o * r + d * (z + 20), f, d, (8, 8, 38), A)
        w.part = "flame"
        w.plate(b + o * r + d * (z + 52), f, d, (13, 9, 21), C)
    for k in range(9):
        t = 0.25 + 0.68 * k
        c, d, f, s = spot(t, 292 * (-1) ** k, 0)
        w.part = "guest"
        person(w, c, d, -s * (-1) ** k, (A, B, C)[k % 3], (C, A, B)[k % 3], (2.9, 0.4) if k % 2 else (1.4, 1.4), 1.1)
    c, d, f, s = spot(-0.62, 0, 0)                                # the first one was only a tree
    for m in range(10):
        r = 25 - 1.3 * m
        w.part = "log"
        hoop(w, c + s * 41 * (m - 4.5) + d * 18, s, d, r, 7, 40, 11, (B, B, W.BLUE), tilt=0, off=m % 2)
    for m in range(5):
        v = W.unit(d * 0.8 + s * 0.5 + f * 0.7 * (-1) ** m)
        w.part = "log"
        w.plate(c + s * (92 + 22 * m) + d * 44 + v * 16, f, v, (9, 9, 40), B)
        w.plate(c + s * (92 + 22 * m) + d * 52 + v * 44, v, f, (31, 9, 31), C)
    eyes(w, c - s * 60 - f * 30 + d * 26, -f, d, 0.62, C)
    hat(w, c - s * 60 + d * 42, d, f, 0.9, A)
    for i in range(130):                                          # the river does not mind
        t = math.tau * (i + 0.5) / 130
        c, d, f, s = at_(t, bed(t), 0)
        g = W.unit(at_(t + 0.02, bed(t + 0.02), 0)[0] - c)
        q = np.cross(d, g)
        for j in range(4):
            w.part = "stream"
            w.plate(d * (R + 26 + 4 * math.sin(i + j)) + q * 40 * (j - 1.5), d, g, (38, 10, 22), A if (i // 2 + j) % 4 else W.BLUE)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return abs(y - bed(t)) < 300

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.5 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 4 == 0:                                            # balloons
            orb(w, c + d * 168, d, f, 44, ((C,), (C, W.BLUE)) if k % 8 else ((B,), (B, W.BLUE)), "gym", 5, 31)
            for m in range(3):
                w.part = "string"
                w.plate(c + d * (24 + 38 * m), f, W.unit(d + s * 0.12 * (-1) ** m), (5, 5, 37), W.BLUE)
        elif k % 4 == 2:                                          # presents
            for m in range(3):
                q = c + s * 58 * (m - 1) + f * 9 * (-1) ** m
                z = (46, 62, 38)[(m + k) % 3]
                w.part = "gift"
                w.plate(q + d * z / 2, d, f, (46, z, 46), (A, B, C)[(m + k) % 3])
                w.plate(q + d * (z + 5), d, f, (12, 6, 50), W.BLUE)
                for e in (-1, 1):
                    w.plate(q + d * (z + 15) + s * 11 * e, W.unit(d + s * 0.6 * e), f, (18, 6, 14), W.BLUE)
        else:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2 == (k // 4) % 2], (C, A)[(k // 2) % 2], 1 + (k // 2) % 2, 0.95, C)
    spread(w, 96, clear, put)
    ground(w, rise, 52, lambda d, i, h: None if abs((d @ S) * R - bed(math.atan2(d @ F, d @ UP))) < 84 else ("land", ((C if (h // 3) % 2 else B) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "crown", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="candle")
    land.first(w, "face", "flame", "candle", "hat", "cake", "guest", "string", "log", "cable", "leaf", "roof", "bridge", "cloth", "gift", "gym", "window", "door", "house", "stream", "land", "core", "core")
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
    "whole": look(at_(-0.75, 620, 520)[0], at_(0.1, 0, 90)[0], 104, at_(-0.2)[1]),
    "under": look(spot(-0.45, 20, 60)[0], spot(0.4, 0, 110)[0], 110, at_(0.0)[1]),
    "cake": look(spot(-0.78, 90, 270)[0], spot(-0.2, 0, 90)[0], 104, at_(-0.4)[1]),
    "cables": look(spot(0.30, -150, 300)[0], spot(0.66, 60, 130)[0], 108, at_(0.5)[1]),
    "draw": look(spot(0.80, 20, 150)[0], spot(1.3, 0, 150)[0], 106, at_(1.1)[1]),
    "try": look(spot(1.94, -190, 260)[0], spot(2.3, 0, 80)[0], 104, at_(2.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Hewasinvited", "cytoplasm": ("Birdsong", "streams"), "sky": "Doyouneedahand"}
FLORA = [
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "WaterHyacinth", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Salamander", "Space", 4), ("Tadpole", "Charge", 4), ("Sunbittern", "Time", 4), ("Podiceps", "Mass", 4), ("Gharial", "Mass", 2))]
HIVES = []

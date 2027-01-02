"""A volcano that has lost its voice and is wearing a scarf
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "volcanosneezes"
SEED = 4878
NAME = "It Is Not to Talk Until Tuesday"
DESCRIPTION = "The volcano has lost its voice. It has a scarf round its neck a mile long and a nurse with a very big spoon. It is writing it all down on a slate."
ORIGIN = {
    "maker": "a volcano, for shouting with",
    "today": "a scarf, from its aunt",
    "needs": "a spoon of something pink",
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


PROF = ((0, 330), (42, 306), (84, 281), (126, 256), (168, 231), (210, 207), (252, 184), (294, 163), (336, 144), (378, 128), (420, 117), (462, 112))


def wide(z):
    return float(np.interp(z, [p[0] for p in PROF], [p[1] for p in PROF]))


def rest(w):
    for h, (z, r) in enumerate(PROF):                             # it is a big one
        if 270 < z < 360:
            continue
        k = max(8, round(math.tau * r / 54))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k
            o = F * math.cos(a) + S * math.sin(a)
            sl = 25 if z < 380 else 11
            n = W.unit(o * 42 + UP * sl)
            gully = (i * (1 + h % 2)) % 7 == 0 and h < 7
            w.part = "hill"
            w.plate(UP * (R + 30 + z) + o * r - o * (10 if gully else 0), n, W.unit(UP * 42 - o * sl), (math.tau * r / k * 0.96, 17, 49), W.BLUE if gully or (3 * i + h) % 13 == 0 else B)
    for i in range(16):                                           # it opens its mouth and nothing comes out
        a = math.tau * i / 16
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "lip"
        w.plate(UP * (R + 526) + o * 112, UP, np.cross(UP, o), (29, 21, 43), C)
    for h in range(3):
        for i in range(12):
            a = math.tau * (i + 0.5 * (h % 2)) / 12
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "throat"
            w.plate(UP * (R + 500 - 44 * h) + o * (88 - 8 * h), o, UP, (math.tau * (88 - 8 * h) / 12 * 0.95, 11, 42), C)
    for m in range(3):                                            # only a very small one
        puff(w, UP * (R + 590 + 60 * m) + F * 26 * m, UP, F, 21 + 9 * m, W.BLUE, "smoke", m, 0.8, 9, W.BLUE)
    for t in range(3):                                            # the scarf, and it goes round three times
        for i in range(30):
            a = math.tau * (i + 0.5 * (t % 2)) / 30
            o = F * math.cos(a) + S * math.sin(a)
            r = wide(272 + 34 * t) + 42 + 7 * math.sin(3 * a + t)
            w.part = "scarf"
            w.plate(UP * (R + 290 + 40 * t + 7 * math.sin(2 * a + 2 * t)) + o * r, o, np.cross(UP, o), (39, 27, math.tau * r / 30 * 0.96), (A if (i // 3) % 2 else C) if i % 3 else W.BLUE)
    for e, l in ((-1, 30), (1, 22)):                              # and then the ends come down, a mile of them
        for i in range(l):
            a0 = 0.42 * e
            o = F * math.cos(a0) + S * math.sin(a0)
            z = 262 - 40 * i
            if z > 8:
                c = UP * (R + 30 + z) + o * (wide(z) + 34)
                n = W.unit(o * 42 + UP * 25)
                g = W.unit(UP * 42 - o * 25)
            else:
                j = i - 7
                th = (330 + 74 + 41 * j) / R
                y = e * (170 + 40 * math.sin(0.4 * j))
                c0, n, f1, s1 = at_(th, y, 30)
                c, g = c0, f1
            q = np.cross(n, g)
            for m in range(3):
                w.part = "scarf"
                w.plate(c + q * 37 * (m - 1), n, g, (36, 13, 39), (A if (i // 2) % 2 else C) if m != 1 or i % 4 else W.BLUE)
        for m in range(6):
            w.part = "scarf"
            w.plate(c + g * 46 * (1 if z <= 8 else -1) + q * 19 * (m - 2.5), n, g, (9, 9, 44), W.BLUE)
    for e in (-1, 1):                                             # it feels sorry for itself
        o = W.unit(F + S * 0.42 * e)
        z = 420
        c = UP * (R + 30 + z) + o * (wide(z) + 19)
        w.part = "face"
        w.plate(c, o, UP, (27, 15, 37), W.BLUE)
        w.plate(c + UP * 34 + o * 2, o, W.unit(np.cross(UP, o) * e - UP * 0.5), (14, 15, 50), C)
    for m in range(5):
        a = 0.17 * (m - 2)
        o = W.unit(F + S * a)
        w.part = "face"
        w.plate(UP * (R + 398 - 5 * (m - 2) ** 2) + o * 144, o, np.cross(UP, o), (13, 14, 21), C)
    q = W.unit(P(150, -372, low(150, -372)))                      # a nurse, with a very big spoon
    fq = turned(q, UP)
    sq = np.cross(q, fq)
    w.part = "nurse"
    person(w, q * (R + 12), q, fq, A, C, (0.3, 1.6), 3.0)
    sp = [q * (R + 214) + fq * 40 + sq * 40, P(196, -210, 352), P(178, -100, 420)]
    tube(w, sp, 12, (C, C, W.BLUE), "spoon", 26)
    for h in range(3):
        w.part = "spoon"
        hoop(w, P(168, -52, 412 + 15 * h), UP, F, (17, 34, 44)[h], (6, 10, 12)[h], 20, 11, (C,), tilt=(1.4, 0.9, 0.4)[h], off=h % 2)
    w.part = "spoon"
    for m in range(7):
        a = 2.4 * m
        w.plate(P(168, -52, 446) + (F * math.cos(a) + S * math.sin(a)) * 11 * math.sqrt(m), UP, F, (18, 10, 18), A)
    d = W.unit(P(290, 292, low(290, 292)))                        # it is writing it all down on a slate
    g = turned(d, F + S * 0.3)
    q1 = np.cross(d, g)
    v = W.unit(d + g * -0.22)
    nn = W.unit(np.cross(q1, v)) * 1.0
    if nn @ g < 0:
        nn = -nn
    for a in range(6):
        for h in range(5):
            w.part = "slate"
            w.plate(d * (R + 62) + v * 40 * h + q1 * 40 * (a - 2.5), nn, v, (39, 13, 39), A)
    for a in range(7):
        for h in (-1, 5):
            w.part = "frame"
            w.plate(d * (R + 62) + v * (40 * h + (10 if h < 0 else -10)) + q1 * 38 * (a - 3), nn, q1, (17, 23, 36), C)
    for h in range(5):
        for e in (-1, 1):
            w.part = "frame"
            w.plate(d * (R + 62) + v * 40 * h + q1 * 130 * e, nn, v, (17, 23, 38), C)
    for h in range(4):
        for a in range((6, 5, 6, 3)[h]):
            w.part = "chalk"
            w.plate(d * (R + 78) + v * 38 * (3 - h + 0.4) + q1 * (31 * (a - 2.5) + 5 * math.sin(3 * a + h)) + nn * 12, nn, W.unit(q1 + v * (0.9 if (a + h) % 2 else -0.6)), (7, 6, 25), W.BLUE)
    tube(w, [UP * (R + 262) + W.unit(F * 0.5 + S) * 232, P(172, 330, 262), P(262, 330, 196)], 25, (B, B, W.BLUE), "arm", 27)
    tube(w, [P(262, 330, 196), P(330, 300, 128)], 9, (C, W.BLUE), "arm", 18)
    for i in range(7):                                            # the others are keeping the noise down
        a = 0.9 + 0.77 * i
        d = W.unit(-UP * 0.16 + F * math.cos(a) + S * math.sin(a))
        if d @ F > 0.45:
            continue
        g = turned(d, UP)
        k = 0.9 + 0.2 * (i % 3)
        for h in range(6):
            r = (112 - 16 * h) * k
            w.part = "small"
            hoop(w, d * (R + 34 + 38 * h), d, g, r, round(math.tau * r / 40), 42, 13, (B, B, W.BLUE) if i % 2 else (A, A, W.BLUE), tilt=0.42, off=h % 2)
        for e in (-1, 1):
            w.part = "face"
            w.plate(d * (R + 164) + W.unit(g + np.cross(d, g) * 0.4 * e) * (68 * k + 11), g, np.cross(d, g), (9, 11, 22), C)
        w.plate(d * (R + 124) + g * (84 * k + 13), g, d, (12, 11, 50), C)

    def clear(d, x, z):
        return d @ UP > 0.42 or (d @ F > 0 and abs(d @ S) * R < 290) or d @ UP > -0.42 and d @ UP < 0.12 and d @ F < 0.5

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 2, d, f, (A, W.BLUE)[k % 2], C, 1 + k % 3 // 2, 1.0, B)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 112, clear, put)
    ground(w, rise, 52, lambda d, i, h: None if d @ UP > 0.86 else ("land", ((A if (h // 3) % 2 else C)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6 + (int(q * 4) % 2) * 0.5) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "leaf", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="teapot")
    land.first(w, "chalk", "face", "frame", "slate", "spoon", "nurse", "lip", "arm", "scarf", "throat", "smoke", "small", "hill", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(760, -330, 480), P(0, 0, 230), 108, UP),
    "face": look(P(420, 40, 470), P(0, 0, 370), 100, UP),
    "spoon": look(P(300, -330, 330), P(60, -20, 400), 108, UP),
    "slate": look(P(500, 360, 200), P(290, 292, 120), 104, UP),
    "scarf": look(at_(1.75, 0, 190)[0], P(120, 0, 200), 108, at_(1.3)[1]),
    "throat": look(P(150, 60, 690), P(0, 0, 420), 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Cinders", "layers"), "sky": "Smoke"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Mass", 4), ("Ailurus", "Time", 4), ("Panda", "Charge", 2), ("Olm", "Space", 4), ("Stag", "Time", 2))]
HIVES = []

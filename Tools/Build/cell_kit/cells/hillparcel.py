"""A hill wrapped up as a present, with one corner torn open
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillparcel"
SEED = 4913
NAME = "It Is a Hill, Isn't It"
DESCRIPTION = "They have wrapped it up with a bow on, and a label. You can tell what it is from the shape. It is a hill, says everybody, and it has had to look surprised for an hour."
ORIGIN = {
    "maker": "a hill, that has been in the cupboard since August",
    "today": "paper, with stripes on",
    "needs": "everybody to say what can it be",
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


AT = 0.55                                                         # where the corner has come off


def skin(z):
    """how wide the hill is at z"""
    return 262 * (1 - (z / 455) ** 1.5) + 30


def party(w, d, k, hue):
    """a guest, with a hat on"""
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 22)
    for h in range(5):
        r = (52 - 9 * h) * k
        w.part = "guest"
        hoop(w, c + d * 28 * h * k, d, f, r, max(5, round(math.tau * r / 34)), 31 * k, 12, (hue, hue, W.BLUE), tilt=0.35, off=h % 2)
    for h in range(3):
        r = (24 - 8 * h) * k
        w.part = "hat"
        hoop(w, c + d * (146 + 24 * h) * k, d, f, r, max(4, round(math.tau * r / 20)), 25 * k, 8, (C, W.BLUE) if h % 2 else (C,), tilt=0.3, off=h % 2)
    for e in (-1, 1):
        w.part = "face"
        w.plate(c + d * 92 * k + f * 38 * k + s * 13 * e * k, f, d, (13 * k, 9, 21 * k), W.BLUE)
    return c, f, s


def rest(w):
    n = 12
    for h in range(n):
        z = 456 * (h + 0.5) / n
        r = skin(z)
        dz = 456 / n
        dr = skin(z + 10) - skin(z - 10)
        lean = math.atan2(-dr, 20)
        m1 = max(8, 2 * round(math.tau * r / 80))
        base = P(0, 0, z - 24)
        for i in range(m1):
            a = math.tau * (i + 0.5) / m1
            o = F * math.cos(a) + S * math.sin(a)
            t = np.cross(UP, o)
            nn = W.unit(o * math.cos(lean) + UP * math.sin(lean))
            q = (a - AT + math.pi) % math.tau - math.pi
            v = W.unit(np.cross(t, nn))
            v = v if v @ UP > 0 else -v
            low_ = z > 455 * 0.2 and z < 455 * 0.72
            gap = 0.44 + 0.13 * (-1) ** h
            tall = dz / max(0.35, math.cos(lean))
            if low_ and abs(q) < gap:
                continue
            band = min(abs((a - AT - 0.8 - g * math.pi / 2 + math.pi) % math.tau - math.pi) for g in range(4)) * r < 27
            w.part = "ribbon" if band else "paper"
            w.plate(base + o * (r + (9 if band else 0)), nn, v, (math.tau * r / m1 * 0.95, 15 if band else 11, min(tall, 58) * 0.96), C if band else ((B if int(a / math.tau * 24) % 2 else W.BLUE)))
            if low_ and abs(q) < gap + 0.24:                      # and that is the paper, hanging off
                w.part = "torn"
                e = 1 if q > 0 else -1
                w.plate(base + o * (r + 36) + t * e * 10, W.unit(nn * 0.5 + t * e * 0.8), W.unit(v + o * 0.3 * (-1) ** h), (44, 8, 42), B if h % 2 else W.BLUE)
    for h in range(9):                                            # it is a hill, isn't it
        z = 456 * (h + 1.6) / 12
        r = skin(z) - 42
        for i in range(5):
            a = AT + 0.24 * (i - 2)
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "hill"
            w.plate(P(0, 0, z - 24) + o * r, W.unit(o + UP * 0.5), np.cross(UP, o), (43, 13, 0.24 * r * 0.95), A if (h + i) % 5 else W.BLUE)
    o = F * math.cos(AT) + S * math.sin(AT)
    t = np.cross(UP, o)
    for e in (-1, 1):                                             # it has had to look surprised for an hour
        c = P(0, 0, 236) + o * (skin(260) - 22) + t * 44 * e
        w.part = "face"
        w.plate(c, W.unit(o + UP * 0.4), UP, (36, 13, 46), W.BLUE)
        w.plate(c + o * 12 - UP * 4, W.unit(o + UP * 0.4), UP, (16, 11, 19), B)
        w.plate(c + UP * 50 - o * 14, W.unit(o + UP * 0.4), W.unit(t * e - UP * 0.35), (10, 14, 42), C)
    hoop(w, P(0, 0, 150) + o * (skin(172) - 20), W.unit(o + UP * 0.3), UP, 20, 7, 18, 11, (C,), tilt=0)
    for i in range(5):                                            # there are still sheep on it
        a = AT + 0.17 * (i - 2)
        o1 = F * math.cos(a) + S * math.sin(a)
        w.part = "sheep"
        c = P(0, 0, 96 + 8 * (i % 2)) + o1 * (skin(110) - 8)
        w.plate(c, W.unit(UP + o1 * 0.4), np.cross(UP, o1), (20, 20, 28), W.BLUE)
        w.plate(c + np.cross(UP, o1) * 19 + UP * 4, W.unit(UP + o1 * 0.4), np.cross(UP, o1), (11, 11, 12), C)
    tp = P(0, 0, 462)                                             # the bow
    orb(w, tp + UP * 12, UP, F, 34, ((C,), (C, W.BLUE)), "bow", 5, 25)
    for i in range(6):
        a = math.tau * i / 6 + 0.3
        o1 = F * math.cos(a) + S * math.sin(a)
        t1 = np.cross(UP, o1)
        for m in range(11):
            b1 = math.tau * (m + 0.5) / 11
            q = o1 * 78 * (1 - math.cos(b1)) + UP * 46 * math.sin(b1) + UP * 15 * (1 - math.cos(b1))
            v = W.unit(o1 * 78 * math.sin(b1) + UP * 46 * math.cos(b1) + UP * 15 * math.sin(b1))
            w.part = "bow"
            w.plate(tp + UP * 18 + o1 * 14 + q, np.cross(t1, v), v, (44, 9, 39), C if m % 4 else W.BLUE)
    for m in range(4):                                            # and a label, it does not say who from
        w.part = "label"
        w.plate(P(0, 0, 366) - o * 172 + UP * -34 * m - o * 16 * m, W.unit(-o + UP * 0.3), UP, (92, 9, 33), W.BLUE)
        if m:
            w.plate(P(0, 0, 366) - o * 184 - UP * 34 * m - o * 16 * m, W.unit(-o + UP * 0.3), t, (6, 6, 62 - 14 * m), B)
    for i in range(11):                                           # everybody has come
        a = AT + (i - 5) * 0.235
        r = 1.02 + 0.10 * (i % 2)
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        c, f, s = party(w, d, 1.0 + 0.12 * (i % 3), (A, C, A, W.BLUE)[i % 4])
        if i % 3 == 0:                                            # one of those things that unrolls
            for m in range(4):
                w.part = "torn"
                w.plate(c + d * 72 + f * (56 + 24 * m), d, f, (14, 12, 23), C if m % 2 else B)
    for k in range(15):                                           # there are some others to do
        a = AT + math.pi - 1.5 + 0.21 * k
        r = 0.92 + 0.13 * (k % 3)
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        f = turned(d, UP + S * 0.6 * math.sin(2 * k))
        s = np.cross(d, f)
        q = 24 + 9 * (k * 5 % 3)
        c = d * (R + 24 + q)
        hue = (A, B, C)[k % 3]
        for v, x in ((f, s), (s, f)):
            for e in (-1, 1):
                w.part = "gift"
                w.plate(c + v * q * e, v, d, (q * 1.7, 9, q * 1.9), hue)
                w.part = "tape"
                w.plate(c + v * (q + 8) * e, v, d, (q * 0.4, 6, q * 1.9), W.BLUE)
        w.part = "gift"
        w.plate(c + d * q, d, f, (q * 1.9, 9, q * 1.9), hue)
        w.part = "tape"
        for e in (-1, 1):
            w.plate(c + d * (q + 17) + s * e * q * 0.4, W.unit(d + s * e * 0.6), W.unit(s * e - d * 0.6), (q * 0.4, 7, q * 0.8), C if hue != C else W.BLUE)

    def clear(d1, x, z):
        return d1 @ UP > 0.36

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", ((A if (h // 2) % 2 else C) if d1 @ UP < 0.86 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "parcel", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="toy")
    land.first(w, "face", "sheep", "label", "bow", "tape", "gift", "hat", "guest", "ribbon", "torn", "hill", "paper", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(560, 480, 400), P(0, 0, 200), 106, UP),
    "torn": look(P(420, 260, 270), P(60, 40, 210), 100, UP),
    "guests": look(P(250, 153, 400), P(460, 300, -160), 112, UP),
    "bow": look(P(230, -230, 640), P(0, 0, 440), 104, UP),
    "presents": look(P(-300, -400, 460), P(-400, -230, -120), 108, UP),
    "label": look(P(-480, -300, 330), P(-60, -40, 260), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Signforhim", "cytoplasm": ("Parade", "clumps"), "sky": "Alwaysasurprise"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Diplodocus", "Mass", 2), ("Stegosaur", "Time", 2), ("Tiger", "Space", 2), ("Kentrosaurus", "Charge", 2), ("Pachycephalosaurus", "Space", 2))]
HIVES = []

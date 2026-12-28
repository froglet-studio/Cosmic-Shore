"""A man who goes round putting the stars out with a very long pole
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "starsnuffer"
SEED = 4893
NAME = "He Does Leave One On for the Ships"
DESCRIPTION = "He comes round just before it gets light, with a ladder and a very long pole. He puts them out one at a time. He does leave one on for the ships."
ORIGIN = {
    "maker": "somebody with a very long pole",
    "today": "a great many stars",
    "needs": "a thermos",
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


def star(w, c, n, u, r, hue, lit):
    s = np.cross(n, u)
    for a in range(5):
        v = u * math.cos(math.tau * a / 5) + s * math.sin(math.tau * a / 5)
        q = np.cross(n, v)
        w.part = "star"
        w.plate(c + v * r * 0.66, n, v, (r * 0.34, 15, r * 0.62), hue)
        w.plate(c + v * r * 1.10, n, v, (r * 0.17, 12, r * 0.30), hue if not lit else W.BLUE)
        if lit:
            t = u * math.cos(math.tau * (a + 0.5) / 5) + s * math.sin(math.tau * (a + 0.5) / 5)
            w.part = "shine"
            w.plate(c + t * r, n, t, (r * 0.09, 7, r * 0.5), W.BLUE)
    w.part = "star"
    for e in (-1, 1):
        w.plate(c + n * 9 * e, n, u, (r * 0.5, 9, r * 0.5), W.BLUE if lit else hue)


def rest(w):
    d = W.unit(P(-40, 60, low(-40, 60)))                          # he comes round just before it gets light
    f = turned(d, F)
    s = np.cross(d, f)
    b = d * (R + 12)
    for e in (-1, 1):
        for h in range(4):
            w.part = "legs"
            w.plate(b + d * (24 + 42 * h) + s * 32 * e + f * (22 * e * (1 - h / 4)), f, d, (38, 36, 40), A)
        w.part = "legs"
        w.plate(b + d * 8 + s * 32 * e + f * (22 * e + 20), d, f, (42, 17, 82), B)
    for h in range(7):                                            # in a long coat, because of the time of year
        r = 92 - 5 * h
        w.part = "coat"
        for i in range(12):
            a = math.tau * (i + 0.5 * (h % 2)) / 12
            if h < 3 and abs(a) < 0.3 + 0.1 * (3 - h):
                continue
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(b + d * (110 + 41 * h) + o * r, W.unit(o + d * 0.12), d, (math.tau * r / 12 * 0.96, 14, 40), B if (i + h) % 6 else W.BLUE)
    for i in range(3):                                            # and a scarf
        w.part = "scarf"
        hoop(w, b + d * (392 + 9 * i), d, f, 60 - 6 * i, 10, 22, 14, (C, W.BLUE), tilt=0.4, off=i % 2)
    for i in range(6):
        w.part = "scarf"
        w.plate(b + d * (384 - 11 * i) - f * (62 + 33 * i) + s * 14 * math.sin(i), W.unit(d + f * 0.3 * math.cos(i)), f, (34, 10, 32), C if i % 2 else W.BLUE)
    h0 = b + d * 452
    orb(w, h0, d, W.unit(f + d * 0.6), 54, ((W.BLUE,), (W.BLUE, C)), "head", 6, 28)
    for q, (z, r, t) in enumerate(((34, 82, 1.45), (58, 54, 0.1), (92, 52, 0.0), (120, 30, 1.5))):
        w.part = "hat"
        hoop(w, h0 + W.unit(d - f * 0.3) * z, W.unit(d - f * 0.3), f, r, round(math.tau * r / 34), 34, 12, (B, W.BLUE) if q == 1 else (B,), tilt=t, off=q % 2)
    fc = W.unit(f + d * 0.6)
    uc = np.cross(fc, s)
    uc = uc if uc @ d > 0 else -uc
    for e in (-1, 1):
        w.part = "face"
        w.plate(h0 + W.unit(fc + s * 0.36 * e + uc * 0.1) * 61, fc, uc, (11, 10, 15), B)
        w.plate(h0 + W.unit(fc + s * 0.22 * e - uc * 0.42) * 62, fc, W.unit(s * e - uc * 0.4), (15, 13, 34), C)       # a moustache
    top = P(330, 40, 610)                                         # and a very long pole
    hold = b + d * 330 + f * 118
    v = W.unit(top - hold)
    L = float(np.linalg.norm(top - hold))
    n = 14
    for i in range(-4, n):
        w.part = "pole"
        w.plate(hold + v * L * (i + 0.5) / n, np.cross(v, s), v, (13, 13, L / n * 0.97), W.BLUE if i % 4 else A)
    for q, r in enumerate((13, 27, 40)):                          # the little hat on the end
        w.part = "snuff"
        hoop(w, top + v * 12 + UP * (30 - 24 * q), UP, F, r, 6 + 2 * q, 28, 10, (A,), tilt=0.55, off=q % 2)
    for e, k in ((1, 0), (-1, 1)):
        tube(w, [b + d * 372 + s * 58 * e, b + d * (318 - 20 * k) + s * 84 * e + f * 56, hold - v * 80 * k + s * 12 * e], 19, (B, B, W.BLUE), "coat", 22)
    tt = top - UP * 74 + v * 12                                   # this one is just going
    star(w, tt, F, UP, 46, C, 0)
    for i in range(5):
        w.part = "smoke"
        w.plate(tt + UP * (120 + 27 * i) + S * 17 * math.sin(1.4 * i), F, W.unit(UP + S * 0.8 * math.cos(1.4 * i)), (9, 7, 25), W.BLUE)
    for i in range(46):                                           # he has done these, and he has still got these to do
        z = 0.96 - 1.72 * i / 46
        a = 2.4 * i
        r = math.sqrt(1 - z * z)
        o = UP * z + (F * math.cos(a) + S * math.sin(a)) * r
        q = o * (R + 420 + 90 * math.sin(1.7 * i))
        if np.linalg.norm(q - top) < 170 or np.linalg.norm(q - h0) < 210:
            continue
        done = o @ F < 0.05
        n1 = W.unit(-o + F * 0.2)
        star(w, q, n1, turned(n1, UP if abs(o @ UP) < 0.9 else F), 40 + 12 * (i % 3), (B if i % 2 else A) if done else C, not done)
        for m in range(3):                                        # they do all hang from something
            w.part = "string"
            w.plate(q + o * (70 + 40 * m), F, o, (4, 4, 36), W.BLUE)
    d1 = at_(-1.32, 0, 0)[1]                                      # he does leave one on for the ships
    g = turned(d1, UP)
    star(w, d1 * (R + 300), g, d1, 92, C, 1)
    for i in range(12):
        a = math.tau * i / 12
        o = d1 * math.cos(a) + np.cross(d1, g) * math.sin(a)
        for m in range(2 + i % 2):
            w.part = "shine"
            w.plate(d1 * (R + 300) + o * (136 + 38 * m), g, o, (9, 7, 33), C if m % 2 else W.BLUE)
    for i in range(6):                                            # there they go
        k0, d2, f2, s2 = at_(-1.32 + 0.21 * (i - 2.5), 150 * math.sin(1.9 * i), 0)
        g2 = turned(d2, d1 - d2 + 0.0001 * f2)
        q2 = np.cross(d2, g2)
        for m in range(5):
            x = (m - 2) / 2
            for e in (-1, 1):
                w.part = "ship"
                w.plate(d2 * (R + 30 + 10 * x * x) + g2 * 52 * x + q2 * (22 - 12 * x * x) * e, W.unit(q2 * e + g2 * 0.4 * x), g2, (30, 9, 27), (A, B)[i % 2])
        for h in range(4):
            w.part = "sail"
            w.plate(d2 * (R + 70 + 34 * h) - g2 * 4 * h, W.unit(q2 + g2 * 0.4), d2, (76 - 17 * h, 7, 33), (B, C)[i % 2] if h % 2 else W.BLUE)
    lad = at_(0.42, -210, 0)                                      # his ladder, and his thermos
    for i in range(13):
        v1 = W.unit(lad[1] + lad[2] * 0.22)
        for e in (-1, 1):
            w.part = "ladder"
            w.plate(lad[1] * (R + 20) + v1 * (18 + 34 * i) + lad[3] * 24 * e, lad[2], v1, (9, 11, 33), A)
        w.plate(lad[1] * (R + 20) + v1 * (18 + 34 * i), lad[2], lad[3], (9, 9, 38), W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.80 or d @ d1 > 0.80 or d @ lad[1] > 0.985

    def put(k, d, x, z):
        f1 = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3 != 1:
            hs(w, c + d * 2, d, f1, (B, W.BLUE, A)[k % 4 % 3], C if d @ F > 0 else W.BLUE, 1 + k % 3 // 2, 1.0, (A, C)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (B if d @ d1 > 0.80 else (A if (h // 3) % 2 else C)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 6) % 2 else A) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "candle", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="ladder")
    land.first(w, "face", "star", "shine", "snuff", "smoke", "hat", "head", "scarf", "pole", "coat", "legs", "string", "ladder", "ship", "sail", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(700, -470, 330), P(60, 20, 300), 110, UP),
    "snuff": look(P(480, -120, 640), P(300, 40, 560), 104, UP),
    "him": look(P(330, -170, 330), P(-30, 60, 330), 104, UP),
    "behind": look(P(-330, 210, 470), P(120, 30, 430), 112, UP),
    "ships": look(at_(-1.62, 240, 330)[0], at_(-1.30, 0, 180)[0], 108, at_(-1.4)[1]),
    "stars": look(at_(1.0, 60, 170)[0], at_(1.6, 0, 420)[0], 112, at_(1.1)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Geese", "cytoplasm": ("Midnight", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aurelia", "Charge", 4), ("Wobbegong", "Mass", 4), ("Cotylorhiza", "Time", 4), ("Eunice", "Space", 4), ("MantisShrimp", "Space", 4))]
HIVES = []

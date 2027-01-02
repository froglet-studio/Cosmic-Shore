"""A river that has lain down between two hills with a hat over its face
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverliesdown"
SEED = 4924
NAME = "It Has Been Running Since the Mountains"
DESCRIPTION = "The river has stopped for a minute. It has lain down on the grass with its hat over its face and its shoes off. It has been running since the mountains."
ORIGIN = {
    "maker": "a river, out of breath",
    "today": "a hat, over its eyes",
    "needs": "five minutes, no more",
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


def flow(t):
    """where the river has come along: how far across"""
    return 96 * math.sin(3.4 * t) * (0 if t > -0.62 else 1)


def rest(w):
    for i in range(46):                                           # it has been running since the mountains
        t = -2.72 + 0.047 * i
        for j in range(5):
            y = 34 * (j - 2) + flow(t)
            p, d, f, s = at_(t, y, 40 + 9 * math.sin(2.1 * i + 1.3 * j) + 7 * (2 - abs(j - 2)))
            w.part = "river"
            w.plate(p, W.unit(d + f * 0.22 * math.cos(2.1 * i + 1.3 * j)), f, (33, 14, 29), A if (i + 2 * j) % 6 else W.BLUE)
    for i in range(20):                                           # and now it is lying down
        t = -0.60 + 0.047 * i
        half = 92 + 26 * math.sin(2.6 * (t + 0.55))
        for j in range(9):
            a = math.pi * (j + 0.5) / 9
            p, d, f, s = at_(t, half * math.cos(a), 24 + (64 + 34 * math.exp(-((t + 0.28) / 0.2) ** 2)) * math.sin(a))
            w.part = "river"
            w.plate(p, W.unit(d * math.sin(a) + s * math.cos(a)), f, (math.pi * half / 9 * 0.92, 14, 28), A if (i + j) % 7 else W.BLUE)
    for e in (-1, 1):                                             # one leg over the other one
        t0 = 0.33
        q = [at_(t0, 50 * e, 70)[0], at_(0.52, 58 * e, 120 + (110 if e > 0 else 0))[0], at_(0.74, 40 * e, 60 + (120 if e > 0 else 0))[0]]
        if e > 0:
            q = [at_(t0, 50, 80)[0], at_(0.55, 46, 236)[0], at_(0.70, -40, 176)[0], at_(0.80, -112, 186)[0]]
        else:
            q = [at_(t0, -50, 80)[0], at_(0.56, -52, 190)[0], at_(0.82, -50, 44)[0]]
        tube(w, q, 40, (A, A, W.BLUE), "river", 32)
        v = W.unit(q[-1] - q[-2])
        orb(w, q[-1] + v * 26, W.unit(np.cross(v, S) if e < 0 else UP), v, 36, ((A,), (W.BLUE, A)), "river", 5, 24)
    hd, d, f, s = at_(-0.80, 0, 104)                              # with its hands behind its head
    orb(w, hd, d, f, 86, ((A,), (A, A, W.BLUE)), "river", 7, 34)
    for e in (-1, 1):
        q = [at_(-0.58, 100 * e, 74)[0], at_(-0.74, 214 * e, 66)[0], at_(-0.92, 84 * e, 58)[0]]
        tube(w, q, 24, (A, W.BLUE), "river", 27)
    hv = W.unit(d + f * 0.55)                                     # you can see its mouth, it is open
    hp = hd + W.unit(d * 0.9 - f * 0.06) * 92
    for m, r in enumerate((128, 92, 58, 56, 50, 22)):
        w.part = "hat"
        z = (0, 6, 12, 42, 68, 80)[m]
        hoop(w, hp + d * z, d, f, r, max(6, round(math.tau * r / 36)), (37, 38, 32, 30, 28, 40)[m], 11, ((C, C, W.BLUE), (C,), (B,), (B,), (C,), (C,))[m], tilt=(1.5, 1.4, 0.1, 0.1, 0.5, 1.5)[m], off=m % 2)
    w.part = "face"
    for m in range(7):
        a = math.tau * m / 7
        w.plate(hd + W.unit(f + d * 0.18) * 99 + d * 17 * math.sin(a) + s * 22 * math.cos(a), f, W.unit(s * math.sin(a) - d * math.cos(a)), (9, 12, 19), C)
    for m in range(5):                                            # it is not asleep, it says
        p = hd + f * (100 + 12 * m) + d * (90 + 62 * m) + s * (34 + 30 * m)
        k = 0.7 + 0.22 * m
        w.part = "snore"
        for e in (-1, 1):
            w.plate(p + d * 24 * k * e, s, f, (10 * k, 10, 48 * k), C)
        w.plate(p, s, W.unit(f - d), (10 * k, 10, 58 * k), C)
    for e in (-1, 1):                                             # its shoes, there is a fish in one of them
        p, d, f, s = at_(0.42 + 0.05 * e, 250 + 62 * e, 0)
        for m in range(7):
            x = 26 * (m - 3)
            r = (30, 36, 37, 35, 33, 34, 28)[m]
            for j in range(5):
                a = math.pi * (j + 0.5) / 5
                if m < 4 and j in (1, 2, 3) and m > 0:
                    continue
                w.part = "shoe"
                w.plate(d * (R + 30) + p - d * float(p @ d) + f * x + s * r * math.cos(a) + d * r * 1.3 * math.sin(a), W.unit(s * math.cos(a) + d * math.sin(a)), f, (23, 9, 25), B if m != 3 else W.BLUE)
        for m in range(4):
            w.part = "shoe"
            w.plate(d * (R + 86) + p - d * float(p @ d) + f * (10 + 14 * m), W.unit(d + f * 0.3), W.unit(s + f * 0.4 * (-1) ** m), (7, 7, 44), C)
        if e > 0:
            c = d * (R + 112) + p - d * float(p @ d) - f * 40
            for m in range(4):
                w.part = "fish"
                w.plate(c + d * 22 * m, s, d, ((30, 34, 24, 34)[m], 14, 21), C if m != 1 else W.BLUE)
    for i in range(30):                                           # the bed is all ready for it
        t = 0.98 + 0.052 * i
        y0 = 92 * math.sin(3.0 * (t - 0.98))
        for j in range(4):
            p, d, f, s = at_(t, 42 * (j - 1.5) + y0, 25)
            w.part = "bed"
            w.plate(p, d, f, (40, 8, 31), B if (i + j) % 4 else W.BLUE)
        for e in (-1, 1):
            if (i + (e > 0)) % 2:
                p, d, f, s = at_(t, 104 * e + y0, 34)
                w.part = "bank"
                hoop(w, p, d, f, 15, 5, 22, 10, (B, W.BLUE), tilt=0.5)
    for i in range(7):                                            # everybody has got as far as here
        t = 1.12 + 0.20 * i
        p, d, f, s = at_(t, 92 * math.sin(3.0 * (t - 0.98)), 62)
        ln = W.unit(d + s * 0.45 * (-1) ** i)
        x = np.cross(ln, f)
        for m in range(5):
            for e in (-1, 1):
                w.part = "boat"
                w.plate(p + f * 33 * (m - 2) + x * e * (33 - 8 * abs(m - 2)) + ln * 2, W.unit(x * e - ln * 0.5), f, (36, 10, 32), (B, A, W.BLUE)[i % 3])
        for m in range(3):
            w.part = "boat"
            w.plate(p + ln * (34 + 36 * m), f, ln, (10, 10, 35), W.BLUE)
        w.plate(p + ln * 92 + f * 26, x, ln, (42, 7, 56), W.BLUE if i % 2 else C)
        w.part = "folk"
        person(w, p + s * 84 - d * 34, d, turned(d, -f), (A, B, W.BLUE)[i % 3], (B, W.BLUE, A)[i % 3], (2.4, 0.5) if i % 2 else (0.6, 0.6), 1.1)
    mp, d, f, s = at_(1.02, -230, 0)                              # the mill has had nothing to do since two
    hs(w, d * (R + 14) + mp - d * float(mp @ d), d, turned(d, s), B, C, 2, 1.5, A)
    wc = d * (R + 92) + mp - d * float(mp @ d) + s * 100
    for r in (88, 52):
        w.part = "wheel"
        hoop(w, wc, s, d, r, round(math.tau * r / 36), 30, 11, (C, W.BLUE), tilt=0)
    for m in range(8):
        a = math.tau * m / 8
        o = d * math.cos(a) + f * math.sin(a)
        w.part = "wheel"
        w.plate(wc + o * 46, s, o, (10, 10, 74), C)
        w.plate(wc + o * 104, np.cross(s, o), o, (32, 9, 26), B)
    for i in range(5):                                            # they were rather high
        a = math.pi + 0.36 * (i - 2)
        d = W.unit(-UP * 0.55 + F * 0.55 * math.cos(a) * 1.5 + S * 1.2 * math.sin(a))
        f = turned(d, UP)
        for h in range(7):
            r = 104 * (1 - h / 7.4)
            w.part = "peak"
            hoop(w, d * (R + 34 + 38 * h), d, f, r, max(5, round(math.tau * r / 42)), 41, 14, (B, B, W.BLUE) if h < 5 else (W.BLUE,), tilt=0.36, off=h % 2)

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        y = float(d1 @ S) * R
        if d1 @ UP < -0.3 and d1 @ F < 0.1:
            return abs(y - flow(t)) < 130 or d1 @ W.unit(-UP * 0.55 - F * 0.8) > 0.86
        return abs(y) < 226 or t > -0.1 and t < 0.9 and y > 0 and y < 390 or t > 0.7 and t < 1.35 and y < 0 and y > -400

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 4 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, C)[k // 4 % 3], (B, C, B)[k // 4 % 3], 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 112, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", C if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "hat", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="pillow")
    land.first(w, "face", "snore", "hat", "fish", "shoe", "river", "wheel", "folk", "boat", "bank", "bed", "peak", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(60, -780, 420), P(0, 0, 60), 108, UP),
    "resting": look(at_(0.55, -330, 330)[0], at_(-0.35, 0, 90)[0], 108, at_(0.2)[1]),
    "hat": look(at_(-0.35, 150, 330)[0], at_(-0.80, 0, 130)[0], 108, at_(-0.5)[1]),
    "shoes": look(at_(0.86, 330, 210)[0], at_(0.40, 200, 60)[0], 104, at_(0.6, 200)[1]),
    "came": look(at_(-1.2, 70, 230)[0], at_(-2.0, 0, 30)[0], 110, at_(-1.4)[1]),
    "waiting": look(at_(1.9, 120, 250)[0], at_(1.1, 0, 60)[0], 110, at_(1.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Bulrushes", "cytoplasm": ("Meadow", "layers"), "sky": "Upwelling"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Space", 4), ("Matamata", "Time", 4), ("Pteridophora", "Mass", 4), ("Pseudobiceros", "Charge", 4), ("Rupicola", "Charge", 4))]
HIVES = []

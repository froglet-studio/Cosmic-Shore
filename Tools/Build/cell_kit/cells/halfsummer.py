"""Two weathers sharing one valley with a line drawn down the middle
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "halfsummer"
SEED = 4945
NAME = "Your Snow Is on My Side"
DESCRIPTION = "Summer and winter have got one valley between them and there is a line down the middle. Your snow is on my side, says summer. Your bees are on mine."
ORIGIN = {
    "maker": "a valley, with one gate",
    "today": "summer and winter",
    "needs": "a fence, that was somebody's idea",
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



def giant(w, c, u, f, k, hue, hue2, arms, eyes=(0.0, 0.0), part="giant", rows=8):
    """somebody very big: arms are two lists of (across, up, out) from the middle of the feet"""
    s = np.cross(u, f)
    for h in range(rows):
        t = h / (rows - 1)
        r = (104 - 46 * t ** 1.4) * k
        w.part = part
        hoop(w, c + u * (24 + 34 * h) * k, u, f, r, max(8, round(math.tau * r / 38)), 38 * k, 14, (hue, hue, W.BLUE) if h % 2 else (hue, hue, hue), tilt=0.1, off=h % 2)
    top = c + u * (24 + 34 * rows + 26) * k
    for h in range(4):
        r = (42, 58, 56, 36)[h] * k
        w.part = part
        hoop(w, top + u * 29 * h * k, u, f, r, 9, 30 * k, 13, (hue, hue, hue) if h % 2 else (hue, W.BLUE, hue), tilt=(-0.3, 0, 0.1, 0.6)[h], off=h % 2)
    for q in (-1, 1):
        g = W.unit(f + s * 0.42 * q)
        w.part = "face"
        w.plate(top + u * 48 * k + g * 64 * k, g, u, (23 * k, 11, 27 * k), W.BLUE)
        w.plate(top + u * (48 + 6 * eyes[1]) * k + g * 74 * k + s * 6 * eyes[0] * k, g, u, (11 * k, 9, 13 * k), hue2)
        w.plate(top + u * 71 * k + g * 62 * k, g, W.unit(s * q + u * 0.35), (8 * k, 12, 30 * k), hue2)
    w.part = "face"
    w.plate(top + u * 26 * k + f * 66 * k, f, u, (13 * k, 20 * k, 20 * k), hue2)
    w.plate(top + u * 6 * k + f * 55 * k, f, s, (9 * k, 12, 34 * k), hue2)
    for a in arms:
        tube(w, [c + (s * x + u * z + f * o) * k for x, z, o in a], 21 * k, (hue, W.BLUE, hue), part, 27)
        x, z, o = a[-1]
        orb(w, c + (s * x + u * z + f * o) * k, u, f, 25 * k, ((hue2,), (hue2,)), "hand", 4, 17)
    return top


def rise(d):
    return R + 12


def rest(w):
    for i in range(58):                                           # it goes the whole way round, to be fair
        a = math.tau * i / 58
        d = UP * math.cos(a) + F * math.sin(a)
        f = -UP * math.sin(a) + F * math.cos(a)
        tall = 74 if abs(a) > 0.45 and a < math.tau - 0.45 else 58
        w.part = "fence"
        w.plate(d * (R + 14 + tall / 2), S, d, (27, 14, tall), B if i % 4 else W.BLUE)
        w.plate(d * (R + 22 + tall), S, W.unit(d + f), (20, 13, 20), B)
    for i in range(29):
        a = math.tau * (i + 0.5) / 29
        d = UP * math.cos(a) + F * math.sin(a)
        f = -UP * math.sin(a) + F * math.cos(a)
        for e in (-1, 1):
            w.part = "rail"
            w.plate(d * (R + 46) + S * 15 * e, S * e, f, (13, 9, 98), B)
    wi = P(40, 196, low(40, 196) + 6)                             # winter
    u1 = W.unit(UP + S * 0.12)
    t1 = giant(w, wi, u1, W.unit(-S - UP * 0.02), 1.16, A, B, ([(-62, 236, 10), (-108, 190, 62), (-56, 172, 138)], [(62, 236, 10), (112, 262, 60), (70, 292, 122)]), (0, -0.5))
    for m in range(9):                                            # it is all icicles, that beard
        o = -S * (74 - 4 * abs(m - 4)) + F * 13 * (m - 4)
        n = 3 - abs(m - 4) // 2
        for h in range(n):
            w.part = "ice"
            w.plate(t1 - UP * (12 + 27 * h) + o, -S, UP, (12 - 3 * h, 11 - 2 * h, 27), W.BLUE)
    for h in range(4):
        w.part = "hat"
        r = (72, 62, 46, 24)[h]
        hoop(w, t1 + u1 * (112 + 27 * h), u1, F, r, max(6, round(math.tau * r / 32)), 28, 15, (B, B, W.BLUE) if h % 2 else (B, W.BLUE), tilt=0.12 * h, off=h % 2)
    orb(w, t1 + u1 * 226, u1, F, 24, ((W.BLUE,), (W.BLUE,)), "hat", 4, 16)
    su = P(40, -196, low(40, 196) + 6)                            # summer
    u2 = W.unit(UP - S * 0.12)
    t2 = giant(w, su, u2, W.unit(S - UP * 0.02), 1.16, C, B, ([(-62, 236, 10), (-112, 262, 60), (-70, 292, 122)], [(62, 236, 10), (108, 190, 62), (56, 172, 138)]), (0, -0.5))
    for h in range(4):                                            # a straw hat, a big one
        w.part = "hat"
        r = (122, 88, 56, 40)[h]
        hoop(w, t2 + u2 * (104, 110, 128, 152)[h], u2, F, r, max(7, round(math.tau * r / 36)), 33 if h < 2 else 27, 10, (B, B, W.BLUE) if h % 2 else (B, W.BLUE, B), tilt=1.45 if h < 2 else 0.1, off=h % 2)
    for m in range(8):
        a = math.tau * m / 8
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "flower"
        w.plate(t2 + u2 * 138 + o * 66, o, W.unit(UP + np.cross(UP, o) * (-1) ** m), (17, 10, 17), A)
    for i in range(44):                                           # some of that has blown over
        a = 2.399 * i
        q = P(150 + 5.5 * i - 240 * (i % 2), 78 + 9 * (i % 11), 0)
        d = W.unit(q + UP * low(min(400, abs(150 + 5.5 * i - 240 * (i % 2))), 90))
        w.part = "flake"
        z = R + 170 + 9 * i
        c = d * z + S * 30 * math.sin(a)
        for m in range(3):
            v = W.unit(F * math.cos(math.pi * m / 3 + a) + UP * math.sin(math.pi * m / 3 + a))
            w.plate(c + S * 5 * (m - 1), S, v, (6, 5, 30), A if i % 3 else W.BLUE)
    for i in range(16):                                           # and those are the bees
        a = 0.9 * i
        c = P(-190 + 22 * i * 0.9, 60 * math.sin(a) + 20, 190 + 44 * math.sin(1.7 * i))
        g = W.unit(F * 0.4 + S)
        w.part = "bee"
        for m in range(3):
            w.plate(c + g * 13 * (m - 1), g, UP, (18, 13, 18), C if m % 2 == 0 else B)
        for e in (-1, 1):
            w.plate(c + UP * 17 + np.cross(g, UP) * 11 * e, W.unit(UP + np.cross(g, UP) * 0.5 * e), np.cross(g, UP), (12, 5, 23), W.BLUE)
    for i in range(20):                                           # they have all come out to watch
        e = 1 if i % 2 else -1
        a = 0.62 + 0.21 * (i // 2)
        d = W.unit(UP * math.cos(a) + F * math.sin(a) + S * 0.24 * e)
        f = turned(d, -S * e + UP * 0.6)
        w.part = "folk"
        person(w, d * (R + 16), d, f, (A if e > 0 else C), (B, W.BLUE)[i // 2 % 2], ((0.4, 0.4), (1.5, 0.4), (2.2, 0.4))[i % 3], 1.05)

    def clear(d1, x, z):
        return abs(float(d1 @ S)) < 0.16 or d1 @ UP > 0.72

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if d1 @ S > 0:                                            # snow, firs, and somebody with a carrot
            if k % 4 == 0:
                for h, r in enumerate((41, 31, 20)):
                    orb(w, c1 + d1 * (38 + (0, 58, 100)[h]), d1, f1, r, ((W.BLUE,), (W.BLUE, W.BLUE, A)), "snowman", 4 if h < 2 else 3, 23 - 2 * h)
                w.part = "nose"
                w.plate(c1 + d1 * 140 + f1 * 30, W.unit(d1), f1, (8, 8, 28), C)
            elif k % 7 == 1:
                hs(w, c1 + d1 * 2, d1, f1, A, W.BLUE, 1, 1.05, C)
            else:
                for h in range(4):
                    w.part = "fir"
                    r = 47 - 12 * h
                    hoop(w, c1 + d1 * (32 + 33 * h), d1, f1, r, max(4, 8 - 2 * h), 37, 10, (A, A, W.BLUE) if h % 2 else (A, W.BLUE), tilt=0.62, off=h % 2)
        else:                                                     # and sunflowers, and somebody in a deck chair
            if k % 5 == 0:
                for m in range(4):
                    w.part = "chair"
                    w.plate(c1 + d1 * (24 + 21 * m) - f1 * (18 * m - 20), W.unit(f1 + d1), W.unit(d1 - f1), (48, 8, 25), C if m % 2 else B)
                for q in (-1, 1):
                    w.plate(c1 + d1 * 30 + s1 * 31 * q, s1, W.unit(d1 + f1), (9, 8, 78), W.BLUE)
            elif k % 7 == 1:
                hs(w, c1 + d1 * 2, d1, f1, C, B, 1, 1.05, W.BLUE)
            else:
                g = W.unit(f1 + d1 * 0.4)
                for m in range(4):
                    w.part = "stem"
                    w.plate(c1 + d1 * (16 + 29 * m), f1, d1, (9, 9, 28), B)
                hoop(w, c1 + d1 * 140 + g * 9, g, d1, 15, 6, 17, 12, (B,), tilt=0)
                w.part = "flower"
                for m in range(9):
                    o = d1 * math.cos(math.tau * m / 9) + s1 * math.sin(math.tau * m / 9)
                    o = W.unit(o - g * float(o @ g))
                    w.plate(c1 + d1 * 140 + g * 9 + o * 40, g, o, (17, 7, 27), C)
    spread(w, 200, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (B if abs(float(d1 @ S)) < 0.36 else A if d1 @ S > 0 else C) if (i + 2 * h) % (4 if d1 @ S > 0 else 7) else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "brolly", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="flake")
    land.first(w, "face", "nose", "flake", "bee", "ice", "flower", "hat", "hand", "rail", "folk", "giant", "fence", "window", "door", "house", "roof", "snowman", "chair", "stem", "fir", "land", "core", "core")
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
    "whole": look(P(820, 0, 430), P(0, 0, 120), 100, UP),
    "row": look(P(400, 0, 330), P(30, 0, 250), 108, UP),
    "winter": look(P(250, 30, 390), P(40, 200, 290), 104, UP),
    "summer": look(P(250, -30, 390), P(40, -200, 290), 104, UP),
    "line": look(at_(1.35, 0, 200)[0], at_(0.55, 0, 60)[0], 106, at_(1.35, 0, 0)[1]),
    "over": look(P(40, 0, 640), P(20, 0, 60), 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Crazing", "cytoplasm": ("Swarm", "clumps"), "sky": "Didntfeelathing"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Siskin", "Mass", 4), ("YetiCrab", "Space", 4), ("Bison", "Charge", 2), ("Smilodon", "Time", 2), ("Gazelle", "Time", 4))]
HIVES = []

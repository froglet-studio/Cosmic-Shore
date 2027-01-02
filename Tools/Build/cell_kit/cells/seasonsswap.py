"""The summer walking across the bit that the autumn has just swept
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seasonsswap"
SEED = 4920
NAME = "I Have Just Done That Bit"
DESCRIPTION = "The autumn has been sweeping since September. The summer has come back for its hat, and it has walked right across. I have just done that bit, says the autumn."
ORIGIN = {
    "maker": "an autumn, with a broom",
    "today": "a summer, that left its hat",
    "needs": "the bit in between",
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


def leaf(w, c, n, v, k, hue):
    q = np.cross(n, v)
    w.part = "leaf"
    w.plate(c, n, v, (26 * k, 7, 34 * k), hue)
    w.plate(c - v * 27 * k, n, v, (5 * k, 5, 17 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(c + q * e * 19 * k + v * 3 * k, W.unit(n + q * e * 0.4), W.unit(v + q * e * 0.7), (15 * k, 6, 24 * k), hue)


def somebody(w, c, u, f, hue, hue2, skirt):
    """a season: a long coat and a head"""
    for h in range(10):
        r = (skirt, skirt * 0.92, skirt * 0.84, 82, 76, 70, 68, 74, 78, 58)[h]
        w.part = "coat"
        hoop(w, c + u * (18 + 36 * h), u, f, r, max(6, round(math.tau * r / 38)), 38, 15, (hue, hue, hue2) if h % 3 else (hue,), tilt=0.12 if h < 9 else 0.8, off=h % 2)
    hd = c + u * 424
    orb(w, hd, u, f, 60, ((W.BLUE,), (W.BLUE, W.BLUE, hue)), "coat", 6, 29)
    return hd


def swept(d):
    """where it has already been"""
    a = math.atan2(float(d @ S), float(d @ F))
    r = math.acos(max(-1.0, min(1.0, float(d @ UP))))
    return r < 1.05 and not (abs((a - 2.2 + math.pi) % math.tau - math.pi) < 0.5 and r > 0.4)


def rest(w):
    ac = P(-130, -40, 22)                                         # the autumn has been at it since September
    f = W.unit(F + S * 0.35)
    s = np.cross(UP, f)
    hd = somebody(w, ac, UP, f, C, B, 128)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + W.unit(f + s * 0.38 * e + UP * 0.12) * 73, f, UP, (13, 10, 22), B)
        w.plate(hd + W.unit(f + s * 0.4 * e + UP * 0.46) * 73, f, W.unit(s * e + UP * 0.55), (9, 12, 30), B)
    w.part = "face"
    w.plate(hd + W.unit(f - UP * 0.42) * 73, f, s, (9, 11, 28), B)
    for i in range(34):                                           # that is its hair
        a = 2.399 * i
        z = 1 - 1.15 * (i + 0.5) / 34
        o = W.unit(UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(max(0, 1 - z * z)))
        if o @ f > 0.45 and z < 0.55:
            continue
        leaf(w, hd + o * (86 + 9 * (i % 2)), o, turned(o, UP + S * math.sin(i)), 0.95, (C, B, C)[i % 3])
    h0 = ac + UP * 250
    g0, g1 = h0 + f * 128 + s * 60 - UP * 20, h0 + f * 104 - s * 40 + UP * 50
    tube(w, [h0 + UP * 60 + s * 78, h0 + s * 116 + f * 60, g0], 17, (C, W.BLUE), "arm", 25)
    tube(w, [h0 + UP * 60 - s * 78, h0 + UP * 30 - s * 104 + f * 50, g1], 17, (C, W.BLUE), "arm", 25)
    v = W.unit(g0 - g1)                                           # with a good broom
    br = g0 + v * 214
    L = float(np.linalg.norm(br - g1)) + 60
    for m in range(round(L / 40)):
        w.part = "broom"
        w.plate(g1 - v * 60 + v * 40 * (m + 0.5), W.unit(np.cross(v, f)), v, (13, 13, 39), B if m % 4 else W.BLUE)
    x = W.unit(np.cross(v, UP))
    for i in range(9):
        for m in range(3):
            w.part = "broom"
            q = x * (i - 4)
            w.plate(br + q * (13 + 4.5 * m) + v * (18 + 34 * m), W.unit(np.cross(v, x)), W.unit(v + q * 0.10), (15, 22 - 3 * m, 33), C if m else B)
    sm = P(230, 150, low(230, 150) + 20)                          # and the summer has come back for its hat
    fs = W.unit(S * 0.9 + F * 0.5)
    ss = np.cross(UP, fs)
    hd = somebody(w, sm, UP, fs, A, W.BLUE, 104)
    for e in (-1, 1):                                             # it has got its dark glasses on, it did not see
        w.part = "face"
        w.plate(hd + W.unit(fs + ss * 0.36 * e + UP * 0.12) * 74, fs, UP, (30, 11, 34), B)
    w.part = "face"
    w.plate(hd + W.unit(fs + UP * 0.2) * 74, fs, ss, (7, 9, 16), B)
    for m in range(5):
        a = math.pi * (m + 0.5) / 5
        w.plate(hd + fs * 70 - UP * (18 + 16 * math.sin(a)) + ss * 30 * math.cos(a), fs, W.unit(ss * math.sin(a) - UP * math.cos(a)), (9, 11, 19), C)
    for h, r in enumerate((104, 72, 46, 42, 24)):
        w.part = "hat"
        hoop(w, hd + UP * (46 + (0, 5, 22, 46, 62)[h]), UP, fs, r, max(6, round(math.tau * r / 34)), (36, 34, 25, 24, 34)[h], 10, ((C, W.BLUE), (C,), (B,), (C,), (C,))[h], tilt=(1.45, 1.4, 0.1, 0.1, 1.5)[h], off=h % 2)
    for e in (-1, 1):
        c0 = sm + UP * 320 + ss * 74 * e
        tube(w, [c0, c0 + ss * 60 * e - UP * 60 + fs * 26 * e, c0 + ss * 66 * e - UP * 120 + fs * 80 * e], 16, (W.BLUE, A), "arm", 25)
    for i in range(23):                                           # and it has walked right across
        t = i / 22
        q = (1 - t) * np.array([-330.0, 250.0]) + t * np.array([200.0, 90.0]) + np.array([0.0, 60 * math.sin(3 * t)])
        v2 = np.array([530.0, -160 + 180 * math.cos(3 * t)])
        v2 = v2 / np.linalg.norm(v2)
        z = np.array([-v2[1], v2[0]]) * 26 * (-1) ** i
        px, py = q + z
        d = W.unit(P(px, py, low(px, py)))
        g = turned(d, F * v2[0] + S * v2[1])
        w.part = "foot"
        w.plate(d * (R + 31) + g * 10, d, g, (24, 10, 34), A)
        w.plate(d * (R + 31) - g * 20, d, g, (17, 10, 16), W.BLUE)
        for m in range(2):
            leaf(w, d * (R + 40) + np.cross(d, g) * 38 * (-1) ** (i + m) + g * 20 * m, W.unit(d + g * 0.5 * (-1) ** m), turned(d, g + np.cross(d, g) * math.sin(i + 2 * m)), 0.8, (C, B)[(i + m) % 2])
    pl = W.unit(P(180, -300, low(180, -300)))                     # this was the heap
    for i in range(120):
        a = 2.399 * i
        r = 15.5 * math.sqrt(i)
        f1 = turned(pl, F)
        s1 = np.cross(pl, f1)
        z = 150 * max(0, 1 - (r / 172) ** 1.4)
        c = pl * (R + 30 + z) + (f1 * math.cos(a) + s1 * math.sin(a)) * r
        n = W.unit(pl * 1.0 + (f1 * math.cos(a) + s1 * math.sin(a)) * 0.9)
        leaf(w, c, n, turned(n, f1 * math.cos(2 * i) + s1 * math.sin(2 * i)), 1.0, (C, B, C, W.BLUE)[i % 4])
    for i in range(4):                                            # the winter is next, it is standing at the edge with a mop
        a = 0.6 + 0.5 * i
        r = 1.24
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        f1 = turned(d, UP)
        for h in range(4):
            q = (46, 38, 33, 24)[h]
            w.part = "wait"
            hoop(w, d * (R + 24 + 18 + 31 * h), d, f1, q, max(5, round(math.tau * q / 28)), 32, 11, (W.BLUE,) if i % 2 else (W.BLUE, A), tilt=(0, 0, 0.1, 0.8)[h], off=h % 2)
        orb(w, d * (R + 174), d, f1, 24, ((W.BLUE,), (W.BLUE,)), "wait", 4, 20)
        s1 = np.cross(d, f1)
        for m in range(5):
            w.part = "broom"
            w.plate(d * (R + 40 + 36 * m) + s1 * 54 + f1 * 16, s1, d, (9, 9, 35), B)

    def clear(d1, x, z):
        return swept(d1) or d1 @ UP > 0.24 and 0.4 < math.atan2(float(d1 @ S), float(d1 @ F)) < 2.4

    def put(k, d1, x, z):                                         # it has not got as far as this yet
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        for m in range(5):
            a = 2.4 * m + k
            leaf(w, c1 + d1 * 12 + (f1 * math.cos(a) + s1 * math.sin(a)) * ((44 if k % 4 else 82) + 8 * (m % 2)), W.unit(d1 + f1 * 0.3 * math.sin(3 * m + k)), turned(d1, f1 * math.cos(3 * a) + s1 * math.sin(3 * a)), 0.95, (C, B, C)[(m + k) % 3])
        if k % 4 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 4 % 3], C, 1, 0.8, A)
        elif k % 2:                                               # bare, and a bit embarrassed
            for h in range(4):
                w.part = "tree"
                w.plate(c1 + d1 * (18 + 32 * h), s1, d1, (15 - 2 * h, 15 - 2 * h, 31), B if h % 2 else W.BLUE)
            for m in range(5):
                a = math.tau * m / 5 + k
                o = f1 * math.cos(a) + s1 * math.sin(a)
                w.part = "tree"
                w.plate(c1 + d1 * (108 + 12 * (m % 2)) + o * 26, W.unit(np.cross(d1, o)), W.unit(o + d1 * 0.9), (8, 8, 50), B)
    spread(w, 104, clear, put)

    def paint(d1, i, h):
        if swept(d1):                                             # you can see the marks of the broom
            a = math.acos(max(-1.0, min(1.0, float(d1 @ W.unit(UP * 0.6 - F * 0.8)))))
            return ("land", A if math.sin(17 * a) > -0.35 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", ((C, B, A)[(i * 3 + h * 5) % 3]) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "tree", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="flower")
    land.first(w, "face", "foot", "hat", "broom", "arm", "coat", "wait", "leaf", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(560, -640, 460), P(0, 0, 170), 108, UP),
    "both": look(P(60, 480, 330), P(20, 0, 250), 108, UP),
    "autumn": look(P(150, -130, 440), P(-130, -40, 360), 104, UP),
    "summer": look(P(330, 450, 330), P(220, 150, 330), 98, UP),
    "across": look(P(-340, 330, 330), P(120, 90, 20), 108, UP),
    "yet": look(at_(2.2, 90, 270)[0], at_(1.5, 0, 30)[0], 110, at_(2.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Blossom", "cytoplasm": ("Oakfall", "streams"), "sky": "Colony"}
FLORA = [
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Boojum", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bactrianus", "Charge", 2), ("Solifuge", "Time", 4), ("Warthog", "Space", 4), ("Phrynosoma", "Mass", 4), ("Camel", "Mass", 2))]
HIVES = []

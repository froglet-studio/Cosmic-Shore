"""An island that has fallen asleep on the sea's shoulder
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "islandasleep"
SEED = 4912
NAME = "It Does Not Like to Move"
DESCRIPTION = "The island has dropped off with its head on the sea's shoulder. The sea has got pins and needles right up to Norway. It does not like to move. It has missed two tides."
ORIGIN = {
    "maker": "an island, that only shut its eyes for a minute",
    "today": "a sea, sitting very still",
    "needs": "a bench, on the prom",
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


def rest(w):
    for j in range(15):                                           # the bench
        y = 48 * (j - 7)
        for m in range(3):
            w.part = "bench"
            w.plate(P(-70 + 44 * m, y, 96), UP, S, (42, 13, 46), C if m % 2 else B)
        for m in range(3):
            w.part = "bench"
            w.plate(P(-116 - 7 * m, y, 128 + 46 * m), W.unit(F + UP * 0.15), S, (43, 13, 46), C if m % 2 else B)
    for y in (-330, -110, 110, 330):
        for x in (-100, 40):
            for h in range(5):
                z = 74 - 38 * h
                if z > low(x, y) + 18:
                    w.part = "bench"
                    w.plate(P(x, y, z), F, UP, (20, 20, 37), W.BLUE)
    b0 = P(-30, 110, 108)                                         # the sea does not like to move
    for h in range(8):
        r = (112, 118, 114, 106, 104, 108, 104, 74)[h]
        w.part = "sea"
        hoop(w, b0 + UP * (16 + 37 * h), UP, F, r, max(6, round(math.tau * r / 38)), 39, 16, (A, A, A, W.BLUE) if h % 2 else (A,), tilt=0.12 * (h - 4), off=h % 2)
    hd = b0 + UP * 366 + F * 8 - S * 8
    g = W.unit(F - S * 0.32)
    s0 = np.cross(UP, g)
    orb(w, hd, UP, g, 76, ((A,), (A, A, W.BLUE)), "sea", 7, 33)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + W.unit(g + s0 * 0.38 * e + UP * 0.12) * 91, g, UP, (24, 11, 33), W.BLUE)
        w.plate(hd + W.unit(g - UP * 0.02 + s0 * (0.38 * e - 0.09 * np.sign(float(s0 @ S)))) * 102, g, UP, (12, 10, 14), B)
        w.plate(hd + W.unit(g + s0 * 0.4 * e + UP * 0.52) * 91, g, W.unit(s0 * e - UP * 0.3), (9, 12, 35), B)
    w.part = "face"
    w.plate(hd + W.unit(g - UP * 0.42) * 91, g, s0, (9, 12, 34), B)
    for i in range(7):                                            # its hair is breaking, a bit, very quietly
        a = -1.5 + 0.5 * i
        for m in range(3):
            o = W.unit(-g * math.cos(a) * 0.4 + s0 * math.sin(a) + UP * (1.1 - 0.35 * m))
            w.part = "foam"
            w.plate(hd + o * (92 + 9 * m), o, W.unit(np.cross(o, s0)), (31, 13, 34), W.BLUE if m % 2 == 0 else A)
    for e, y in ((-1, 60), (1, 164)):                             # legs, down to the beach
        tube(w, [P(-10, y, 134), P(130, y, 142), P(168, y, 40), P(190, y, low(190, y) + 34)], 37, (A, A, W.BLUE), "sea", 38)
        q = W.unit(P(230, y, low(230, y)))
        w.part = "foam"
        for m in range(3):
            w.plate(q * (R + 40 - 5 * m) + F * 36 * m, W.unit(q + F * 0.2 * m), F, (78 - 8 * m, 28, 35), W.BLUE if m != 1 else A)
    tube(w, [b0 + UP * 262 + S * 108, b0 + UP * 160 + S * 160 + F * 20, b0 + UP * 76 + S * 96 + F * 96], 27, (A, W.BLUE, A), "sea", 32)
    ar = [b0 + UP * 262 - S * 100, b0 + UP * 214 - S * 128 + F * 50, b0 + UP * 90 - S * 122 + F * 96, b0 + UP * 46 - S * 70 + F * 150]
    tube(w, ar, 27, (A, W.BLUE, A), "sea", 32)
    for i in range(44):                                           # pins and needles, right up to Norway
        t = i / 44
        k = min(2, int(t * 3))
        c = ar[k] + (ar[k + 1] - ar[k]) * (t * 3 - k)
        v = W.unit(ar[k + 1] - ar[k])
        x = W.unit(np.cross(v, F + UP * 0.3))
        a = 2.4 * i
        o = x * math.cos(a) + np.cross(v, x) * math.sin(a)
        w.part = "pin"
        w.plate(c + o * 52, x, o, (5, 5, 30), C)
        w.plate(c + o * 71, o, v, (10, 9, 10), B if i % 2 else W.BLUE)
    ax = W.unit(UP + S * 0.62)                                    # and the island has dropped off
    ic = P(10, -190, 122)
    for h in range(6):
        r = (124, 128, 118, 104, 92, 82)[h]
        w.part = "isle"
        hoop(w, ic + ax * (14 + 36 * h), ax, F, r, max(6, round(math.tau * r / 38)), 38, 16, (C, C, C, B) if h % 2 else (C, C, W.BLUE), tilt=0.16 * (h - 1), off=h % 2)
    ih = ic + ax * 276
    fw = W.unit(F + UP * 0.1)
    fs = np.cross(ax, fw)
    orb(w, ih, ax, fw, 74, ((C,), (C, C, B)), "isle", 7, 33)
    for e in (-1, 1):
        for m in range(3):
            w.part = "face"
            w.plate(ih + W.unit(fw + fs * (0.36 * e + 0.12 * (m - 1)) + ax * (0.10 - 0.05 * (m == 1))) * 90, fw, W.unit(fs + ax * 0.5 * (m - 1)), (8, 11, 14), B)
    hoop(w, ih + W.unit(fw - ax * 0.38) * 90, fw, ax, 11, 6, 11, 9, (B,), tilt=0)
    for m in range(6):                                            # with its palm tree over one eye
        w.part = "palm"
        w.plate(ih + ax * (84 + 21 * m) + fw * 2.5 * m, fs, ax, (14, 14, 21), B if m % 2 else W.BLUE)
    for i in range(8):
        a = math.tau * i / 8
        o = fw * math.cos(a) + fs * math.sin(a)
        for m in range(3):
            w.part = "palm"
            w.plate(ih + ax * (212 + 6 * m - 15 * m * m) + o * (22 + 34 * m), W.unit(ax + o * (0.1 + 0.4 * m)), W.unit(o - ax * (0.1 + 0.4 * m)), (21, 8, 36), A if (i + m) % 4 else W.BLUE)
    for i in range(3):                                            # there are people living on its knee
        w.part = "house"
        hs(w, P(-10 + 40 * i, -190 - 50 * (i % 2) + 14, 60) + ax * 60 + F * 132, W.unit(ax + F * 0.9), F, (B, A, W.BLUE)[i], C, 1, 0.5, A)
    tube(w, [ic + ax * 170 - S * 96, ic + ax * 110 - S * 150 + F * 60, ic + ax * 60 - S * 90 + F * 128], 21, (C, C, B), "isle", 28)
    for i in range(6):                                            # you can hear it from Denmark
        k = 13 + 6 * i
        p = ih + UP * (110 + 40 * i) - S * (60 + 22 * i) + F * 30
        for e in (-1, 1):
            w.part = "snore"
            w.plate(p + UP * k * 0.8 * e, F, S, (6, 8, k * 1.6), C if i % 2 else W.BLUE)
        w.plate(p, F, W.unit(UP - S * 0.9), (6, 8, k * 1.7), C if i % 2 else W.BLUE)
    for i in range(7):                                            # it has missed two tides, and they have come to see
        a = -1.1 + 2.2 * i / 6
        d = W.unit(UP * math.cos(1.05) + (F * math.cos(a) + S * math.sin(a)) * math.sin(1.05))
        f = turned(d, UP)
        s = np.cross(d, f)
        for j in range(3):
            for m in range(5):
                b1 = 0.15 + 0.42 * m
                q = d * (R + 24) + s * 38 * (j - 1) - f * 34 + d * 82 * math.sin(b1) + f * 66 * (1 - math.cos(b1))
                w.part = "tide"
                w.plate(q, W.unit(-f * math.cos(b1) * 0.6 + d * 0.8 * math.sin(b1) + d * 0.01), W.unit(d * math.cos(b1) + f * math.sin(b1)), (36, 13, 36), ((A, B)[i % 2]) if m < 4 else W.BLUE)
        for e in (-1, 1):
            w.part = "face"
            w.plate(d * (R + 74) + s * 22 * e + f * 4, f, d, (14, 10, 22), W.BLUE)

    def clear(d1, x, z):
        return d1 @ UP > 0.70 or (d1 @ F > 0.42 and d1 @ UP > 0.25)

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        elif k % 6 == 1:                                          # boats, which are stuck, and being nice about it
            s1 = np.cross(d1, f1)
            for e in (-1, 1):
                for i in range(3):
                    w.part = "boat"
                    w.plate(c1 + d1 * 26 + f1 * 36 * (i - 1) + s1 * (27 - 9 * abs(i - 1)) * e, W.unit(s1 * e - d1 * 0.4), f1, (30, 9, 36), C if i % 2 else B)
            for m in range(4):
                w.part = "boat"
                w.plate(c1 + d1 * (56 + 32 * m), s1, d1, (9, 9, 31), W.BLUE)
                if m:
                    w.plate(c1 + d1 * (52 + 32 * m) + f1 * (40 - 8 * m), s1, d1, (62 - 15 * m, 7, 30), W.BLUE if m % 2 else A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)

    def paint(d1, i, h):
        if d1 @ F > 0.36 and d1 @ UP < 0.9:
            return ("land", (A if (h + i // 3) % 3 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (B if (h // 3) % 2 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "palm", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pillow")
    land.first(w, "face", "pin", "snore", "palm", "boat", "foam", "sea", "isle", "bench", "tide", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(660, -170, 330), P(-20, -10, 230), 106, UP),
    "heads": look(P(330, -10, 470), P(-10, -20, 420), 104, UP),
    "pins": look(P(290, -60, 210), P(20, -30, 230), 104, UP),
    "asleep": look(P(230, -330, 400), P(0, -40, 390), 104, UP),
    "tides": look(P(200, 0, 520), P(430, 0, -140), 112, UP),
    "behind": look(P(-520, 150, 330), P(-20, -10, 260), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Thistimeanet", "cytoplasm": ("Tideline", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpanishDancer", "Space", 4), ("Solaster", "Time", 4), ("Harlequin", "Mass", 4), ("Mola", "Charge", 2), ("MantisShrimp", "Mass", 4))]
HIVES = []

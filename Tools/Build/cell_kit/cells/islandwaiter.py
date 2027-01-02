"""An island carrying a very full tray of smaller islands across the sea
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "islandwaiter"
SEED = 4948
NAME = "One of Them Is a Soup"
DESCRIPTION = "The big island has got all of the little ones on a tray and it has a long way to go. Mind your backs, it says, and it keeps its elbow in."
ORIGIN = {
    "maker": "an island, with a long way to go",
    "today": "a lot of little ones, on a tray",
    "needs": "a sea, with tables",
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


def isle(w, c, u, f, r, kind, k=1.0):
    """a small one"""
    for h in range(2):
        w.part = "isle"
        hoop(w, c + u * (9 + 19 * h) * k, u, f, r - 13 * h, max(6, round(math.tau * r / 30)), 24 * k, 13, (C, C, W.BLUE) if h == 0 else (B, B, C), tilt=0.45 + 0.3 * h, off=h % 2)
    w.part = "isle"
    w.plate(c + u * 34 * k, u, f, (r * 1.05, 11, r * 1.05), B)
    p = c + u * 40 * k
    s = np.cross(u, f)
    if kind == 0:                                                 # a palm tree
        for m in range(4):
            w.part = "palm"
            w.plate(p + u * (13 + 25 * m) * k + f * 2.5 * m * m * k, W.unit(f - u * 0.2 * m), W.unit(u + f * 0.2 * m), (10 * k, 10 * k, 25 * k), W.BLUE)
        for m in range(6):
            o = f * math.cos(math.tau * m / 6) + s * math.sin(math.tau * m / 6)
            w.plate(p + u * 108 * k + f * 22 * k + o * 25 * k, W.unit(u + o * 0.35), W.unit(o - u * 0.3), (15 * k, 7, 38 * k), B)
    elif kind == 1:                                               # that is the soup
        for h in range(3):
            w.part = "bowl"
            hoop(w, p + u * (12 + 21 * h) * k, u, f, (34, 27, 19)[h] * k, 8 - h, 24 * k, 10, (C, C, W.BLUE), tilt=0.4, off=h % 2)
        for m in range(4):
            w.part = "steam"
            hoop(w, p + u * (86 + 26 * m) * k + f * 10 * math.sin(2 * m), u, f, (10 + 5 * m) * k, 5 + m, 13, 8, (W.BLUE,), tilt=0.4)
    elif kind == 2:                                               # a lighthouse
        for h in range(4):
            w.part = "light"
            hoop(w, p + u * (13 + 25 * h) * k, u, f, (20 - 2.5 * h) * k, 6, 25 * k, 9, (C,) if h % 2 else (W.BLUE,), tilt=0, off=h % 2)
        orb(w, p + u * 118 * k, u, f, 14 * k, ((A,), (A,)), "light", 3, 13)
    else:
        hs(w, p, u, f, W.BLUE, C, 1, 0.72 * k, A)


def rest(w):
    c = P(0, 0, 16)
    u = W.unit(UP + S * 0.10)                                     # it is a bit heavy on that side
    f = W.unit(F - u * float(F @ u))
    s = np.cross(u, f)
    top = giant(w, c, u, f, 1.18, C, B, ([(-62, 236, 10), (-128, 178, 20), (-92, 130, 66)], [(62, 236, 10), (124, 262, 20), (150, 352, 24)]), (0.9, 0.5))
    for m in range(13):                                           # it has got grass on, that is what it wears
        a = math.tau * m / 13
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "hair"
        w.plate(top + u * 124 + o * 34, W.unit(u + o * 0.5), W.unit(o + u * 0.5), (18, 10, 45), B)
    for m in range(3):
        w.part = "hair"
        w.plate(top + u * (142 + 24 * m) + s * 5 * m, f, u, (10, 10, 23), W.BLUE)
    for m in range(6):
        o = f * math.cos(math.tau * m / 6) + s * math.sin(math.tau * m / 6)
        w.plate(top + u * 214 + s * 10 + o * 27, W.unit(u + o * 0.35), W.unit(o - u * 0.3), (16, 7, 42), B)
    for q in (-1, 1):                                             # and a tie
        w.part = "tie"
        w.plate(top - u * 26 + f * 80 + s * 22 * q, f, W.unit(s * q + u * 0.25), (30, 12, 32), A)
        w.plate(top - u * 26 + f * 82 + s * 32 * q, f, W.unit(s * q - u * 0.25), (30, 13, 20), A)
    for h in range(4):                                            # a cloth, over that arm
        for j in range(3):
            w.part = "cloth"
            w.plate(c + (s * -118 + u * (160 - 27 * h) + f * (30 + 24 * j)) * 1.18 - s * 25, -s, u, (26, 9, 30), W.BLUE if (h + j) % 3 else A)
    tr = c + (s * 150 + u * 352 + f * 24) * 1.18 + u * 40         # mind your backs
    tu = W.unit(u + s * 0.06)
    for m, r in enumerate((26, 72, 118, 164, 210)):
        w.part = "tray"
        hoop(w, tr, tu, f, r, max(5, round(math.tau * r / 47)), 12, 44, (A, A, W.BLUE) if m % 2 else (A, W.BLUE, A), tilt=0, off=m % 2)
    hoop(w, tr + tu * 16, tu, f, 238, 34, 34, 11, (A, W.BLUE), tilt=-0.35)
    g = np.cross(tu, f)
    for i, (r, a, k2, kd, z) in enumerate(((0, 0, 50, 0, 1.25), (142, 0.2, 40, 1, 1), (150, 1.35, 42, 2, 1), (142, 2.5, 38, 3, 1), (150, 3.6, 42, 0, 0.95), (142, 4.6, 38, 2, 0.9), (148, 5.5, 36, 3, 0.95))):
        isle(w, tr + tu * 9 + (f * math.cos(a) + g * math.sin(a)) * r, tu, W.unit(f * math.cos(a) + g * math.sin(a) + f * 0.01), k2, kd, z)
    for m in range(26):                                           # it makes a bit of a wave when it walks
        a = math.tau * m / 26
        for h in range(3):
            r = 172 + 39 * h
            o = F * math.cos(a) + S * math.sin(a)
            d = W.unit(o * r + UP * (R + 12 + low(r, 0)))
            w.part = "wave"
            w.plate(d * (R + 22 + 10 * (2 - h) + 9 * (m % 2)), W.unit(d + o * 0.8), np.cross(d, o), (24, 12, math.tau * r / 26 * 0.92), W.BLUE if (m + h) % 2 else A)
    T = 9
    for i in range(T):                                            # these have been waiting ages
        a = math.tau * i / T + 0.25
        e = 0.86 + 0.42 * (i % 2)
        d = W.unit(UP * math.cos(e) + (F * math.cos(a) + S * math.sin(a)) * math.sin(e))
        f1 = turned(d, UP)
        s1 = np.cross(d, f1)
        p = d * (R + 18)
        for m in range(3):
            w.part = "table"
            w.plate(p + d * (12 + 24 * m), f1, d, (15, 15, 23), W.BLUE)
        for m, r in enumerate((20, 52)):
            hoop(w, p + d * 82, d, f1, r, (5, 9)[m], 11, 31, (B, W.BLUE) if m else (B,), tilt=0)
        for m in range(10):
            o = f1 * math.cos(math.tau * m / 10) + s1 * math.sin(math.tau * m / 10)
            w.part = "cloth"
            w.plate(p + d * 63 + o * 73, o, d, (41, 8, 31), B if m % 2 else W.BLUE)
        w.part = "tie"
        w.plate(p + d * 98, f1, d, (9, 9, 19), A)                 # with a candle
        w.plate(p + d * 114, f1, W.unit(d + f1), (9, 9, 11), C)
        for q in (-1, 1):                                         # two rocks, having a night out
            c1 = p + s1 * 118 * q
            for h in range(4):
                r = (38, 41, 34, 18)[h]
                w.part = "rock"
                hoop(w, c1 + d * (14 + 27 * h), d, f1, r, max(5, round(math.tau * r / 29)), 28, 12, (C, C, W.BLUE) if (i + q) % 3 else (A, A, W.BLUE), tilt=(-0.1, 0, 0.25, 0.7)[h], off=h % 2)
            for y in (-1, 1):
                w.part = "face"
                w.plate(c1 + d * 76 - s1 * 40 * q + f1 * 14 * y, -s1 * q, d, (15, 13, 19), W.BLUE)
                w.plate(c1 + d * 78 - s1 * 47 * q + f1 * 14 * y, -s1 * q, d, (8, 9, 9), B)
            if q > 0:                                             # over here
                tube(w, [c1 + d * 62 + s1 * 36, c1 + d * 110 + s1 * 54, c1 + d * 162 + s1 * 34], 9, (C, W.BLUE), "rock", 18)

    def clear(d1, x, z):
        if d1 @ UP > 0.86:
            return True
        for i in range(T):
            a = math.tau * i / T + 0.25
            e = 0.86 + 0.42 * (i % 2)
            if d1 @ W.unit(UP * math.cos(e) + (F * math.cos(a) + S * math.sin(a)) * math.sin(e)) > 0.93:
                return True
        return False

    def put(k, d1, x, z):                                         # and the sea is in between
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if k % 5 == 0:
            isle(w, c1 + d1 * 4, d1, f1, 46, k // 5 % 4, 1.0)
        else:
            for m in range(5):
                w.part = "wave"
                w.plate(c1 + d1 * (12 + 13 * math.sin(math.pi * m / 4)) + s1 * 31 * (m - 2), W.unit(d1 + f1 * 0.9), s1, (29, 12, 29), A if m % 2 else W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A, C, B)[(h // 2) % 3] if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "cup", "file", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "face", "hand", "tie", "palm", "steam", "bowl", "light", "window", "door", "house", "roof", "isle", "hair", "cloth", "giant", "tray", "table", "rock", "wave", "land", "core", "core")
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
    "whole": look(P(780, -240, 440), P(0, 60, 230), 104, UP),
    "tray": look(P(300, 480, 640), P(20, 190, 470), 104, UP),
    "waiter": look(P(400, -60, 330), P(0, 60, 330), 106, UP),
    "under": look(P(230, 330, 250), P(10, 170, 460), 108, UP),
    "table": look(P(560, 60, -20), P(300, 40, 20), 108, UP),
    "over": look(P(-60, 160, 700), P(60, 130, 160), 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Rigging", "cytoplasm": ("Tideline", "streams"), "sky": "Itsnottheweight"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpiderCrab", "Time", 4), ("Eunice", "Charge", 4), ("Thunnus", "Space", 4), ("MantisShrimp", "Mass", 4), ("Guitarfish", "Space", 4))]
HIVES = []

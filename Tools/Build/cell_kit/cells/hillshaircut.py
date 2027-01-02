"""A very old hill is having its hair cut.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillshaircut"
SEED = 4697
NAME = "Just Take the Trees Off the Ears"
DESCRIPTION = "He comes up on a ladder with a sheet as big as a parish. It is tucked in all round the bottom. The hill says not too much off and then goes to sleep. It all falls down in lumps with the birds still in. There is a bald bit that everybody knows about and nobody is going to say. He finds a village behind an ear. The one waiting has brought a volcano magazine. He holds up a lake so that it can see the back. A shepherd is told to keep his head still. Fly up under the sheet, through the part that he has not done yet, round the ladder, and past the lake where you can see it all again."
ORIGIN = {
    "maker": "one man with a ladder and a comb",
    "today": "a sheet the size of a parish",
    "needs": "it to keep its head still",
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


HX = W.unit(F)                                                    # the way that the hill is looking
CUT = -0.15                                                       # he has got as far as here


def spot3(lat, q, y=0.0):
    d = W.unit(UP * math.sin(lat) + (F * math.cos(q) + S * math.sin(q)) * math.cos(lat))
    return d * (rise(d) + y), d


def rise(d):
    u = d @ UP
    return R + 10 + 150 * smooth(0.12, 0.62, u) + 26 * smooth(0.6, 1.0, u) - 40 * smooth(0.5, 0.9, d @ HX) * smooth(0.0, 0.3, u)


def shaggy(d):
    return d @ UP > 0.46 and d @ S < CUT and d @ HX < 0.62


def hair(w):
    """not too much off"""
    k = 0
    for i in range(16):
        lat = 0.5 + 0.068 * i
        n = max(3, int(math.tau * R * 1.3 * math.cos(lat) / 58))
        for j in range(n):
            q = math.tau * (j + 0.5 * (i % 2)) / n
            c, d = spot3(lat, q)
            if d @ UP < 0.46 or d @ HX > 0.66:
                continue
            k += 1
            f = turned(d, UP + F * 0.01)
            s = np.cross(d, f)
            if d @ S < CUT:                                       # the part that he has not done yet
                v = W.unit(d * 0.8 - f * 0.7 + s * 0.3 * math.sin(3 * k))
                w.part = "tree"
                for h in range(4):
                    v = W.unit(v - d * 0.22)
                    c = c + v * 27
                    w.plate(c, W.unit(np.cross(v, s)), v, (27 - 4 * h, 12, 26), (C, C, C, B)[h])
            else:
                if math.acos(max(-1, min(1, d @ W.unit(UP * 0.9 - F * 0.2 + S * 0.4)))) < 0.17:
                    continue                                      # a bit that everybody knows about
                w.part = "stubble"
                w.plate(c + d * 11, f, d, (11, 11, 20), C if (i + j) % 3 else B)
    for e in (-1, 1):                                             # and a village behind an ear
        for h in range(3):
            c, d = spot3(0.52, e * 1.42, 30 + 8 * h)
            t = turned(d, S * e)
            w.part = "ear"
            hoop(w, c + S * e * 26 * h, W.unit(S * e + HX * 0.4), UP, 76 - 17 * h, 14 - 3 * h, 24, 13, (A, W.BLUE) if h == 1 else (A,), tilt=0.5)
    w.part = "village"
    for i in range(5):
        c, d = spot3(0.42 + 0.02 * (i % 2), 1.78 + 0.13 * i)
        hs(w, c, d, turned(d, S), (B, W.BLUE, B)[i % 3], C, 1, 0.8)


def face(w):
    """then it went to sleep"""
    for e in (-1, 1):
        c, d = spot3(0.6, 0.3 * e, 12)
        s = turned(d, S)
        f = np.cross(s, d)
        w.part = "eye"
        for i in range(7):
            a = (i - 3) / 3
            w.plate(c + s * 56 * a - UP * 17 * (1 - a * a) + HX * 4, d, W.unit(s + UP * 0.6 * a), (13, 12, 21), W.BLUE)
        w.part = "brow"
        for i in range(5):
            a = (i - 2) / 2
            w.plate(c + s * 58 * a + UP * (48 - 9 * a * a) + HX * 6, d, W.unit(UP + s * 0.4 * a), (24, 14, 34), C)
    w.part = "nose"
    for h in range(4):
        c, d = spot3(0.56 - 0.055 * h, 0, 14 + 10 * h)
        w.plate(c, d, W.unit(UP), (36 + 13 * h, 30 + 8 * h, 33), A)
    w.part = "mouth"
    for i in range(9):
        a = (i - 4) / 4
        c, d = spot3(0.215 + 0.03 * a * a, 0.24 * a, 9)
        w.plate(c, d, turned(d, S), (14, 12, 24), B)


def sheet(w):
    """it is tucked in all the way round"""
    for i in range(17):
        q = i / 16
        lat = 0.13 - 0.62 * q
        r = R + 58 + 118 * smooth(0, 1, q) ** 0.9
        n = max(24, int(math.tau * r * math.cos(lat) / 62))
        for j in range(n):
            a = math.tau * j / n
            if abs(math.remainder(a - math.pi, math.tau)) < 0.3 and q > 0.12:
                continue                                          # it does up at the back
            g = r + 16 * math.sin(11 * a) * q
            d = W.unit(UP * math.sin(lat) + (F * math.cos(a) + S * math.sin(a)) * math.cos(lat))
            t = W.unit(np.cross(d, UP))
            v = W.unit(np.cross(t, d) - d * 0.35 * (1 - q))
            w.part = "sheet"
            w.plate(d * g, W.unit(np.cross(v, t)), t, (min(r * 0.62 / 16, 25) * 0.95, 9, math.tau * r * math.cos(lat) / n * 0.93), (B if i in (0, 1, 15) else (W.BLUE if (j // 2) % 5 else B)))
    w.part = "peg"
    c, d = spot3(0.13, math.pi, 70)
    for e in (-1, 1):
        w.plate(c + UP * 24 * e, d, W.unit(UP + S * 0.3 * e), (15, 13, 52), C)


def barber(w):
    c, d = spot3(0.42, -2.25, 0)                                  # he comes up on a ladder
    foot, d0 = spot3(0.08, -2.4, 90)
    top = c + d * 190
    v = top - foot
    L = float(np.linalg.norm(v))
    v = v / L
    s = W.unit(np.cross(v, d))
    w.part = "ladder"
    n = int(L / 45)
    for i in range(n):
        for e in (-1, 1):
            w.plate(foot + v * L * (i + 0.5) / n + s * 22 * e, d, v, (8, 9, L / n * 0.93), A)
        w.plate(foot + v * L * (i + 0.5) / n, d, s, (7, 7, 34), A)
    w.part = "man"
    person(w, top + v * 4, W.unit(d + UP), W.unit(turned(W.unit(d + UP), UP)), W.BLUE, B, (0.6, 2.1), 1.25)
    m = top + W.unit(d + UP) * 128 + UP * 50
    w.part = "scissors"
    f = turned(d, UP)
    for e in (-1, 1):
        for i in range(3):
            w.plate(m + W.unit(f + S * 0.34 * e) * (30 * i - 26), S, W.unit(f + S * 0.34 * e), (9, 12, 28), A)
        hoop(w, m - f * 66 - S * 28 * e, d, f, 19, 7, 9, 9, (A,), tilt=0)
    c, d = spot3(0.92, 2.6, 120)                                  # he holds a lake up at the back
    w.part = "lake"
    n = W.unit(-d * 0.6 - UP * 0.5)
    g = turned(n, UP)
    h = np.cross(n, g)
    c = d * (R + 300)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if math.hypot(i, j) < 3.3:
                w.plate(c + g * 34 * i + h * 34 * j, n, g, (32, 9, 32), A if (i + j) % 4 else W.BLUE)
    w.part = "rim"
    hoop(w, c, n, g, 128, 22, 15, 14, (C,), tilt=0)
    for k in range(30):                                           # with the birds still in
        a = 2.39996 * k
        c, d = spot3(0.95 - 0.028 * k, 0.5 + 0.055 * k + 0.4 * math.sin(a), 92 + 55 * ((k * 0.618) % 1))
        f = turned(d, F * math.cos(a) + S * math.sin(a))
        w.part = "lock"
        for i in range(3):
            w.plate(c + W.unit(f + d * 0.6 * (i - 1)) * 0 + f * 24 * (i - 1) - d * 9 * (i - 1) ** 2, W.unit(d + f * 0.5 * (i - 1)), f, (17, 9, 23), C)
        if k % 3 == 0:
            w.part = "bird"
            for e in (-1, 1):
                w.plate(c + d * 19 + np.cross(d, f) * 12 * e, W.unit(d - np.cross(d, f) * 0.5 * e), np.cross(d, f), (10, 5, 20), A)


def rest(w):
    def clear(d, x, z):
        return d @ UP > -0.62

    def put(k, d, x, z):                                          # the ones waiting have a magazine
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 2 % 3], C, 1, 0.8)
        else:
            w.part = "bush"
            hoop(w, c + d * 18, d, f, 19, 7, 26, 8, (C,), tilt=0.3)
    spread(w, 70, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.05:
            if d @ HX > 0.55:
                return ("skin", A if (i + h) % 5 else W.BLUE, False, 0)
            return ("skin", A if (i + 2 * h) % 3 else W.BLUE, d @ UP > 0.3 and d @ S > CUT, 0)
        return ("under_", (B, W.BLUE, C, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C, B)[int((3 * q + 5 * lat) % 2)], 0) if int((3 * q + 5 * lat) * 2) % 2 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    barber(w)
    face(w)
    hair(w)
    sheet(w)
    rest(w)
    core(w)
    air.fill(w, "comb", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="scissors")
    land.first(w, "scissors", "man", "bird", "lock", "ladder", "lake", "rim", "peg", "eye", "brow", "mouth", "nose", "ear", "window", "door", "house", "village", "roof", "tree", "stubble", "bush", "sheet", "skin", "under_", "core", "core")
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
    "whole": look(F * 900 + UP * 620 + S * 220, UP * 160, 104, UP),
    "face": look(F * 900 + UP * 420 - S * 130, F * 300 + UP * 400, 104, UP),
    "hair": look(spot3(0.72, -2.9, 250)[0], spot3(1.0, -1.2, 60)[0], 106, UP),
    "ladder": look(spot3(0.3, -1.6, 330)[0], spot3(0.62, -2.3, 150)[0], 106, UP),
    "lake": look(spot3(1.2, 0.3, 270)[0], spot3(0.95, 2.6, 260)[0], 106, UP),
    "back": look(spot3(-0.2, 3.14, 330)[0], spot3(0.5, 3.14, 130)[0], 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Closeshave", "cytoplasm": ("Pockets", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ailurus", "Charge", 4), ("Manis", "Mass", 4), ("Triturus", "Time", 4), ("Paddlefish", "Space", 4), ("Macrochelys", "Charge", 4))]
HIVES = []

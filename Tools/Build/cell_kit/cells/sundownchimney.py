"""The sun has come down a chimney by mistake and is stuck.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sundownchimney"
SEED = 4814
NAME = "It Came Down the Wrong One"
DESCRIPTION = "The sun was going down, and it came down the wrong one. It is stuck in the chimney of number nine. All of the windows are gold and the soup has boiled twice. They are pushing with a mop. The other side of the world has rung up to ask where it is."
ORIGIN = {
    "maker": "the sun, who was not looking",
    "today": "number nine, a mop and a telephone",
    "needs": "it out before breakfast",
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



def rise(d):
    return R + 12


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def number_nine(w):
    """with the front off, so that you can see"""
    for h in range(6):
        z = 22 + 44 * h
        for j in range(-4, 5):
            if abs(j) < 2 and h < 2:
                continue                                          # the fire goes here
            w.part = "wall"
            w.plate(P(-122, 44 * j, z), F, UP, (42, 13, 42), W.BLUE if (j + h) % 4 == 0 else B)
        for i in range(-2, 3):
            for e in (-1, 1):
                hole = i in (-1, 1) and h in (1, 2, 4)
                w.part = "gold" if hole else "wall"
                w.plate(P(44 * i, 204 * e, z), S, UP, (42 if not hole else 34, 13 if not hole else 8, 42), C if hole else B)
    for lev in (0, 1):
        for i in range(-2, 3):
            for j in range(-4, 5):
                if lev and (i < -1 and abs(j) < 2):
                    continue
                w.part = "floor"
                w.plate(P(44 * i, 44 * j, 2 + 130 * lev), UP, F, (42, 9, 42), A if (i + j) % 2 else W.BLUE)
    for h in range(5):                                            # the flue, and it is glowing
        for e in (-1, 1):
            w.part = "flue"
            w.plate(P(-88, 62 * e, 64 + 44 * h), S, UP, (50, 14, 42), A)
        if h != 1:
            w.plate(P(-60, 0, 64 + 44 * h + (22 if h == 0 else 0)), F, UP, (108, 12, 40 if h else 20), A if h % 2 else W.BLUE)
    for m in range(5):
        w.part = "glow"
        w.plate(P(-92, 18 * (m - 2), 14 + 6 * (m % 2)), W.unit(F + S * 0.2 * (m - 2)), W.unit(UP + S * 0.3 * (m - 2)), (14, 10, 34), C)
    for i in range(6):                                            # the roof, with the front off too
        for e in (-1, 1):
            q = (i + 0.5) / 6
            y, z = 222 * (1 - q), 266 + 150 * q
            for j in range(5):
                x = -106 + 44 * j
                if y < 78 and j < 4:
                    continue
                w.part = "roof"
                w.plate(P(x, y * e, z), W.unit(UP * 222 + S * 150 * e), W.unit(S * -222 * e + UP * 150), (42, 12, 43), C if (i + j) % 4 else W.BLUE)
    for h in range(4):                                            # the chimney of number nine
        z = 300 + 40 * h
        r = 74 + (12 * (h - 1) if h > 1 else 0)
        w.part = "chimney"
        hoop(w, P(-40, 0, z), UP, F, r, 11, 39, 15, (A, A, W.BLUE) if h % 2 else (A,), tilt=0.28 if h > 1 else 0, off=h % 2)
    c = P(-40, 0, 510)                                            # the wrong one
    w.part = "sun"
    orb(w, c, UP, F, 118, ((C,), (C, C, C, W.BLUE)), "sun", 0, 41)
    for i in range(14):
        a = math.tau * i / 14
        for e, rr in ((0.02, 0), (0.52, 1)):
            aa = a + rr * math.pi / 14
            o = W.unit((F * math.cos(aa) + S * math.sin(aa)) * math.cos(e) + UP * math.sin(e))
            t = W.unit(np.cross(o, UP))
            for m in range(2):
                w.part = "ray"
                w.plate(c + o * (158 + 42 * m), np.cross(o, t), o, (26 - 11 * m, 10, 40), C if m == 0 else W.BLUE)
    for e in (-1, 1):                                             # it is very sorry
        g = W.unit(F + S * 0.34 * e + UP * 0.14)
        w.part = "face"
        w.plate(c + g * 131, g, UP, (28, 12, 34), W.BLUE)
        w.plate(c + g * 139 - UP * 8, g, UP, (12, 8, 15), B)
    for m in range(5):
        g = W.unit(F + S * 0.13 * (m - 2) - UP * (0.22 + 0.035 * (m - 2) ** 2))
        w.part = "face"
        w.plate(c + g * 132, g, W.unit(S - UP * 0.32 * (m - 2)), (13, 11, 21), B)
    for k, (x, y) in enumerate(((-30, -30), (-24, 34))):          # with a mop
        w.part = "folk"
        person(w, P(x, y, 8), UP, -F, (B, C)[k], C if k == 0 else B, (2.8, 2.8), 0.82)
    for h in range(4):
        w.part = "mop"
        w.plate(P(-86, 0, 50 + 38 * h), F, UP, (8, 8, 36), W.BLUE)
    for i in range(6):
        a = math.tau * i / 6
        w.plate(P(-86, 0, 206) + (F * math.cos(a) + S * math.sin(a)) * 13, W.unit(F * math.cos(a) + S * math.sin(a)), UP, (13, 8, 26), W.BLUE)
    for j in range(2):                                            # the soup, which has boiled twice
        for i in range(2):
            w.part = "table"
            w.plate(P(56 + 38 * i, 96 + 38 * j, 52), UP, F, (36, 8, 36), C)
    w.plate(P(75, 115, 28), F, UP, (12, 12, 40), W.BLUE)
    w.part = "soup"
    hoop(w, P(75, 115, 72), UP, F, 23, 9, 26, 7, (B, W.BLUE), tilt=0.2)
    for m in range(4):
        w.plate(P(75 + 9 * math.sin(2 * m), 115 + 9 * math.cos(2 * m), 100 + 8 * m), F, W.unit(UP + S * 0.5 * math.sin(3 * m)), (10, 6, 17), W.BLUE)
    w.part = "folk"
    person(w, P(76, -110, 8), UP, W.unit(F + S * 0.3), W.BLUE, C, (0.6, 2.5), 0.84)      # the other side has rung up
    for m in range(9):
        a = 0.7 * m
        w.part = "wire"
        w.plate(P(88, -152 + 6 * math.cos(a), 60 + 9 * m), F, W.unit(UP + S * 0.8 * math.sin(a)), (6, 6, 13), C)
    for k in range(4):
        w.part = "folk"
        person(w, P(40, -132 + 88 * k, 138), UP, W.unit(F * (1 if k % 2 else -1) + S * 0.4), (C, W.BLUE, B, C)[k], (B, C, W.BLUE, B)[k], (2.4, 2.4) if k % 2 else (0.4, 2.7), 0.78)


def rest(w):
    number_nine(w)
    for k in range(18):
        a = 2.39996 * k
        q = 0.66 + 0.036 * k
        d = W.unit(UP * math.cos(q) + (F * math.cos(a) + S * math.sin(a)) * math.sin(q))
        w.part = "folk"
        person(w, d * rise(d), d, W.unit(turned(d, UP)), (B, C, W.BLUE)[k % 3], (C, B, B)[k % 3], (0.4, 2.7) if k % 2 else (2.5, 2.5), 1.05)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.72 or 0 < t < 1.3 and abs(y) < 150

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.2)
        c = d * (rise(d) + 3)
        if d @ UP > -0.25:                                        # the right one is one of these
            hs(w, c, d, f, (B, W.BLUE, B)[k % 3], (A, B, A)[k % 3], 1 + k % 3, 1.05, C)
            w.part = "chimney"
            hoop(w, c + d * (178 + 40 * (k % 3)) - f * 18, d, f, 14, 6, 40, 8, (A, W.BLUE), tilt=0)
        else:                                                     # the other side, in the dark
            hs(w, c, d, f, (A, W.BLUE)[k % 2], (B, A)[k % 2], 1 + k % 2, 1.05, W.BLUE)
            s = np.cross(d, f)
            w.part = "folk"
            p = c + f * 74 - d * 3
            person(w, p, d, f, B, W.BLUE, (0.5, 1.6), 1.05)
            w.part = "lantern"
            w.plate(p + s * 50 + f * 34 + d * 44, f, d, (24, 24, 32), C)
    spread(w, 158, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((C if d @ UP > 0.30 else (B if d @ UP > -0.2 else A)) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if lat > 0.1 else A) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "broom", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "face", "mop", "glow", "lantern", "folk", "wire", "soup", "table", "sun", "ray", "flue", "gold", "floor", "wall", "window", "door", "house", "chimney", "roof", "land", "core", "core")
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
    "whole": look(P(860, 330, 470), P(-40, 0, 330), 104, UP),
    "front": look(P(470, 10, 230), P(-40, 0, 260), 108, UP),
    "room": look(P(190, -150, 90), P(-80, 30, 80), 110, UP),
    "sun": look(P(330, -230, 600), P(-40, 0, 490), 104, UP),
    "street": look(at_(1.22, 20, 250)[0], P(0, 0, 330), 110, at_(0.9)[1]),
    "dark": look(at_(2.70, 210, 230)[0], at_(2.1, -60, 60)[0], 108, at_(2.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lampions", "cytoplasm": ("Cinders", "layers"), "sky": "Marbling"}
FLORA = [
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Boojum", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmeleon", "Mass", 4), ("Geococcyx", "Charge", 4), ("AntLion", "Time", 4), ("Upupa", "Space", 4), ("Chlamyphorus", "Mass", 4))]
HIVES = []

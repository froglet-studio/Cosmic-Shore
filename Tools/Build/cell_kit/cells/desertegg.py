"""A desert run through a giant egg timer that people live in, moving house every three minutes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "desertegg"
SEED = 4838
NAME = "Everybody Move Down, Please"
DESCRIPTION = "The town is in the egg timer. When the sand has gone they all pick up their houses and go to the other end, and it is turned over. Everybody move down, please. It does very good eggs. Nobody has ever finished a jigsaw."
ORIGIN = {
    "maker": "somebody who likes them soft",
    "today": "one egg timer, with people in it",
    "needs": "somebody to turn it over",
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
    a, b = float(d @ F), float(d @ S)
    return R + 16 + 20 * abs(math.sin(5 * a + 2.2 * math.sin(3 * b))) * (1 - smooth(0.80, 0.92, float(d @ UP)))


def P(x, y, z):
    return UP * (R + 30 + z) + F * x + S * y


PROF = ((26, 182), (66, 204), (112, 206), (158, 184), (200, 138), (234, 80), (262, 34), (290, 34), (318, 80), (352, 138), (394, 184), (440, 206), (486, 204), (526, 182))


def egg(w, c, u, f, r, hues):
    for h, (z, q) in enumerate(((0.12, 0.62), (0.44, 0.94), (0.80, 1.0), (1.18, 0.88), (1.52, 0.62), (1.78, 0.28))):
        w.part = "egg"
        hoop(w, c + u * z * r, u, f, q * r, max(6, round(math.tau * q * r / 32)), 0.38 * r, 12, hues, tilt=(-0.9, -0.3, 0.12, 0.42, 0.75, 1.1)[h], off=h % 2)


def carrier(w, c, u, f, hue, roof, k=0.62):
    """somebody with their house on their head"""
    w.part = "folk"
    person(w, c, u, f, hue, W.BLUE, (2.7, 2.7), 0.92)
    hs(w, c + u * 100, W.unit(u + f * 0.12), f, W.BLUE if hue != C else A, roof, 1, k, C if roof != C else B)


def rest(w):
    for i, (a, b) in enumerate(zip(PROF, PROF[1:])):              # the glass
        z, r = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = 16 if r > 60 else 8
        for j in range(n):
            t = math.tau * j / n
            o = F * math.cos(t) + S * math.sin(t)
            v = W.unit(o * (b[1] - a[1]) + UP * (b[0] - a[0]))
            w.part = "glass"
            w.plate(P(0, 0, z) + o * r, np.cross(np.cross(UP, o), v), v, (9, 9, L * 0.98), A if (i + j) % 5 else W.BLUE)
        if i in (0, 3, 9, 12):
            w.part = "glass"
            hoop(w, P(0, 0, b[0]), UP, F, b[1] + 3, round(math.tau * b[1] / 40), 10, 10, (A, W.BLUE), tilt=0)
    for z in (0, 552):                                            # the ends
        for m, r in enumerate((24, 68, 112, 156, 200, 242)):
            n = max(5, round(math.tau * r / 46))
            for j in range(n):
                t = math.tau * (j + 0.5 * (m % 2)) / n
                o = F * math.cos(t) + S * math.sin(t)
                w.part = "wood"
                w.plate(P(0, 0, z) + o * r, UP, o, (math.tau * r / n * 0.95, 24, 41), B if (m + j) % 6 else W.BLUE)
    for q in range(4):                                            # the posts are turned
        t = math.tau * (q + 0.5) / 4
        o = F * math.cos(t) + S * math.sin(t)
        for h in range(12):
            r = 15 + 9 * abs(math.sin(math.pi * h / 4))
            w.part = "wood"
            hoop(w, P(0, 0, 35 + 44 * h) + o * 236, UP, F, r, 7, 42, 11, (B, B, W.BLUE) if h % 4 else (C,), tilt=0, off=h % 2)
    for m, r in enumerate((30, 74, 118, 160)):                    # the sand that has come down
        n = max(6, round(math.tau * r / 42))
        for j in range(n):
            t = math.tau * (j + 0.5 * (m % 2)) / n
            o = F * math.cos(t) + S * math.sin(t)
            w.part = "sand"
            w.plate(P(0, 0, 92 - 14 * m) + o * r, W.unit(UP + o * 0.32), W.unit(o - UP * 0.32), (math.tau * r / n * 0.95, 14, 43), C if (m + j) % 6 else W.BLUE)
    for h in range(8):
        w.part = "sand"
        hoop(w, P(0, 0, 118 + 22 * h), UP, F, 11 + (h == 0) * 9, 6, 20, 9, (C,), tilt=0, off=h % 2)
    for m, r in enumerate((26, 62, 98, 132)):                     # and what has not
        n = max(6, round(math.tau * r / 40))
        for j in range(n):
            t = math.tau * (j + 0.5 * (m % 2)) / n
            o = F * math.cos(t) + S * math.sin(t)
            w.part = "sand"
            w.plate(P(0, 0, 332 + 13 * m) + o * r, W.unit(UP - o * 0.42), W.unit(o + UP * 0.42), (math.tau * r / n * 0.95, 14, 40), C if (m + j) % 6 else W.BLUE)
    for k in range(10):                                           # everybody move down
        t = math.tau * k / 10 + 0.2
        r = 96 + 38 * (k % 2)
        o = F * math.cos(t) + S * math.sin(t)
        c = P(0, 0, 100 - 0.32 * r + 10) + o * r
        if k % 2:
            hs(w, c, UP, -o, (B, A, W.BLUE)[k % 3], (A, B, B)[k % 3], 1, 0.72, C)
        else:
            carrier(w, c, UP, W.unit(np.cross(UP, o)), (A, B)[k % 4 == 0], (B, A)[k % 4 == 0], 0.50)
    for k in range(5):                                            # and some have not started
        t = math.tau * k / 5 + 0.5
        o = F * math.cos(t) + S * math.sin(t)
        hs(w, P(0, 0, 372) + o * 104, UP, -o, (B, A)[k % 2], (A, B)[k % 2], 1, 0.70, C)
    for k in range(4):                                            # it is nearly time to turn it
        t = math.pi * k / 2
        o = F * math.cos(t) + S * math.sin(t)
        d = W.unit(P(0, 0, 0) + o * 312)
        w.part = "folk"
        person(w, d * (rise(d) + 4), d, turned(d, -o), C, B, (1.7, 1.7), 1.4)
    for k in range(8):                                            # a queue, with houses on
        t = 0.80 + 0.17 * k
        c, d, f, s = at_(t, 60 * math.sin(1.4 * k), 0)
        carrier(w, d * (rise(d) + 4), d, -f, (A, B)[k % 2], (B, C)[k % 2], 0.74)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.72 or 0.6 < t < 2.2 and abs(y) < 125

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.5 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 4 == 3:                                            # nobody has ever finished one
            for i in range(4):
                for j in range(3):
                    if (i * 3 + j * 5 + k) % 5 == 0:
                        continue
                    q = c + f * 43 * (i - 1.5) + s * 43 * (j - 1)
                    e = W.unit(q)
                    w.part = "jigsaw"
                    w.plate(e * (rise(e) + 14), e, turned(e, f), (40, 12, 40), (A, B, W.BLUE)[(i + j) % 3])
                    if j < 2:
                        w.plate(e * (rise(e) + 26) + s * 21, e, s, (15, 9, 17), C)
        else:                                                     # it does very good eggs
            hue = (A, B)[k % 2]
            for h, r in enumerate((44, 26, 40)):
                w.part = "cup"
                hoop(w, c + d * (10 + 24 * h), d, f, r, max(7, round(math.tau * r / 30)), 24, 11, (hue, hue, W.BLUE), tilt=(0.6, 0, -0.5)[h], off=h % 2)
            egg(w, c + d * 74, d, f, 48, (C, C, C, W.BLUE) if k % 4 else (W.BLUE, W.BLUE, C))
    spread(w, 74, clear, put)
    ground(w, rise, 54, lambda d, i, h: ("dune", ((C if float(np.cross(d, F) @ UP) > -0.2 and (h // 4) % 3 else (B if (h // 4) % 2 else A)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "cactus", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="clock")
    land.first(w, "folk", "window", "door", "house", "roof", "sand", "glass", "wood", "jigsaw", "egg", "cup", "dune", "core", "core")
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
    "whole": look(P(780, 380, 420), P(0, 0, 250), 104, UP),
    "glass": look(P(330, 60, 160), P(0, 0, 210), 108, UP),
    "town": look(P(-99, 153, 242), P(30, -60, 110), 112, UP),
    "top": look(P(300, -200, 480), P(0, 0, 400), 106, UP),
    "queue": look(at_(1.62, 190, 230)[0], at_(1.1, 0, 90)[0], 106, at_(1.3)[1]),
    "eggs": look(at_(3.4, 250, 270)[0], at_(3.0, 0, 30)[0], 108, at_(3.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Shelaiditherself", "cytoplasm": ("Kitchen", "streams"), "sky": "Theycantseeme"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Space", 4), ("Mouse", "Mass", 3), ("Panda", "Charge", 2), ("Chlamydoselachus", "Time", 4), ("Koala", "Space", 2))]
HIVES = []

"""A draught going through every door in a city, all the way round the world
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "draughtdoors"
SEED = 4891
NAME = "Somebody Has Left the Back Open"
DESCRIPTION = "A draught lives here. It comes in at the back of the city and goes out at the front, and every door that there is goes bang, one after another, all the way round the world."
ORIGIN = {
    "maker": "a draught, that lives here",
    "today": "two hundred doors, all open",
    "needs": "somebody, who left the back one",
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


N = 30


def rest(w):
    for i in range(N):                                            # a corridor, right round the world, with a door every so often
        t = math.tau * (i + 0.5) / N
        k0, d, f, s = at_(t, 0, 0)
        hue = (B, A, C)[i % 3]
        wd, hi = 82, 262
        for h in range(6):                                        # the wall that the door is in
            for e in (-1, 1):
                w.part = "jamb"
                w.plate(d * (R + 40 + 45 * h) + s * (wd + 13) * e, f, d, (24, 32, 43), W.BLUE if h % 3 == 1 else hue)
                for q in range(2):
                    w.part = "paper"
                    w.plate(d * (R + 40 + 45 * h) + s * (wd + 50 + 46 * q) * e, f, d, (45, 13, 43), hue if (h + q + i) % 4 else W.BLUE)
        for m in range(5):
            w.part = "jamb"
            w.plate(d * (R + hi + 34) + s * 41 * (m - 2), f, s, (26, 32, 39), hue if m % 2 else W.BLUE)
            w.part = "paper"
            w.plate(d * (R + hi + 72) + s * 58 * (m - 2), f, s, (43, 13, 56), hue)
        phase = i / N                                             # and every door that there is goes bang, one after another
        op = 1.42 * (0.5 + 0.5 * math.cos(math.tau * phase * 2)) ** 1.6 + 0.02
        side = 1 if i % 2 else -1
        hinge = d * (R + 20) + s * wd * side
        g = W.unit(-s * side * math.cos(op) + f * math.sin(op))
        nn = np.cross(d, g)
        for a in range(4):
            for h in range(6):
                if h == 4 and a in (1, 2):
                    w.part = "pane"
                    w.plate(hinge + g * (21 + 39 * a) + d * (20 + 41 * h), nn, d, (37, 6, 39), W.BLUE)
                    continue
                w.part = "doors"
                w.plate(hinge + g * (21 + 39 * a) + d * (20 + 41 * h), nn, d, (38, 11, 40), (C, B, A)[i % 3] if h not in (2,) or a in (0, 3) else W.BLUE)
        w.part = "knob"
        for e in (-1, 1):
            w.plate(hinge + g * 146 + d * 118 + nn * 15 * e, nn, d, (15, 17, 15), W.BLUE)
        if op < 0.12:                                             # bang
            for m in range(12):
                a = math.tau * m / 12
                v = d * math.sin(a) + s * math.cos(a)
                w.part = "bang"
                w.plate(d * (R + 150) + f * 44 + v * (112 + 26 * (m % 2)), f, v, (15, 8, 50), C if hue != C else B)
        for m in range(7):                                        # it goes straight through the middle of everything
            a = 2.4 * m + i
            tt = t + (m - 3) / 7 * math.tau / N
            k1, d1, f1, s1 = at_(tt, 0, 0)
            w.part = "draught"
            w.plate(d1 * (R + 150 + 66 * math.sin(a)) + s1 * 50 * math.cos(a), W.unit(d1 + s1 * 0.4 * math.sin(a)), W.unit(f1 + s1 * 0.3 * math.cos(a)), (10, 6, 52), W.BLUE)
        k2, d2, f2, s2 = at_(t + math.pi / N, 0, 0)               # the floor, and a rug that keeps getting up
        for m in range(5):
            w.part = "boards"
            for q in range(2):
                k3, d3, f3, s3 = at_(t + math.tau / N * (0.25 + 0.5 * q), 0, 0)
                v = W.unit(d3 * R + s3 * 46 * (m - 2))
                w.plate(v * (R + 20), v, turned(v, f3), (45, 11, 50), (B if m % 2 else W.BLUE) if i % 3 == 1 else (B if (m + q) % 2 else C))
        if i % 3 == 0:
            for m in range(6):
                w.part = "rug"
                x = 15 * (m - 2.5)
                z = 34 + 26 * math.sin(1.25 * m) ** 2 + 9 * m
                w.plate(d2 * (R + z) + f2 * x, W.unit(d2 - f2 * math.sin(2.5 * m) * 1.1), f2, (92, 6, 17), A if m % 2 else C)
        elif i % 3 == 1:                                          # everybody is holding on to something
            w.part = "folk"
            person(w, d2 * (R + 26) + s2 * 58 * side, d2, turned(d2, -f2), (A, C)[i % 2], B, (2.8, 1.5), 1.3)
            w.plate(d2 * (R + 212) + f2 * 40 + s2 * 20 * side, W.unit(d2 + f2), s2, (34, 7, 34), (C, A)[i % 2])
        else:
            for m in range(7):
                w.part = "page"
                w.plate(d2 * (R + 80 + 27 * m) + s2 * 44 * math.sin(2.1 * m) + f2 * 8 * (m - 3), W.unit(d2 + s2 * math.sin(m) + f2 * math.cos(2 * m)), W.unit(f2 + d2 * 0.4 * math.sin(3 * m)), (22, 4, 29), W.BLUE if m % 3 else C)
    for i in range(26):                                           # and out of the front, and up
        t = i / 26
        a = 7 * t
        q = UP * (R + 400 + 220 * t) + (F * math.cos(a) + S * math.sin(a)) * (60 + 170 * t)
        w.part = "draught"
        for m in range(2):
            w.plate(q + UP * 34 * (m - 0.5), W.unit(F * math.cos(a) + S * math.sin(a)), W.unit(np.cross(UP, F * math.cos(a) + S * math.sin(a)) + UP * 0.2), (17, 8, 56), W.BLUE if (i + m) % 3 else A)

    def clear(d, x, z):
        return abs(math.asin(max(-1, min(1, float(d @ S)))) * R) < 232

    def put(k, d, x, z):                                          # the rest of the city, with its shutters going
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        n = 2 + (k * 7) % 4
        hue = (B, W.BLUE, A)[k % 3]
        for h in range(n):
            for o, wide in ((f, 80), (-f, 80), (s, 66), (-s, 66)):
                w.part = "flat"
                w.plate(c + o * (36 if abs(o @ f) > 0.5 else 41) + d * (24 + 46 * h), o, d, (wide, 9, 44), hue)
            for e in (-1, 1):
                w.part = "shut"
                w.plate(c + f * 43 + s * 19 * e + d * (28 + 46 * h), f, d, (13, 5, 22), C)
                w.plate(c + f * 51 + s * (19 * e + 12 * e) + d * (28 + 46 * h), W.unit(s + f * 0.7 * math.sin(k + h + e)), d, (13, 5, 24), A if hue != A else B)
        w.part = "flatroof"
        for e in (-1, 1):
            w.plate(c + d * (46 * n + 21) + s * 21 * e, W.unit(d + s * 0.8 * e), f, (56, 9, 86), C if k % 2 else B)
    spread(w, 118, clear, put)
    ground(w, rise, 52, lambda d, i, h: None if abs(math.asin(max(-1, min(1, float(d @ S)))) * R) < 118 else ("land", (A if (h // 3) % 2 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if (int((lat + 1.6) * 5) + int(q * 5)) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "key", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "knob", "pane", "bang", "doors", "page", "folk", "rug", "draught", "jamb", "paper", "boards", "shut", "flat", "flatroof", "land", "core", "core")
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
    "whole": look(P(560, -640, 380), P(0, 0, 150), 108, UP),
    "through": look(at_(0.11, 0, 130)[0], at_(0.75, 0, 110)[0], 112, at_(0.3)[1]),
    "bang": look(at_(1.40, 0, 200)[0], at_(1.75, 0, 130)[0], 112, at_(1.5)[1]),
    "round": look(at_(3.36, 0, 170)[0], at_(3.76, 0, 130)[0], 112, at_(3.5)[1]),
    "over": look(at_(-0.75, 190, 470)[0], at_(0.05, 0, 190)[0], 108, UP),
    "city": look(W.unit(UP * 0.5 + S * 0.72) * (R + 330), W.unit(-UP * 0.2 + S * 0.9 + F * 0.4) * (R + 60), 110, S),
}
PARTS = {"nucleus": "Peel", "membrane": "Telegraph", "cytoplasm": ("Swarm", "streams"), "sky": "Edge"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dryocopus", "Mass", 4), ("Corgi", "Time", 4), ("WeaverBird", "Charge", 4), ("Badger", "Space", 4), ("Cockroach", "Time", 4))]
HIVES = []

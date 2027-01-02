"""A valley whose hills are eating their dinner with napkins in, and one won't eat its forest.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillsdinner"
SEED = 4844
NAME = "It Has Hidden Its Trees"
DESCRIPTION = "The hills are having their dinner. One of them has hidden its trees under its fork. No lake until you have finished, it is told. The little one has got snow all round its mouth."
ORIGIN = {
    "maker": "nine hills, and their mother",
    "today": "one long table",
    "needs": "everybody to sit up",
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
    return R + 14


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def under(x, y):
    return math.sqrt(max(1, R * R - x * x - y * y)) - R


def tree(w, c, u, f, k, hue=C):
    for h, r in ((0, 26), (1, 18), (2, 8)):
        w.part = "tree"
        hoop(w, c + u * (26 + 23 * h) * k, u, f, r * k, 7 - h, 25 * k, 9, (hue, hue, W.BLUE), tilt=0.5, off=h % 2)
    w.part = "tree"
    w.plate(c + u * 8 * k, f, u, (9 * k, 9 * k, 16 * k), W.BLUE)


def plate(w, c, u, f, r, hue):
    n = round(math.tau * r * 0.62 / 34)
    s = np.cross(u, f)
    for j in range(n):
        a = math.tau * j / n
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "plate"
        w.plate(c + o * r * 0.62 + u * 5, W.unit(u - o * 0.2), o, (math.tau * r * 0.62 / n * 0.95, 9, r * 0.70), hue if j % 3 else W.BLUE)
    w.part = "plate"
    w.plate(c + u * 4, u, f, (r * 0.5, 9, r * 0.5), W.BLUE)


def hill(w, c, u, f, k, hue, bib, mood, hat=False):
    """sitting up, with its napkin in"""
    s = np.cross(u, f)
    prof = ((8, 92), (48, 91), (88, 86), (128, 78), (168, 66), (204, 48), (232, 24))
    for h, (z, r) in enumerate(prof):
        w.part = "hill"
        hoop(w, c + u * (z + 14) * k, u, f, r * k, max(7, round(math.tau * r * k / 42)), 42 * k, 14, ((W.BLUE, W.BLUE, hue) if hat and h > 4 else (hue, hue, hue, W.BLUE)), tilt=(0, 0.05, 0.1, 0.22, 0.4, 0.62, 0.9)[h], off=h % 2)
    p = c + u * 158 * k
    for e in (-1, 1):
        o = W.unit(f + s * 0.36 * e)
        w.part = "face"
        w.plate(p + o * 76 * k + u * 16 * k, o, u, (25 * k, 11, 27 * k), W.BLUE)
        w.plate(p + o * 84 * k + u * (16 - 6 * (mood < 0)) * k + s * 5 * k * (1 if mood < 0 else 0), o, u, (12 * k, 9, 14 * k), bib)
    for m in range(4):
        q = m - 1.5
        o = W.unit(f + s * 0.16 * q)
        w.part = "face"
        w.plate(p + o * 86 * k - u * (30 - mood * (5 * q * q - 6)) * k, o, W.unit(s + u * 0.32 * q * mood), (9 * k, 11, 17 * k), bib)
    for m in range(3):                                            # a napkin
        w.part = "napkin"
        w.plate(c + f * (91 - 3 * m) * k + u * (92 - 27 * m) * k, W.unit(f + u * 0.1), s, ((88, 60, 32)[m] * k, 9, 26 * k)[::-1] if False else (26 * k, 9, (92, 62, 30)[m] * k), bib if m != 1 else W.BLUE)
    for e in (-1, 1):                                             # elbows off
        for m in range(3):
            w.part = "arm"
            w.plate(c + s * (88 - 9 * m) * e * k + u * (84 + 4 * m) * k + f * (28 + 32 * m) * k, u, W.unit(f - s * 0.3 * e), (24 * k, 22, 33 * k), hue if m < 2 else W.BLUE)


def fork(w, c, u, a, k, hue=W.BLUE):
    """lying down, prongs along a"""
    s = np.cross(u, a)
    for m in range(5):
        w.part = "fork"
        w.plate(c + a * (-150 + 36 * m) * k, u, a, (17 * k, 10, 35 * k), hue)
    w.plate(c + a * 22 * k, u, a, (62 * k, 10, 24 * k), hue)
    for m in range(4):
        for h in range(2):
            w.plate(c + a * (50 + 33 * h) * k + s * 17 * (m - 1.5) * k, u, a, (9 * k, 9, 32 * k), hue)


TOP = 62


def rest(w):
    for i in range(17):                                           # the table, and its cloth
        for j in range(5):
            w.part = "table"
            w.plate(P(44 * (i - 8), 43 * (j - 2), TOP), UP, F, (41, 14, 42), W.BLUE if (i + j) % 2 else A)
        for e in (-1, 1):
            w.part = "table"
            w.plate(P(44 * (i - 8), 112 * e, TOP - 24), S, F, (40, 9, 41), A if i % 2 else W.BLUE)
            w.plate(P(44 * (i - 8), 113 * e, TOP - 56 - 6 * (i % 2)), S, F, (24, 8, 28), C if i % 2 else A)
    for x in (-300, 300):
        for y in (-70, 70):
            b0 = under(x, y) - 6
            n = max(2, int((TOP - b0) / 44))
            for h in range(n):
                w.part = "table"
                hoop(w, P(x, y, b0 + (TOP - 12 - b0) * (h + 0.5) / n), UP, F, 17, 6, (TOP - 12 - b0) / n * 0.95, 11, (B, W.BLUE), tilt=0, off=h % 2)
    seats = []
    for i in range(4):
        for e in (-1, 1):
            x = -234 + 156 * i
            z = under(x, 204) + 4
            hue = (B, C, B, C)[i] if e > 0 else (C, B, C, B)[i]
            bib = A
            c = P(x, 206 * e, z)
            seats.append((x, e))
            mood = -1 if (i, e) == (2, 1) else 1
            k = (1.0, 0.92, 0.84, 0.66)[i] if e < 0 else (0.96, 1.0, 0.9, 1.0)[i]
            hill(w, c, W.unit(UP * 2.4 + W.unit(c)), -S * e, k * 1.02, hue, bib, mood, i == 1)
            q = P(x, 62 * e, TOP + 8)
            plate(w, q, UP, F, 44, B if e > 0 else C)
            if mood > 0:                                          # it is forest again
                for m in range(4):
                    a = 1.6 * m + i
                    tree(w, q + (F * math.cos(a) + S * math.sin(a)) * 19 + UP * 9, UP, F, 0.62, C if e > 0 else B)
            else:                                                 # there are trees under that
                fork(w, q + UP * 42 - S * 4, UP, W.unit(-S * 0.8 + F * 0.6), 0.92, A)
                for m in range(3):
                    tree(w, q + F * 21 * (m - 1) + UP * 8, UP, F, 0.42, C)
    c = P(-436, 0, under(-436, 0) + 6)                            # at the end of the table
    hill(w, c, W.unit(UP * 1.6 + W.unit(c)), F, 1.62, B, C, 1, True)
    for m in range(5):                                            # no lake until you have finished
        w.part = "arm"
        w.plate(P(-330 + 26 * m, -118 + 9 * m, 250 + 15 * m), S, W.unit(F + UP * 0.6), (24, 22, 29), B if m < 4 else W.BLUE)
    q = P(20, 0, TOP + 10)                                        # that is the lake
    for h, (z, r) in enumerate(((0, 34), (20, 14), (42, 14), (66, 40), (86, 58))):
        w.part = "bowl"
        hoop(w, q + UP * (10 + z), UP, F, r, max(6, round(math.tau * r / 28)), 22, 9, (C, W.BLUE) if h != 4 else (C,), tilt=(0.5, 0, 0, -0.9, -0.4)[h], off=h % 2)
    for m, r in enumerate((14, 40)):
        n = 5 + 5 * m
        for j in range(n):
            a = math.tau * j / n
            w.part = "bowl"
            w.plate(q + UP * 98 + (F * math.cos(a) + S * math.sin(a)) * r, UP, F * math.cos(a) + S * math.sin(a), (math.tau * r / n * 0.94, 8, 25), A)
    for x, hue in ((-130, C), (176, B)):                          # candles, because it is Sunday
        for h in range(4):
            w.part = "candle"
            hoop(w, P(x, 0, TOP + 24 + 34 * h), UP, F, 13 if h else 24, 6, 32, 9, (hue, W.BLUE), tilt=0, off=h % 2)
        w.part = "flame"
        w.plate(P(x, 0, TOP + 176), F, UP, (17, 11, 32), C)
    hill(w, P(438, 0, under(438, 0) + 6), W.unit(F * 0.9 + UP), -F, 0.86, C, B, 1)

    def clear(d, x, z):
        return d @ UP > 0.55

    def put(k, d, x, z):                                          # the kitchen is all the way round
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        q = k % 5
        if q == 0:                                                # a pan of river
            for h in range(2):
                w.part = "pan"
                hoop(w, c + d * (16 + 32 * h), d, f, 62, 11, 31, 11, (B, B, W.BLUE), tilt=0, off=h % 2)
            for m, r in enumerate((18, 45)):
                n = 6 + 5 * m
                for j in range(n):
                    a = math.tau * j / n
                    w.part = "pan"
                    w.plate(c + d * 50 + (f * math.cos(a) + s * math.sin(a)) * r, d, f * math.cos(a) + s * math.sin(a), (math.tau * r / n * 0.94, 8, 26), A)
            for m in range(4):
                w.part = "pan"
                w.plate(c + d * 48 + f * (82 + 36 * m), d, f, (19, 13, 35), W.BLUE if m % 2 else B)
        elif q == 1:                                              # salt, and pepper
            for h in range(4):
                r = (31, 27, 22, 27)[h]
                w.part = "pot"
                hoop(w, c + d * (18 + 33 * h), d, f, r, 8, 32, 11, ((C, W.BLUE), (A, W.BLUE))[k % 2] if h < 3 else (B,), tilt=0.1, off=h % 2)
            orb(w, c + d * 140, d, f, 15, ((B,), (W.BLUE,)), "pot", 3, 15)
        elif q == 2:
            plate(w, c + d * 3, d, f, 74, (A, C)[k % 2])
            fork(w, c + s * 96 + d * 8, d, f, 0.8, W.BLUE)
        elif q == 3:                                              # and what they are having tomorrow
            for m in range(5):
                a = 1.26 * m
                tree(w, c + (f * math.cos(a) + s * math.sin(a)) * 40, d, f, 1.0, (C, B)[k % 2])
            for h in range(2):
                w.part = "pan"
                hoop(w, c + d * (10 + 20 * h), d, f, 80, 13, 19, 9, (A, W.BLUE), tilt=0, off=h)
        else:
            hill(w, c, d, f, 0.62, (A, C)[k % 2], B, 1, k % 3 == 0)
    spread(w, 104, clear, put)
    ground(w, rise, 54, lambda d, i, h: ("floor", ((B if (i // 2 + h) % 2 else (A if d @ UP > 0.2 else C)) if (i + 2 * h) % 7 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 5) % 2 else B) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "chair", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, 26, 6, second="spoon")
    land.first(w, "face", "flame", "napkin", "fork", "candle", "tree", "arm", "bowl", "plate", "table", "hill", "pot", "pan", "floor", "core", "core")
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
    "whole": look(P(620, 520, 480), P(0, 0, 100), 104, UP),
    "table": look(P(380, 20, 270), P(-436, 0, 190), 104, UP),
    "mother": look(P(-150, -30, 260), P(-436, 0, 200), 100, UP),
    "hidden": look(P(170, -70, 270), P(70, 160, 110), 104, UP),
    "side": look(P(60, 640, 200), P(0, 60, 80), 104, UP),
    "kitchen": look(at_(2.6, 280, 290)[0], at_(2.2, 0, 40)[0], 108, at_(2.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Onemorespoonful", "cytoplasm": ("Kitchen", "layers"), "sky": "Vigil"}
FLORA = [
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Time", 2), ("Micromys", "Charge", 4), ("Helix", "Mass", 4), ("Stegosaur", "Space", 2), ("Goose", "Time", 5))]
HIVES = []

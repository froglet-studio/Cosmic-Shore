"""A mountain sitting very carefully on an egg
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountainegg"
SEED = 4907
NAME = "It Moved"
DESCRIPTION = "The mountain has been sitting on it since the ice went. It is not sure what it is. The valley has knitted something. It moved, the mountain says, and nobody is to breathe."
ORIGIN = {
    "maker": "a mountain, that has not done this before",
    "today": "an egg, the size of a town",
    "needs": "nobody to breathe",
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
    ec = P(0, 0, 176)                                             # it is not sure what it is
    n = 13
    for h in range(n):
        la = -math.pi / 2 + math.pi * (h + 0.5) / n
        r = 150 * math.cos(la) * (1 - 0.13 * math.sin(la))
        q = ec + UP * 186 * math.sin(la)
        m1 = max(5, round(math.tau * r / 42))
        for i in range(m1):
            a = math.tau * (i + 0.5 * (h % 2)) / m1
            o = F * math.cos(a) + S * math.sin(a)
            crack = abs(math.sin(la) * 6 - 0.4 - 1.5 * abs(((3.2 * a) % 2) - 1)) < 0.5
            if crack and math.cos(a - 0.5) > -0.3:
                w.part = "light"                                  # it moved
                w.plate(q + o * (r - 16), W.unit(o * math.cos(la) / 150 + UP * math.sin(la) / 186), np.cross(UP, o), (30, 9, 34), A)
                continue
            w.part = "egg"
            w.plate(q + o * r, W.unit(o * math.cos(la) / 150 + UP * math.sin(la) / 186), np.cross(UP, o), (186 * math.pi / n * 0.92 * (0.75 + 0.25 * math.cos(la)), 14, math.tau * r / m1 * 0.93), C if (i * 5 + h * 3) % 7 else W.BLUE)
    for i in range(150):                                          # the nest is made out of a wood, and a fence, and somebody's shed
        a = 2.399 * i
        lv = i % 6
        r = 196 + 15 * ((i * 7) % 5) - 6 * lv
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        c = P(r * math.cos(a), r * math.sin(a), 0)
        z = low(r * math.cos(a), r * math.sin(a)) + 24 + 20 * lv
        w.part = "nest"
        w.plate(P(r * math.cos(a), r * math.sin(a), z), W.unit(o + UP * 0.6 * math.sin(i)), W.unit(t + o * 0.35 * math.sin(1.7 * i) + UP * 0.22 * math.sin(2.3 * i)), (14, 14, 86), (B, B, C, W.BLUE)[(i * 3) % 4])
    mz = 316                                                      # and the mountain is on top of it, being very careful
    for h in range(10):
        q = h / 9
        r = 262 * (1 - q) ** 1.05 + 34
        z = mz + 30 * h + (0 if h else -10)
        w.part = "mountain"
        hoop(w, P(-26 * q, 0, z), UP, F, r, max(6, round(math.tau * r / 42)), 41, 17, (B, B, B, W.BLUE) if h < 7 else (W.BLUE,), tilt=0.92 - 0.25 * q, off=h % 2)
    for i in range(24):                                           # with its skirts down round it to keep it warm
        a = math.tau * i / 24
        if math.cos(a - 0.5) > 0.35:
            continue
        o = F * math.cos(a) + S * math.sin(a)
        for m in range(4):
            w.part = "mountain"
            w.plate(P(0, 0, mz - 38 - 41 * m) + o * (292 + 7 * m), W.unit(o + UP * 0.18), UP, (72, 14, 40), B if (i + m) % 4 else W.BLUE)
    fd = W.unit(F * math.cos(0.5) + S * math.sin(0.5))
    fs = np.cross(UP, fd)
    for e in (-1, 1):
        w.part = "face"
        w.plate(P(0, 0, mz + 128) + fd * 178 + fs * 44 * e, W.unit(fd + UP * 0.5), UP, (30, 13, 40), W.BLUE)
        w.plate(P(0, 0, mz + 114) + fd * 194 + fs * 40 * e, W.unit(fd + UP * 0.5), UP, (14, 12, 17), C)
        w.plate(P(0, 0, mz + 164) + fd * 158 + fs * 46 * e, W.unit(fd + UP * 0.5), W.unit(fs * e - UP * 0.5), (11, 15, 48), C)
    w.part = "face"
    w.plate(P(0, 0, mz + 74) + fd * 218, W.unit(fd + UP * 0.6), fs, (17, 13, 26), C)
    for i in range(16):                                           # pines, all standing very still
        a = 0.5 + 0.75 + (math.tau - 1.5) * i / 15
        o = F * math.cos(a) + S * math.sin(a)
        c = P(0, 0, mz + 44 + 48 * (i % 2)) + o * (238 - 50 * (i % 2))
        for g in range(2):
            r = 21 - 8 * g
            w.part = "pine"
            hoop(w, c + UP * (18 + 24 * g), UP, F, r, 5, 27, 9, (A,), tilt=0.5, off=g % 2)
    # the valley has knitted something
    for i in range(9):
        for j in range(5):
            y = 33 * (i - 4)
            x = 300 + 33 * j
            p = fd * x + fs * y
            px, py = float(p @ F), float(p @ S)
            w.part = "knit"
            w.plate(P(px, py, low(px, py) + 20), W.unit(P(px, py, low(px, py))), fd, (32, 10, 32), (C, W.BLUE, A)[j % 3] if (i + j) % 5 else B)
    for e in (-1, 1):
        for m in range(3):
            d = W.unit(P(0, 0, 0) + fd * (430 + 30 * m) + fs * 64 * e - UP * 150)
            w.part = "knit"
            hoop(w, d * (R + 34) + d * 22 * (1 if m == 0 else 0), d, fd, 25, 7, 23, 20, (A, W.BLUE) if m else (C,), tilt=0, off=m % 2)
    for i in range(7):                                            # and the others are all watching, with one finger up
        a = 0.5 - 1.25 + 2.5 * i / 6
        r = 1.18 + 0.05 * (i % 2)
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        f = turned(d, UP)
        s = np.cross(d, f)
        hue = (C, A)[i % 2]
        g = W.unit(d + f * 0.22)
        for h in range(6):
            rr = 74 - 11 * h
            w.part = "peer"
            hoop(w, d * (R + 28) + g * 34 * h, g, f, rr, max(5, round(math.tau * rr / 38)), 38, 14, (hue, hue, W.BLUE) if h < 5 else (W.BLUE,), tilt=0.3, off=h % 2)
        for e in (-1, 1):
            w.part = "face"
            w.plate(d * (R + 28) + g * 122 + f * 48 + s * 14 * e, f, d, (11, 10, 21), W.BLUE)
        w.part = "face"
        w.plate(d * (R + 28) + g * 78 + f * 70, f, d, (11, 14, 62), B)

    def clear(d1, x, z):
        return d1 @ UP > 0.44 or (d1 @ fd > 0.55 and d1 @ UP > 0.12)

    def put(k, d1, x, z):                                         # everybody is on tiptoe
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        elif k % 3 == 1:
            w.part = "folk"
            for m in (-1, 1):
                person(w, c1 + np.cross(d1, f1) * 32 * m, d1, f1, (A, C, B)[(k + m) % 3], (W.BLUE, B, A)[(k + m) % 3], (1.9, 0.3) if m > 0 else (0.5, 0.5), 1.25)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if (h // 3) % 2 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "tree", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "face", "light", "egg", "knit", "pine", "folk", "peer", "mountain", "nest", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(660, 430, 330), P(0, 0, 230), 108, UP),
    "egg": look(P(330, 180, 130), P(0, 0, 210), 110, UP),
    "under": look(P(250, 60, 90), P(60, 40, 330), 116, UP),
    "careful": look(P(400, 230, 400), P(60, 40, 440), 100, UP),
    "watching": look(P(330, 180, 250), P(560, 300, -190), 112, UP),
    "back": look(P(-560, -330, 210), P(0, 0, 250), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Signforhim", "cytoplasm": ("Birdsong", "layers"), "sky": "Itisntmine"}
FLORA = [
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stegosaur", "Time", 2), ("Styracosaurus", "Mass", 2), ("Protoceratops", "Charge", 2), ("Ankylosaur", "Space", 2), ("Tiger", "Charge", 2))]
HIVES = []

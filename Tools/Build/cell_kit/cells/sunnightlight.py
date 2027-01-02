"""the sun is afraid of the dark and has a night light
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sunnightlight"
SEED = 4757
NAME = "It Is Only the Dark, Look"
DESCRIPTION = "The sun has never seen the dark, because it is always gone when it comes. Tonight it woke up. The moon has come and sat on the edge of the bed, and put the small light on. They have looked in the wardrobe together. There was nothing in it but some more night, on hangers."
ORIGIN = {
    "maker": "the sun, which had never seen it before",
    "today": "a small light, and somebody to sit with it",
    "needs": "to look in the wardrobe together",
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


def rise(d):
    return R + 12


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def bed(w):
    for i in range(17):
        t = -0.44 + 0.066 * i
        for j in range(-4, 5):
            c, d, f, s = at_(t, 47 * j, 66)
            w.part = "bed"
            w.plate(c, d, f, (46 * 1.15, 19, 0.066 * (R + 78) * 0.96), W.BLUE if (i + j) % 3 else A)
        for e in (-1, 1):
            c, d, f, s = at_(t, 214 * e, 52)
            w.part = "frame"
            w.plate(c, s, f, (46, 17, 0.066 * (R + 60) * 0.97), C if i % 4 else W.BLUE)
    for j in range(-4, 5):
        for t, n in ((-0.50, 6), (0.68, 3)):
            for h in range(n):
                c, d, f, s = at_(t, 48 * j, 24 + 42 * h + 20 * math.cos(j * 0.36) * (h > 1))
                w.part = "frame"
                w.plate(c, f, d, (47 * (R + 40 + 42 * h) / R, 18, 41), C if (h + j) % 4 else W.BLUE)
    for e in (-1, 1):
        for i in range(2):
            c, d, f, s = at_(-0.34, (62 + 74 * i) * e, 98)
            w.part = "pillow"
            w.plate(c, W.unit(d + f * 0.3), s, (92, 30, 80), W.BLUE)
    for i in range(9):                                            # the quilt, pulled up
        t = 0.02 + 0.07 * i
        q = i / 8
        for j in range(-5, 6):
            z = 44 * j
            y = 92 + (118 * (1 - q) + 28) * max(0.0, 1 - (z / 236) ** 2) ** 0.7 + 7 * math.sin(2 * i + 1.3 * j) - 44 * (abs(j) == 5)
            c, d, f, s = at_(t, z, y)
            w.part = "quilt"
            w.plate(c, W.unit(d + s * z / 330 + f * 0.24), f, (52, 15, 0.07 * (R + 130) * 0.97), (B if (i // 2 + (j + 6) // 2) % 2 else A))


def sun(w):
    """it is only looking over the top"""
    c, d, f, s = at_(-0.13, 0, 214)
    g = W.unit(f * 0.94 + d * 0.34)
    u = turned(g, d)
    orb(w, c, u, g, 112, ((C,), (C, C, W.BLUE)), "sun")
    x = np.cross(u, g)
    for k in range(11):                                           # not all of them lit
        a = -0.55 + 4.24 * k / 10
        o = x * math.cos(a) + u * math.sin(a)
        w.part = "ray"
        w.plate(c + o * 146, g, o, (25, 14, 38), C)
        w.plate(c + o * 180 - g * 10, g, W.unit(o - g * 0.5), (14, 12, 27), W.BLUE)
    for e in (-1, 1):
        p = c + g * 118 + x * 35 * e + u * 24
        w.part = "eye"
        w.plate(p, g, u, (36, 13, 44), W.BLUE)
        w.plate(p + g * 11 + x * 6, g, u, (12, 9, 15), B)
        w.plate(p + u * 38 - g * 8, g, W.unit(x * e - u * 0.6), (10, 14, 40), B)
        w.part = "hand"
        for i in range(4):                                        # holding the edge of it
            q = at_(0.005, (74 + 17 * i) * e, 212 - 5 * i)
            w.plate(q[0], W.unit(q[2] + q[1] * 0.4), q[1], (14, 22, 42), C)


def moon(w):
    """on the edge of the bed"""
    c, d, f, s = at_(0.33, -262, 172)
    g = W.unit(at_(-0.1, 0, 230)[0] - c)
    u = turned(g, d)
    x = np.cross(u, g)
    orb(w, c, u, g, 82, ((A,), (A, A, W.BLUE)), "moon")
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + g * 87 + x * 27 * e + u * 16, g, u, (24, 12, 28), W.BLUE)
        w.plate(c + g * 96 + x * 27 * e + u * 13, g, u, (10, 9, 12), B)
        for i in range(3):
            w.part = "leg"
            hoop(w, c - u * (88 + 27 * i) + x * 32 * e + g * (22 * (i > 0)), W.unit(u), g, 16, 7, 26, 11, (A, W.BLUE), tilt=0)
        w.part = "slipper"
        w.plate(c - u * 158 + x * 32 * e + g * 36, u, g, (32, 18, 54), B)
        for i in range(4):
            a = c + x * 78 * e
            b = a + g * (30 + 24 * i) + x * (16 * e) * (i < 2) - u * 6 * i
            w.part = "leg"
            hoop(w, b, g, u, 14, 6, 24, 11, (A,), tilt=0)
    for i in (-2, -1, 0, 1, 2):
        w.part = "eye"
        w.plate(c + g * 86 + x * 10 * i - u * (22 - 2.4 * i * i), g, W.unit(x + u * 0.4 * i), (8, 12, 11), B)
    for i, (r, y) in enumerate(((66, 58), (46, 82), (28, 104), (14, 128))):   # its own nightcap
        w.part = "cap"
        hoop(w, c + u * y - x * 9 * i, u, g, r, max(5, 11 - 2 * i), 25, 13, (B, W.BLUE) if i % 2 else (B,), tilt=0.55)
    w.plate(c + u * 148 - x * 44, u, g, (24, 24, 24), W.BLUE)


def room_(w):
    c, d, f, s = at_(-0.36, 316, 0)                               # the small light
    for h in range(4):
        w.part = "table"
        hoop(w, c + d * (16 + 30 * h), d, f, 34 + 8 * (h == 3), 8, 29, 13, (C, W.BLUE) if h % 2 else (C,), tilt=0)
    w.plate(c + d * 122, d, f, (96, 12, 96), B)
    for h in range(3):
        w.part = "light"
        hoop(w, c + d * (142 + 22 * h), d, f, 27 - 6 * h, 7, 21, 11, (W.BLUE, C), tilt=0.3)
    for k in range(10):
        a = math.tau * k / 10
        o = W.unit(f * math.cos(a) + s * math.sin(a) + d * 0.35)
        w.plate(c + d * 158 + o * 62, np.cross(o, d), o, (8, 8, 32), C)
    b, D, f, s = at_(0.96, 0, 0)                                  # the wardrobe
    g = -f
    for h in range(9):
        for i in range(-4, 5):
            w.part = "wardrobe"
            w.plate(b + D * (22 + 42 * h) + s * 41 * i + f * 116, f, D, (40, 14, 41), C if (h + i) % 4 else W.BLUE)
        for e in (-1, 1):
            for i in range(5):
                w.plate(b + D * (22 + 42 * h) + s * 186 * e + f * (92 - 44 * i), s, D, (43, 15, 41), C if (h + i) % 4 else W.BLUE)
            v = W.unit(g * 0.55 + s * e * 0.84)                   # with both its doors open
            n = np.cross(v, D)
            for i in range(4):
                w.part = "door"
                w.plate(b + D * (22 + 42 * h) + s * 190 * e + g * 102 + v * (24 + 40 * i), n, D, (39, 14, 41), W.BLUE if i in (1, 2) and h % 4 in (1, 2) else B)
    for i in range(-4, 5):
        for k in range(5):
            w.part = "wardrobe"
            w.plate(b + D * 392 + s * 44 * i + f * (92 - 44 * k), D, s, (43, 18, 43), C if (i + k) % 3 else W.BLUE)
    for i in range(-4, 5):                                        # some more night
        w.part = "rail"
        w.plate(b + D * 338 + s * 41 * i, D, s, (13, 13, 40), W.BLUE)
    for k in range(6):
        x = 60 * (k - 2.5)
        for h in range(6):
            for j in (-1, 0, 1):
                w.part = "night"
                w.plate(b + D * (296 - 42 * h) + s * (x + 7 * math.sin(h + k)) + f * (30 + 5 * h) * j * 0.9, s, D, (29 + 4 * h, 15, 40), B if (h * 3 + j + k) % 5 else W.BLUE)
        w.part = "rail"
        w.plate(b + D * 322 + s * x, s, f, (9, 9, 58), A)
    for i in range(12):                                           # the rug
        for j in range(-2, 3):
            c, d, f, s = at_(-0.86 - 0.082 * i, 62 * j, 8)
            w.part = "rug"
            w.plate(c, d, f, (60, 13, 0.082 * R * 0.95), W.BLUE if max(abs(j) * 2.4, abs(i - 5.5)) < 2.6 else (A if max(abs(j) * 2.4, abs(i - 5.5)) < 5 else C))


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.9 < t < 1.3 and abs(y) < 380

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 3 == 0:                                            # what it plays with
            orb(w, c + d * 44, d, f, 42, (((A, B, C)[k // 3 % 3],), (W.BLUE,)), "toy", 5)
        elif k % 3 == 1:
            for i, h in enumerate((0, 0, 1)):
                w.part = "toy"
                p = c + s * (29 * (2 * i - 1) if i < 2 else 0) + d * (27 + 54 * h)
                for n, v in ((f, d), (-f, d), (s, d), (-s, d), (d, f)):
                    w.plate(p + n * 21, n, v, (36, 11, 48 if v is d else 36), (C, A, B)[(i + k) % 3])
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 3 % 3], (B, C, C)[k // 3 % 3], 1, 0.95, W.BLUE)
    spread(w, 185, clear, put)

    def paint(d, i, h):
        return ("boards", ((B if d @ UP > -0.2 else C) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if (int(9 * lat) + int(5 * q)) % 4 == 0 else ((A if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bed(w)
    sun(w)
    moon(w)
    room_(w)
    rest(w)
    core(w)
    air.fill(w, "lamp", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bed")
    land.first(w, "eye", "hand", "light", "ray", "cap", "slipper", "leg", "rail", "pillow", "toy", "table", "sun", "moon", "night", "door", "quilt", "rug", "frame", "bed", "wardrobe", "window", "door", "house", "roof", "tree", "boards", "core", "core")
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
    "whole": look(F * -640 + UP * 1020 + S * 460, UP * 520 + F * 80, 106, UP),
    "bed": look(at_(0.34, 30, 390)[0], at_(-0.10, 0, 225)[0], 104, at_(0.1)[1]),
    "moon": look(at_(0.02, 230, 340)[0], at_(0.30, -230, 180)[0], 104, at_(0.2)[1]),
    "wardrobe": look(at_(0.36, 30, 330)[0], at_(0.98, 0, 200)[0], 108, at_(0.7)[1]),
    "light": look(at_(-0.66, 400, 270)[0], at_(-0.2, 130, 170)[0], 106, at_(-0.4, 200)[1]),
    "rug": look(at_(-1.85, -30, 190)[0], at_(-0.7, 0, 150)[0], 108, at_(-1.3)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Abitoverdressed", "cytoplasm": ("Midnight", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vipera", "Charge", 4), ("VampireSquid", "Mass", 4), ("Orthocone", "Space", 4), ("Acherontia", "Time", 4), ("Cordylus", "Space", 4))]
HIVES = []

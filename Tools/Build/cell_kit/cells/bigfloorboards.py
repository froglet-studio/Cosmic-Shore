"""Under the floor of the sky, where everything that was dropped has gone.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bigfloorboards"
SEED = 4713
NAME = "So That Is Where the Other Comet Went"
DESCRIPTION = "There are joists, and it is dusty. You can see the light come down through the cracks. An angel's slipper. Eleven stars that rolled. A harp string and half a biscuit. Somebody walks across every evening at seven with a lamp and it goes along line by line. A thunderstorm has nested. There is a letter to a sailor that was put down for a minute. Nobody up there will move the wardrobe. Fly in along between the joists, through the stripes of light, over the ones that rolled, and round where it has nested."
ORIGIN = {
    "maker": "everybody up there who ever dropped anything",
    "today": "the underneath of the sky, and a good deal of dust",
    "needs": "somebody to move the wardrobe",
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
    return R + 10 + 9 * math.sin(4 * (d @ X) + 2) * math.cos(5 * (d @ Z))


TOP = 262.0                                                       # how far it is up to the boards


def up_(t, z, y):
    """measured down from the floor"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = turned(d, F * math.cos(t) - UP * math.sin(t))
    return d * (R + TOP - y), d, f, np.cross(d, f)


def floor_(w):
    """you can see the light come down through the cracks"""
    for j in range(-6, 7):
        z = 74 * j
        for i in range(27):
            t = -1.36 + 2.72 * (i + 0.5 * (j % 2) * 0.6) / 26
            if (i + 3 * j) % 17 == 0:                             # and one is missing
                continue
            c, d, f, s = up_(t, z, 0)
            L = 2.72 * (R + TOP) * math.cos(z / R) / 26
            w.part = "board"
            w.plate(c, d, f, (56, 14, L * 0.95), C if (i + 2 * j) % 6 else W.BLUE)
        if j < 6 and j % 2 == 0:                                  # where somebody is walking, with a lamp
            for k in range(7):
                t = -1.1 + 0.36 * k + 0.05 * j
                c, d, f, s = up_(t, z + 37, 30)
                w.part = "light"
                for g in range(2):
                    w.plate(c - d * 52 * g, s, d, (9, 5, 49), W.BLUE)
    for i in range(11):                                           # there are joists
        t = -1.3 + 0.26 * i
        for j in range(-7, 8):
            c, d, f, s = up_(t, 60 * j, 36)
            w.part = "joist"
            w.plate(c, f, s, (48, 21, 57 * (R + TOP) / R * 0.95), B if (i + j) % 5 else W.BLUE)
    for e in (-1, 1):
        for i in range(24):                                       # and a skirting
            t = -1.36 + 2.72 * (i + 0.5) / 24
            c, d, f, s = up_(t, 492 * e, 22)
            w.part = "joist"
            w.plate(c, s, f, (66, 14, 2.72 * (R + TOP) * 0.72 / 24), B)


def star(w, c, n, u, r, hue):
    s = np.cross(n, u)
    w.part = "star"
    w.plate(c, n, u, (r * 0.66, 14, r * 0.66), hue)
    for i in range(5):
        a = math.tau * i / 5
        v = u * math.cos(a) + s * math.sin(a)
        w.plate(c + v * r * 0.74, n, v, (r * 0.4, 11, r * 0.62), hue)


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def dropped(w):
    for k in range(11):                                           # ones that rolled
        c, d, f, s = put_(-0.9 + 0.17 * k, 118 * math.sin(2.1 * k) + 20, 38)
        a = 1.3 * k
        n = W.unit(s * math.cos(a) + f * math.sin(a) + d * 0.35)
        star(w, c, n, turned(n, d), 41 + 9 * (k % 3), A if k % 4 else W.BLUE)
    c, d, f, s = put_(0.38, -210)                                 # an angel's slipper
    w.part = "slipper"
    for i in range(5):
        w.plate(c + f * (29 * i - 58) + d * 9, d, f, (52 - 5 * abs(i - 3), 13, 28), B)
    for i in range(3):
        for e in (-1, 1):
            w.plate(c + f * (29 * i + 2) + s * 21 * e + d * 30, W.unit(s * e + d * 0.7), f, (32, 10, 28), B)
    for i in range(6):
        a = math.tau * i / 6
        w.plate(c + f * 52 + d * 58 + (f * math.cos(a) + s * math.sin(a)) * 13, d, f, (14, 14, 14), W.BLUE)
    c, d, f, s = put_(-0.42, 232)                                 # half a biscuit
    w.part = "biscuit"
    for i in range(3):
        r = 24 + 29 * i
        n = 4 + 3 * i
        for j in range(n):
            a = math.pi * (j + 0.5) / n
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(c + o * r + d * (16 + 9 * (r > 60) * 0), W.unit(d + f * 0.12), W.unit(np.cross(d, o)), (27, 22, math.pi * r / n * 0.92), C if (i + j) % 4 else W.BLUE)
    c, d, f, s = put_(0.02, -40)                                  # the other comet
    w.part = "comet"
    m = c + d * 48 + f * 90
    for y, r, k in ((-26, 32, 8), (0, 42, 10), (26, 32, 8)):
        hoop(w, m + d * y, d, f, r, k, 26, 11, (A,), tilt=-y / 60)
    for i in range(12):
        for g in range(3):
            w.plate(m - f * (62 + 29 * i) + s * (g - 1) * (15 + 3.6 * i) + d * (7 * math.sin(i + g) - 8), W.unit(d + s * 0.2 * (g - 1)), W.unit(f - s * 0.13 * (g - 1)), (17 - 0.6 * i, 8, 27), A if (i + g) % 3 else W.BLUE)
    c, d, f, s = put_(0.82, 150)                                  # to a sailor, that was put down for a minute
    w.part = "letter"
    v = W.unit(d * 0.3 + f)
    for i in range(3):
        for j in range(4):
            w.plate(c + s * 34 * (j - 1.5) + v * 34 * (i - 1) + d * 34, W.unit(np.cross(s, v)), v, (32, 8, 32), W.BLUE)
    for i in range(6):
        q = abs(i - 2.5) - 2.5
        w.plate(c + s * 22 * (i - 2.5) + v * (42 + 17 * q) + d * 34 + W.unit(np.cross(v, s)) * -9, W.unit(np.cross(s, v)), W.unit(s - v * math.copysign(0.75, i - 2.5) * -1), (6, 6, 25), B)
    w.part = "string"                                             # a harp string
    for i in range(30):
        q = i / 30
        a = 15 * q
        c, d, f, s = put_(0.62 + 0.42 * q, -90 + 52 * math.cos(a), 32 + 27 * math.sin(a))
        w.plate(c, d, W.unit(-s * math.sin(a) + d * 0.5 * math.cos(a) + f * 0.3), (6, 6, 25), C)


def nest(w):
    """a thunderstorm, and you have to go round"""
    c, d, f, s = put_(1.02, -190)
    w.part = "nest"
    for h in range(3):
        for i in range(18):
            a = math.tau * i / 18 + 0.3 * h
            o = f * math.cos(a) + s * math.sin(a)
            r = 78 + 13 * h
            w.plate(c + o * r + d * (13 + 17 * h), W.unit(o + d * 0.2), W.unit(np.cross(d, o) + d * 0.35 * (-1) ** (i + h)), (9, 9, 43), C if (i + h) % 3 else B)
    for i, (x, z, r) in enumerate(((0, 0, 50), (34, 22, 38), (-34, -14, 40), (8, -40, 34))):
        for la in (-0.3, 0.4, 1.0):
            n = max(5, round(math.tau * r * math.cos(la) / 27))
            for j in range(n):
                a = math.tau * j / n
                v = (f * math.cos(a) + s * math.sin(a)) * math.cos(la) + d * math.sin(la)
                w.part = "storm"
                w.plate(c + f * x + s * z + d * (74 + 6 * i) + v * r, v, turned(v, d), (math.tau * r * math.cos(la) / n * 0.92, 10, r * 0.66), B if la < 0.9 else W.BLUE)
    w.part = "bolt"
    for k in range(5):
        a = 1.2 * k
        o = f * math.cos(a) + s * math.sin(a)
        p = c + d * 118 + o * 52
        for g in range(3):
            v = W.unit(d + o * 0.9 * (-1) ** g)
            w.plate(p + v * 12, np.cross(d, o), v, (9, 6, 23), C)
            p = p + v * 24
    for t in (-0.2, 0.55):                                        # it is dusty
        c, d, f, s = put_(t, 330)
        w.part = "fluff"
        for k in range(24):
            a = 2.4 * k
            o = W.unit(f * math.cos(a) + s * math.sin(a) + d * (1 - 2 * (k + 0.5) / 24))
            w.plate(c + d * 50 + o * 42, W.unit(np.cross(o, d) + o * 0.4), o, (7, 7, 26), W.BLUE if k % 3 else B)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 420 and -1.2 < t < 1.35

    def put(k, d, x, z):                                          # what has been swept to the side
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 3 == 0:
            n = W.unit(s + d * 0.4)
            star(w, c + d * 34, n, turned(n, d), 36, A if k % 2 else C)
        elif k % 3 == 1:
            w.part = "button"
            hoop(w, c + d * 7, d, f, 25, 9, 10, 17, ((C, B, A)[k // 3 % 3],), tilt=0)
        else:
            w.part = "pin"
            v = W.unit(f + d * 0.7)
            for i in range(3):
                w.plate(c + v * (13 + 24 * i), s, v, (6, 6, 23), W.BLUE)
            w.plate(c + v * 86, d, f, (18, 18, 18), B)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if int((z + 740) / 74) % 2 == 0 and abs(z) < 480 and abs(t) < 1.3:      # line by line
            return ("lit", W.BLUE, False, 0)
        return ("dust", (B, A, B, A)[(i // 2 + 2 * h) % 4] if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 2) * 5) % 2 else ((C, A)[int((q + 4) * 3) % 2], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dropped(w)
    nest(w)
    floor_(w)
    rest(w)
    core(w)
    air.fill(w, "key", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="button")
    land.first(w, "bolt", "letter", "slipper", "biscuit", "string", "star", "comet", "storm", "nest", "fluff", "button", "pin", "light", "joist", "board", "lit", "dust", "core", "core")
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
    "whole": look(S * 960 + UP * 420 + F * 300, UP * 420, 104, UP),
    "along": look(at_(-1.02, 30, 120)[0], at_(0.0, 0, 110)[0], 108, at_(-0.5)[1]),
    "stars": look(at_(-0.24, -160, 130)[0], at_(0.4, 60, 70)[0], 106, at_(0.1)[1]),
    "nest": look(at_(0.5, -60, 130)[0], at_(1.04, -190, 80)[0], 106, at_(0.8)[1]),
    "up": look(at_(-0.5, 60, 60)[0], at_(-0.1, 0, 240)[0], 108, at_(-0.4)[2]),
    "side": look(at_(0.1, 560, 110)[0], at_(0.1, 0, 110)[0], 106, at_(0.1)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Woodgrain", "cytoplasm": ("Pockets", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Time", 4), ("Acherontia", "Space", 4), ("Firefish", "Mass", 4), ("Tomopteris", "Charge", 4), ("Orthocone", "Time", 4))]
HIVES = []

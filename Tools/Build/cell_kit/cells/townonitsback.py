"""A town that lies down on its back on Sundays to look at the sky.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "townonitsback"
SEED = 4707
NAME = "Which One Is the Plough"
DESCRIPTION = "It does it all at once, about four o'clock, with a long creak. The houses have got their doors on top. The church has its arms behind its head. You have to get into bed by climbing down to it. Milk has gone everywhere, and nobody minds. A dog is standing on what was a wall. The town hall is saying that one looks like a duck. The chimneys all smoke sideways along the street. On Monday it will get up again and have bits of grass on it. Fly along over the front doors, between the smoke, down into a window, and out past the soles of its feet."
ORIGIN = {
    "maker": "a whole town, all at once",
    "today": "an ordinary street, and nothing on until Monday",
    "needs": "somebody to say what that one looks like",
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
    return R + 10 + 7 * math.sin(5 * (d @ X) + 1) * math.cos(4 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def lying(w, c, d, f, k, hue, tile, fl):
    """with its front door on top, and c is the back of its head"""
    s = np.cross(d, f)
    L = (46 + 34 * fl) * k                                        # along f are its walls, from its feet to its roof
    w.part = "house"
    W2 = 41 * k
    D = 54 * k                                                    # how thick it is
    n = 2 + fl
    for i in range(n):
        x = L * ((i + 0.5) / n)
        for e in (-1, 1):
            w.plate(c + f * x + s * W2 * e + d * D / 2, s, f, (D, 9 * k, L / n * 0.95), hue)
            w.plate(c + f * x + s * W2 * 0.5 * e + d * D, d, f, (W2 * 0.93, 9 * k, L / n * 0.95), hue)
    for e in (-1, 1):
        w.plate(c + s * W2 * 0.5 * e + d * D / 2 - f * 2, f, d, (W2 * 0.93, 8 * k, D), W.BLUE)
    w.part = "window"
    for i in range(fl):
        for e in (-1, 1):
            w.plate(c + f * (56 + 33 * i) * k + s * 20 * k * e + d * (D + 7 * k), d, f, (17 * k, 6 * k, 19 * k), C if hue != C else A)
    w.part = "door"
    w.plate(c + f * 19 * k + d * (D + 7 * k), d, f, (19 * k, 7 * k, 33 * k), tile)
    w.part = "roof"
    for e in (-1, 1):
        v = W.unit(f * 0.78 - s * e * 0.72)
        for g in range(2):
            w.plate(c + f * (L + 20 * k) + s * e * 25 * k + d * D * (0.26 + 0.5 * g), W.unit(np.cross(v, d)), v, (D * 0.5, 9 * k, 64 * k), tile)
    w.part = "chimney"
    for h in range(2):
        w.plate(c + f * (L + 34 * k + 21 * h * k) + s * 25 * k + d * D * 0.5, s, f, (15 * k, 15 * k, 20 * k), C if tile != C else W.BLUE)


def town(w):
    n = 0
    for i in range(9):
        t = -1.12 + 0.262 * i
        for z in (-262, -152, 152, 262):
            n += 1
            if abs(z) == 262 and i in (3, 4) and z > 0:
                continue
            c, d, f, s = put_(t, z + 7 * math.sin(4 * n), 2)
            lying(w, c, d, f, 1.05, (B, W.BLUE, A, B)[n % 4], (C, C, B, A)[n % 4], 1 + (n * 5) % 3 // 2)
            if n % 3 == 0:                                        # sideways, along the street
                w.part = "smoke"
                for k in range(4):
                    q, d2, f2, s2 = put_(t + 0.2 + 0.035 * k, z + 27, 36 + 10 * k)
                    hoop(w, q, W.unit(f2 + d2 * 0.3), d2, 9 + 5 * k, 6, 9, 7, (W.BLUE,), tilt=0)
    c, d, f, s = put_(-0.42, 210, 2)                              # its arms behind its head
    w.part = "church"
    for i in range(5):
        for e in (-1, 1):
            w.plate(c + f * (34 * i + 17) + s * 48 * e + d * 48, s, f, (90, 11, 32), W.BLUE if i % 2 else A)
            w.plate(c + f * (34 * i + 17) + s * 24 * e + d * 94, d, f, (45, 11, 32), A)
    for i in range(8):
        r = 46 * (1 - i / 9)
        hoop(w, c + f * (186 + 29 * i) + d * 48, f, d, r, 6, 28, 9, (C,) if i > 2 else (W.BLUE,), tilt=0.12)
    w.part = "arm"
    for e in (-1, 1):
        for i in range(5):
            q = i / 4
            w.plate(c + f * (150 + 70 * math.sin(3.0 * q)) + s * e * (76 + 92 * math.sin(math.pi * q) ** 0.8 * 0.8) + d * 30, d, W.unit(f * math.cos(3.0 * q) + s * e * math.cos(math.pi * q) * 0.9), (20, 18, 33), W.BLUE)


def hall(w):
    """that one looks like a duck"""
    c, d, f, s = put_(1.42, 0, 2)
    w.part = "hall"
    for j in range(-3, 4):
        for i in range(5):
            w.plate(c + f * (37 * i) + s * 40 * j + d * 62, d, f, (37, 11, 35), A if (i + j) % 4 else W.BLUE)
        for g in range(2):
            w.plate(c - f * 24 + s * 40 * j + d * (16 + 31 * g), f, s, (29, 11, 37), W.BLUE)
    w.part = "column"
    for j in range(-3, 4, 2):
        for i in range(3):
            w.plate(c + f * (22 + 37 * i) + s * 40 * j + d * 78, d, f, (14, 14, 35), C)
    w.part = "face"
    w.plate(c + f * 168 + d * 74, d, f, (62, 14, 62), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 178 + s * 15 * e + d * 85, d, f, (11, 8, 14), B)
    w.plate(c + f * 152 + d * 85, d, s, (8, 8, 28), B)
    w.part = "pointing"
    for i in range(6):
        v = W.unit(d + s * 0.3)
        w.plate(c + s * 142 + f * 90 + v * (24 + 27 * i), s, v, (20 if i < 5 else 11, 20 if i < 5 else 11, 26), A if i < 4 else W.BLUE)
    m = c + d * 330 + s * 40 - f * 10                             # it does, as well
    w.part = "duck"
    for i, (x, y, r) in enumerate(((0, 0, 58), (-52, 8, 44), (44, 22, 40), (70, 72, 36))):
        for la in (-0.7, 0.0, 0.7):
            k = max(5, round(math.tau * r * math.cos(la) / 31))
            for j in range(k):
                a = math.tau * (j + 0.3 * i) / k
                v = (f * math.cos(a) + s * math.sin(a)) * math.cos(la) + d * math.sin(la)
                w.plate(m + s * x + f * y + v * r, v, turned(v, d), (math.tau * r * math.cos(la) / k * 0.92, 10, r * 0.66), W.BLUE if (i + j) % 3 else A)
    w.plate(m + s * 118 + f * 70, d, s, (20, 14, 28), C)


def street(w):
    """nobody minds"""
    c, d, f, s = put_(-0.05, 24)
    w.part = "dog"
    w.plate(c + d * 27, d, f, (19, 21, 46), C)
    w.plate(c + d * 45 + f * 27, f, d, (20, 19, 20), C)
    w.plate(c + d * 41 + f * 42, f, d, (10, 9, 13), W.BLUE)
    for e in (-1, 1):
        w.plate(c + d * 59 + f * 24 + s * 9 * e, f, d, (7, 5, 12), B)
        for g in (-1, 1):
            w.plate(c + d * 8 + f * 17 * g + s * 6 * e, f, d, (6, 6, 16), C)
    for k in range(9):                                            # the people went first
        c, d, f, s = put_(-0.95 + 0.24 * k, 50 * (-1) ** k, 15)
        v = W.unit(f + s * 0.3 * math.sin(2 * k))
        w.part = "folk"
        person(w, c, v, d, (C, A, B)[k % 3], (B, C, W.BLUE)[k % 3], (2.6, 2.6) if k % 2 else (0.3, 1.5), 0.95)
    for k in range(10):                                           # lamp posts too
        c, d, f, s = put_(-1.2 + 0.24 * k, 88 * (-1) ** k, 9)
        w.part = "lamp"
        for i in range(4):
            w.plate(c + f * (14 + 27 * i), d, f, (7, 7, 25), W.BLUE)
        w.plate(c + f * 122, d, f, (19, 19, 22), C)
    for e in (-1, 1):                                             # the soles of its feet
        c, d, f, s = put_(-1.5, 78 * e, 0)
        for j in range(3):
            for h in range(6):
                q = 1 if h < 5 else 0.7
                w.part = "sole"
                w.plate(c + s * 31 * (j - 1) * (0.8 + 0.2 * math.sin(h)) + d * (18 + 33 * h) - f * 7 * (h == 5), f, d, (29 * q, 15, 31), C if h in (0, 1) else B)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 345 and -1.7 < t < 2.0

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:                                            # they are getting up already
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1, 0.95)
        else:                                                     # and even the trees
            v = W.unit(f + d * 0.16)
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * 26 + v * (30 + 19 * h), v, d, r, 7, 21, 8, (A, A, W.BLUE) if k % 2 else (B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 18 + v * 8, d, v, (9, 9, 24), C)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 96 and -1.6 < t < 1.35:
            return ("road", W.BLUE, False, 0)
        return ("grass", (B, C, W.BLUE, A)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (int(q * 9) * 7 + int(lat * 9) * 5) % 11 == 0 else (B if lat > -0.2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    street(w)
    hall(w)
    town(w)
    rest(w)
    core(w)
    air.fill(w, "star", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pillow")
    land.first(w, "dog", "folk", "face", "pointing", "column", "hall", "duck", "lamp", "sole", "window", "door", "chimney", "smoke", "arm", "church", "roof", "house", "tree", "road", "grass", "core", "core")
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
    "whole": look(S * 760 + UP * 860 - F * 160, UP * 340, 104, UP),
    "over": look(at_(-0.75, -60, 230)[0], at_(0.2, 30, 40)[0], 106, at_(-0.3)[1]),
    "duck": look(at_(0.82, -60, 130)[0], at_(1.42, 20, 230)[0], 108, at_(1.1)[1]),
    "low": look(at_(0.72, 0, 90)[0], at_(-0.3, 0, 60)[0], 106, at_(0.2)[1]),
    "soles": look(at_(-2.1, 40, 210)[0], at_(-1.4, 0, 100)[0], 104, at_(-1.7)[1]),
    "church": look(at_(0.24, 380, 210)[0], at_(-0.2, 200, 50)[0], 104, at_(0.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Geese", "cytoplasm": ("Meadow", "layers"), "sky": "Drifters"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Mass", 4), ("Hedgehog", "Charge", 3), ("Fox", "Time", 2), ("Starling", "Space", 5), ("Harvestman", "Mass", 4))]
HIVES = []

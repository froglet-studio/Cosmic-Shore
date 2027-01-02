"""A lot of small hills sit in rows and are taught to be mountains.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "schoolforhills"
SEED = 4656
NAME = "Sit Up Straight and Think of Snow"
DESCRIPTION = "The teacher is an Alp and has been there for ever. Today it is echoes. They all put up their trees when they know the answer. One at the back is a slag heap and has been told that it is just as good. The dinner is gravel. There is a volcano who is not allowed to sit near the window. They have to be able to do their own weather by the summer. The small ones cry and that is where the streams come from. Fly along between the rows, up over the desk, and round the head of the one with chalk on it."
ORIGIN = {
    "maker": "an Alp, who has been there for ever",
    "today": "one class of small hills",
    "needs": "chalk",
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


def rise(d):
    return R + 9 + 4 * math.sin(8 * (d @ X)) * math.cos(8 * (d @ Z))


def hill(w, c, d, f, r, tall, hue, cap, face=1, seed=0):
    """sit up straight"""
    s = np.cross(d, f)
    n = max(3, int(tall / 34))
    P = lambda q, u: c + d * tall * u + (f * math.cos(q) + s * math.sin(q)) * r * (1 - u) ** 0.72 * (1 + 0.12 * math.sin(3 * q + seed) * (1 - u))
    w.part = "hill"
    for i in range(n):
        u = (i + 0.5) / n
        m = max(5, int(math.tau * r * (1 - u) ** 0.72 / 37))
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            a, b = P(q + 0.05, u) - P(q - 0.05, u), P(q, min(0.99, u + 0.05)) - P(q, u - 0.05)
            nn = W.unit(np.cross(a, b))
            o = f * math.cos(q) + s * math.sin(q)
            nn = nn if nn @ (o + d * 0.3) > 0 else -nn
            w.plate(P(q, u), nn, W.unit(b - nn * (b @ nn)), (math.tau * r * (1 - u) ** 0.72 / m * 0.97, 10, tall / n * 1.12), W.BLUE if u > cap else (hue if (i + j) % 5 else W.BLUE))
    if face:
        u = 0.5
        x = r * (1 - u) ** 0.72
        k = r / 62
        w.part = "face"
        for e in (-1, 1):
            q = c + d * tall * 0.52 + f * (x + 5 * k) + s * 15 * k * e
            w.plate(q, W.unit(f + d * 0.5), d, (13 * k, 8 * k, 17 * k), W.BLUE if hue != W.BLUE else A)
            w.plate(q + f * 6 * k, W.unit(f + d * 0.5), d, (6 * k, 8 * k, 8 * k), B if hue != B else C)
        w.plate(c + d * tall * 0.33 + f * (x + 15 * k), W.unit(f + d * 0.5), s, (7 * k, 8 * k, (22 if seed % 2 else 13) * k), C if hue != C else B)
    return c + d * tall


def fir(w, c, d, f, k):
    for h in range(3):
        hoop(w, c + d * (9 + 14 * h) * k, d, f, (12 - 3.4 * h) * k, 5, 14 * k, 5, (A, A, W.BLUE), tilt=0.7)


def clas(w):
    n = 0
    for i in range(7):
        for j in range(4):
            t, z = -1.62 + 0.29 * i, 128 * j - 192
            p, d, f, s = at_(t, z, 0)
            c = d * rise(d)
            n += 1
            if (i, j) == (0, 0):                                  # and it is just as good
                top = hill(w, c, d, f, 60, 112, B, 2, 1, 1)
                w.part = "tip"
                for h in range(3):
                    w.plate(c - f * 60 + s * 30 + d * (20 + 38 * h), s, d, (10, 10, 37), C)
                hoop(w, c - f * 60 + s * 30 + d * 132, s, d, 16, 7, 14, 7, (C, W.BLUE))
                continue
            if (i, j) == (4, 1):                                  # not near the window
                top = hill(w, c, d, f, 58, 122, C, 2, 1, 1)
                w.part = "smoke"
                for h in range(5):
                    hoop(w, top + d * (18 + 27 * h) + f * 5 * h * math.sin(h), d, f, 11 + 6 * h, 7, 24, 7, (C,) if h == 0 else (W.BLUE, B), tilt=0.3 * (-1) ** h)
                continue
            hue = (A, B, A, C)[n % 4]
            r, tall = 48 + 5 * (n % 4), 88 + 17 * ((n * 5) % 4)
            top = hill(w, c, d, f, r, tall, hue, 0.82 if n % 3 == 0 else 2, 1, n)
            w.part = "wood"
            if n % 3 == 1:                                        # they know the answer
                for h in range(4):
                    w.plate(top + d * (10 + 23 * h) + s * 3 * h, f, d, (10, 10, 22), C if h % 2 else W.BLUE)
                fir(w, top + d * 92 + s * 9, d, f, 1.7)
                for h in range(3):
                    a = 2.1 * h + n
                    fir(w, c + d * tall * 0.72 + (f * math.cos(a) + s * math.sin(a)) * r * 0.42, d, f, 1.0)
            elif n % 3 == 2:
                for h in range(4):
                    a = 1.6 * h + n
                    fir(w, c + d * tall * 0.66 + (f * math.cos(a) + s * math.sin(a)) * r * 0.5, d, f, 0.9)
            else:                                                 # the small ones cry
                w.part = "tear"
                for h in range(6):
                    q = d * (rise(d) + 5)
                    pp, dd, ff, ss = at_(t + 0.10 + 0.045 * h, z + 12 * math.sin(1.4 * h) + 40, 0)
                    w.plate(dd * (rise(dd) + 9), dd, W.unit(ff + ss * 0.4 * math.cos(1.4 * h)), (15, 6, 30), A)
            w.part = "desk"                                       # and they all have one of these
            q = c + f * (r + 28)
            w.plate(q + d * 26, W.unit(d - f * 0.15), s, (28, 7, 62), C if hue != C else W.BLUE)
            for e in (-1, 1):
                w.plate(q + d * 12 + s * 26 * e, s, d, (24, 6, 22), W.BLUE)
            if n % 2:
                w.plate(q + d * 33, d, s, (18, 5, 25), W.BLUE)


def teacher(w):
    p, d, f, s = at_(1.02, 0, 0)
    c = d * rise(d)
    g = -f
    e_ = np.cross(d, g)
    tall, r = 372, 168
    top = hill(w, c, d, g, r, tall, A, 0.56, 0)
    w.part = "face"
    x = r * 0.55 ** 0.72
    q0 = c + d * tall * 0.46 + g * (x + 12)
    for e in (-1, 1):
        q = q0 + e_ * 38 * e
        hoop(w, q + g * 9, W.unit(g + d * 0.4), d, 27, 10, 8, 9, (C,), tilt=9)
        w.plate(q, W.unit(g + d * 0.4), d, (28, 11, 32), W.BLUE)
        w.plate(q + g * 11, W.unit(g + d * 0.4), d, (12, 9, 14), B)
        w.plate(q + d * 43, W.unit(g + d * 0.4), W.unit(e_ - d * 0.2 * e), (11, 14, 52), W.BLUE)
    w.plate(q0 + g * 9, W.unit(g + d * 0.4), e_, (7, 8, 24), C)
    for h in range(3):
        w.plate(q0 - d * (28 + 15 * h) + g * (22 + 8 * h), W.unit(g + d * 0.3), d, (24 + 6 * h, 22, 17), A)
    for h in range(3):                                            # that is a glacier, really
        for j in range(3):
            w.plate(q0 - d * (88 + 26 * h) + g * (18 + 13 * h) + e_ * (24 - 5 * h) * (j - 1), W.unit(g + d * 0.35), d, (23 - 4 * h, 14, 27), W.BLUE)
    w.part = "mortar"
    w.plate(top + d * 9, d, g, (62, 24, 62), B)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(top + d * 27 + g * 33 * a + e_ * 33 * b, d, g, (64, 8, 64), B)
    for h in range(3):
        w.plate(top + g * 66 + e_ * 60 + d * (18 - 21 * h), g, d, (7, 7, 20), C)
    w.part = "chalk"                                              # today it is echoes
    a = c + d * 196 + e_ * 132 + g * 20
    v = W.unit(d * 0.7 + e_ * 0.7 - g * 0.35)
    for h in range(5):
        w.plate(a + v * (18 + 34 * h), turned(v, g), v, (22 if h < 4 else 13, 22 if h < 4 else 13, 33), A if h < 3 else W.BLUE)
    p, d, f, s = at_(1.55, 0, 0)
    c = d * rise(d)
    n_ = -f
    u, t = d, np.cross(d, n_)
    w.part = "board"
    for i in range(12):
        for h in range(6):
            w.plate(c + t * (46 * i - 253) + u * (96 + 46 * h), n_, u, (44, 9, 44), B if (i + h) % 6 else W.BLUE)
    for i in range(12):
        for y in (66, 356):
            w.plate(c + t * (46 * i - 253) + u * y, n_, t, (15, 15, 45), C)
    w.part = "chalk"
    for k, (x0, amp) in enumerate(((-170, 70), (0, 150), (160, 95))):
        for e in (-1, 1):
            for h in range(4):
                w.plate(c + t * (x0 + e * (74 - 18.5 * h) * amp / 110) + u * (106 + amp * (h + 0.5) / 4) + n_ * 12, n_, W.unit(u * amp / 4 - t * e * 18.5 * amp / 110), (8, 8, 37), W.BLUE if k != 1 or h < 3 else A)
    for k in range(4):                                            # echo, echo, echo
        for h in range(5):
            a = -0.7 + 0.35 * h
            w.plate(c + t * (60 + (30 + 24 * k) * math.cos(a)) + u * (285 + (30 + 24 * k) * 0.8 * math.sin(a)) + n_ * 12, n_, W.unit(u * math.cos(a) - t * math.sin(a)), (7, 8, 14 + 6 * k), C)


def room_(w):
    """a hook for every coat, and a very long window"""
    for i in range(12):
        t = -1.72 + 0.245 * i
        p, d, f, s = at_(t, -328, 0)
        c = d * rise(d)
        n = W.unit(s - d * (s @ d))
        w.part = "frame"
        for h in range(4):
            w.plate(c + d * (26 + 50 * h) - f * 62, n, d, (12, 13, 48), C)
        for y in (6, 104, 202):
            w.plate(c + d * y, n, f, (12, 12, 128), C if y != 104 else W.BLUE)
        p, d, f, s = at_(t, 328, 0)                               # the dinner is gravel
        c = d * rise(d)
        w.part = "bowl"
        hoop(w, c + d * 19, d, f, 29, 8, 31, 8, (W.BLUE, C), tilt=-0.5)
        for h in range(5):
            a = 2.4 * h
            w.plate(c + d * (24 + 5 * h) + (f * math.cos(a) + s * math.sin(a)) * 9 * math.sqrt(h), W.unit(d + f * math.sin(h)), f, (14, 12, 14), B if h % 2 else W.BLUE)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -2.0 < t < 1.8 and abs(z) < 395

    def put(k, d, x, z):                                          # the ones who have left
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 1:
            home(w, d, f, (W.BLUE, B)[k // 4 % 2], C, 0.95, 1, C)
            return
        if k % 4 == 3:
            w.part = "wood"
            fir(w, c, d, f, 2.0)
            return
        top = hill(w, c, d, f, 62 + 8 * (k % 3), 150 + 30 * (k % 3), (A, B)[k // 4 % 2], 0.6, 0, k)
    spread(w, 62, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -1.95 < t < 1.75 and abs(z) < 340:
            return ("floor", (C if (i // 2 + h) % 2 else W.BLUE), (i + h) % 4 == 0, 0)
        return ("land", (A, B, C, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > 0.55 + 0.2 * math.sin(3 * q) else ((A if int((lat + 2) * 5) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    clas(w)
    teacher(w)
    room_(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="book")
    land.first(w, "face", "desk", "wood", "tear", "smoke", "tip", "chalk", "mortar", "board", "frame", "bowl", "hill", "window", "door", "house", "roof", "floor", "land", "core", "core")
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
    "whole": look(S * 780 + UP * 860 - F * 240, UP * 480, 104, UP),
    "class": look(at_(-1.85, 0, 210)[0], at_(-0.2, 0, 90)[0], 104, at_(-1.2)[1]),
    "rows": look(at_(0.45, 40, 130)[0], at_(-0.6, 0, 60)[0], 106, at_(0)[1]),
    "teacher": look(at_(0.42, 0, 170)[0], at_(1.05, 0, 190)[0], 104, at_(0.7)[1]),
    "board": look(at_(1.28, 210, 330)[0], at_(1.56, 10, 200)[0], 104, at_(1.3)[1]),
    "far": look(-F * 900 + UP * 620 - S * 300, -F * 260 + UP * 240, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Onemorespoonful", "cytoplasm": ("Splinter", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phrynosoma", "Space", 4), ("Bison", "Time", 2), ("Weta", "Charge", 4), ("Kudu", "Mass", 2), ("Styracosaurus", "Space", 2))]
HIVES = []

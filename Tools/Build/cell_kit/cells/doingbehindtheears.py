"""A stone giant as long as a street, lying on his side with his head on his hand, and forty people washing him with mops on the first of the year.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "doingbehindtheears"
SEED = 4440
NAME = "They Do Behind the Ears First"
DESCRIPTION = "He is a hundred and eighty feet long and he is having a lie down. He has been lying down since before there was a town. Once a year they put up the ladders, and everybody comes with a bucket and a mop, and they start with behind the ears. There are eleven people on his shoulder and two in his hand. The smallest ones do his toes. Somebody always asks if it tickles. Nobody has ever seen him move, but the year they forgot to do it he was facing the other way."
ORIGIN = {
    "maker": "nobody remembers, but he was tired",
    "today": "one very long stone and forty mops",
    "needs": "the first day of the year",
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


def rise(d):
    return table(d, 462, 1.0)


SHAPE = ((-330, 62, 44), (-290, 60, 46), (-220, 74, 54), (-150, 92, 66), (-90, 116, 82), (-30, 146, 96), (30, 128, 88), (90, 112, 78), (150, 140, 86), (205, 176, 92), (250, 150, 74))


def girth(z):
    """how high he is and how deep, at each place along him"""
    for (z0, h0, d0), (z1, h1, d1) in zip(SHAPE, SHAPE[1:]):
        if z <= z1:
            a = smooth(z0, z1, z)
            return h0 + (h1 - h0) * a, d0 + (d1 - d0) * a
    return SHAPE[-1][1:]


def body(w):
    w.part = "robe"
    rows = 17
    for i in range(rows):
        z = -318 + 34.4 * i
        h, dp = girth(z)
        ha, da = girth(z - 12)
        hb, db = girth(min(z + 12, 250))
        n = 18
        for k in range(n):
            q = math.tau * (k + 0.5) / n
            if math.sin(q) < -0.72:
                continue
            y, x = h / 2 + h / 2 * math.sin(q), dp * math.cos(q)
            nn = W.unit(F * math.cos(q) / dp + UP * math.sin(q) / (h / 2))
            sl = ((hb - ha) / 2 * max(0, math.sin(q)) * 1.3 + (db - da) * abs(math.cos(q))) / 24
            al = W.unit(S + nn * max(-0.6, min(0.6, sl)))
            t = np.cross(al, nn)
            size = math.hypot(dp * math.sin(q), h / 2 * math.cos(q)) * math.tau / n
            fold = (k + i // 2) % 5 == 0                          # it hangs in folds
            w.plate(G(x, y + 2, z), W.unit(nn - al * (nn @ al)), al, (size * 0.96, 11 if fold else 8, 34), W.BLUE if fold else C)
    w.part = "arm_"                                               # along the top of him
    pts = [(206, 172, 34), (150, 156, 50), (96, 136, 58), (40, 146, 52), (-14, 158, 40), (-62, 146, 34)]
    for (z0, y0, x0), (z1, y1, x1) in zip(pts, pts[1:]):
        a, b = G(x0 + 22, y0 + 10, z0), G(x1 + 22, y1 + 10, z1)
        v = W.unit(b - a)
        hoop(w, (a + b) / 2, v, UP, 26, 9, np.linalg.norm(b - a) * 0.95, 8, (C,))
    for m in range(4):
        w.plate(G(48 + 11 * m, 149 - 9 * m, -96), W.unit(UP + F * 0.6), S, (10, 12, 40), C)
    w.part = "foot"
    for h in range(2):                                            # the smallest ones do his toes
        w.plate(G(4, 32 + 44 * h, -352), S, F, (40, 26, 96), C if h else W.BLUE)
        for m in range(5):
            w.plate(G(58, 18 + 8.4 * m + 44 * h, -355), F, S, (7.4, 17 - 1.5 * m, 24), C)


def head(w):
    o = G(20, 222, 326)
    tip = W.unit(S * 0.86 + UP * 0.5)                             # the top of his head points this way
    side = np.cross(tip, F)
    w.part = "face"
    for g in (-1, 1):
        e = o + F * 62 + side * 25 * g + tip * 9                  # having a lie down
        for m in range(3):
            w.plate(e + side * 11 * (m - 1) - tip * (4 if m == 1 else 0), W.unit(F + side * 0.3 * g), side, (6, 9, 12), A)
            w.plate(e + side * 11 * (m - 1) + tip * (19 + (3 if m == 1 else 0)), W.unit(F + side * 0.3 * g + tip * 0.2), side, (5, 9, 12), B)
        p = o + side * 72 * g - tip * 4
        w.plate(p, side * g, tip, (24, 11, 50), C)                # behind the ears
        w.plate(p - tip * 38, side * g, tip, (17, 11, 32), C)
        w.plate(p + side * 7 * g, side * g, tip, (10, 5, 30), W.BLUE)
    for m in range(3):
        w.plate(o + F * (68 + 5 * m) + tip * (6 - 12 * m), W.unit(F + tip * 0.4), tip, (11 + 4 * m, 14, 13), C)
    for m in range(5):
        w.plate(o + F * 62 - tip * (38 - 2.2 * (m - 2) ** 2) + side * 9 * (m - 2), W.unit(F + side * 0.15 * (m - 2)), side, (9, 11, 9.5), B)
    w.part = "head_"
    n = 10
    for i in range(n):
        p = math.pi * (i + 0.5) / n
        m = max(4, round(18 * math.sin(p)))
        for k in range(m):
            q = math.tau * (k + 0.5 * (i % 2)) / m
            v = tip * math.cos(p) + (F * math.cos(q) + side * math.sin(q)) * math.sin(p)
            hair = v @ tip > 0.50 - 0.35 * (v @ F < 0.15)
            r = 66 + (7 if hair else 0)
            w.plate(o + v * r + tip * 8 * math.cos(p), v, np.cross(v, W.unit(np.cross(tip, v))), (math.tau * r * math.sin(p) / m * 0.94, 14 if hair else 9, math.pi * r / n * 0.94), (B if (i + k) % 3 else W.BLUE) if hair else C)
    for i in range(2):                                            # curls
        hoop(w, o + tip * (88 + 19 * i), tip, F, 24 - 11 * i, 8 - 2 * i, 19, 12, (B,), off=0.5 * i)
    w.part = "neck"
    hoop(w, G(16, 178, 268), W.unit(S * 0.9 + UP * 0.45), F, 36, 11, 40, 9, (C,))
    w.part = "arm_"                                               # and his head on his hand
    a, b = G(26, 26, 392), G(6, 164, 396)
    for m in range(4):
        c = a + (b - a) * (m + 0.5) / 4
        hoop(w, c, W.unit(b - a), F, 30 - 2 * m, 9, 35, 8, (C,) if m % 2 else (C, W.BLUE))
    w.part = "pillow"
    for m in range(3):
        for i in range(4):
            w.plate(G(48 * (i - 1.5), 10, 304 + 42 * m), UP, F, (40, 20, 46), B if (m + i) % 2 else W.BLUE)


def mop(w, c, u, f, k, K=0.62):
    s = np.cross(u, f)
    person(w, c, u, f, (A, B)[k % 2], W.BLUE, (1.9, 1.3), K)
    w.part = "mop"
    a = c + (u * 74 + f * 20 + s * 6) * K
    b = c + (u * 8 + f * 62 + s * 12) * K
    stick(w, a, b, 4, 4, A)
    w.plate(b, u, s, (17, 7, 21), W.BLUE)


def washing(w):
    n = 0
    for i in range(26):                                           # on top of him
        z = -286 + 20.6 * i
        if 226 < z:
            continue
        h, dp = girth(z)
        q = 1.57 + 0.55 * math.sin(2.4 * i)
        if abs(math.cos(q)) * dp > 26 and -80 < z < 220 and math.cos(q) > 0:
            q = 1.9
        u = W.unit(UP + F * math.cos(q) * 0.3)
        n += 1
        mop(w, G(dp * math.cos(q), h / 2 + h / 2 * math.sin(q) + 7, z), u, turned(u, S * (-1) ** i), n)
    for i in range(9):                                            # and in front, with ladders
        z = -250 + 62 * i
        h, dp = girth(min(z, 240))
        a, b = G(dp + 74, 4, z), G(dp * 0.72 + 14, h * 0.86, z)
        w.part = "ladder"
        for g in (-1, 1):
            stick(w, a + S * 11 * g, b + S * 11 * g, 5, 5, A)
        for m in range(6):
            p = a + (b - a) * (m + 0.5) / 6
            stick(w, p - S * 10, p + S * 10, 4, 4, W.BLUE)
        n += 1
        mop(w, a + (b - a) * 0.5 + F * 9 - UP * 6, UP, -F, n)
        w.part = "bucket"
        c = G(dp + 104, 14, z + 26)
        hoop(w, c, UP, F, 11, 8, 23, 5, (B, A), tilt=-0.15)
        w.plate(c + UP * 9, UP, F, (16, 4, 16), W.BLUE)
    for k in range(26):                                           # and everybody who has come to say whether it tickles
        q = 2.4 * k
        x, z = 236 + 130 * ((k * 0.618) % 1), -330 + 660 * ((k * 0.414) % 1)
        if math.hypot(x, z) > 430:
            continue
        n += 1
        c = G(x, 2, z)
        person(w, c, UP, W.unit(-F + S * 0.4 * math.sin(k)), (B, A, C)[k % 3], (C, W.BLUE, A)[k % 3], ((0.4, 2.6), (0.4, 0.4), (1.7, 1.7))[k % 3], 0.8)
    w.part = "foam"
    for k in range(60):
        z = -300 + 560 * ((k * 0.618) % 1)
        h, dp = girth(z)
        a = (k * 0.414) % 1
        w.plate(G(dp + 13 + 9 * a, h * (0.65 - 0.6 * a), z), W.unit(F + UP * 0.3), UP, (11, 5, 27), W.BLUE)


def yard(w):
    w.part = "yard"
    for i in range(18):
        for k in range(18):
            x, z = 50 * (i - 8.5), 50 * (k - 8.5)
            if math.hypot(x, z) < 436:
                w.plate(G(x, -4, z), UP, F, (47, 8, 47), A if (i + k) % 3 else W.BLUE)
    w.part = "pillar"
    for k in range(10):                                           # there used to be a roof
        z = -315 + 70 * k
        x = -math.sqrt(max(0, 418 ** 2 - z * z)) * 0.72 - 40
        tall = (4, 6, 3, 6, 5, 6, 2, 5, 6, 3)[k]
        for h in range(tall):
            hoop(w, G(x, 22 + 40 * h, z), UP, F, 19, 8, 38, 8, (B,) if h % 3 else (W.BLUE,), off=0.5 * (h % 2))

    def clear(d, x, z):
        return d @ UP > 0.42

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        s = np.cross(d, f)
        if k % 2:                                                 # little towers like bells
            w.part = "stupa"
            for h in range(5):
                hoop(w, c + d * (13 + 24 * h), d, f, (44, 38, 30, 16, 8)[h], (11, 10, 9, 7, 5)[h], 23, 8, (C,) if h != 1 else (W.BLUE, C), tilt=(0.2, 0.2, 0.5, 0.3, 0.2)[h], off=0.5 * (h % 2))
            stick(w, c + d * 122, c + d * 158, 7, 5, C)
            return
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (56 + 25 * h), d, f, (28, 37, 23)[h], 8, 26, 7, (A,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
        stick(w, c, c + d * 48, 12, 10, B)
    spread(w, 116, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.45:
            return ("land", B if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", C if d @ F < 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    washing(w)
    head(w)
    body(w)
    yard(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    washing(w)
    head(w)
    body(w)
    yard(w)
    core(w)
    air.fill(w, "broom", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "mop", "bucket", "hat", "arm", "man", "ladder", "face", "head_", "neck", "foot", "arm_", "robe", "pillow", "foam", "pillar", "yard", "stupa", "tree", "land", "core", "core")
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
    "whole": look(F * 860 + S * 230 + UP * 960, UP * 600, 104, UP),
    "him": look(G(400, 210, 60), G(20, 90, 0), 104, UP),
    "face": look(G(235, 240, 260), G(30, 205, 330), 104, UP),
    "along": look(G(60, 330, 210), G(20, 90, -230), 104, UP),
    "toes": look(G(190, 90, -470), G(10, 90, -200), 104, UP),
    "far": look(-F * 860 - S * 560 + UP * 860, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Sittinggiant", "cytoplasm": ("Birdsong", "streams"), "sky": "Shafts"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Time", 3), ("Tarsier", "Mass", 4), ("Fox", "Time", 2), ("Chlamydoselachus", "Space", 4), ("Sloth", "Mass", 2))]
HIVES = []

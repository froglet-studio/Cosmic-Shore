"""The edge of the world, with a railing, a telescope that takes coins, and a place to buy tea.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pleasekeepbehindtherail"
SEED = 4609
NAME = "Children Must Be Held"
DESCRIPTION = "It is a long way to come and there is not a lot to see. It stops, and there is a rail. All the water goes over, and there is a shop with postcards of it, and a line of coaches, and people hold their hats and lean, and drop a coin and listen. A man said that he heard one land once. Underneath there are the four elephants, but you have to go on the boat trip for that. Fly out over the rail and look back at it from below."
ORIGIN = {
    "maker": "whoever put the railing up",
    "today": "one flat world, and four elephants",
    "needs": "a longer rope on the boat trip",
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
    return R + 8


HY = 262                                                          # how high up it is
EDGE = 560                                                        # and where it stops


def edge_(q):
    return EDGE + 15 * math.sin(5 * q) + 8 * math.sin(11 * q + 1)


def lie(x, z):
    r = math.hypot(x, z)
    return HY + 9 * math.sin(0.02 * x) * math.cos(0.024 * z) + 118 * math.exp(-((x + 150) ** 2 + (z + 60) ** 2) / 9000)


def river(x, z):
    q = math.atan2(z, x)
    return abs(math.atan2(math.sin(q - 0.75 - 0.0008 * x), math.cos(q - 0.75))) * math.hypot(x, z) < 44 and x > -40 or math.hypot(x, z) > 430 + 34 * math.sin(3 * q + 1) and not (abs(q) < 0.34)


def flat_(w):
    for i in range(24):
        for j in range(24):
            x, z = -575 + 50 * i, -575 + 50 * j
            q = math.atan2(z, x)
            if math.hypot(x, z) > edge_(q) - 12:
                continue
            g = river(x, z)
            y = HY - 6 if g else lie(x, z)
            n = UP if g else W.unit(UP - F * (lie(x + 6, z) - lie(x - 6, z)) / 12 - S * (lie(x, z + 6) - lie(x, z - 6)) / 12)
            w.part = "water" if g else "land"
            hue = (A if (i + 2 * j) % 4 else W.BLUE) if g else (W.BLUE if y > HY + 70 else (C, B, C, W.BLUE)[(i // 2 + j) % 4])
            w.plate(G(x, y, z), n, F, (49, 14, 49), hue)


def falls(w):
    """all of the water goes over"""
    M = 64
    for j in range(M):
        q = math.tau * (j + 0.5) / M
        o = F * math.cos(q) + S * math.sin(q)
        r = edge_(q)
        t = np.cross(UP, o)
        if abs(math.atan2(math.sin(q), math.cos(q))) < 0.34:      # but not where the rail is
            w.part = "cliff"
            for h in range(3):
                w.plate(G(0, HY - 20 - 44 * h, 0) + o * (r - 14 - 12 * h), W.unit(o - UP * 0.2), t, (43, 16, math.tau * r / M * 0.96), C if (h + j) % 2 else B)
            continue
        w.part = "fall"
        for h in range(7):
            a = min(1.0, h / 2.5)
            if h > 3 and (j * 3 + h * 5) % 4 == 0:
                continue
            w.plate(G(0, HY - 8 - 47 * h + 14 * (1 - a), 0) + o * (r + 26 * a + 3 * h), W.unit(o * (0.35 + a) + UP * (1 - a)), UP if h else o, (math.tau * r / M * (0.94 - 0.05 * h), 8, 45), (A, W.BLUE, A, B)[(j + 2 * h) % 4] if h else W.BLUE)
    w.part = "spray"
    for i in range(70):
        q = 2.4 * i
        if abs(math.atan2(math.sin(q), math.cos(q))) < 0.4:
            continue
        o = F * math.cos(q) + S * math.sin(q)
        g = (43758.5 * math.sin(12.99 * i)) % 1
        w.plate(G(0, HY - 330 - 120 * g, 0) + o * (EDGE + 50 + 40 * g), o, UP, (6, 6, 16), W.BLUE if i % 2 else A)
    w.part = "under"                                              # it is not very thick
    for ring in range(6):
        r = 60 + 84 * ring
        m = max(6, int(math.tau * r / 86))
        for j in range(m):
            q = math.tau * (j + 0.5 * (ring % 2)) / m
            o = F * math.cos(q) + S * math.sin(q)
            w.plate(G(0, HY - 62 + 7 * ring, 0) + o * r, W.unit(-UP + o * 0.1), o, (math.tau * r / m * 0.95, 20, 82), (B, W.BLUE, B, C)[(j + ring) % 4])


def rail_(w):
    w.part = "rail"
    for i in range(15):
        q = -0.31 + 0.62 * i / 14
        o = F * math.cos(q) + S * math.sin(q)
        r = edge_(q) - 40
        p = G(0, lie(r * math.cos(q), r * math.sin(q)) + 7, 0) + o * r
        w.plate(p + UP * 27, o, UP, (8, 8, 50), W.BLUE)
        if i < 14:
            q2 = q + 0.62 / 14
            p2 = G(0, HY + 7, 0) + (F * math.cos(q2) + S * math.sin(q2)) * (edge_(q2) - 40)
            for y in (30, 54):
                stick(w, p + UP * y, p2 + UP * y, 6, 6, C)
        if i % 2:
            w.part = "looker"
            person(w, p - o * 27, W.unit(UP + o * 0.14), o, (A, C, B)[i % 3], (B, A, C)[i % 3], (1.7, 2.6) if i % 4 == 1 else (1.3, 1.3), 0.72)
            w.part = "rail"
    w.part = "telescope"
    c = G(478, HY + 9, 92)
    for h in range(2):
        w.plate(c + UP * (20 + 30 * h), F, UP, (13, 13, 29), B)
    v = W.unit(F - UP * 0.35 + S * 0.2)
    for h in range(3):
        hoop(w, c + UP * 76 + v * (24 * h - 20), v, UP, 11 + 3 * h, 7, 23, 6, (C, W.BLUE) if h == 2 else (C,))
    w.part = "shop"                                               # there are postcards
    c = G(388, HY + 8, -118)
    f, s = W.unit(-F + S * 0.7), W.unit(-F * 0.7 - S)
    for h in range(2):
        for e in (-1, 1):
            w.plate(c + s * 58 * e + UP * (26 + 48 * h), s, f, (46, 9, 62), B)
        w.plate(c - f * 34 + UP * (26 + 48 * h), f, s, (46, 9, 108), B if h else W.BLUE)
    w.plate(c + f * 34 + UP * 20, f, s, (34, 9, 108), C)
    for j in range(6):
        w.plate(c + f * 52 + UP * 98 + s * (j - 2.5) * 21, W.unit(UP + f * 0.5), f, (19, 6, 52), A if j % 2 else W.BLUE)
    w.plate(c + UP * 104 - f * 10, UP, s, (72, 9, 126), C)
    for j in range(4):
        w.plate(c + f * 46 + UP * 48 + s * (j - 1.5) * 24, W.unit(f + UP * 0.4), UP, (15, 4, 21), (A, C, W.BLUE)[j % 3])
    w.part = "looker"
    person(w, c + UP * 22 - f * 4, UP, f, A, C, (1.2, 1.2), 0.7)
    person(w, c + f * 92 + s * 20, UP, -f, C, B, (1.3, 0.4), 0.72)
    w.part = "coach"
    for i in range(4):
        c = G(268 - 6 * i, HY + 12, 40 + 54 * i * 1.0 - 60)
        for e in (-1, 1):
            w.plate(c + S * 17 * e + UP * 24, S, F, (24, 7, 92), (A, B, C, A)[i])
            w.plate(c + S * 17 * e + UP * 45, S, F, (15, 6, 88), W.BLUE)
            for x in (-28, 28):
                hoop(w, c + S * 19 * e + F * x + UP * 9, S, UP, 8, 7, 8, 5, (B,))
        w.plate(c + UP * 56, UP, F, (38, 7, 94), (A, B, C, A)[i])


def inland(w):
    n = 0
    for i, v in enumerate(range(70)):
        q = 2.4 * i
        r = 410 * math.sqrt((i + 0.5) / 70)
        x, z = r * math.cos(q), r * math.sin(q)
        if river(x, z) or river(x + 34, z) or river(x, z + 34) or (x > 200 and abs(z) < 170) or lie(x, z) > HY + 60:
            continue
        c = G(x, lie(x, z) + 6, z)
        n += 1
        if n % 3 == 0:
            f = F * math.cos(i) + S * math.sin(i)
            s = np.cross(UP, f)
            w.part = "house"
            for e in (-1, 1):
                w.plate(c + f * e * 23 + UP * 20, f, s, (37, 8, 66), W.BLUE if n % 2 else B)
                w.plate(c + s * e * 31 + UP * 20, s, f, (37, 8, 37), W.BLUE if n % 2 else B)
            w.part = "roof"
            for e in (-1, 1):
                w.plate(c + f * e * 18 + UP * 52, W.unit(UP + f * e * 0.75), s, (45, 8, 78), C if n % 2 else A)
        else:
            w.part = "tree"
            w.plate(c + UP * 11, F, UP, (8, 8, 20), C)
            for h in range(3):
                hoop(w, c + UP * (28 + 18 * h), UP, F, (20, 14, 6)[h], (6, 5, 4)[h], 20, 6, (A, A, W.BLUE), tilt=0.75)


def elephants(w):
    """you have to go on the boat trip for that"""
    for k in range(4):
        q = math.tau * k / 4 + 0.6
        o = F * math.cos(q) + S * math.sin(q)
        d = W.unit(UP * 0.86 + o * 0.62)
        f = turned(d, o)
        s = np.cross(d, f)
        c = d * (R + 8)
        hue = (B, C)[k % 2]
        w.part = "elephant"
        K = 1.38
        for h in range(5):
            r = (31, 40, 43, 40, 29)[h] * K
            hoop(w, c + (d * 84 + f * (-50 + 25 * h)) * K, f, d, r, 11, 25 * K, 11, (hue, hue, hue, W.BLUE), off=0.5 * (h % 2))
        for x in (-36, 34):
            for e in (-1, 1):
                w.plate(c + (f * x + s * 22 * e + d * 22) * K, f, d, (21 * K, 21 * K, 42 * K), hue)
        for h in range(2):
            hoop(w, c + (d * 104 + f * (74 + 19 * h)) * K, f, d, (26 - 6 * h) * K, 8, 19 * K, 11, (hue, W.BLUE), tilt=0.1 + 0.4 * h)
        for e in (-1, 1):
            w.plate(c + (d * 104 + f * 68 + s * 46 * e) * K, W.unit(f - s * 0.45 * e), d, (43 * K, 8, 54 * K), A)
            w.plate(c + (d * 76 + f * 110 + s * 13 * e) * K, d, W.unit(f - d * 0.1), (7 * K, 7 * K, 40 * K), W.BLUE)
        for h in range(5):
            w.plate(c + (d * (84 + 6 * (h - 1) ** 2 - 14) + f * (110 + 15 * h)) * K, W.unit(d - f * 0.2 * (h - 1)), W.unit(f + d * 0.3 * (h - 1)), ((14 - 1.6 * h) * K, (14 - 1.6 * h) * K, 17 * K), hue)
        w.part = "pad"                                            # and it stands on their backs
        for h in range(2):
            hoop(w, c + d * (128 + 13 * h) * K, UP, f, (36 + 12 * h) * K, 10, 15 * K, 11, (C, W.BLUE) if hue != C else (A, W.BLUE))
    w.part = "boat"                                               # this is the boat trip
    p, d, f, s = at_(1.62, 40, 60)
    for h in range(7):
        x = -84 + 28 * h
        half = 31 * (1 - (abs(x) / 118) ** 2.4)
        w.plate(p + f * x, d, f, (half * 1.5, 8, 27), W.BLUE)
        for e in (-1, 1):
            w.plate(p + f * x + s * e * half + d * 17, W.unit(s * e - d * 0.45), f, (30, 8, 27), A)
    for i in range(4):
        w.part = "looker"
        person(w, p + f * (-52 + 34 * i) + d * 5, d, W.unit(-f + s * 0.4 * (-1) ** i), (C, B)[i % 2], (B, C)[i % 2], (0.8, 2.6 if i == 1 else 0.6), 0.62)


def floor_(w):
    def paint(d, i, h):
        if d @ UP > 0.2 or (3 * i + h) % 4:
            return ("deep", (B, W.BLUE, A)[(i // 2 + 2 * h) % 3], (i + h) % 2 == 0, 0)
        return ("deep", C, (i + h) % 2 == 0, 0)
    ground(w, rise, 46, paint, UP)
    w.part = "coin"                                               # nobody has heard one land
    for i in range(60):
        q = 2.4 * i
        y = 1 - 1.75 * (i + 0.5) / 60
        d = W.unit(UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(max(0, 1 - y * y)))
        c = d * (R + 24)
        f = turned(d, F + UP * 0.3)
        n = W.unit(d + f * math.sin(3 * i) * 0.8)
        hoop(w, c, n, np.cross(n, f), 13, 7, 7, 8, (C,) if i % 3 else (W.BLUE,))
        w.plate(c, n, W.unit(np.cross(n, np.cross(n, f))), (14, 6, 14), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(6 * q) * math.sin(5 * lat) > 0.6 else (B if int((lat + 2) * 3) % 2 else A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    elephants(w)
    rail_(w)
    flat_(w)
    inland(w)
    falls(w)
    floor_(w)
    core(w)
    air.fill(w, "star", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "telescope", "looker", "shop", "coach", "rail", "boat", "elephant", "pad", "house", "roof", "tree", "water", "land", "cliff", "fall", "under", "spray", "coin", "deep", "core", "core")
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
    "whole": look(F * 960 + S * 420 + UP * 820, UP * 600, 104, UP),
    "rail": look(G(300, HY + 150, 60), G(620, HY - 60, -10), 104, UP),
    "below": look(at_(1.28, 130, 150)[0], UP * 640, 106, UP),
    "elephants": look(G(20, 30, 200), G(150, 130, -200), 108, UP),
    "over": look(G(40, HY + 200, 260), G(-60, HY + 20, -60), 104, UP),
    "far": look(-F * 960 + S * 420 + UP * 420, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Geese", "cytoplasm": ("Seafront", "streams"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Time", 4), ("Flyingfish", "Charge", 5), ("Murex", "Mass", 4), ("Salamander", "Space", 4), ("Waterscorpion", "Mass", 4))]
HIVES = []

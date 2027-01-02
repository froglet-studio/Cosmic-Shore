"""A seaside town that is taken down every winter and put away in one very large suitcase.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "foldedforthewinter"
SEED = 4647
NAME = "Sit on the Lid, Everybody"
DESCRIPTION = "The hotels go in flat, with the balconies tucked under. The pier rolls up. They wrap the lighthouse in a towel. The donkeys go in the pocket with a carrot. The sand is shaken out first, but there is always some left. The band is still playing in one corner because no one told them. It has got labels on it from all the other places it thought about going. Eleven people are sitting on the lid. Fly in over the hinge, down between the folded streets, and out by the handle."
ORIGIN = {
    "maker": "the council",
    "today": "one seaside, folded",
    "needs": "somebody else to sit on the lid",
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
    return table(d, 380, 1.05) + smooth(0.75, 0.45, d @ UP) * 7 * math.sin(9 * (d @ X)) * math.cos(8 * (d @ Z))


LX, LZ, DEEP = 306, 196, 118                                      # half as long, half as wide, and how deep
TILT = 0.42                                                       # the lid leans back so much


def lid(x, v, off=0.0):
    """x along it, v up it from the hinge, off out of the back"""
    a = UP * math.cos(TILT) - S * math.sin(TILT)
    n = -S * math.cos(TILT) - UP * math.sin(TILT)
    return G(x, DEEP + 12, -LZ - 8) + a * v + n * off


LUP, LOUT = UP * math.cos(TILT) - S * math.sin(TILT), -S * math.cos(TILT) - UP * math.sin(TILT)


def case(w):
    w.part = "case"
    for i in range(14):
        x = -LX + 2 * LX * (i + 0.5) / 14
        for h in range(3):
            y = DEEP * (h + 0.5) / 3 + 4
            for e in (-1, 1):
                w.plate(G(x, y, (LZ + 6) * e), S, F, (DEEP / 3 * 0.95, 11, 2 * LX / 14 * 0.95), W.BLUE if h == 2 else (B if (i + h) % 5 else A))
        for j in range(9):
            w.plate(lid(x, 372 * (j + 0.5) / 9, 10), LOUT, F, (372 / 9 * 0.95, 10, 2 * LX / 14 * 0.95), B if (i + j) % 5 else A)
        for e in (0, 1):
            w.plate(lid(x, 372 * e + (6 if e else -4), -26), LUP, F, (62, 9, 2 * LX / 14 * 0.95), W.BLUE)
    for j in range(9):
        z = -LZ + 2 * LZ * (j + 0.5) / 9
        for h in range(3):
            for e in (-1, 1):
                w.plate(G((LX + 6) * e, DEEP * (h + 0.5) / 3 + 4, z), F, S, (DEEP / 3 * 0.95, 11, 2 * LZ / 9 * 0.95), W.BLUE if h == 2 else (B if (j + h) % 4 else A))
        for e in (-1, 1):
            w.plate(lid((LX + 6) * e, 372 * (j + 0.5) / 9, -26), F, LUP, (62, 9, 372 / 9 * 0.95), W.BLUE)
    w.part = "corner"
    for ex in (-1, 1):
        for ez in (-1, 1):
            for h in range(2):
                w.plate(G((LX + 10) * ex, 22 + 74 * h, (LZ + 10) * ez), W.unit(F * ex + S * ez), UP, (44, 10, 40), C)
        w.plate(lid((LX + 8) * ex, 366, 2), W.unit(F * ex + LUP), LOUT, (44, 10, 50), C)
        for h in range(2):                                        # the hinge
            w.plate(G(LX * 0.7 * ex, DEEP - 2 + 20 * h, -LZ - 21), S, UP, (40, 9, 19), C)
        w.plate(G(LX * 0.62 * ex, DEEP - 12, LZ + 19), S, UP, (30, 10, 40), C)
    w.part = "handle"
    for i in range(7):
        a = math.pi * (i + 0.5) / 7
        w.plate(G(78 * math.cos(a), DEEP * 0.52, LZ + 16 + 54 * math.sin(a)), UP, -F * math.sin(a) + S * math.cos(a) * 0.69, (22, 20, 36), C)


def sticker(w):
    """all the other places it thought about going"""
    w.part = "label"
    for i, (x, v, a) in enumerate(((-210, 270, 0.2), (-90, 120, -0.3), (40, 290, 0.1), (160, 170, 0.4), (240, 300, -0.2), (-230, 90, 0.5), (60, 70, -0.1))):
        t = F * math.cos(a) + LUP * math.sin(a)
        s = np.cross(LOUT, t)
        if i % 2:
            hoop(w, lid(x, v, 23), LOUT, t, 26, 9, 30, 7, (C, W.BLUE, C), tilt=9)
        else:
            for k in (-1, 0, 1):
                w.plate(lid(x, v, 22) + s * 24 * k, LOUT, t, (22, 7, 84), (C, W.BLUE, A)[(k + i) % 3])


def front_(w, x, k):
    """the hotels go in flat, with the balconies tucked under"""
    lean = 0.10 * math.sin(2.3 * k)
    u = W.unit(UP + F * lean)
    n = np.cross(u, S)
    tall = 4 + (k * 5) % 3
    hue = (A, C, B, W.BLUE)[k % 4]
    for j in range(8):
        z = -LZ + 28 + (2 * LZ - 56) * (j + 0.5) / 8
        top = tall + (1 if (j + k) % 4 == 1 else 0)
        for h in range(top):
            c = G(x, 14, z) + u * (21 + 41 * h)
            if (j + h) % 2 == 0 and h:
                w.part = "pane"
                w.plate(c, n, u, (26, 6, 27), C if hue != C else W.BLUE)
                w.part = "hotel"
                for e in (-1, 1):
                    w.plate(c + S * 17.5 * e, n, u, (7, 9, 39), hue)
            else:
                w.part = "hotel"
                w.plate(c, n, u, (41, 9, 39), hue if h % 3 else W.BLUE)
        w.part = "gable"
        c = G(x, 14, z) + u * (4 + 41 * top)
        for e in (-1, 1):
            w.plate(c + S * 11 * e + u * 8, n, W.unit(S * e - u * 0.9), (12, 10, 32), C if hue != C else B)


def packed(w):
    for k, x in enumerate((-262, -196, -130, -62, 4, 70)):
        front_(w, x, k)
    c = G(132, 14, 0)                                             # the pier rolls up
    w.part = "pier"
    for i in range(34):
        a = 0.42 * i
        r = 15 + 2.15 * i * 0.9
        o = F * math.cos(a) + UP * math.sin(a)
        for z in (-1, 1):
            w.plate(c + UP * 88 + F * 34 + o * r + S * z * 46, o, S, (0.42 * r * 0.92 + 3, 7, 88), (C, W.BLUE)[(i + (z > 0)) % 2])
    c = G(238, 40, -150)                                          # in a towel
    w.part = "lighthouse"
    for h in range(9):
        hoop(w, c + S * (18 + 33 * h) + UP * 12, S, UP, 40 - 1.8 * h, 8, 31, 9, (A, W.BLUE) if 1 < h < 6 else ((C,) if h % 2 else (W.BLUE,)), tilt=0.05)
    for h in range(2):
        hoop(w, c + S * (318 + 22 * h) + UP * 12, S, UP, 25 - 11 * h, 7, 22, 8, (C, B), tilt=0.7 * h)
    w.part = "band"                                               # because no one told them
    for i in range(6):
        p = G(226 + 27 * (i % 3), 96 + 0 * i, 118 + 38 * (i // 3) - 8)
        person(w, p + UP * 2, UP, W.unit(-F - S * 0.4), B, C, (1.6, 1.9), 0.62)
        g = W.unit(-F - S * 0.4)
        if i % 2:
            for h in range(2):
                hoop(w, p + UP * 48 + g * (18 + 11 * h), g, UP, 5 + 5 * h, 5, 11, 5, (C,), tilt=-0.35)
        else:
            hoop(w, p + UP * 42 + g * 21, g, UP, 13, 7, 14, 10, (A, W.BLUE))
    w.part = "stand"
    for i in range(3):
        for j in range(2):
            w.plate(G(226 + 30 * i, 90, 114 + 42 * j), UP, S, (29, 9, 41), W.BLUE if (i + j) % 2 else B)
    w.part = "pocket"                                             # with a carrot
    for i in range(9):
        x = -232 + 58 * i
        w.plate(lid(x, 62, -20), LOUT, LUP, (55, 8, 92), A if i % 2 else W.BLUE)
        w.plate(lid(x, 113, -22), LUP, F, (16, 9, 56), C)
    w.part = "donkey"
    for i in range(6):
        c = lid(-206 + 83 * i, 122, -10)
        g = -LOUT
        w.plate(c + LUP * 16, g, LUP, (23, 17, 40), B if i % 2 else W.BLUE)
        w.plate(c + LUP * 43 + g * 13, F, g, (20, 20, 37), B if i % 2 else W.BLUE)
        for e in (-1, 1):
            w.plate(c + LUP * 66 + F * 8 * e, g, W.unit(LUP + F * 0.3 * e), (8, 7, 27), C)


def sitting(w):
    w.part = "sitter"
    for i in range(11):
        x = -270 + 54 * i
        p = lid(x, 391, -24)
        person(w, p - UP * 20, UP, W.unit(S + F * 0.3 * math.sin(i)), (C, B, A)[i % 3], (A, C, B)[i % 3], (2.7, 0.5) if i % 4 == 1 else (1.0, 1.0), 0.95)
    for i in range(7):
        q = 0.5 + 0.36 * i
        person(w, G(330 * math.cos(q), 4, 330 * math.sin(q)), UP, -(F * math.cos(q) + S * math.sin(q)), (A, W.BLUE, C)[i % 3], (B, C, A)[i % 3], (0.6, 2.8) if i % 2 else (1.6, 1.6), 0.95)


def beach(w):
    """this is where it was"""
    def clear(d, x, z):
        return d @ UP > 0.6 or d @ S > 0.7

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * (rise(d) + 8)
        if k % 3 == 2:                                            # wrapped up until Easter
            w.part = "bundle"
            for h in range(2):
                for a, v in ((f, s), (s, f), (-f, s), (-s, f)):
                    w.plate(c + d * (20 + 38 * h) + a * (28 - 5 * h), W.unit(a + d * 0.12), d, (52 - 9 * h, 8, 37), W.BLUE if h else A)
            w.plate(c + d * 81, d, f, (44, 8, 44), W.BLUE)
            for e in (f, s):
                w.plate(c + d * 88, d, e, (8, 7, 56), C)
            return
        w.part = "mark"                                           # there is a clean patch
        for a, v in ((f, s), (s, f)):
            for e in (-1, 1):
                w.plate(c + a * 44 * e, d, v, (11, 7, 78), C if k % 2 else B)
        w.plate(c + s * 9, d, f, (17, 7, 17), W.BLUE)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ S > 0.72 + 0.03 * math.sin(7 * math.atan2(d @ F, d @ UP)):
            return ("sea", A if (i + 3 * h) % 6 else W.BLUE, (i + h) % 3 == 0, 0)
        if d @ UP > 0.7:
            return ("sand", (W.BLUE if (i + h) % 3 == 0 else C), False, 0)
        return ("sand", (C, W.BLUE, C, A, B)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.14 or abs(math.sin(q)) < 0.14 else ((B if (int((lat + 2) * 5) + int(q * 5)) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    packed(w)
    case(w)
    sticker(w)
    sitting(w)
    beach(w)
    core(w)
    air.fill(w, "case", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="brolly")
    land.first(w, "band", "sitter", "donkey", "pane", "gable", "lighthouse", "pier", "stand", "hotel", "pocket", "label", "corner", "handle", "case", "bundle", "mark", "sea", "sand", "core", "core")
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
    "whole": look(S * 860 + F * 460 + UP * 900, UP * 640, 104, UP),
    "in": look(G(-60, 330, 330), G(-20, 120, -40), 106, UP),
    "between": look(G(-29, 150, 230), G(-29, 120, -200), 106, UP),
    "lid": look(G(150, 260, 60), G(-60, 300, -290), 106, UP),
    "handle": look(G(180, 150, 380), G(0, 60, 220), 104, UP),
    "back": look(-S * 900 + UP * 780 - F * 200, UP * 640 - S * 200, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Giveitabang", "cytoplasm": ("Tideline", "clumps"), "sky": "Hedoeswave"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpiderCrab", "Charge", 4), ("FeatherStar", "Mass", 4), ("Delphinapterus", "Space", 2), ("Lybia", "Time", 4), ("Zalophus", "Charge", 2))]
HIVES = []

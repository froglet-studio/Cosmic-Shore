"""A man asleep on a beach, who is as long as a street, and several thousand very small people with string.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pleasedonotsitup"
SEED = 4462
NAME = "Nobody Wake Him Up until We Have Finished"
DESCRIPTION = "He came in with the tide and he has not woken up yet. He is as long as the high street. So they have fetched all of the string there is, and nine hundred carpenters, and they have been going over the top of him since it got light, tying down his arms, and his legs, and every single hair. They have got ladders up against his ears. Somebody has gone into his pocket with a lantern and come out with a thing that ticks. There is a man on his chest reading out a list of rules, and he has just started to breathe in through his nose."
ORIGIN = {
    "maker": "nine hundred carpenters and a man with a list",
    "today": "all of the string there is",
    "needs": "somebody very much larger, who was tired",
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
    return table(d, 470, 1.0)


def bow(w, c, v, r, n, wide, thick, cols, flat=1.0, lo=-0.12):
    """half a hoop, from the sand over the top and down to the sand again"""
    s = W.unit(np.cross(UP, v))
    hi = math.pi - lo
    for m in range(n):
        a = lo + (hi - lo) * (m + 0.5) / n
        p = s * math.cos(a) + UP * math.sin(a) * flat
        q = W.unit(-s * math.sin(a) + UP * math.cos(a) * flat)
        nn = W.unit(np.cross(v, q))
        w.plate(c + p * r, nn, v, (r * (hi - lo) / n * 0.97 * (1 if flat > 0.8 else 0.93), thick, wide), cols[m % len(cols)])


COAT = [(-24, 74), (12, 79), (48, 84), (84, 88), (120, 88), (156, 80)]


def coat(w):
    w.part = "coat"
    for m, (x, r) in enumerate(COAT):
        bow(w, G(x, 4, 0), F, r, 9, 34, 10, (B,), 0.86)
    w.part = "collar"
    bow(w, G(188, 4, 0), F, 56, 7, 22, 10, (A,), 0.9)
    w.part = "button"
    for m, (x, r) in enumerate(COAT):
        w.plate(G(x, 4 + r * 0.86 + 11, 0), UP, F, (17, 7, 17), C)
    w.part = "trouser"
    for g in (-1, 1):
        for m in range(8):
            bow(w, G(-58 - 34 * m, 4, 43 * g), F, 38 - 1.0 * m, 6, 31, 9, (W.BLUE,) if m % 4 else (B,), 1.0)
    w.part = "shoe"
    for g in (-1, 1):
        for m in range(4):
            hoop(w, G(-338, 26 + 24 * m, 43 * g), UP, F, 27 + (4 if m == 0 else 0), 8, 22, 8, (C if m == 2 else B,))
        w.plate(G(-338, 114, 43 * g), UP, F, (46, 9, 46), B)
        w.plate(G(-306, 66, 43 * g), F, UP, (34, 8, 34), C)
    w.part = "sleeve"
    for g in (-1, 1):
        for m in range(6):
            bow(w, G(150 - 33 * m, 4, (124 + 2 * m) * g), F, 28, 6, 30, 8, (B,) if m < 5 else (A,), 1.0)
    w.part = "hand"
    for g in (-1, 1):
        w.plate(G(-74, 20, 136 * g), UP, F, (48, 26, 54), C)
        for e in range(4):
            w.plate(G(-122 + 3 * abs(e - 1.5), 14, (136 + 14 * (e - 1.5)) * g), UP, F, (11, 13, 38), C)
        w.plate(G(-78, 20, 101 * g), UP, W.unit(F + S * 0.3 * g), (12, 13, 36), C)


def face(w):
    w.part = "head"
    for m, (x, r) in enumerate(((222, 50), (250, 60), (279, 64), (308, 61), (336, 48))):
        bow(w, G(x, 6, 0), F, r, 9, 27, 10, (C,) if m < 4 else (B,), 1.12)
    w.part = "nose"
    for m in range(3):
        w.plate(G(262 + 14 * m, 96 - 7 * m, 0), W.unit(UP + F * 0.45), F, (24 - 5 * m, 24, 16), C)
    w.part = "eye"
    for g in (-1, 1):
        for m in range(3):
            w.plate(G(302 + 3 * abs(m - 1), 77 - 4 * m, (15 + 11 * m) * g), W.unit(UP + S * g * 0.5), S, (6, 6, 10), B)
        w.plate(G(320, 76, 25 * g), W.unit(UP + S * g * 0.5), S, (8, 9, 27), B)
        w.part = "ear"
        hoop(w, G(279, 34, 73 * g), S, F, 13, 7, 9, 8, (C,))
        w.part = "eye"
    w.part = "mouth"                                              # he is about to breathe in
    hoop(w, G(243, 79, 0), UP, S, 13, 8, 8, 7, (B,))
    w.part = "hair"
    for k in range(17):
        a = 0.06 + (math.pi - 0.12) * k / 16
        p = G(352, 8, 0) + S * 46 * math.cos(a) + UP * 48 * math.sin(a)
        e = G(430 - 24 * abs(math.cos(a)), 3, 0) + S * 128 * math.cos(a) + F * 12 * (k % 2)
        for m in range(3):
            stick(w, p + (e - p) * (m + 0.04) / 3, p + (e - p) * (m + 0.95) / 3, 7 - m, 6 - m, B if k % 3 else C)
        w.plate(e + UP * 7, F, UP, (7, 7, 24), A)


def string(w):
    """over and over, and a peg at each end"""
    w.part = "string"
    for m, (x, r) in enumerate([(a - 17, b) for a, b in COAT] + [(172, 78)]):
        lo, n = 0.02, 11
        q = []
        for i in range(n + 1):
            a = lo + (math.pi - 2 * lo) * i / n
            z, y = math.cos(a) * 176, 4 + math.sin(a) ** 0.8 * (r * 0.86 + 15)
            if abs(z) > 92:
                y = 46 + 4 * (1 - abs(z) / 176) if abs(z) < 150 else 10
            q.append(G(x + 6 * math.sin(5 * i + m), y, z))
        for i in range(n):
            stick(w, q[i] + (q[i + 1] - q[i]) * 0.03, q[i] + (q[i + 1] - q[i]) * 0.96, 4, 4, A)
        w.part = "peg"
        for g in (0, -1):
            w.plate(q[g] - UP * 0, F, UP, (9, 9, 30), W.BLUE)
        w.part = "string"
    for m in range(7):
        x = -75 - 36 * m
        q = [G(x, 3, -112), G(x, 46, -74), G(x + 5, 53, -43), G(x, 42, 0), G(x - 5, 53, 43), G(x, 46, 74), G(x, 3, 112)]
        for i in range(6):
            stick(w, q[i] + (q[i + 1] - q[i]) * 0.03, q[i] + (q[i + 1] - q[i]) * 0.96, 4, 4, A)
        w.part = "peg"
        for g in (0, -1):
            w.plate(q[g], F, UP, (9, 9, 26), W.BLUE)
        w.part = "string"


def climb(w, a, b, wide=9):
    w.part = "ladder"
    v = W.unit(b - a)
    L = float(np.linalg.norm(b - a))
    s = W.unit(np.cross(UP, v))
    n = W.unit(np.cross(s, v))
    for g in (-1, 1):
        for m in range(3):
            w.plate(a + v * L * (m + 0.5) / 3 + s * wide * g, n, v, (4, 4, L / 3 * 0.94), W.BLUE)
    for m in range(int(L / 13)):
        w.plate(a + v * (7 + 13 * m) + n * 4, n, s, (3, 3, wide * 2), W.BLUE)


def carpenters(w):
    climb(w, G(279, 2, 150), G(279, 92, 76))
    climb(w, G(292, 2, -150), G(292, 92, -76))
    climb(w, G(60, 2, 206), G(60, 66, 168))
    climb(w, G(-384, 2, 43), G(-366, 122, 43))
    w.part = "list"                                               # there are eleven rules
    b = G(98, 92, 18)
    person(w, b, UP, F, A, C, (1.2, 1.2), 0.52)
    for m in range(4):
        w.plate(b + F * (18 + 4 * m) + UP * (30 - 8 * m), W.unit(F + UP * 0.4), UP, (26, 3, 9), W.BLUE)
    n = 0
    for x, y, z, tx, tz in ((40, 85, -20, 1, 0), (150, 80, -26, 1, 0.3), (-120, 47, 43, 0, -1), (-210, 45, -43, 0, 1), (330, 78, 8, -1, 0), (120, 40, 130, 0, -1), (30, 40, -130, 0, 1), (-338, 123, 43, 1, 0)):
        n += 1
        person(w, G(x, y, z), UP, W.unit(F * tx + S * tz), (A, W.BLUE)[n % 2], (C, B)[n % 2], ((1.1, 1.1), (0.4, 2.6), (2.5, 1.0))[n % 3], 0.44)
    for k in range(64):                                           # and all of the rest of them
        q = 2.39996 * k
        r = 1.0 + 0.55 * ((k * 7) % 11) / 11
        x, z = 20 + 385 * r * math.cos(q) * 0.94, 205 * r * math.sin(q)
        if math.hypot(x, z) > 455 or abs(z) < 118:
            continue
        n += 1
        f = W.unit(G(x * 0.5, 0, 0) - G(x, 0, z))
        person(w, G(x, 2, z), UP, W.unit(f + S * 0.2 * math.sin(3 * k)), (C, B, W.BLUE, A)[n % 4], (B, C, W.BLUE)[n % 3], ((0.4, 0.5), (1.3, 1.3), (2.6, 0.4), (1.1, 2.4))[n % 4], 0.46)
    w.part = "watch"                                              # it ticks
    c = G(-20, 4, 236)
    hoop(w, c + UP * 30, S, UP, 28, 12, 10, 8, (C,))
    w.plate(c + UP * 30, S, UP, (38, 5, 38), W.BLUE)
    w.plate(c + UP * 37 + S * 6, S, UP, (4, 4, 20), B)
    w.plate(c + UP * 30 + S * 6 + F * 7, S, F, (4, 4, 14), B)
    hoop(w, c + UP * 68, S, UP, 8, 6, 6, 5, (C,))
    for m in range(9):
        w.plate(G(-20 + 6 * math.sin(m), 60 - 4 * abs(m - 4), 218 - 13 * m), UP, S, (8, 5, 9) if m % 2 else (4, 7, 9), C)
    w.part = "cart"                                               # they mean to take him to the king
    for m in range(5):
        c = G(-130 + 74 * m, 14, -262)
        w.plate(c, UP, F, (92, 9, 70), C)
        for g in (-1, 1):
            hoop(w, c + S * 52 * g - UP * 1, S, UP, 12, 8, 7, 4, (W.BLUE,))


def sea(d):
    return d @ S < -0.62 + 0.05 * math.sin(7 * (d @ F))


def boats(w):
    for k in range(17):
        q, p = 2.39996 * k, 0.16 + 0.19 * math.sqrt(k)
        d = W.unit(-S * math.cos(p) + (F * math.cos(q) + UP * math.sin(q)) * math.sin(p))
        if d @ S > -0.70:
            continue
        f = turned(d, F)
        s = np.cross(d, f)
        c = d * (rise(d) + 8)
        w.part = "boat"
        for m in range(4):
            wide = (17, 27, 27, 13)[m]
            w.plate(c + f * 24 * (m - 1.5), d, f, (wide, 12, 23), C)
        w.part = "sail"
        for m in range(3):
            w.plate(c + d * (24 + 22 * m) + s * 1, W.unit(f + s * 0.4), d, (52 - 13 * m, 4, 21), W.BLUE if k % 2 else C)
        w.plate(c + d * 91, s, f, (6, 3, 18), A)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.55 or d @ S < -0.44

    def put(k, d, x, z):
        if k % 5 == 4:
            w.part = "tree"
            c = d * rise(d)
            w.plate(c + d * 16, turned(d, F), d, (7, 7, 34), C)
            for m in range(3):
                hoop(w, c + d * (36 + 13 * m), d, turned(d, F), 15 - 4 * m, 6, 13, 8, (A,), tilt=0.3)
            return
        home(w, d, turned(d, UP), (W.BLUE, C, B)[k % 3], (C, B, C)[k % 3], 0.62, 1 + (k % 4 == 0), A)
    spread(w, 230, clear, put)

    def paint(d, i, h):
        if sea(d):
            return ("sea", B if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 14 + 4 * math.sin(9 * (d @ UP)))
        if d @ UP > 0.5:
            return ("sand", A if (i * 3 + h) % 7 else W.BLUE, False, 0)
        return ("land", (C if d @ F > -0.1 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(3 * lat) * math.sin(4 * q) > -0.2 else (C, 0))


def build(w):
    face(w)
    coat(w)
    string(w)
    carpenters(w)
    boats(w)
    country(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    face(w)
    coat(w)
    string(w)
    carpenters(w)
    boats(w)
    country(w)
    core(w)
    air.fill(w, "crab", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="shell")
    land.first(w, "button", "eye", "mouth", "nose", "ear", "list", "hat", "arm", "man", "peg", "string", "watch", "ladder", "shoe", "hand", "hair", "collar", "cart", "boat", "sail", "tree", "head", "sleeve", "trouser", "coat", "window", "house", "roof", "sand", "land", "sea", "core", "core")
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
    "whole": look(-F * 640 - S * 720 + UP * 1080, UP * 500, 104, UP),
    "along": look(G(450, 150, 84), G(60, 50, 0), 104, UP),
    "feet": look(G(-450, 170, 6), G(60, 60, 0), 104, UP),
    "under": look(G(240, 70, 176), G(40, 60, 130), 108, UP),
    "above": look(G(280, 330, -40), G(180, 0, 0), 104, F),
    "far": look(S * 860 + UP * 760 + F * 300, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Catasleep", "cytoplasm": ("Tideline", "layers"), "sky": "Moonrise"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Space", 4), ("Cowfish", "Time", 4), ("Flounder", "Charge", 4), ("AngelShark", "Mass", 4), ("Cotylorhiza", "Charge", 4))]
HIVES = []

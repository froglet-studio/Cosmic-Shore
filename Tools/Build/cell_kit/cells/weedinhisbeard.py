"""A stone king five times as big as a house, coming up out of a harbour on a crane, after two thousand years at the bottom.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "weedinhisbeard"
SEED = 4353
NAME = "He Has Got a Crab in His Ear"
DESCRIPTION = "The town slid into the sea one night, and took the king with it, and everybody forgot where they had put him. Then somebody was looking for an anchor and found a nose. So here he comes, out of the water on six yellow straps, lying a bit back as if he is in a bath, with two thousand years of weed coming off him in a sheet. He has a crab in one ear. An octopus has been living in his hand, and it stayed until the very last minute, and then it let go and dropped. His feet are still down there. The divers have found one of them. Every boat in the harbour has come out to look and all of them are blowing their horns, and he has exactly the same face on as when he went in."
ORIGIN = {
    "maker": "a town that forgot where it had put him",
    "today": "six yellow straps and a very long pull",
    "needs": "somebody to find the other foot",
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


V = W.unit(UP * 0.95 - F * 0.31)      # from his feet to his head
N = W.unit(F * 0.95 + UP * 0.31)      # the way his chest faces
FOOT = UP * (R + 10) + F * 70


def K(a, b, c):
    return FOOT + V * a + N * b + S * c


def shore(d):
    q = math.atan2(d @ S, d @ F)
    return 0.92 + 0.10 * math.sin(3 * q + 0.6) + 0.05 * math.sin(7 * q)


def rise(d):
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = shore(d)
    if t < e:
        return R + 6 + 3 * math.sin(16 * (d @ F) + 3 * math.sin(9 * (d @ S)))
    return R + 24 + 92 * smooth(e + 0.12, e + 0.62, t) * (0.8 + 0.2 * math.sin(5 * (d @ S)))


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


def king(w0):
    w = Bigger(w0, K(306, 0, 0), 1.32)
    w.part = "eye"
    for g in (-1, 1):
        w.plate(K(362, 53, 21 * g), W.unit(N + S * 0.15 * g), S, (17, 7, 28), W.BLUE)
        w.plate(K(362, 57, 21 * g), W.unit(N + S * 0.15 * g), S, (13, 6, 12), C)
        w.part = "face"
        w.plate(K(379, 55, 21 * g), N, W.unit(S - V * 0.12 * g), (8, 9, 27), C)
        w.part = "eye"
    w.part = "face"
    stick(w, K(368, 54, 0), K(343, 66, 0), 11, 12, W.BLUE)
    w.plate(K(330, 55, 0), N, S, (6, 6, 32), C)
    for g in (-1, 1):
        w.plate(K(338, 57, 13 * g), N, W.unit(S * g - V * 0.35), (8, 8, 26), W.BLUE)
        w.plate(K(357, 6, 55 * g), S * g, V, (22, 9, 30), B)
    w.part = "crab"                                               # in his ear
    c = K(360, 8, 68)
    w.plate(c, S, V, (20, 9, 26), C)
    for g in (-1, 1):
        for m in (-1, 0, 1):
            w.plate(c + V * 19 * g + N * 9 * m, S, W.unit(V * g + N * m * 0.5), (4, 4, 15), C)
        w.plate(c + V * 20 * g + N * 22, S, N, (9, 7, 13), C)
    w.part = "head"
    for h in range(6):
        hoop(w, K(316 + 14.5 * h, 0, 0), V, N, (43, 49, 51, 51, 50, 47)[h], 14, 13.6, 7, (B,), 0, 0.5)
    w.part = "crown"
    for h in range(2):
        hoop(w, K(405 + 13 * h, 0, 0), V, N, 53, 14, 12, 8, (C,) if h == 0 else (C, W.BLUE), 0, 0.5)
    for i in range(7):
        q = math.tau * (i + 0.5) / 14 * 2
        o = N * math.cos(q) + S * math.sin(q)
        w.plate(K(434, 0, 0) + o * 54, o, V, (12, 6, 27), C)
    w.part = "beard"
    for h in range(5):
        for j in range(5 - h // 2):
            c = 17 * (j - (4 - h // 2) / 2)
            w.plate(K(320 - 17 * h, 58 - 0.02 * c * c + 2 * h, c), W.unit(N + S * 0.01 * c), V, (15, 9, 16), A)
    w = w0
    w.part = "arm"
    for g in (-1, 1):
        for h in range(4):
            hoop(w, K(272 - 25 * h, 0, (86 + 4 * h) * g), V, N, 23 - 2 * h, 8, 23, 6, (B,))
    v = W.unit(N * 0.9 + V * 0.42)                                # one of them held out, with a hand on the end
    e = K(178, 14, 98)
    for h in range(3):
        hoop(w, e + v * (12 + 25 * h), v, S, 18 - 1.5 * h, 7, 23, 6, (B,))
    c = e + v * 96
    w.plate(c, V, v, (36, 11, 34), B)
    for i in range(4):
        w.plate(c + v * 30 + S * (12 * i - 18), V, v, (9, 9, 22), B)
    w.part = "octopus"                                            # until the very last minute
    o = c - V * 74 + v * 22
    hoop(w, o + V * 16, V, N, 13, 7, 22, 5, (C,), 0.4)
    for i in range(8):
        q = math.tau * i / 8
        u = N * math.cos(q) + S * math.sin(q)
        for m in range(3):
            w.plate(o + u * (17 + 13 * m) - V * (4 + 5 * m * m * (0.6 if i % 2 else 0.2)), W.unit(V + u * 0.4 * m), u, (8 - 2 * m, 6, 14), C)
    w.part = "stick"                                              # of the king
    stick(w, K(60, 40, -112), K(420, 26, -112), 10, 10, C)
    hoop(w, K(436, 26, -112), V, N, 15, 8, 18, 6, (C, W.BLUE))
    w.part = "arm"
    for h in range(3):
        hoop(w, K(166, 12 + 5 * h, -104) - V * 20 * h * 0.3, V, N, 17, 7, 18, 6, (B,))
    w.part = "chest"
    for h in range(8):
        hoop(w, K(150 + 21 * h, 0, 0), V, N, (54, 53, 55, 60, 65, 67, 58, 42)[h], 16, 20, 8, (B,) if h != 0 else (C, W.BLUE), 0, 0.5, 0.86)
    w.part = "robe"
    for h in range(8):
        r = 56 + 2.6 * (7 - h)
        hoop(w, K(-22 + 21 * h, 0, 0), V, N, r, 18, 20, 9, (B, B, W.BLUE), 0, 0.5 * (h % 2) * 0, 0.86)


def weed(w):
    w.part = "weed"
    for i in range(60):
        a = (40 + 97 * i) % 290
        q = -1.4 + 2.8 * ((i * 0.618) % 1)
        o = N * math.cos(q) + S * math.sin(q)
        c = K(a, 0, 0) + o * (84 if a < 150 else 76)
        for h in range(2 + i % 3):
            w.plate(c + o * 3 * h - UP * (12 + 21 * h), W.unit(o + UP * 0.1), UP, (10 - 2 * h, 4, 20), A)
    for i in range(24):                                           # and the water, coming off him in a sheet
        w.part = "drip"
        q = math.tau * i / 24
        c = K(-20, 0, 0) + N * 88 * math.cos(q) + S * 92 * math.sin(q)
        for h in range(2):
            p = c - UP * (18 + 34 * h)
            if np.linalg.norm(p) > R + 24:
                w.plate(p, UP, F, (6, 24, 6), A if i % 2 else W.BLUE)


def crane(w):
    top = UP * (R + 628) - F * 190
    for g in (-1, 1):
        foot = UP * (R + 24) - F * 262 + S * 176 * g
        for m in (-1, 1):
            w.part = "leg"
            for h in range(4):
                p, q = foot + S * 20 * m, top + S * 9 * m
                stick(w, p + (q - p) * (h + 0.04) / 4, p + (q - p) * (h + 0.96) / 4, 11, 11, C)
        w.part = "lace"
        for h in range(11):
            t = (h + 0.5) / 11
            c = foot + (top - foot) * t
            wide = 40 - 22 * t
            v = W.unit(top - foot)
            stick(w, c + S * wide / 2 * (-1) ** h * 0.62 - v * 14, c - S * wide / 2 * (-1) ** h * 0.62 + v * 14, 5, 5, C)
        w.part = "leg"
        stick(w, UP * (R + 24) - F * 372 + S * 110 * g, top - F * 16 + S * 10 * g, 7, 7, W.BLUE)
    w.part = "hook"
    w.plate(top + UP * 8, UP, S, (36, 24, 60), C)
    hang = UP * (R + 540) - F * 190
    for g in (-1, 1):
        stick(w, top + S * 12 * g - UP * 8, hang + S * 12 * g + UP * 14, 4, 4, W.BLUE)
    w.plate(hang, UP, S, (32, 22, 56), C)
    w.part = "strap"
    for h, a in enumerate((62, 236)):
        r = 80 if h == 0 else 76
        hoop(w, K(a, 0, 0), V, N, r + 5, 18, 13, 5, (C,), 0, 0.5, 0.9)
        for g in (-1, 1):
            stick(w, K(a, 0, (r + 6) * g), hang + S * 24 * g - UP * 12, 6, 6, C)
    w.part = "barge"
    d, f, s = axes(-290, 0)
    for i in range(5):
        for j in range(8):
            if 1 <= j <= 6 and i > 3:
                continue
            w.plate(at(-370 + 46 * i, -161 + 46 * j, 22), axes(-370 + 46 * i, -161 + 46 * j)[0], f, (43, 16, 43), W.BLUE if (i + j) % 3 else C)
    for k in range(12):
        x, z = -350 + 28 * (k % 6), (-120, 110)[k // 6] + 9 * (k % 3)
        d, f, s = axes(x, z)
        person(w, at(x, z, 32), d, f, (A, W.BLUE, B)[k % 3], C, (2.5, 2.5) if k % 3 == 0 else (1.3, 0.5), 0.5)


def boats(w):
    n = 0
    for k in range(46):
        q = 2.39996 * k
        t = 0.36 + 0.50 * ((k * 0.7549) % 1)
        d = W.unit(UP * math.cos(t) + (F * math.cos(q) + S * math.sin(q)) * math.sin(t))
        x, z = flat(d)
        if t > shore(d) - 0.10 or (x < -60 and abs(z) < 250) or math.hypot(x - 90, z) < 160 or n and min(math.acos(min(1, d @ e)) for e in w.seen) < 0.17:
            continue
        w.seen = (w.seen if n else []) + [d]
        n += 1
        f = turned(d, UP * 1.0 + S * 0.3 * math.sin(k))
        s = np.cross(d, f)
        c = d * (R + 14)
        hue = (C, W.BLUE, B)[k % 3]
        w.part = "side"
        for g in (-1, 1):
            w.plate(c + s * 15 * g + d * 11, W.unit(s * g - d * 0.35), f, (21, 6, 62), hue)
        w.plate(c + f * 38 + d * 14, W.unit(f - d * 0.3), s, (20, 6, 22), hue)
        w.part = "cabin"
        w.plate(c - f * 16 + d * 24, d, f, (22, 26, 22), W.BLUE if hue is not W.BLUE else C)
        stick(w, c - f * 16 + d * 38, c - f * 16 + d * 74, 4, 4, C)
        for j in range(4):
            w.plate(c - f * 16 + f * (9 * j - 14) + d * (70 - 7 * j), s, f, (8, 2.5, 7), (A, C, B)[j % 3])
        person(w, c + f * 12 + d * 5, d, f, (B, A)[k % 2], C, (2.6, 2.6) if k % 2 else (2.6, 0.4), 0.5)


def town(w):
    def clear(d, x, z):
        return math.acos(max(-1.0, min(1.0, d @ UP))) < shore(d) + 0.13

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 6 == 0:
            w.part = "palm"
            c = d * (rise(d) + 3)
            stick(w, c, c + d * 78 + f * 8, 7, 7, C)
            for i in range(6):
                q = math.tau * i / 6
                o = f * math.cos(q) + np.cross(d, f) * math.sin(q)
                w.plate(c + d * 84 + f * 8 + o * 21, W.unit(d + o * 0.5), W.unit(o - d * 0.5), (10, 4, 34), A)
        else:
            home(w, d, f, (W.BLUE, C, W.BLUE, B)[k % 4], (B, B, C, C)[k % 4], 0.9, 1 + k % 3, A)
    spread(w, 148, clear, put)


def bay(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < shore(d):
            return ("water", A if (i + 2 * h) % 8 else W.BLUE, False, 0)
        return ("land", C if t < shore(d) + 0.14 else (B, W.BLUE, C)[(i // 2 + h // 2) % 3], (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    king(w)
    crane(w)
    weed(w)
    boats(w)
    town(w)
    bay(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    king(w)
    crane(w)
    weed(w)
    boats(w)
    town(w)
    bay(w)
    core(w)
    air.fill(w, "shell", "shoal", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="anchor")
    land.first(w, "hat", "eye", "head", "face", "arm", "man", "crab", "crown", "beard", "octopus", "stick", "strap", "hook", "chest", "robe", "weed", "drip", "leg", "lace", "barge", "side", "cabin", "window", "house", "roof", "palm", "water", "land", "core", "core")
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
    "whole": look(F * 900 + S * 500 + UP * 760, UP * 640, 104, UP),
    "face": look(K(345, 215, 40), K(345, 0, 0), 104, V),
    "feet": look(K(-10, 190, -40), K(260, 0, 0), 110, UP),
    "behind": look(UP * (R + 470) + F * 190 + S * 230, K(290, 0, 0), 104, UP),
    "harbour": look(at(330, 190, 60), K(180, 0, 0), 104, UP),
    "far": look(-F * 860 - S * 620 + UP * 460, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Masks", "membrane": "Captainsbeard", "cytoplasm": ("Bailing", "streams"), "sky": "Colossi"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pagurus", "Time", 4), ("FeatherStar", "Space", 4), ("EagleRay", "Mass", 2), ("Hymenocera", "Charge", 4), ("Tridacna", "Time", 4))]
HIVES = []

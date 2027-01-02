"""A mountain up on a ramp in a garage having its underneath looked at
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountainonramp"
SEED = 4883
NAME = "You Have Been Driving on This"
DESCRIPTION = "The mountain is up on the ramp. The mechanic has got a lamp and is sucking his teeth. You have been driving on this. A goat is sitting in the waiting room with a magazine."
ORIGIN = {
    "maker": "a mountain, with a knocking noise",
    "today": "one ramp and a very bright lamp",
    "needs": "a goat, in the waiting room",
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


def slope(x, y):
    """how high the mountain is over its own floor"""
    r = math.hypot(x, y * 1.25)
    a = math.atan2(y, x)
    return max(0.0, (330 - r) * 0.95) * (0.86 + 0.14 * math.cos(5 * a + 0.01 * r)) + 30 * smooth(120, 0, abs(x - 200) + abs(y)) + 12


def rest(w):
    Z = 236                                                       # it is up on the ramp
    for i in range(14):
        for j in range(12):
            x, y = 47 * (i - 6.5), 47 * (j - 5.5)
            if math.hypot(x, y * 1.25) > 330:
                continue
            h = slope(x, y)
            n = W.unit(UP - F * (slope(x + 9, y) - slope(x - 9, y)) / 18 - S * (slope(x, y + 9) - slope(x, y - 9)) / 18)
            st = 1 / max(0.62, float(n @ UP))
            g = W.unit(F - n * float(F @ n))
            w.part = "hill"
            w.plate(P(x, y, Z + h), n, g, (46 * st ** 0.5, 17, 46 * st), W.BLUE if h > 205 else (A if (i + j) % 6 else B))
            if (i + j) % 7 == 3 and h < 170 and h > 24:
                for m, r in enumerate((21, 15, 8)):
                    w.part = "pine"
                    hoop(w, P(x, y, Z + h + 24 + 17 * m), UP, F, r, 6, 18, 8, (A, B), tilt=0.7, off=m % 2)
            w.part = "belly"                                      # you have been driving on this
            u0 = 9 * math.sin(0.03 * x) * math.cos(0.04 * y)
            w.plate(P(x, y, Z - 22 + u0), UP, F, (45, 15, 45), C if (i + 2 * j) % 5 else (B if (i + j) % 2 else W.BLUE))
    for i in range(24):                                           # roots, a pipe, and something that ought not to be dripping
        a = 2.4 * i
        r = 58 * math.sqrt(i + 1)
        if r > 286:
            break
        c = P(r * math.cos(a), r * 0.8 * math.sin(a), Z - 40)
        for m in range(1 + i % 3):
            w.part = "root"
            v = W.unit(UP + (F * math.cos(3 * a) + S * math.sin(3 * a)) * 0.35 * (m + 0.3))
            w.plate(c - v * (16 + 31 * m), F, v, (15 - 4 * m, 14 - 4 * m, 30), B if i % 2 else A)
    tube(w, [P(-250, 60, Z - 52), P(-90, 84, Z - 64), P(40, 30, Z - 52), P(250, 40, Z - 60)], 15, (W.BLUE, C, W.BLUE), "pipe", 18)
    for m in range(5):
        w.part = "drip"
        w.plate(P(40, 30, Z - 78 - 32 * m), F, UP, (11 + m, 11 + m, 18), A)
    for e in (-1, 1):                                             # two posts, and four arms
        for h in range(9):
            for q in (-1, 1):
                w.part = "post"
                w.plate(P(17 * q, 336 * e, 20 + 46 * h), F * q, UP, (46, 13, 45), C if h % 4 else W.BLUE)
        for q in (-1, 1):
            for m in range(5):
                w.part = "arm"
                w.plate(P(q * (30 + 37 * m), e * (322 - 34 * m), Z - 56), UP, W.unit(F * q * 37 - S * e * 34), (31, 21, 48), C)
        for i in range(3):
            w.part = "post"
            w.plate(P(46 * (i - 1), 336 * e, 4), UP, F, (120, 19, 45), B)
    d = W.unit(P(-70, -60, low(-70, -60)))                        # the mechanic, sucking his teeth
    w.part = "folk"
    person(w, d * (R + 12), d, turned(d, F + S), B, C, (2.75, 0.5), 1.72)
    for i in range(9):                                            # and his lamp
        a = math.tau * i / 9
        o = F * math.cos(a) + S * math.sin(a)
        for m in range(2):
            w.part = "beam"
            w.plate(P(-36, -26, 172 - 36 * m) + o * (52 - 22 * m), W.unit(o - UP * 0.6), W.unit(UP + o * 0.6), (22 - 8 * m, 6, 36), C)
    for i in range(3):                                            # a very big toolbox
        x, y = 96, -178
        d = W.unit(P(x, y, low(x, y)))
        g = turned(d, F)
        s1 = np.cross(d, g)
        for e in (-1, 1):
            w.part = "tools"
            w.plate(d * (R + 30 + 30 * i) + s1 * (28 + 6 * i) * e, s1 * e, g, (28, 9, 118 - 8 * i), B if i % 2 else A)
            w.plate(d * (R + 30 + 30 * i) + g * (60 - 4 * i) * e, g, s1, (28, 9, 48), B if i % 2 else A)
    for i in range(8):
        d = W.unit(P(96 + 13 * (i - 3.5), -178, low(96, -178)))
        w.part = "tools"
        w.plate(d * (R + 130 + 9 * (i % 3)) + S * 9 * (-1) ** i, F, W.unit(d + F * 0.12 * (i - 3.5)), (9, 7, 46), W.BLUE if i % 3 else C)
    for i in range(4):                                            # tyres, for something else
        for m in range(3 + i % 2):
            d = W.unit(P(-300, -190 + 128 * i, low(-300, -190 + 128 * i)))
            w.part = "tyre"
            hoop(w, d * (R + 32 + 37 * m) + F * 5 * math.sin(m + i), d, turned(d, F), 47, 11, 33, 25, ((B, B, W.BLUE), (A, A, W.BLUE))[i % 2], tilt=0, off=m % 2)
    c0 = W.unit(P(470, 0, 0))                                     # the waiting room
    g0 = turned(c0, UP)
    s0 = np.cross(c0, g0)
    b0 = c0 * (R + 14)
    for i in range(5):
        for h in range(4):
            w.part = "room"
            if not (h in (1, 2) and i in (1, 3)):
                w.plate(b0 - g0 * 104 + s0 * 48 * (i - 2) + c0 * (26 + 46 * h), g0, c0, (47, 12, 45), B if (i + h) % 4 else W.BLUE)
            if i < 4:
                for e in (-1, 1):
                    w.plate(b0 + s0 * 126 * e + g0 * 50 * (i - 1.6) + c0 * (26 + 46 * h), s0, c0, (48, 12, 45), B if (i + h) % 4 else W.BLUE)
        for j in range(5):
            w.part = "roofs"
            w.plate(b0 + s0 * 55 * (i - 2) + g0 * 50 * (j - 1.8) + c0 * 206, W.unit(c0 + g0 * 0.12), g0, (53, 12, 48), C if (i + j) % 4 else W.BLUE)
    for i in range(4):
        x = b0 - g0 * 62 + s0 * 52 * (i - 1.5)
        for a, n in ((x + c0 * 40, c0), (x - g0 * 22 + c0 * 66, g0)):
            w.part = "chair"
            w.plate(a, n, s0, (42, 9, 44), A)
    x = b0 - g0 * 54 + s0 * 26                                    # it has read this one
    for v, u1, sz in ((x + c0 * 78, c0, (32, 30, 56)), (x + c0 * 112 + g0 * 14, c0, (17, 17, 40)), (x + c0 * 138 + g0 * 26, W.unit(g0 - c0 * 0.3), (18, 21, 40))):
        w.part = "goat"
        w.plate(v, np.cross(u1, s0), u1, sz, W.BLUE)
    for e in (-1, 1):
        w.part = "goat"
        for m in range(3):
            w.plate(x + c0 * (158 + 12 * m) + g0 * (12 - 9 * m * m * 0.7) + s0 * 8 * e, s0, W.unit(c0 - g0 * 0.6 * m), (6, 6, 17), C)
        w.plate(x + c0 * 142 + g0 * 30 + s0 * 11 * e, s0, g0, (6, 4, 6), B)
        w.plate(x + c0 * 94 + g0 * 30 + s0 * 17 * e, W.unit(c0 * 0.6 + g0), g0, (8, 8, 34), W.BLUE)
        w.plate(x + c0 * 54 + g0 * 34 + s0 * 12 * e, c0, g0, (11, 11, 38), W.BLUE)
        w.plate(x + c0 * 108 + g0 * 56 + s0 * 15 * e, W.unit(g0 + s0 * 0.4 * e + c0 * 0.4), c0, (28, 5, 38), (A, C)[e > 0])
    w.plate(x + c0 * 122 + g0 * 41, g0, c0, (7, 7, 17), B)
    for i in range(6):                                            # and there is a queue
        t = 1.95 + 0.42 * i
        c, d, f1, s1 = at_(t, 0, 0)
        w.part = "small"
        for m in range(5):
            r = (74 - 15 * m) * (0.9 + 0.1 * (i % 3))
            hoop(w, d * (R + 34 + 27 * m), d, f1, r, round(math.tau * r / 40), 33, 12, (W.BLUE,) if m > 2 else ((A, A, B), (B, B, A), (C, C, B))[i % 3], tilt=0.55, off=m % 2)
        for e in (-1, 1):
            w.plate(d * (R + 92) - f1 * 62 + s1 * 17 * e, -f1, d, (11, 11, 18), C if i % 3 != 2 else B)

    def clear(d, x, z):
        return d @ UP > 0.52 or abs(d @ S) < 0.34

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 2 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k // 2 % 2], C, 1 + k % 3 // 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 118, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((B if (i + h) % 2 else W.BLUE) if d @ UP > 0.68 else ((C if abs(d @ S) < 0.16 else (A if (h // 3) % 2 else B)))) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "wheel", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cog")
    land.first(w, "goat", "drip", "beam", "folk", "tools", "pipe", "root", "chair", "tyre", "pine", "post", "arm", "belly", "hill", "small", "room", "roofs", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(720, -420, 330), P(0, 0, 250), 108, UP),
    "under": look(P(260, -150, 66), P(-90, 40, 214), 114, UP),
    "front": look(P(330, -560, 190), P(0, 0, 220), 108, UP),
    "goat": look(W.unit(F + UP) * (R + 130) + W.unit(UP - F) * 190 - S * 40, W.unit(F + UP) * (R + 96) - W.unit(UP - F) * 40, 104, F + UP),
    "queue": look(at_(1.75, -110, 190)[0], at_(2.7, 0, 60)[0], 108, at_(2.1)[1]),
    "top": look(P(-300, 260, 560), P(30, 0, 330), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Clockwork", "cytoplasm": ("Workbench", "layers"), "sky": "Hehasntgotalicence"}
FLORA = [
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Charge", 4), ("Tarsier", "Mass", 4), ("Diplodocus", "Time", 2), ("Anteater", "Space", 4), ("Weta", "Mass", 4))]
HIVES = []

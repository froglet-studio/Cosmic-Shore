"""A thunderstorm in a waiting room, holding its jaw.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stormdentist"
SEED = 4724
NAME = "It Only Hurts When I Rumble"
DESCRIPTION = "A thunderstorm has toothache and is in the waiting room with a scarf tied round it. A volcano is next, and a small earthquake is under a chair. The chair in the other room goes up and down and the drill is a well borer. There is a tank with a sea in it, to keep everybody calm."
ORIGIN = {
    "maker": "a dentist, with very long arms",
    "today": "a waiting room, about four miles across",
    "needs": "a volcano, who is next",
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
    return table(d, 454, 0.38)


def dome(w, c, u, f, r, h, hue, part, bare=()):
    s = np.cross(u, f)
    n = max(4, round(h / 32))
    for i in range(n):
        q = (i + 0.5) / n
        k = r * math.sqrt(max(0.05, 1 - q * q))
        m = max(6, round(math.tau * k / 38))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            b = math.remainder(a, math.tau)
            if any(math.hypot(b - x, (q - y) * 1.6) < g for x, y, g in bare):
                continue
            o = f * math.cos(a) + s * math.sin(a)
            w.part = part
            w.plate(c + u * h * q + o * k, W.unit(o + u * q * 1.1), u, (math.tau * k / m * 0.94, 13, h / n * 1.12), hue if (i * 2 + j) % 5 else W.BLUE)
    w.plate(c + u * h, u, f, (r * 0.34, 12, r * 0.34), hue)


def storm(w):
    """holding its jaw"""
    c = G(-20, 116, -10)
    f = W.unit(F + S * 0.1)
    s = np.cross(UP, f)
    for x, y, z, r, h in ((-20, 24, 0, 136, 168), (6, 0, -118, 74, 104), (6, 0, 120, 78, 112), (-70, 60, -66, 70, 100), (-70, 70, 74, 66, 96)):
        dome(w, c + f * x + UP * y + s * z, UP, f, r, h, A, "cloud", ((-0.36, 0.42, 0.2), (0.36, 0.42, 0.2), (0.0, 0.1, 0.3)) if r == 136 else ())
    for i in range(14):                                           # flat underneath
        a = 2.4 * i
        r = 32 * math.sqrt(i + 0.4)
        w.part = "cloud"
        w.plate(c + (f * math.cos(a) + s * math.sin(a)) * r + UP * 12, UP, f, (52, 12, 52), W.BLUE if i % 3 == 0 else A)
    w.part = "eye"
    for e in (-1, 1):
        o = W.unit(f * math.cos(0.34) + s * math.sin(0.34) * e)
        q = c + o * 120 + UP * 96 - f * 8
        w.plate(q, o, UP, (30, 12, 32), W.BLUE)
        w.plate(q + o * 10 - UP * 7, o, UP, (13, 9, 14), B)
        w.plate(q + o * 9 + UP * 30, o, W.unit(np.cross(UP, o) - UP * 0.5 * e), (11, 13, 46), B)
    w.part = "mouth"
    for i in range(6):
        x = i / 5 * 2 - 1
        w.plate(c + f * 126 + s * 36 * x + UP * (48 + 9 * math.sin(3 * x)), f, W.unit(s + UP * 0.6 * math.cos(3 * x)), (10, 12, 17), B)
    w.part = "scarf"                                              # with a scarf tied round it
    for i in range(30):
        a = math.tau * i / 30
        o = s * math.cos(a) + UP * math.sin(a)
        if math.sin(a) < -0.75:
            continue
        k = 1 / math.sqrt((math.cos(a) / 172) ** 2 + (math.sin(a) / (160 if math.sin(a) > 0 else 118)) ** 2)
        for j in (-1, 1):
            w.plate(c + UP * 66 + o * k + f * (18 * j - 20), o, W.unit(UP * math.cos(a) - s * math.sin(a)), (35, 9, math.tau * k / 30 * 0.95), C if (i // 2 + (j > 0)) % 3 else W.BLUE)
    for e in (-1, 1):
        for i in range(4):
            w.plate(c + UP * (252 + 20 * i) + s * e * (18 + 23 * i) - f * 20, W.unit(UP - s * 0.7 * e), W.unit(s * e + UP * 0.8), (40 - 4 * i, 10, 27), C)
    w.part = "hand"                                               # it only hurts when it rumbles
    for i in range(5):
        w.plate(c + f * (104 + 5 * (i % 2)) + s * (92 + 3 * i) + UP * (24 + 16 * i), W.unit(f + s * 0.7), W.unit(s * -0.7 + f * 0.7), (13, 12, 42), W.BLUE)
    w.part = "bolt"
    for e, x in ((-1, -86), (1, 40)):
        p = c + s * x + f * 30 - UP * 4
        for i in range(5):
            g = W.unit(-UP + s * 0.9 * (-1) ** i)
            w.plate(p + g * 14, f, g, (16 - 2 * i, 11, 32), C)
            p = p + g * 28


def chair(w, x, z, f, hue):
    s = np.cross(UP, f)
    c = G(x, 0, z)
    w.part = "chair"
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(c + f * 34 * g + s * 38 * e + UP * 22, f, UP, (11, 11, 40), W.BLUE)
    for i in range(3):
        for j in (-1, 1):
            w.plate(c + f * 28 * (i - 1) + s * 22 * j + UP * 50, UP, f, (42, 13, 26), hue)
    for h in range(3):
        for j in (-1, 1):
            w.plate(c - f * 46 + s * 22 * j + UP * (74 + 29 * h), W.unit(f + UP * 0.12), UP, (42, 12, 27), hue if h != 1 else W.BLUE)


def others(w):
    for k, z in enumerate((-290, -196, 186, 280)):
        chair(w, 0, z, F, (C, B, B, C)[k])
    c = G(6, 60, -196)                                            # a volcano is next
    for h in range(4):
        w.part = "volcano"
        hoop(w, c + UP * (14 + 27 * h), UP, F, 40 - 7 * h, 9 - h, 28, 11, ((B, C, B, W.BLUE)[h],), tilt=0.3)
    w.part = "smoke"
    for i in range(5):
        hoop(w, c + UP * (124 + 19 * i) + S * 7 * i, UP, F, 11 + 4 * i, 6, 12, 8, (W.BLUE,), tilt=0.1)
    c = G(4, 0, 280)                                              # under a chair
    w.part = "quake"
    for i in range(7):
        a = math.tau * i / 7
        w.plate(c + F * 19 * math.cos(a) + S * 21 * math.sin(a) + UP * 19, W.unit(F * math.cos(a) + S * math.sin(a) + UP * 0.5), UP, (15, 9, 25), A if i % 2 else B)
    c = G(10, 58, 186)                                            # and somebody's small wind
    w.part = "wind"
    for i in range(16):
        a = 0.8 * i
        r = 9 + 2.0 * i
        w.plate(c + UP * (5 + 5.2 * i) + (F * math.cos(a) + S * math.sin(a)) * r, F * math.cos(a) + S * math.sin(a), W.unit(S * math.cos(a) - F * math.sin(a)), (15, 7, max(13, 0.62 * r)), A if i % 4 else W.BLUE)
    c = G(170, 0, -170)                                           # with a sea in it, to keep everybody calm
    for h in (0, 1):
        for i in range(5):
            for e in (-1, 1):
                w.part = "tank"
                w.plate(c + S * 38 * (i - 2) + F * 44 * e + UP * (9 + 142 * h), UP, S, (15, 13, 36), W.BLUE)
    for x in (-1, 1):
        for e in (-1, 1):
            for h in range(3):
                w.part = "tank"
                w.plate(c + S * 96 * x + F * 44 * e + UP * (36 + 41 * h), F, UP, (13, 13, 38), W.BLUE)
    for h in range(3):
        for i in range(5):
            w.part = "water"
            w.plate(c + S * 34 * (i - 2) + UP * (32 + 38 * h + 5 * math.sin(2 * i) * (h == 2)), F, S, (35, 48, 31), A if (h + i) % 3 else B)
    c = G(176, 0, 150)
    w.part = "table"
    for i in range(3):
        w.plate(c + S * 38 * (i - 1) + UP * 42, UP, F, (36, 11, 76), C)
    for x in (-1, 1):
        for e in (-1, 1):
            w.plate(c + S * 48 * x + F * 30 * e + UP * 18, F, UP, (10, 10, 34), W.BLUE)
    for i in range(6):                                            # from a very long time ago
        w.part = "paper"
        w.plate(c + S * (15 * i - 38) + F * 9 * (-1) ** i + UP * (52 + 5 * (i % 3)), UP, W.unit(F + S * 0.4 * math.sin(3 * i)), (24, 5, 33), (B, W.BLUE, A)[i % 3])


def walls(w):
    for i in range(-10, 11):
        gap = 5 <= abs(i) <= 7 and i > 0
        for h in range(8):
            if gap and h < 6:
                continue
            pic = i in (-7, -6, -1, 0, 1) and h in (5, 6)
            w.part = "wall"
            w.plate(G(-226, 24 + 45 * h, 43 * i), F, S, (43, 13, 41), (C if pic else W.BLUE) if pic or (i + h) % 5 == 0 else B)
    c = G(-330, 0, 258)                                           # the other room
    for h in range(4):
        w.part = "pump"
        hoop(w, c + UP * (14 + 22 * h), UP, F, 38 - 5 * h, 9, 23, 11, (W.BLUE,), tilt=0)
    for i in range(7):
        q = i / 6
        w.part = "big_chair"
        for j in (-1, 1):
            p = c + F * (92 - 184 * q) + UP * (112 + 104 * smooth(0.45, 1, q)) + S * 27 * j
            w.plate(p, W.unit(UP + F * 1.1 * smooth(0.4, 0.8, q)), W.unit(F - UP * 1.1 * smooth(0.4, 0.8, q)), (52, 14, 33), C)
    v = c + F * -30 + UP * 330                                    # the drill is for wells
    for i in range(7):
        w.part = "drill"
        r = 34 - 4.4 * i
        if i < 5:
            hoop(w, v - UP * 25 * i, UP, F, r, 8 if i < 3 else 6, 24, 9, (A, W.BLUE), tilt=0.35)
        else:
            w.plate(v - UP * 25 * i, F, UP, (17, 17, 23), W.BLUE)
    w.part = "drill"
    for i in range(6):
        w.plate(v + UP * (28 + 8 * i) - S * (30 * i), W.unit(UP + S * 0.2), S, (19, 19, 30), W.BLUE if i % 2 else A)
    c = G(-300, 392, 258)
    w.part = "lamp"
    for k, r in ((1, 0), (7, 46)):
        for i in range(k):
            a = math.tau * i / k
            w.plate(c + (F * math.cos(a) + S * math.sin(a)) * r, UP, F, (38, 12, 38), W.BLUE if r else C)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:                                            # a cloud of its own to go home in
            for i in range(3):
                w.part = "puff"
                hoop(w, c + np.cross(d, f) * 28 * (i - 1) + d * (30 + 9 * (i == 1)), f, d, 21 + 5 * (i == 1), 7, 34, 9, (A, A, W.BLUE), tilt=0)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, C)[k % 3], (B, C, B)[k % 3], 1 + (k * 5 % 4) // 2, 0.97, A)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return ("floor", C if ((i // 2) + h) % 2 else W.BLUE, False, 0)
        return ("land", (C, B, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > 0.75 else ((A if math.sin(3 * q + 4 * lat) > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    storm(w)
    others(w)
    walls(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="lamp")
    land.first(w, "eye", "mouth", "hand", "bolt", "smoke", "volcano", "quake", "wind", "paper", "lamp", "drill", "scarf", "pump", "big_chair", "table", "tank", "water", "chair", "cloud", "puff", "wall", "window", "door", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(F * 820 + UP * 760 + S * 420, UP * 600, 104, UP),
    "storm": look(G(330, 250, 60), G(-20, 180, -10), 108, UP),
    "row": look(G(110, 170, 400), G(0, 120, -80), 106, UP),
    "next": look(G(190, 190, -330), G(0, 90, -150), 104, UP),
    "room": look(G(-90, 330, 130), G(-330, 170, 262), 106, UP),
    "tank": look(G(330, 110, -60), G(60, 110, -170), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Steam", "cytoplasm": ("Pockets", "clumps"), "sky": "Barometer"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Groundsel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Platypus", "Mass", 1), ("Manis", "Charge", 4), ("Hylobates", "Time", 4), ("Apteryx", "Space", 4), ("Sloth", "Mass", 2))]
HIVES = []

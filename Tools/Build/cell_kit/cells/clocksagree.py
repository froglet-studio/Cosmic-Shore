"""A sky full of town clocks that all disagree, in a square where they've come to settle it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "clocksagree"
SEED = 4853
NAME = "I Make It Ten To"
DESCRIPTION = "They have all come to the square to settle it. I make it ten to, says the church. The station says that it is never ten to at the station. The sundial wants to wait until it is brighter. They have been here since about four."
ORIGIN = {
    "maker": "all of the clocks",
    "today": "one square",
    "needs": "somebody to go first",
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


def rise(d):
    return R + 14


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def dial(w, c, n, u, r, hue, hour, minute):
    """n is the way it looks; the hands go round the way they do in the game"""
    s = np.cross(u, n)
    k = round(math.tau * r / 34)
    w.part = "rim"
    hoop(w, c, n, u, r, k, 26, 15, (hue,), tilt=0)
    for m, q in enumerate((r * 0.25, r * 0.70)):
        j = max(5, round(math.tau * q / 36))
        for i in range(j):
            a = math.tau * i / j
            o = u * math.cos(a) + s * math.sin(a)
            w.part = "dial"
            w.plate(c + o * q - n * 5, n, o, (math.tau * q / j * 0.96, 8, r * 0.45), W.BLUE)
    for i in range(12):
        a = math.tau * i / 12
        o = u * math.cos(a) + s * math.sin(a)
        w.part = "tick"
        w.plate(c + o * r * 0.80 + n * 5, n, o, (5 + 4 * (i % 3 == 0), 7, r * 0.17), hue)
    for a, long, wide in ((math.tau * (hour + minute / 60) / 12, 0.48, 13), (math.tau * minute / 60, 0.74, 9)):
        o = u * math.cos(a) + s * math.sin(a)
        w.part = "hand"
        w.plate(c + o * r * long / 2 + n * (14 if wide == 9 else 11), n, o, (wide * r / 80, 5, r * long), B if hue != B else C)


def legs(w, c, u, f, hue, wide=26):
    s = np.cross(u, f)
    for e in (-1, 1):
        for h in range(2):
            w.part = "leg"
            w.plate(c + s * wide * e + u * (12 + 24 * h), f, u, (12, 12, 23), hue)
        w.plate(c + s * wide * e + f * 9 + u * 3, u, f, (17, 9, 34), W.BLUE)


def box(w, c, u, f, wide, deep, z0, z1, hue, part="clock", gap=None):
    s = np.cross(u, f)
    n = max(1, round((z1 - z0) / 44))
    m = max(1, round(wide / 46))
    for h in range(n):
        z = z0 + (z1 - z0) * (h + 0.5) / n
        for i in range(m):
            for e in (-1, 1):
                if e > 0 and gap and gap[0] < z < gap[1]:
                    continue
                w.part = part
                w.plate(c + s * wide * ((i + 0.5) / m - 0.5) + f * deep / 2 * e + u * z, f, u, (wide / m * 0.95, 13, (z1 - z0) / n * 0.95), hue if (i + h) % 4 else W.BLUE)
        for e in (-1, 1):
            w.part = part
            w.plate(c + s * wide / 2 * e + u * z, s, u, (deep * 0.9, 13, (z1 - z0) / n * 0.95), hue if h % 3 else W.BLUE)


def church(w, c, u, f):
    box(w, c, u, f, 128, 128, 0, 300, A, gap=(180, 300))
    dial(w, c + f * 72 + u * 238, f, u, 58, C, 9, 50)
    for h in range(4):
        w.part = "roof"
        hoop(w, c + u * (322 + 40 * h), u, f, (74, 52, 30, 11)[h], (9, 8, 6, 5)[h], 46, 13, (C, C, W.BLUE), tilt=0.5, off=h % 2)
    w.part = "door"
    w.plate(c + f * 74 + u * 40, f, u, (44, 12, 76), B)


def station(w, c, u, f):
    """it is never ten to at the station"""
    s = np.cross(u, f)
    for h in range(8):
        w.part = "clock"
        hoop(w, c + u * (22 + 40 * h), u, f, 19 if h else 34, 7, 39, 11, (B, B, W.BLUE), tilt=0, off=h % 2)
    for m in range(4):
        w.part = "clock"
        w.plate(c + u * (330 - 6 * m) + s * (22 + 28 * m), u, s, (20, 14, 27), B)
    dial(w, c + u * 262 + s * 84 + f * 12, f, u, 70, B, 4, 17)
    dial(w, c + u * 262 + s * 84 - f * 12, -f, u, 70, B, 4, 17)


def tall(w, c, u, f):
    """a very old family"""
    box(w, c, u, f, 104, 64, 26, 92, C)
    box(w, c, u, f, 66, 52, 92, 232, C, gap=(100, 230))
    box(w, c, u, f, 112, 66, 232, 340, C, gap=(232, 340))
    dial(w, c + f * 36 + u * 286, f, u, 47, A, 2, 25)
    for m in range(3):
        w.part = "hand"
        w.plate(c + f * 20 + u * (206 - 36 * m) + np.cross(u, f) * 7 * m, f, u, (7, 5, 35), W.BLUE)
    w.plate(c + f * 20 + u * 104 + np.cross(u, f) * 18, f, u, (32, 9, 32), A)
    for e in (-1, 1):
        w.part = "roof"
        w.plate(c + np.cross(u, f) * 30 * e + u * 362, W.unit(u + np.cross(u, f) * 0.6 * e), f, (62, 13, 70), C if e > 0 else B)
    legs(w, c, u, f, C, 36)


def alarm(w, c, u, f, k=1.0, hue=A, h0=7, m0=0):
    s = np.cross(u, f)
    m = c + u * 128 * k
    dial(w, m + f * 26 * k, f, u, 84 * k, hue, h0, m0)
    n = round(math.tau * 84 * k / 38)
    w.part = "clock"
    hoop(w, m, f, u, 84 * k, n, 46 * k, 14, (hue, hue, W.BLUE), tilt=0)
    for e in (-1, 1):
        for h in range(2):
            w.part = "bell"
            hoop(w, m + W.unit(u + s * 0.75 * e) * (104 + 24 * h) * k, W.unit(u + s * 0.75 * e), f, (40, 20)[h] * k, 8 - 2 * h, 26 * k, 11, (C if hue != C else B,), tilt=0.6, off=h)
        for h in range(2):
            w.part = "leg"
            w.plate(c + s * 46 * e * k + u * (12 + 22 * h) * k, f, W.unit(u - s * 0.25 * e), (12 * k, 12, 24 * k), W.BLUE)
    w.part = "bell"
    w.plate(m + u * 122 * k, s, u, (12 * k, 12, 46 * k), W.BLUE)


def cuckoo(w, c, u, f):
    s = np.cross(u, f)
    b = c + u * 100
    box(w, b, u, f, 124, 74, 0, 128, B, gap=(0, 128))
    dial(w, b + f * 42 + u * 52, f, u, 44, C, 12, 5)
    for e in (-1, 1):
        for m in range(2):
            w.part = "roof"
            w.plate(b + s * (22 + 42 * m) * e + u * (176 - 34 * m) , W.unit(u + s * 0.8 * e), f, (50, 13, 98), A if m else W.BLUE)
    w.part = "bird"                                               # it only knows how to say one thing
    for m in range(4):
        w.plate(b + f * (50 + 27 * m) + u * 118, u, f, (14, 9, 26), W.BLUE)
    orb(w, b + f * 146 + u * 128, u, f, 23, ((A,), (C, A)), "bird", 4, 20)
    w.part = "bird"
    w.plate(b + f * 178 + u * 130, u, f, (12, 9, 24), C)
    for e in (-1, 1):                                             # its weights are what it stands on
        for h in range(3):
            w.part = "leg"
            hoop(w, c + s * 36 * e + u * (18 + 34 * h), u, f, 17, 6, 32, 9, (C, W.BLUE), tilt=0.2, off=h % 2)


def sundial(w, c, u, f):
    """it wants to wait until it is brighter"""
    s = np.cross(u, f)
    for h in range(4):
        w.part = "clock"
        hoop(w, c + u * (20 + 36 * h), u, f, (44, 27, 27, 42)[h], 8, 35, 12, (W.BLUE, C), tilt=(-0.4, 0, 0, 0.4)[h] * -1, off=h % 2)
    v = W.unit(u + f * 0.45)
    p = c + u * 166
    for m, q in enumerate((28, 74)):
        n = max(6, round(math.tau * q / 40))
        for i in range(n):
            a = math.tau * i / n
            g = np.cross(v, s)
            o = g * math.cos(a) + s * math.sin(a)
            w.part = "dial"
            w.plate(p + o * q, v, o, (math.tau * q / n * 0.95, 12, 46), C if m else W.BLUE)
    for m in range(3):
        w.part = "hand"
        w.plate(p + v * (26 + 22 * m) - np.cross(v, s) * (22 - 18 * m), s, W.unit(v + np.cross(v, s) * 0.8), (40 - 12 * m, 9, 28), B)


def rest(w):
    who = (church, station, tall, alarm, cuckoo, sundial)
    for i, fn in enumerate(who):
        a = math.tau * (i + 0.5) / 6
        t = 0.60
        d = UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t)
        f = turned(d, UP * 1.0)
        fn(w, d * (R + 18), d, f)
    alarm(w, P(0, 0, 4), UP, F, 0.60, C, 10, 10)                  # the little one is crying
    for k in range(10):                                           # they have been here since about four
        a = math.tau * k / 10
        d = W.unit(UP + (F * math.cos(a) + S * math.sin(a)) * 0.30)
        w.part = "folk"
        person(w, d * (R + 18), d, turned(d, UP * (-1) ** k), (B, A, W.BLUE)[k % 3], (C, B, A)[k % 3], (0.6, 2.6) if k % 3 == 0 else (1.8, 0.6), 0.86)
    for i in range(16):                                           # and there are more of them coming
        t = 1.45 + 0.30 * (i // 2)
        c, d, f, s = at_(t, 92 * (1 if i % 2 else -1) + 40 * math.sin(2.2 * i), 0)
        b = d * (R + 18)
        g = W.unit(-f + s * 0.3 * (-1) ** i)
        if i % 4 == 2:
            tall(w, b, d, g)
        else:
            alarm(w, b, d, g, 0.72, (A, B, C)[i % 3], (3 * i) % 12, (17 * i) % 60)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return d @ UP > 0.55 or 1.3 < t < 3.8 and abs(y) < 235

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        hs(w, c + d * 2, d, f, (B, W.BLUE, A)[k % 3], (C, C, B)[k % 3], 1 + k % 2, 1.0, C if k % 3 == 2 else A)
    spread(w, 92, clear, put)
    ground(w, rise, 54, lambda d, i, h: ("floor", (((C if (i + h) % 2 else B) if d @ UP > 0.82 else (B if (h // 3) % 2 else A)) if (i + 2 * h) % 6 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 5) % 2 else A) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "clock", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "hand", "tick", "rim", "bird", "folk", "dial", "bell", "window", "door", "house", "roof", "leg", "clock", "floor", "core", "core")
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
    "whole": look(P(560, 700, 520), P(0, 0, 100), 104, UP),
    "square": look(P(-210, 40, 150), P(180, -30, 150), 112, UP),
    "church": look(P(-60, -90, 210), P(230, 130, 190), 108, UP),
    "round": look(P(90, 150, 200), P(-230, -110, 170), 110, UP),
    "over": look(P(-120, 60, 560), P(40, -10, 0), 106, F),
    "late": look(at_(1.25, 20, 230)[0], at_(1.75, 0, 80)[0], 108, at_(1.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Threeturnsandstop", "cytoplasm": ("Workbench", "layers"), "sky": "Quarterpast"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lepas", "Space", 4), ("Olm", "Mass", 4), ("VelvetWorm", "Charge", 4), ("Anteater", "Time", 4), ("Greyhound", "Mass", 4))]
HIVES = []

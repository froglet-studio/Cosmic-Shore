"""A city with a river through it that has been turned bright green for one day, because of a party.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlyuntiltomorrow"
SEED = 4452
NAME = "It Was Orange When They Put It In"
DESCRIPTION = "It began with some plumbers, who had been putting dye down the drains to find a leak. One of them came back with his overalls bright green, and the boss looked at them for a long time. So now, once a year, two small boats go up and down the river very early in the morning tipping orange powder over the back with a flour sieve, and the whole river goes green from one side to the other. It lasts until tomorrow. There are people on all of the bridges, and the ducks do not know what to think."
ORIGIN = {
    "maker": "some plumbers who were looking for a leak",
    "today": "forty pounds of orange powder and a flour sieve",
    "needs": "a party",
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


def block(w, c, d, f, wide, deep, floors, hue, trim, glass=C):
    s = np.cross(d, f)
    nx, nz = max(2, round(wide / 46)), max(2, round(deep / 46))
    for h in range(floors):
        y = 28 + 56 * h
        for v, t, half, other, n in ((f, s, wide / 2, deep / 2, nx), (-f, s, wide / 2, deep / 2, nx), (s, f, deep / 2, wide / 2, nz), (-s, f, deep / 2, wide / 2, nz)):
            for k in range(n):
                x = 2 * half * ((k + 0.5) / n - 0.5)
                w.part = "wall"
                w.plate(c + v * other + t * x + d * y, v, d, (2 * half / n * 0.93, 9, 53), hue if (h + k) % 5 else W.BLUE)
                w.part = "pane"
                w.plate(c + v * (other + 7) + t * x + d * (y + 2), v, d, (20, 5, 32), glass if (h * 3 + k) % 4 else W.BLUE)
        if h == 0:
            w.part = "wall"
    w.part = "roof_"
    y = 56 * floors + 6
    for i in range(nx):
        for k in range(nz):
            w.plate(c + s * wide * ((i + 0.5) / nx - 0.5) + f * deep * ((k + 0.5) / nz - 0.5) + d * y, d, s, (deep / nz * 0.94, 9, wide / nx * 0.94), trim if (i + k) % 3 else W.BLUE)
    w.part = "edge"
    for v, t, half, other in ((f, s, wide / 2, deep / 2), (-f, s, wide / 2, deep / 2), (s, f, deep / 2, wide / 2), (-s, f, deep / 2, wide / 2)):
        w.plate(c + v * (other - 1) + d * (y + 14), v, t, (15, 7, 2 * half * 0.93), trim)
    return y


RIVER = 0.165                                                     # half as wide as it is, as an angle


def at_(t, z, h=0.0):
    """so far along the river, so far over to one side"""
    a = z / (R + 30)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(a) + S * math.sin(a)
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 34 + h), d, f, W.unit(S - d * (S @ d))


def rise(d):
    a = abs(math.asin(max(-1, min(1, d @ S))))
    return R + 6 if a < RIVER else R + 30


def boats(w):
    for t, g in ((0.06, 1), (-0.30, -1)):
        c, d, f, s = at_(t, 14 * g, -14)
        w.part = "boat"
        for e in (-1, 1):
            for m in range(4):
                x = -42 + 28 * m
                w.plate(c + f * x + s * (19 - 5 * (m == 3)) * e + d * 8, W.unit(s * e - d * 0.3), W.unit(f - s * e * (0.45 if m == 3 else 0)), (20, 5, 27), C if m % 2 else W.BLUE)
        w.plate(c, d, f, (30, 5, 104), B)
        w.plate(c - f * 57 + d * 12, f, s, (22, 6, 36), B)
        person(w, c + d * 3 - f * 26, d, -f, W.BLUE, C, (1.2, 1.4), 0.8)
        person(w, c + d * 3 + f * 20, d, f, B, W.BLUE, (1.0, 1.0), 0.8)
        w.part = "powder"                                         # it is orange when it goes in
        for m in range(30):
            q = 2.4 * m
            r = 4.2 * math.sqrt(m)
            w.plate(c - f * (72 + 5.4 * m) + s * r * math.sin(q) + d * (20 - 0.8 * m + 5 * math.sin(m)), W.unit(d + f * math.sin(q)), W.unit(f + s * math.cos(q)), (8, 5, 9), C)


def ducks(w):
    w.part = "duck"
    for k in range(26):
        t = math.tau * ((k * 0.618) % 1)
        c, d, f, s = at_(t, 46 * math.sin(2.7 * k), -14)
        f = W.unit(f * math.cos(k) + s * math.sin(k))
        w.plate(c + d * 4, d, f, (12, 9, 20), W.BLUE if k % 2 else C)
        w.plate(c + d * 13 + f * 9, d, f, (7, 9, 8), B)
        w.plate(c + d * 12 + f * 16, d, f, (5, 3, 6), C)


def bridges(w):
    n = 0
    for k in range(9):
        t = 0.24 + math.tau * k / 9
        up_ = k == 0
        w.part = "deck"
        for e in (-1, 1):
            for m in range(3):
                z = (13 + 29 * m) * e
                c, d, f, s = at_(t, z, 0)
                if up_:                                           # this one is letting somebody through
                    c0, d0, f0, s0 = at_(t, 92 * e, 6)
                    a = W.unit(d0 * 0.86 - s0 * e * 0.5)
                    w.plate(c0 + a * (16 + 30 * (2 - m)), np.cross(a, f0), f0, (28, 9, 50), C)
                    continue
                h = 26 * (1 - (z / 100) ** 2) + 8
                w.plate(c + d * h, W.unit(d + s * z * 0.0045), s, (52, 9, 28), B if m % 2 else W.BLUE)
        if not up_:
            w.part = "rail"
            for g in (-1, 1):
                for m in range(5):
                    z = 38 * (m - 2)
                    c, d, f, s = at_(t, z, 0)
                    h = 26 * (1 - (z / 100) ** 2) + 8
                    w.plate(c + d * (h + 24) + f * 25 * g, f, s, (5, 4, 36), C)
                    stick(w, c + d * (h + 5) + f * 25 * g, c + d * (h + 22) + f * 25 * g, 4, 4, C)
            for m in range(7):
                z = 27 * (m - 3)
                c, d, f, s = at_(t, z, 0)
                n += 1
                g = 1 if n % 2 else -1
                person(w, c + d * (26 * (1 - (z / 100) ** 2) + 13) + f * 13 * g, d, W.unit(f * g), (B, W.BLUE, A)[n % 3], (C, A, W.BLUE)[n % 3], ((0.4, 0.4), (2.7, 2.7), (0.4, 2.7))[n % 3], 0.62)
        for g in (-1, 1):                                         # little towers, for the man with the lever
            w.part = "hut"
            c, d, f, s = at_(t, 118 * g, 0)
            p = c + f * 40
            for h in range(3):
                hoop(w, p + d * (16 + 30 * h), d, f, 17, 6, 29, 7, (C, W.BLUE) if h == 1 else (B,))
            hoop(w, p + d * 100, d, f, 14, 6, 20, 6, (C,), tilt=0.5)


def crowd(w):
    n = 0
    for k in range(74):
        g = 1 if k % 2 else -1
        t = math.tau * (k + 0.3 * math.sin(3 * k)) / 74
        c, d, f, s = at_(t, (100 + 9 * (k % 3)) * g, 1)
        if min(abs((t - 0.24 - math.tau * j / 9 + math.pi) % math.tau - math.pi) for j in range(9)) < 0.11:
            continue
        n += 1
        person(w, c, d, W.unit(-s * g + f * 0.4 * math.sin(n)), (B, C, W.BLUE)[n % 3], (C, W.BLUE, A)[n % 3], ((0.4, 2.7), (0.4, 0.4), (2.6, 2.6), (1.4, 0.4))[n % 4], 0.68)


def towers(w):
    n = 0
    for g in (-1, 1):
        for k in range(18):
            t = math.tau * (k + 0.25 * g) / 18
            c, d, f, s = at_(t, 205 * g, 0)
            n += 1
            fl = (3, 6, 4, 7, 5, 3, 6)[(k * 3 + (g > 0)) % 7]
            hue, trim = ((C, B), (W.BLUE, C), (B, C), (C, W.BLUE), (W.BLUE, B))[n % 5]
            y = block(w, c, d, -s * g, 122, 104, fl, hue, trim, A if hue != B else C)
            if fl > 5:
                w.part = "mast"
                for h in range(3):
                    hoop(w, c + d * (y + 14 + 22 * h), d, f, 22 - 6 * h, 6, 21, 6, (trim if h % 2 else C,))
                stick(w, c + d * (y + 72), c + d * (y + 130), 5, 5, C)
        for k in range(10):
            t = math.tau * k / 10
            c, d, f, s = at_(t, 372 * g, 0)
            home(w, d, turned(d, -S * g), (W.BLUE, C)[k % 2], B, 1.2, 1 + k % 3, C)
        for k in range(5):
            t = math.tau * k / 5
            c, d, f, s = at_(t, 540 * g, 0)
            home(w, d, turned(d, -S * g), W.BLUE, (C, B)[k % 2], 1.2, 1 + k % 2, C)


def ground_(w):
    w.part = "quay"
    for g in (-1, 1):
        m = 66
        for k in range(m):
            t = math.tau * (k + 0.5) / m
            c, d, f, s = at_(t, 85 * g, -12)
            w.plate(c, s, f, (27, 8, 44), C if k % 3 else W.BLUE)

    def paint(d, i, h):
        a = abs(math.asin(max(-1, min(1, d @ S))))
        if a < RIVER - 0.005:
            return ("river", A, False, 0)
        if a < 0.28:
            return ("bank", W.BLUE, False, 0)
        return ("land", B if a < 0.85 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    boats(w)
    ducks(w)
    bridges(w)
    crowd(w)
    towers(w)
    ground_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boats(w)
    ducks(w)
    bridges(w)
    crowd(w)
    towers(w)
    ground_(w)
    core(w)
    land.first(w, "powder", "duck", "hat", "arm", "man", "boat", "rail", "hut", "mast", "deck", "pane", "edge", "wall", "roof_", "window", "house", "roof", "quay", "river", "bank", "land", "core", "core")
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
    "whole": look(UP * 1080 + F * 560 + S * 360, UP * 420, 104, UP),
    "river": look(at_(-0.62, 0, 90)[0], at_(-0.05, 0, 40)[0], 108, at_(-0.62, 0)[1]),
    "boat": look(at_(-0.02, -52, 78)[0], at_(-0.06, 20, -5)[0] + F * 60, 104, UP),
    "bridge": look(at_(1.12, 0, 24)[0], at_(1.75, 0, 30)[0], 108, at_(1.12, 0)[1]),
    "towers": look(at_(3.0, 60, 330)[0], at_(3.6, 0, 0)[0], 104, at_(3.0, 0)[1]),
    "far": look(-F * 800 + S * 620 + UP * 700, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Comicpage", "cytoplasm": ("Goingup", "clumps"), "sky": "Gondolas"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Anhinga", "Time", 4), ("Waterscorpion", "Mass", 4), ("Pipa", "Charge", 4), ("Betta", "Space", 4), ("Mudskipper", "Charge", 4))]
HIVES = []

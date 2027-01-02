"""Night is let in through a tap, and it has to be turned off before it reaches the beds.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "darkenoughthankyou"
SEED = 4661
NAME = "That Is Quite Dark Enough, Thank You"
DESCRIPTION = "It comes out of the wall at about four in the winter. It fills the valley first and then it is up to the windows. There is a man in waders with the key. The stars come out with it and have to be fished out of the drains. Some people have a boat. In June it only drips. Somebody has pulled the plug by mistake in Finland and they had none for a month. The children say it is nice once you are in. Fly down from the light, under the top of the dark, and along the street on the bottom."
ORIGIN = {
    "maker": "whoever left it running",
    "today": "one valley, filling up",
    "needs": "a washer, half inch",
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


TOP_ = 262.0                                                      # up to the bedroom windows, and then some


def rise(d):
    t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    side = smooth(250, 370, abs(z)) * smooth(2.0, 1.7, abs(t))
    end = smooth(1.62, 1.8, abs(t)) * smooth(2.35, 2.05, abs(t)) * smooth(420, 300, abs(z))
    return R + 9 + 210 * max(side * smooth(560, 470, abs(z)), end) + 6 * math.sin(6 * (d @ X)) * math.cos(6 * (d @ Z))


def deep(t):
    """it has only just got to this end"""
    return TOP_ - 60 * smooth(0.5, 1.5, t)


def dark(w):
    n = 46
    for i in range(n):
        t = -1.6 + 3.0 * (i + 0.5) / n
        for j in range(9):
            z = 58 * (j - 4)
            y = deep(t) + 11 * math.sin(7 * t + 0.012 * z) + 8 * math.sin(0.02 * z + 3 * t)
            p, d, f, s = at_(t, z, y)
            if (i, j) in ((20, 4), (21, 4), (20, 5), (21, 5), (33, 2), (33, 3), (34, 3)):
                continue                                          # somebody has just gone in
            w.part = "dark"
            w.plate(p, W.unit(d + f * 0.12 * math.cos(7 * t)), f, (55, 8, 3.0 / n * (R + y) * 0.95), B if (i + 2 * j) % 5 else W.BLUE)
    w.part = "star"                                               # these come out with it
    for i in range(120):
        t = -1.55 + 2.9 * ((i * 0.618) % 1)
        z = 220 * math.sin(2.4 * i)
        y = 96 + (deep(t) - 130) * ((i * 0.37) % 1)
        p, d, f, s = at_(t, z, y)
        for h in range(2):
            v = W.unit(d * math.cos(0.8 + math.pi / 2 * h) + s * math.sin(0.8 + math.pi / 2 * h))
            w.plate(p + f * 5 * h, f, v, (5, 5, 21 + 6 * (i % 3)), C if i % 4 else W.BLUE)
    for i in range(3):                                            # that is a big one
        p, d, f, s = at_(-0.6 + 0.7 * i, 60 * (-1) ** i, 205)
        hoop(w, p, s, d, 15, 7, 13, 8, (C,), tilt=9)


def tap(w):
    """half inch"""
    p, d, f, s = at_(-1.98, 0, 0)
    f = turned(d, f)
    c = d * (R + 236)
    w.part = "tap"
    for h in range(5):                                            # out of the wall
        q = c + d * 190 + f * (-40 + 46 * h)
        hoop(w, q, f, d, 50, 10, 32, 44, (C, C, W.BLUE))
    for h in range(4):
        a = 0.35 + 0.4 * h
        q = c + d * (190 - 96 * (1 - math.cos(a))) + f * (190 + 90 * math.sin(a))
        g = W.unit(f * math.cos(a) - d * math.sin(a))
        hoop(w, q, g, turned(g, s), 50 - h, 10, 32, 44, (C, C, W.BLUE))
    w.part = "handle"
    for h in range(3):
        hoop(w, c + d * (252 + 26 * h) + f * 80, d, f, 21, 7, 21, 25, (W.BLUE, C))
    for i in range(4):
        a = math.pi / 2 * i + 0.4
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + d * 334 + f * 80 + o * 48, d, o, (25, 20, 74), C)
        w.plate(c + d * 334 + f * 80 + o * 96, d, o, (33, 28, 24), W.BLUE)
    w.plate(c + d * 338 + f * 80, d, f, (38, 24, 38), A)
    w.part = "pour"
    a0 = c + d * 92 + f * 284
    for h in range(8):
        for i in range(7):
            a = math.tau * i / 7 + 0.2 * h
            o = f * math.cos(a) + s * math.sin(a)
            q = a0 + f * 1.3 * h * h - d * (6 + 32 * h)
            if np.linalg.norm(q) > R + 20:
                w.plate(q + o * (34 + 3 * h), o, d, (31 + 3 * h, 8, 31), B if (i + h) % 4 else W.BLUE)
    w.part = "man"                                                # he has got the key
    person(w, d * (rise(d) + 6) + s * 96 + f * 60, d, -s, A, C, (2.7, 2.7), 1.25)
    w.plate(d * (rise(d) + 176) + s * 96 + f * 60, f, d, (11, 11, 62), W.BLUE)
    w.plate(d * (rise(d) + 210) + s * 96 + f * 60, f, s, (11, 11, 62), W.BLUE)


def street(w):
    n = 0
    for i in range(12):
        t = -1.38 + 0.24 * i
        for e in (-1, 1):
            n += 1
            p, d, f, s = at_(t, 118 * e, -4)
            hs(w, p, d, -s * e, (A, W.BLUE, C)[n % 3], (C, A, B)[n % 3], 1 + (n % 3 > 0), 0.98)
            if n % 3 == 0:
                w.part = "lamp"
                p, d, f, s = at_(t + 0.12, 58 * e, 0)
                for h in range(3):
                    w.plate(p + d * (18 + 34 * h), f, d, (8, 8, 32), W.BLUE)
                w.plate(p + d * 118, f, d, (22, 22, 25), C)
    for i in range(15):
        t = -1.3 + 0.19 * i
        p, d, f, s = at_(t, 26 * (-1) ** i, 0)
        w.part = "man"
        person(w, p - d * 3, d, f * (-1) ** (i // 2), (C, A, W.BLUE)[i % 3], (B, C, A)[i % 3], (0.5, 2.6) if i % 3 else (2.5, 2.5), 0.9 if i % 4 else 0.6)
        if i % 3 == 0:                                            # fishing them out of the drains
            w.part = "net"
            q = p + s * 34 + d * 74
            w.plate(q, s, W.unit(d + f * 0.4), (6, 6, 74), C)
            hoop(w, q + W.unit(d + f * 0.4) * 48, f, d, 14, 5, 14, 6, (W.BLUE,), tilt=9)
    for i in range(7):                                            # some people have a boat
        t = -1.25 + 0.4 * i
        p, d, f, s = at_(t, 150 * math.sin(2 * i + 1), deep(t) + 26)
        w.part = "boat"
        for e in (-1, 1):
            w.plate(p + d * 10 + s * 14 * e, W.unit(s * e - d * 0.5), f, (25, 7, 78), C)
        w.plate(p, d, f, (18, 6, 66), W.BLUE)
        person(w, p + d * 5, d, f, A, B, (1.1, 1.1), 0.75)
        w.part = "boat"


def day(w):
    """it is quite light up here"""
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -2.4 < t < 2.1 and abs(z) < 300

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 0:
            home(w, d, f, (W.BLUE, A)[k // 4 % 2], C, 0.95, 1, B)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 31), (2, 19)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -1.65 < t < 1.6 and abs(z) < 60:
            return ("road", W.BLUE if (i + h) % 4 else B, False, 0)
        if -1.65 < t < 1.6 and abs(z) < 270:
            return ("garden", (B, C)[(i + h) % 2], (i + h) % 3 == 0, 0)
        return ("land", (A, C, B, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if int(q * 16 / math.tau) * 5 % 7 == 0 and int((lat + 2) * 6) % 2 else ((B if int((lat + 2) * 5) % 3 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tap(w)
    street(w)
    dark(w)
    day(w)
    core(w)
    air.fill(w, "broom", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bed")
    land.first(w, "man", "net", "star", "boat", "handle", "tap", "pour", "dark", "lamp", "window", "door", "house", "roof", "tree", "road", "garden", "land", "core", "core")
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
    "whole": look(S * 980 + UP * 620 - F * 220, UP * 380, 104, UP),
    "bottom": look(at_(-1.25, 0, 96)[0], at_(-0.5, 0, 120)[0], 108, at_(-0.9)[1]),
    "tap": look(at_(-1.22, 30, 420)[0], at_(-1.9, 0, 340)[0], 104, at_(-1.6)[1]),
    "under": look(at_(0.95, -10, 170)[0], at_(0.2, 0, 150)[0], 106, at_(0.6)[1]),
    "boats": look(at_(-0.95, -40, 370)[0], at_(-0.1, 0, 262)[0], 106, at_(-0.5)[1]),
    "edge": look(at_(1.75, 60, 390)[0], at_(1.05, 0, 200)[0], 104, at_(1.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Drizzle", "cytoplasm": ("Midnight", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Charge", 4), ("Fregata", "Time", 4), ("Zeus", "Space", 4), ("Caligo", "Mass", 4), ("Flyingfish", "Charge", 5))]
HIVES = []

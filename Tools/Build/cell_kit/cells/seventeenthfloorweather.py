"""A lift that goes from the bottom of the sea up to the stars, and stops everywhere.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seventeenthfloorweather"
SEED = 4604
NAME = "Going Up, Mind the Whale"
DESCRIPTION = "There is a boy in a red coat who shuts the gate. The first floor is mud, with crabs. Then it is fish, and then for a moment it is all bright and you are out of the water, and somebody gets in with an umbrella. Gulls. Clouds, and that is where you change for the mountains. There is a geese floor in October only. At the top it is dark again and very quiet, and he says that this is as far as it goes. Fly up the shaft, past all of the doors."
ORIGIN = {
    "maker": "a boy in a red coat",
    "today": "one lift, and nineteen floors",
    "needs": "somebody to hold the gate",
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
    return table(d, 300, 1.1) + smooth(0.85, 0.5, d @ UP) * 14 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z))


WET, TOP_ = 262, 640                                              # where the water stops, and the lift does
W2 = 47                                                           # half of the shaft


def corner(k):
    return F * W2 * (1 if k in (0, 3) else -1) + S * W2 * (1 if k < 2 else -1)


def shaft(w):
    w.part = "shaft"
    for k in range(4):
        c = corner(k)
        for h in range(17):
            w.plate(G(0, 22 + 38 * h, 0) + c, F, UP, (11, 11, 37), C)
    for h in range(13):
        y = 14 + 51 * h
        for k in range(4):
            a, b = corner(k), corner((k + 1) % 4)
            w.plate(G(0, y, 0) + (a + b) / 2, UP, W.unit(b - a), (9, 9, 82), C if h % 3 else W.BLUE)
            if k % 2 == h % 2:
                stick(w, G(0, y + 6, 0) + a, G(0, y + 46, 0) + b, 5, 5, W.BLUE)
    w.part = "cable"
    for h in range(9):
        w.plate(G(0, 392 + 28 * h, 0), F, UP, (5, 5, 26), W.BLUE)
    w.part = "wheel"
    hoop(w, G(0, TOP_ + 36, 0), S, UP, 25, 12, 11, 8, (C, A))
    for e in (-1, 1):
        w.plate(G(0, TOP_ + 32, 20 * e), S, UP, (52, 8, 48), C)
    w.part = "cage"                                               # it has got as far as the clouds
    c = G(0, 312, 0)
    for y in (0, 78):
        w.plate(c + UP * y, UP, F, (76, 9, 76), A)
    for k in range(4):
        w.plate(c + UP * 39 + corner(k) * 0.76, F, UP, (8, 8, 68), A)
    w.part = "rider"
    person(w, c + UP * 5 - F * 14 + S * 14, UP, F, C, C, (0.4, 2.4), 0.62)
    person(w, c + UP * 5 + F * 12 - S * 14, UP, F, A, B, (0.4, 0.4), 0.58)


STOPS = ((14, 0.0), (96, 1.5), (178, 3.1), (262, 4.6), (344, 0.8), (426, 2.4), (508, 3.9), (590, 5.5))


def floors(w):
    """there is a door on each of them, and it goes out a little way"""
    for i, (y, q) in enumerate(STOPS):
        o = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, o)
        w.part = "landing"
        for j in range(4):
            for e in (-1, 1):
                w.plate(G(0, y, 0) + o * (92 + 37 * j) + t * 21 * e, UP, o, (40, 9, 35), W.BLUE if (j + (e > 0)) % 2 else (B if y < WET else C))
        for j in range(4):
            for e in (-1, 1):
                w.plate(G(0, y + 26, 0) + o * (92 + 37 * j) + t * 42 * e, UP, o, (6, 6, 34), C)
                w.plate(G(0, y + 14, 0) + o * (76 + 37 * j) + t * 42 * e, o, UP, (6, 6, 20), C)
        w.part = "door"
        for e in (-1, 1):
            w.plate(G(0, y + 42, 0) + o * 74 + t * 34 * e, o, UP, (12, 9, 74), A)
        w.plate(G(0, y + 84, 0) + o * 74, o, t, (11, 9, 82), A)
        w.part = "number"
        for j in range(1 + i % 3):
            w.plate(G(0, y + 97, 0) + o * 74 + t * (j * 17 - 8.5 * (i % 3)), o, UP, (9, 7, 13), C)
        w.part = "waiter"                                         # somebody is always waiting
        person(w, G(0, y + 5, 0) + o * 146 + t * 10, UP, -o, (C, A, B)[i % 3], (A, C, W.BLUE)[i % 3], (0.4, 2.0 if i % 2 else 0.4), 0.72)
        if y == WET:                                              # with an umbrella
            hoop(w, G(0, y + 118, 0) + o * 146, UP, o, 22, 8, 37, 5, (A, W.BLUE), tilt=1.8)


def fish(w, c, f, u, k, hue):
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    w.plate(c + f * 17 * k, s, f, (22 * k, 13 * k, 24 * k), hue)
    w.plate(c - f * 7 * k, s, f, (30 * k, 15 * k, 22 * k), W.BLUE)
    w.plate(c - f * 28 * k, s, f, (17 * k, 11 * k, 18 * k), hue)
    w.plate(c - f * 47 * k, s, u, (17 * k, 6 * k, 38 * k), hue)


def sea(w):
    w.part = "crab"                                               # the first floor is mud
    for i in range(9):
        q = 0.7 * i + 0.4
        d = W.unit(G(0, 0, 0) + (F * math.cos(q) + S * math.sin(q)) * (150 + 26 * (i % 3)))
        c = d * (rise(d) + 17)
        f = turned(d, F * math.cos(3 * i) + S * math.sin(3 * i))
        s = np.cross(d, f)
        hoop(w, c, d, f, 19, 7, 14, 12, (C, C, W.BLUE), tilt=0.7)
        for e in (-1, 1):
            w.plate(c + s * 34 * e + f * 13 + d * 8, d, W.unit(f + s * 0.6 * e), (13, 9, 24), C)
            for g in (-1, 0, 1):
                w.plate(c + s * 30 * e + f * (13 * g - 7), W.unit(d + s * e), W.unit(s * e - d * 0.5), (5, 5, 27), C)
    w.part = "fish"
    for i in range(54):
        q = 2.4 * i
        o = F * math.cos(q) + S * math.sin(q)
        g = (43758.5 * math.sin(12.99 * i)) % 1
        r = 170 + 210 * ((i * 0.618) % 1)
        fish(w, G(0, 40 + 190 * g, 0) + o * r, W.unit(np.cross(UP, o) + UP * 0.2 * math.sin(i)), UP, 0.6 + 0.5 * ((i * 0.37) % 1), (A, C, B)[i % 3])
    w.part = "whale"                                              # mind him
    c = G(-60, 176, -250)
    f, u, s = W.unit(F + S * 0.45 + UP * 0.16), UP, None
    u = W.unit(UP - f * (UP @ f))
    s = np.cross(u, f)
    for h in range(9):
        x = 104 - 28 * h
        r = (26, 41, 48, 49, 44, 35, 25, 16, 9)[h]
        m = 10 if r > 30 else 7
        for j in range(m):
            q = math.tau * (j + 0.5 * (h % 2)) / m
            o = u * math.cos(q) + s * math.sin(q)
            w.plate(c + f * x + o * r, W.unit(o + f * (0.5 if h == 0 else -0.2 if h > 4 else 0)), f, (math.tau * r / m * 0.95, 9, 27), W.BLUE if math.cos(q) < -0.35 else B)
    for e in (-1, 1):
        w.plate(c - f * 160 + s * 30 * e, u, W.unit(s * e - f * 0.5), (29, 8, 52), B)
        w.plate(c + f * 46 + s * 64 * e - u * 24, W.unit(u + s * 0.5 * e), W.unit(s * e - f * 0.7), (22, 8, 56), B)
    w.part = "wave"                                               # and then for a moment it is all bright
    for ring in range(6):
        r = 96 + 58 * ring
        m = int(math.tau * r / 60)
        for j in range(m):
            q = math.tau * (j + 0.5 * (ring % 2)) / m
            if (j * 3 + ring * 5) % 7 == 0:
                continue
            o = F * math.cos(q) + S * math.sin(q)
            if abs(math.atan2(math.sin(q - 4.6), math.cos(q - 4.6))) < 0.35 and r < 260:
                continue
            w.plate(G(0, WET - 16 + 8 * math.sin(5 * q + ring), 0) + o * r, W.unit(UP + np.cross(UP, o) * 0.25 * math.cos(5 * q + ring)), np.cross(UP, o), (50, 6, 54), A if (j + ring) % 3 else W.BLUE)


def sky(w):
    w.part = "gull"
    for i in range(24):
        q = 2.4 * i
        o = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, o)
        p = G(0, 330 + 52 * ((i * 0.37) % 1), 0) + o * (130 + 190 * ((i * 0.618) % 1))
        for e in (-1, 1):
            w.plate(p + o * 14 * e, W.unit(UP - o * e * 0.5), W.unit(o * e - t * 0.4), (11, 4, 30), W.BLUE)
        w.plate(p, UP, t, (8, 8, 26), W.BLUE if i % 2 else C)
    w.part = "cloud"                                              # that is where you change for the mountains
    for i in range(11):
        q = math.tau * i / 11 + 0.2
        o = F * math.cos(q) + S * math.sin(q)
        g = 50 + 15 * math.sin(4 * i)
        p = G(0, 436 + 17 * math.sin(3 * i), 0) + o * (238 + 40 * (i % 2))
        for h in (-1, 0, 1):
            hoop(w, p + UP * g * 0.56 * h, UP, o, g * (1 if h == 0 else 0.68), 9, g * 0.56, 8, (W.BLUE, W.BLUE, A) if h > -1 else (B, W.BLUE), tilt=0.75 * h, off=0.4 * h)
    w.part = "goose"                                              # October only
    c = G(150, 530, 130)
    f, s = W.unit(F * 0.5 - S), W.unit(F + S * 0.5)
    for k in range(-4, 5):
        p = c - f * 37 * abs(k) + s * 34 * k
        w.plate(p, UP, f, (12, 12, 30), B)
        w.plate(p + f * 27 + UP * 4, UP, f, (6, 6, 24), W.BLUE)
        for e in (-1, 1):
            w.plate(p + s * 21 * e + UP * 6, W.unit(UP - s * e * 0.5), W.unit(s * e - f * 0.3), (13, 4, 30), B)
    w.part = "star"                                               # and this is as far as it goes
    for i in range(46):
        q = 2.4 * i
        o = F * math.cos(q) + S * math.sin(q)
        p = G(0, 592 + 70 * ((43758.5 * math.sin(12.99 * i)) % 1), 0) + o * (105 + 270 * math.sqrt((i + 0.5) / 46))
        if np.linalg.norm(p) > 1130:
            continue
        n = W.unit(o + UP * 0.3)
        a = W.unit(UP - n * (UP @ n))
        for g in range(3):
            v = a * math.cos(math.pi * g / 3) + np.cross(n, a) * math.sin(math.pi * g / 3)
            if g == 0:
                w.plate(p, n, v, (8, 7, 30), C if i % 3 else W.BLUE)
            else:
                for e in (-1, 1):
                    w.plate(p + v * 12 * e, n, v, (6, 7, 12), C if i % 3 else W.BLUE)


def bottom(w):
    def clear(d, x, z):
        return d @ UP > 0.93

    def put(k, d, x, z):
        c = d * (rise(d) - 3)
        f = turned(d, UP + F * 0.3)
        s = np.cross(d, f)
        if k % 3 == 0:
            w.part = "weed"
            for h in range(7):
                e = 9 * math.sin(0.9 * h + k)
                w.plate(c + d * (18 + 31 * h) + s * e, W.unit(f + s * 0.3 * math.sin(k)), W.unit(d + s * 0.3 * math.cos(0.9 * h + k)), (19 - 1.7 * h, 6, 31), A if h % 3 else B)
        elif k % 3 == 1:
            w.part = "coral"
            for j in range(6):
                a = math.tau * j / 6 + k
                v = W.unit(d + (f * math.cos(a) + s * math.sin(a)) * 0.6)
                g = W.unit(f - v * (f @ v))
                w.plate(c + v * 36, g, v, (13, 13, 58), C)
                w.plate(c + v * 74 + d * 6, g, W.unit(v + d * 0.6), (10, 10, 27), C if j % 2 else W.BLUE)
        else:
            w.part = "rock"
            for h in range(3):
                hoop(w, c + d * (13 + 25 * h), d, f, (40, 32, 18)[h], 8, 27, 11, (B, W.BLUE, B), tilt=0.25 * h)
    spread(w, 230, clear, put)

    def paint(d, i, h):
        return ("mud", (B, W.BLUE, B, A, C)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B, A, W.BLUE, C, B, W.BLUE)[int((lat + 1.58) * 1.9) % 6], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    shaft(w)
    floors(w)
    sea(w)
    sky(w)
    bottom(w)
    core(w)
    air.fill(w, "cloud", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="fish")
    land.first(w, "rider", "cage", "cable", "wheel", "waiter", "number", "door", "landing", "shaft", "goose", "gull", "star", "crab", "fish", "whale", "cloud", "wave", "weed", "coral", "rock", "mud", "core", "core")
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
    "whole": look(F * 760 + S * 760 + UP * 860, UP * 720, 104, UP),
    "up": look(G(24, 40, 20), G(0, 600, 0), 108, F),
    "fish": look(G(250, 120, 60), G(0, 170, -60), 106, UP),
    "clouds": look(G(210, 380, -190), G(0, 420, 0), 106, UP),
    "down": look(G(130, 660, 60), G(0, 200, 0), 104, F),
    "far": look(-F * 860 + S * 420 + UP * 860, UP * 760, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Windingthemoon", "cytoplasm": ("Bubbles", "layers"), "sky": "Topfloor"}
FLORA = [
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cyanea", "Mass", 4), ("Scallop", "Charge", 4), ("Harlequin", "Space", 4), ("Remora", "Time", 4), ("Snakefly", "Space", 4))]
HIVES = []

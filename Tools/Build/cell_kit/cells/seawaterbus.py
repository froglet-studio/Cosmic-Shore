"""A bus on legs as tall as a house, going through the sea to an island at high tide, with thirty people on top holding on to their hats.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seawaterbus"
SEED = 4441
NAME = "It Is Six Minutes and You Will Get Wet"
DESCRIPTION = "When the tide is out you can walk to the island. When the tide is in there is the bus. It has got a floor and a roof and seats, and underneath it has legs, and at the bottom of the legs there are four wheels, and they are on the sand and you are not. The waves go through in the middle. A dog has come all the way out to have a look, swimming. The driver says that it never gets stuck. The driver's brother is up on the hill with a rope."
ORIGIN = {
    "maker": "a hotel on an island, and guests with good shoes",
    "today": "a bus, four very long legs and a tide",
    "needs": "a driver whose brother has a rope",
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


WET = 158.0                                                       # how deep it is, just now


def P(x, y, z=0.0):
    """x towards the island, y up from the sand"""
    q = math.hypot(x, z)
    if q < 1e-6:
        return UP * (R + 8 + y)
    v = (F * x + S * z) / q
    return (UP * math.cos(q / R) + v * math.sin(q / R)) * (R + 8 + y)


def isle(d):
    return max(0.0, 1 - math.acos(max(-1, min(1, d @ ISLE))) / 0.62)


ISLE = spot(0.0, 1.18)
HOME_ = spot(math.pi, 1.22)


def rise(d):
    a = smooth(0, 0.8, isle(d)) * 262
    b = smooth(-0.05, 0.75, 1 - math.acos(max(-1, min(1, d @ HOME_))) / 0.75) * 196
    return R + 4 + max(a, b) + 4 * math.sin(17 * (d @ F) + 9 * (d @ S))


def dry(d):
    return rise(d) > R + WET - 14


def bus(w):
    w.part = "deck"
    c = UP * (R + 268)
    for i in range(6):
        for k in range(4):
            w.plate(c + F * 46 * (i - 2.5) + S * 42 * (k - 1.5), UP, F, (40, 9, 44), C if (i + k) % 2 else W.BLUE)
    w.part = "rail"
    for g in (-1, 1):
        for k in range(7):
            x = 46 * (k - 3)
            stick(w, c + F * x + S * 84 * g, c + F * x + S * 84 * g + UP * 52, 5, 5, C)
        for h in range(2):
            w.plate(c + S * 84 * g + UP * (28 + 26 * h), S, F, (8, 5, 276), B if h == 0 else C)
        w.plate(c + F * 138 * g + UP * 54, F, S, (8, 5, 166), C)
        w.plate(c + F * 138 * g + UP * 28, F, S, (8, 5, 166), B)
    w.part = "roof_"
    for i in range(5):
        for k in range(3):
            w.plate(c + F * 50 * (i - 2) + S * 54 * (k - 1) + UP * (138 - 5 * abs(k - 1)), W.unit(UP + S * 0.12 * (k - 1)), F, (52, 7, 48), B if i % 2 else W.BLUE)
    for e in (-1, 1):
        for g in (-1, 1):
            stick(w, c + F * 118 * e + S * 78 * g, c + F * 118 * e + S * 78 * g + UP * 130, 7, 7, A)
    n = 0
    for g in (-1, 1):                                             # holding on to their hats
        for k in range(7):
            n += 1
            person(w, c + F * 34 * (k - 3) + S * 56 * g + UP * 5, UP, W.unit(S * g + F * 0.5 * math.sin(n)), (A, B, W.BLUE)[n % 3], (C, W.BLUE, B)[n % 3], ((2.9, 0.6), (0.6, 2.9), (2.9, 2.6))[n % 3], 0.84)
    for k in range(4):
        n += 1
        person(w, c + F * 52 * (k - 1.5) + S * 8 * (-1) ** k + UP * 5, UP, F * (-1) ** k, (B, A)[k % 2], C, (0.6, 2.9), 0.84)
    person(w, c + F * 116 + UP * 5, UP, F, C, W.BLUE, (1.5, 1.5), 0.9)
    w.part = "helm"
    hoop(w, c + F * 137 + UP * 78, W.unit(F * 0.8 + UP * 0.4), UP, 15, 9, 6, 5, (A,))
    w.part = "leg"
    for e in (-1, 1):
        for g in (-1, 1):
            a = c + F * 122 * e + S * 76 * g - UP * 6
            b = P(150 * e, 30, 100 * g)
            for m in range(4):
                stick(w, a + (b - a) * (m / 4 + 0.01), a + (b - a) * ((m + 1) / 4 - 0.01), 15, 15, C if m % 2 else B)
            u = W.unit(b)
            hoop(w, b, S, u, 40, 13, 28, 12, (B, B, W.BLUE))
            w.plate(b, S, u, (30, 34, 30), C)
        stick(w, P(150 * e, 40, -84), P(150 * e, 40, 84), 10, 10, C)
        stick(w, c + F * 122 * e - S * 70 - UP * 20, P(150 * e, 60, 84), 7, 7, A)
        stick(w, c + F * 122 * e + S * 70 - UP * 20, P(150 * e, 60, -84), 7, 7, A)
    for g in (-1, 1):
        stick(w, c + F * 116 + S * 76 * g - UP * 20, P(-142, 62, 98 * g), 7, 7, A)


def dog(w):
    d = spot(0.75, 0.52)
    f = turned(d, -(F + S))
    s = np.cross(d, f)
    c = d * (R + WET + 22)
    w.part = "dog"
    w.plate(c + d * 24 + f * 22, d, f, (24, 20, 30), C)
    w.plate(c + d * 20 + f * 42, d, f, (13, 11, 18), W.BLUE)
    for g in (-1, 1):
        w.plate(c + d * 30 + f * 14 + s * 15 * g, W.unit(s * g + d * 0.5), d, (11, 4, 20), B)
        w.plate(c + d * 10 - f * 2 + s * 14 * g, W.unit(d + s * g), f, (9, 6, 30), C)
    w.plate(c + d * 8 - f * 16, d, f, (24, 16, 44), C)
    stick(w, c + d * 14 - f * 40, c + d * 36 - f * 60, 7, 5, C)


def waves(w):
    """you can go underneath"""
    w.part = "wave"
    r = R + WET + 8
    rows = 21
    for i in range(rows):
        p = 0.05 + 1.50 * (i + 0.5) / rows
        n = max(4, round(math.tau * r * math.sin(p) / 47))
        for k in range(n):
            q = math.tau * (k + 0.5 * (i % 2)) / n
            v = F * math.cos(q) + S * math.sin(q)
            d = UP * math.cos(p) + v * math.sin(p)
            x, z = p * R * math.cos(q), p * R * math.sin(q)
            if dry(d) or (abs(abs(x) - 142) < 44 and abs(abs(z) - 92) < 36):
                continue
            h = 13 * math.sin(0.019 * x + 0.008 * z) + 6 * math.sin(0.033 * z)
            sl = 13 * 0.019 * math.cos(0.019 * x + 0.008 * z)
            f = turned(d, F)
            w.plate(d * (r + h), W.unit(d - f * sl), turned(d, v + 0.001 * F), (math.tau * r * math.sin(p) / n * 0.93, 7, 1.50 / rows * r * 0.93), A if h < 9 else W.BLUE)


def under(w):
    n = 0
    for k in range(70):                                           # down here it is quite calm
        q, p = 2.4 * k, 0.16 + 1.15 * ((k * 0.618) % 1)
        d = spot(q, p)
        if rise(d) > R + 60:
            continue
        f = turned(d, S * math.cos(k // 9) + F * math.sin(k // 9))
        n += 1
        if k % 4:
            w.part = "fish"
            c = d * (R + 46 + 70 * ((k * 0.414) % 1))
            hue = (C, B)[k // 9 % 2]
            w.plate(c, np.cross(d, f), f, (17, 8, 30), hue)
            w.plate(c - f * 22, np.cross(d, f), d, (10, 5, 20), hue)
        else:
            w.part = "weed"
            for m in range(5):
                c = d * (R + 16 + 21 * m) + f * 9 * math.sin(1.1 * m + k)
                w.plate(c, W.unit(f + np.cross(d, f) * math.cos(m)), W.unit(d + f * 0.4 * math.cos(1.1 * m + k)), (13, 4, 24), B)


def ashore(w):
    d = ISLE
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    for m in range(3):                                            # the hotel. it is why there is a bus
        e = W.unit(d + s * 0.19 * (m - 1))
        home(w, e, turned(e, UP), W.BLUE, (C, B, C)[m], 1.35, (3, 5, 3)[m], A)
    e = W.unit(d + f * 0.24 + s * 0.12)
    c = e * (rise(e) + 4)
    ff = turned(e, UP)
    person(w, c, e, ff, C, W.BLUE, (2.7, 1.2), 1.1)               # the driver's brother
    w.part = "rope"
    for m in range(3):
        hoop(w, c + np.cross(e, ff) * 46 + e * (8 + 11 * m), e, ff, 20, 9, 9, 7, (B, C))
    for g, base in ((1, ISLE), (-1, HOME_)):
        for k in range(17):
            q = 2.4 * k
            e = W.unit(base + (turned(base, UP) * (0.30 + 0.03 * (k % 4)) + np.cross(base, turned(base, UP)) * 0.075 * (k - 8)))
            if not dry(e):
                continue
            person(w, e * (rise(e) + 3), e, turned(e, UP), (B, A, C)[k % 3], (W.BLUE, C, A)[k % 3], ((2.7, 0.5), (0.4, 0.4), (0.4, 2.8))[k % 3], 0.8)

    def clear(d, x, z):
        return not dry(d) or d @ ISLE > 0.92

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B)[k % 2], C, 1.15, 1 + k % 2, A)
    spread(w, 128, clear, put)

    def paint(d, i, h):
        if dry(d):
            return ("land", B if d @ F > 0 else C, (i + h) % 3 == 0, 0)
        return ("sand", (C if d @ UP > 0.25 else B) if (i + h) % 4 else W.BLUE, (i * 3 + h) % 5 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    dog(w)
    bus(w)
    waves(w)
    under(w)
    ashore(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dog(w)
    bus(w)
    waves(w)
    under(w)
    ashore(w)
    core(w)
    air.fill(w, "shell", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "dog", "helm", "hat", "arm", "man", "rail", "rope", "fish", "weed", "leg", "deck", "roof_", "wave", "window", "house", "roof", "sand", "land", "core", "core")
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
    "whole": look(-S * 660 + F * 160 + UP * 1080, UP * 560 + F * 60, 104, UP),
    "bus": look(P(-330, 330, -300), P(0, 250, 0), 104, UP),
    "under": look(P(-300, 98, 20), P(60, 110, 0), 104, UP),
    "deck": look(P(-210, 350, 70), P(300, 230, -20), 104, UP),
    "dog": look(P(330, 260, 330), P(120, 190, 90), 104, UP),
    "far": look(S * 860 - F * 460 + UP * 660, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Motorworks", "cytoplasm": ("Tideline", "streams"), "sky": "Walkinghouses"}
FLORA = [
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Space", 2), ("Mola", "Time", 2), ("Lybia", "Charge", 4), ("FanWorm", "Mass", 4), ("Cucumaria", "Space", 4))]
HIVES = []

"""A great fountain at five in the morning, with the water turned off, and a man with a broom sweeping up all of the wishes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "somebodywishedforapony"
SEED = 4531
NAME = "Somebody Has Wished for a Pony Again"
DESCRIPTION = "A palace front with a great fountain built on to it, sea horses, shells and a stone man with a beard, at five in the morning with the water turned off. The floor of the pool is covered in coins, and two people with brooms are sweeping the wishes into heaps as high as they are."
ORIGIN = {
    "maker": "a very old idea about turning your back",
    "today": "one coin each, over the left shoulder",
    "needs": "a broom, before anybody wakes up",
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
    return table(d, 470, 1.0)


XX = -330.0


def front(w):
    """a palace, and somebody has built a sea on to it"""
    w.part = "column"
    for z in (-230, -138, -58, 58, 138, 230):
        for h in range(5):
            hoop(w, G(XX + 22, 110 + 52 * h, z), UP, F, 17, 7, 50, 9, (C,))
        w.plate(G(XX + 22, 376, z), UP, F, (54, 13, 54), C)
    w.part = "front"
    for i in range(7):
        z = -276 + 92 * i
        for h in range(4):
            if i == 3 and h < 3:
                continue
            w.plate(G(XX - 8, 96 + 86 * h, z), F, S, (83, 12, 89), B if h % 2 == 0 else W.BLUE)
            if i != 3 and h in (1, 2) and i % 1 == 0:
                w.plate(G(XX + 3, 96 + 86 * h, z), F, UP, (34, 8, 56), A)
    w.part = "niche"
    for i in range(7):                                            # his own private shell
        a = math.pi * (i + 0.5) / 7
        for h in range(5):
            w.plate(G(XX - 44 * math.sin(a) - 6, 92 + 46 * h, 46 * math.cos(a)), W.unit(F * math.sin(a) - S * math.cos(a)), UP, (21, 9, 44), W.BLUE if h % 4 else C)
        for m in range(3):
            v = W.unit(-S * math.cos(a) + UP * math.sin(a))
            w.plate(G(XX + 2 - 12 * m, 318, 0) - S * 0 + v * (18 + 17 * m), W.unit(F + v * 0.2), v, (15 + 2 * m, 7, 18), C)
    w.part = "cornice"
    for i in range(8):
        z = -287 + 82 * i
        w.plate(G(XX + 14, 398, z), UP, S, (74, 16, 80), W.BLUE)
        w.plate(G(XX + 2, 432, z), F, S, (48, 13, 74), C)
        if i % 2:
            person(w, G(XX + 4, 458, z), UP, F, W.BLUE, W.BLUE, (0.5, 1.8), 0.6)


def god(w):
    w.part = "god"                                                # he has seen a lot of coins
    c = G(XX + 26, 74, 0)
    k = 1.75
    s = np.cross(UP, F)
    for e in (-1, 1):
        w.plate(c + (UP * 26 + s * 10 * e + F * 7 * e) * k, F, UP, (16 * k, 17 * k, 50 * k), W.BLUE)
    w.plate(c + UP * 64 * k, F, UP, (36 * k, 22 * k, 24 * k), A)
    w.plate(c + UP * 90 * k, F, UP, (42 * k, 24 * k, 27 * k), W.BLUE)
    w.plate(c + UP * 117 * k, F, UP, (19 * k, 20 * k, 23 * k), W.BLUE)
    w.plate(c + (UP * 106 + F * 14) * k, F, UP, (18 * k, 9 * k, 20 * k), C)
    for e, a in ((-1, 1.9), (1, 0.7)):
        v = W.unit(s * e * math.sin(a) - UP * math.cos(a) + F * 0.5)
        w.plate(c + (UP * 98 + s * 26 * e) * k + v * 26 * k, W.unit(np.cross(v, F)), v, (12 * k, 12 * k, 50 * k), W.BLUE)
    w.part = "rock"                                               # rocks, that took four men thirty years
    for lay in range(4):
        n = 5 + 2 * lay
        for i in range(n):
            a = -1.4 + 2.8 * (i + 0.5) / n
            r = 74 + 36 * lay
            v = W.unit(F * math.cos(a) + S * 1.35 * math.sin(a))
            w.plate(G(XX + 26, 62 - 15 * lay + 7 * (i % 2), 0) + F * r * math.cos(a) + S * r * 1.35 * math.sin(a), W.unit(UP + v * 0.4 + S * 0.25 * math.sin(5 * i + lay)), np.cross(UP, v), (29, 22, 37), W.BLUE if (i + lay) % 3 else B)


def horses(w):
    for g in (-1, 1):                                             # one of them is quiet and one of them is not
        c = G(XX + 236, 34, 128 * g)
        f = W.unit(F * 0.8 + S * 0.6 * g)
        s = np.cross(UP, f)
        up = 0.75 if g > 0 else 0.35
        w.part = "horse"
        v = W.unit(f + UP * up)
        for i in range(3):
            w.plate(c + v * 30 * (i - 1) + UP * 14, np.cross(s, v), v, (38 - 3 * abs(i - 1), 40, 32), A)
        n = W.unit(f * 0.5 + UP)
        b = c + v * 42 + UP * 20
        for i in range(3):
            w.plate(b + n * (18 + 24 * i), s, n, (28 - 4 * i, 21, 25), A)
        h = b + n * 84
        w.plate(h + f * 20 - UP * 6, s, W.unit(f - UP * 0.45), (21, 18, 48), A)
        w.plate(h + n * 14 - f * 6, s, n, (9, 15, 18), W.BLUE)
        for i in range(4):
            w.plate(b + n * (14 + 21 * i) - f * 19, s, W.unit(n - f * 0.5), (20, 6, 21), W.BLUE)
        for e in (-1, 1):
            q = c + v * 40 + s * 14 * e
            t = W.unit(f + UP * (0.5 if e > 0 else -0.5))
            w.plate(q + t * 30, s, t, (13, 12, 42), A)
            w.plate(q + t * 52 - UP * 18, s, UP, (11, 11, 32), W.BLUE)
            o = W.unit(-f * 0.6 + UP * 0.6 + s * e)
            for i in range(3):                                    # and wings, why not
                w.plate(c + s * 18 * e + UP * 30 + o * (24 + 20 * i) + UP * 8 * i, W.unit(np.cross(o, f)), o, (30 - 5 * i, 6, 34), C)
        for i in range(6):                                        # the other half is a fish
            t = 0.5 * i
            w.plate(c - f * (52 + 26 * i) + UP * (8 + 26 * math.sin(t)), s, W.unit(-f + UP * math.cos(t)), (30 - 4 * i, 28 - 4 * i, 28), B if i % 2 else A)
        w.plate(c - f * 206 + UP * 30, s, UP, (18, 8, 54), C)


def pool(w):
    w.part = "coin"
    for i in range(300):                                          # every one of these is a secret
        a = 2.39996 * i
        r = 150 + 225 * ((i * 0.7548) % 1) ** 0.8
        p = G(XX + 60 + r * abs(math.cos(a)) * 1.25, 9, r * 0.92 * math.sin(a))
        w.plate(p, W.unit(UP + F * 0.2 * math.sin(i)), W.unit(F + S * math.sin(3 * i)), (13, 5, 13), C)
    for k, (x, z, n) in enumerate(((150, -60, 5), (60, 170, 4), (190, 100, 6))):
        for j in range(n):
            hoop(w, G(x, 12 + 15 * j, z), UP, F, 9 + 11 * (n - 1 - j), 5 + 2 * (n - 1 - j), 13, 14, (C, C, C, W.BLUE), tilt=0.6, off=0.4 * j)
        w.plate(G(x, 18 + 15 * n, z), UP, F, (14, 8, 14), C)
    w.part = "rim"
    for lay in range(2):
        for i in range(24):
            a = -1.5 + 3.0 * (i + 0.5) / 24
            v = W.unit(F * math.cos(a) * 0.9 + S * math.sin(a))
            w.plate(G(XX + 80 + (352 + 30 * lay) * math.cos(a), 26 - 14 * lay, (330 + 30 * lay) * math.sin(a)), UP, np.cross(UP, v), (28, 22 - 8 * lay, 43), W.BLUE if lay else C)
    for x, z, v in ((108, -96, W.unit(F * 0.8 + S * 0.7)), (20, 128, W.unit(F * 0.7 + S * 0.8))):
        person(w, G(x, 4, z), W.unit(UP + v * 0.15), v, B, A, (1.2, 0.8), 1.25)
        w.part = "broom"
        t = W.unit(v * 0.9 - UP)
        w.plate(G(x, 66, z) + v * 34 - UP * 4, np.cross(t, UP), t, (6, 6, 104), W.BLUE)
        w.plate(G(x, 14, z) + v * 78, W.unit(v + UP * 0.6), np.cross(UP, v), (26, 13, 46), B)
    person(w, G(296, 4, -40), UP, -F, A, B, (0.6, 0.6), 1.1)      # she counts them
    w.part = "broom"
    for i in range(4):
        hoop(w, G(262, 16 + 20 * 0, -130 + 44 * i), UP, F, 16, 8, 30, 6, (B,), tilt=-0.2)
        w.plate(G(262, 29, -130 + 44 * i), UP, F, (22, 7, 22), C)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.36

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (C, B, W.BLUE)[k % 3], (B, C, C)[k % 3], 1.45, 1 + k % 3, A)
    spread(w, 100, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("floor", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("streets", (B if d @ F > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.5 and abs(math.sin(q)) > 0.3 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    god(w)
    horses(w)
    pool(w)
    front(w)
    city(w)
    core(w)
    air.fill(w, "wheel", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="button")
    land.first(w, "broom", "hat", "arm", "man", "god", "horse", "coin", "rim", "rock", "niche", "column", "cornice", "front", "window", "house", "roof", "wall", "floor", "streets", "core", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 1130, UP * 690, 104, UP),
    "front": look(G(250, 210, 40), G(-330, 200, 0), 106, UP),
    "horse": look(G(60, 130, 40), G(-90, 90, 130), 104, UP),
    "sweep": look(G(230, 150, -170), G(130, 40, -40), 104, UP),
    "out": look(G(-220, 270, 10), G(200, 20, -10), 108, UP),
    "far": look(F * 820 - S * 460 + UP * 960, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Geniescloud", "cytoplasm": ("Pockets", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amphiprion", "Charge", 4), ("MantisShrimp", "Space", 4), ("WhaleShark", "Mass", 2), ("CombJelly", "Time", 4), ("Cowfish", "Time", 4))]
HIVES = []

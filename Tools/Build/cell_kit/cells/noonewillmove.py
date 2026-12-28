"""A traffic jam that has gone on so long that it has become a town.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "noonewillmove"
SEED = 4634
NAME = "It Moved a Bit in the Spring"
DESCRIPTION = "Nobody remembers where it was going. There are gardens on the roofs of the buses and a school in a lorry. A woman was born in the green car and lives in the blue one, two in front. There is a washing line between every pair of lamps. Someone at the back still sounds the horn at eight, and that is how they know to get up. At the very front there is a man looking for his keys. Fly over the roofs from the back to the front, and you can see that the road is empty."
ORIGIN = {
    "maker": "a man who has put his keys down somewhere",
    "today": "a road, and everybody on it",
    "needs": "somebody to look in his other coat",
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


T0, T1 = -2.5, 0.92                                             # the back of it, and the front


def rise(d):
    z = math.asin(max(-1.0, min(1.0, d @ S)))
    return R + 9 + 34 * smooth(0.42, 0.95, abs(z)) * (0.6 + 0.4 * math.sin(5 * math.atan2(d @ F, d @ UP)))


LANE = (-88, 0, 88)


def slab(w, c, d, f, s, x, y, z, a, b, l, hue, n=None, v=None):
    w.plate(c + f * x + d * y + s * z, d if n is None else n, f if v is None else v, (a, b, l), hue)


def wheels(w, c, d, f, s, xs, half, r):
    w.part = "wheel"
    for x in xs:
        for e in (-1, 1):
            hoop(w, c + f * x + s * half * e + d * r, s, f, r * 0.72, 6, 9, r * 0.6, (B, W.BLUE))


def bus(w, c, d, f, s, hue, decks, k):
    """they live upstairs, mostly"""
    wheels(w, c, d, f, s, (-48, 48), 29, 15)
    for x in (-54, -18, 18, 54):
        for e in (-1, 1):
            for h in range(decks):
                w.part = "bus"
                slab(w, c, d, f, s, x, 24 + 43 * h, 30 * e, 21, 7, 34, hue, s * e)
                if (k + h + int(x)) % 3:
                    w.part = "pane"
                    slab(w, c, d, f, s, x, 45 + 43 * h, 30 * e, 19, 6, 27, W.BLUE, s * e)
        w.part = "bus"
        slab(w, c, d, f, s, x, 58 + 43 * (decks - 1), 0, 58, 7, 34, hue)
    for x in (-74, 74):
        for h in range(decks):
            w.part = "bus"
            slab(w, c, d, f, s, x, 25 + 43 * h, 0, 54, 7, 24, hue if h else C if hue != C else B, f, d)
    top = c + d * (62 + 43 * (decks - 1))
    w.part = "bean"                                               # beans, and one sunflower
    for i in range(6):
        p = top + f * (24 * i - 60) + s * (16 if i % 2 else -14)
        for h in range(2):
            w.plate(p + d * (10 + 18 * h), f, d, (5, 5, 17), A)
        hoop(w, p + d * 42, W.unit(d + f * 0.6), s, 7 if (i + k) % 5 else 12, 6, 10, 5, (C, C, W.BLUE) if (i + k) % 5 == 0 else (A,))
    w.part = "liver"
    person(w, top + s * 3 + f * 4, d, W.unit(f + s * math.sin(k)), (C, W.BLUE, B)[k % 3], (B, A, C)[k % 3], (0.4, 2.2) if k % 2 else (1.6, 1.6), 0.55)


def lorry(w, c, d, f, s, hue, k):
    """there is a school in one of these"""
    wheels(w, c, d, f, s, (-52, -20, 58), 29, 15)
    w.part = "bus"
    for x in (-58, -24, 10):
        for h in range(2):
            slab(w, c, d, f, s, x, 40 + 34 * h, 30, 32, 7, 32, hue, s)
        slab(w, c, d, f, s, x, 25, 0, 56, 7, 32, W.BLUE)
        slab(w, c, d, f, s, x, 94, 0, 60, 7, 32, W.BLUE if k % 2 else hue)
    slab(w, c, d, f, s, 58, 38, 0, 56, 34, 32, C if hue != C else B)
    w.part = "pane"
    slab(w, c, d, f, s, 60, 66, 0, 46, 24, 20, W.BLUE)
    w.part = "liver"                                              # you can see in at the side
    for i in range(3):
        person(w, c + f * (24 * i - 54) - s * 8 + d * 30, d, f, (A, C, B)[i], (C, B, A)[i], (2.7, 0.4) if i == k % 3 else (0.4, 0.4), 0.42)
    person(w, c + f * 14 - s * 6 + d * 30, d, -f, W.BLUE, B, (1.5, 0.4), 0.52)


def car(w, c, d, f, s, hue, k):
    wheels(w, c, d, f, s, (-27, 27), 24, 12)
    w.part = "bus"
    for x in (-34, 0, 34):
        slab(w, c, d, f, s, x, 27, 0, 46, 19, 32, hue)
    w.part = "pane"
    for x in (-19, 19):
        slab(w, c, d, f, s, x, 49, 0, 40, 6, 25, W.BLUE, W.unit(d + f * (0.8 if x > 0 else -0.8)), W.unit(f - d * (0.8 if x > 0 else -0.8)))
    w.part = "bus"
    slab(w, c, d, f, s, 0, 60, 0, 42, 8, 24, hue)
    if k % 3 == 0:                                                # with a chimney
        w.part = "stack"
        for h in range(2):
            hoop(w, c + d * (74 + 21 * h), d, f, 8, 5, 20, 6, (C, W.BLUE))
    elif k % 3 == 1:
        w.part = "liver"
        person(w, c + d * 65, d, W.unit(f + s * 0.6), (B, C)[k % 2], A, (0.5, 0.5), 0.5)
    else:                                                         # or a pair of them, with a cot
        w.part = "liver"
        person(w, c + s * 40 + f * 6, d, W.unit(-s + f * 0.4), (C, A)[k % 2], B, (1.5, 1.5), 0.62)


def jam(w):
    n = 0
    for L, z in enumerate(LANE):
        t = T1 - 0.16 - 0.05 * L
        while t > T0:
            n += 1
            kind = (n * 5 + L) % 4
            hue = (A, C, B, C, A, B)[(n * 7 + L) % 6]
            p, d, f, s = at_(t, z + 5 * math.sin(3 * n), 0)
            c = d * (rise(d) + 7)
            if kind == 0:
                bus(w, c, d, f, s, hue, 1 + n % 2, n)
                t -= 0.35
            elif kind == 1:
                lorry(w, c, d, f, s, hue, n)
                t -= 0.36
            else:
                car(w, c, d, f, s, hue, n)
                t -= 0.245


def line(w):
    """one of these between every pair of lamps"""
    for i in range(12):
        t = T0 + 0.05 + 0.31 * i
        w.part = "lamp"
        ends = []
        for e in (-1, 1):
            p, d, f, s = at_(t, 146 * e, 0)
            c = d * rise(d)
            for h in range(5):
                w.plate(c + d * (22 + 42 * h), f, d, (9, 9, 40), W.BLUE if h % 2 else C)
            w.plate(c + d * 222 - s * e * 13, d, s, (13, 9, 34), C)
            ends.append(c + d * 205 - s * e * 6)
        d, f = at_(t)[1:3]
        a, b = ends
        for j in range(9):
            q = a + (b - a) * (j + 0.5) / 9 - d * (4 * 26 * (j + 0.5) / 9 * (1 - (j + 0.5) / 9) - 22)
            w.part = "string"
            w.plate(q, d, b - a, (4, 4, 29), W.BLUE)
            if j in (1, 2, 4, 6, 7):
                w.part = "shirt"
                w.plate(q - d * 17, f, d, (19, 5, 26 if (i + j) % 2 else 16), (A, C, B)[(i + j) % 3])


def front(w):
    p, d, f, s = at_(T1 + 0.03, -20, 0)                           # they were here a minute ago
    c = d * (rise(d) + 6)
    w.part = "keys"
    person(w, c, d, W.unit(-f + s * 0.3), C, B, (0.9, 0.6), 1.25)
    for i in range(7):                                            # everything out of his pockets
        q = c + f * (34 + 13 * (i % 3)) + s * (18 * i - 54)
        w.plate(q + d * 5, d, W.unit(f + s * math.sin(2 * i)), (13, 7, 17), (A, W.BLUE, C, B)[i % 4])
    for i in range(3):
        p, d, f, s = at_(T1 + 0.05, 70 * (-1) ** i * (1 + 0.2 * i), 0)
        person(w, d * (rise(d) + 5), d, W.unit(-f - s * (-1) ** i), (B, A, W.BLUE)[i], (C, B, A)[i], (2.9, 0.4), 0.9)
    w.part = "sign"                                               # not far now
    for i, t in enumerate((1.45, 2.2, 3.0)):
        p, d, f, s = at_(t, 160 * (-1) ** i, 0)
        c = d * rise(d)
        for h in range(4):
            w.plate(c + d * (22 + 42 * h), f, d, (13, 13, 40), W.BLUE)
        for a in range(3):
            w.plate(c + d * 196 + s * (36 * a - 36), f, s, (46, 9, 34), A)
        for e in (-1, 1):
            w.plate(c + d * (196 + 9 * e) - f * 10, f, W.unit(s + d * 0.6 * -e), (8, 7, 40), W.BLUE)


def fields(w):
    def clear(d, x, z):
        return abs(z) < 178

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 5 == 0:
            home(w, d, f, (W.BLUE, B)[k % 2], C, 0.95, 1, C)
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 22), (1, 27), (2, 16)):
            hoop(w, c + d * (36 + 22 * h), d, f, r, 7, 24, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 105, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 140:
            if abs(abs(z) - 44) < 15:
                return ("road", W.BLUE if i % 2 else B, False, 0)
            return ("road", B, False, 0)
        return ("land", (A, W.BLUE, A, C)[(i // 3 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat > 0.45 else ((A, 0) if lat < -0.45 else (W.BLUE if int(q * 6) % 2 else B, 0)))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    front(w)
    jam(w)
    line(w)
    fields(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="teapot")
    land.first(w, "keys", "liver", "bean", "stack", "wheel", "pane", "shirt", "string", "sign", "lamp", "bus", "tree", "window", "door", "house", "roof", "road", "land", "core", "core")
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
    "whole": look(-F * 620 + S * 760 + UP * 640, UP * 300 - F * 160, 104, UP),
    "roofs": look(at_(-1.1, 40, 190)[0], at_(-0.2, 0, 100)[0], 104, at_(-0.65)[1]),
    "between": look(at_(-0.7, 44, 95)[0], at_(0.1, 44, 60)[0], 106, at_(-0.3)[1]),
    "front": look(at_(1.25, 30, 110)[0], at_(0.8, -10, 60)[0], 104, at_(1.0)[1]),
    "line": look(at_(0.2, -60, 235)[0], at_(-0.7, 10, 170)[0], 106, at_(-0.25)[1]),
    "empty": look(at_(1.0, 60, 130)[0], at_(2.0, 0, 40)[0], 106, at_(1.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Telegraph", "cytoplasm": ("Bee", "clumps"), "sky": "Drifters"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Charge", 4), ("Musca", "Mass", 4), ("Quetzal", "Space", 4), ("Caprella", "Time", 4), ("Badger", "Charge", 4))]
HIVES = []

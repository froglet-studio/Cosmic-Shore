"""A railway in a garden with an engine no bigger than a dog, and grown men sitting astride the carriages.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindyourkneesplease"
SEED = 4489
NAME = "Mind Your Knees in the Tunnel, Please"
DESCRIPTION = "It took him eleven years, and it goes round the vegetables. The engine is the size of a dog and it burns real coal, which he puts in with a teaspoon. Everybody sits on top with their feet out at the sides and their knees up round their ears, and nobody is allowed to laugh, because it is a railway. It stops at the shed. It has a signal, a bridge over the marrows and a tunnel through the compost that you have to lie down for. There is a timetable. His wife has the red flag and the only whistle, and has used it twice."
ORIGIN = {
    "maker": "eleven years of evenings",
    "today": "a teaspoon, some coal and the space round the vegetables",
    "needs": "his wife, who has the red flag",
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


def rise(d):
    return table(d, 470, 1.0)


def way(t):
    """round the vegetables. where, and how high the line is"""
    a = math.tau * t
    r = 318 + 34 * math.cos(3 * a + 0.5)
    return r * math.cos(a), r * math.sin(a), 6 + 66 * smooth(0.35, 0.95, math.sin(a - 0.9))


def on(t):
    x, z, y = way(t)
    x2, z2, y2 = way(t + 0.002)
    p = G(x, y, z)
    f = W.unit(G(x2, y2, z2) - p)
    s = W.unit(np.cross(UP, f))
    return p, W.unit(np.cross(f, s)), f, s


def line(w):
    M = 92
    for m in range(M):
        p, u, f, s = on((m + 0.5) / M)
        L = float(np.linalg.norm(on((m + 1) / M)[0] - on(m / M)[0]))
        w.part = "sleeper"
        w.plate(p + u * 1, u, s, (11, 6, 48), C if m % 2 else W.BLUE)
        w.part = "rail"
        for g in (-1, 1):
            w.plate(p + u * 7 + s * 13 * g, u, f, (5, 6, L * 0.95), B)
        h = (p @ UP) - BASE
        if h > 24 and m % 3 == 0:                                 # the bridge over the marrows
            w.part = "trestle"
            for g in (-1, 1):
                a = p - u * 5 + s * 15 * g
                stick(w, a, a + s * 9 * g - UP * (h - 6), 7, 7, C)
            stick(w, p - UP * h * 0.55 - s * 17, p - UP * h * 0.55 + s * 17, 5, 5, C)


def train(w):
    t0 = 0.135
    p, u, f, s = on(t0)
    k = 1.0

    def q(x, y, z=0.0):
        return p + f * x + u * y + s * z
    w.part = "engine"
    for m in range(4):
        hoop(w, q(34 - 17 * m, 37), f, u, 15, 10, 16, 6, (A, A, B) if m == 0 else (A,))
    w.plate(q(-34, 44), f, u, (34, 6, 36), A)
    for g in (-1, 1):
        w.plate(q(-46, 38, 17 * g), s, f, (24, 5, 24), A)
    w.plate(q(4, 17), u, f, (30, 7, 96), B)
    w.part = "funnel"
    hoop(w, q(30, 60), u, f, 6, 7, 17, 4, (C,))
    hoop(w, q(30, 72), u, f, 9, 7, 8, 4, (C,), tilt=-0.3)
    hoop(w, q(8, 57), u, f, 7, 7, 10, 4, (C,), tilt=0.4)
    w.part = "steam"
    for m in range(6):
        r = 11 + 6 * m
        hoop(w, q(30 - 34 * m, 96 + 21 * m) + s * 6 * math.sin(m), u, f, r, max(6, int(r / 4)), r * 1.1, 6, (W.BLUE,), tilt=0.3)
    w.part = "truck"
    for g in (-1, 1):
        for m in range(4):
            hoop(w, q(34 - 22 * m, 15, 19 * g), s, u, 9, 8, 5, 5, (C,))
    person(w, q(-62, 0) + u * 16, W.unit(u + f * 0.10), f, B, C, (1.2, 1.4), 1.0)       # with a teaspoon
    w.part = "spoon"
    stick(w, q(-34, 92, 12), q(-10, 74, 10), 3, 3, W.BLUE)
    w.plate(q(-7, 73, 10), u, f, (8, 4, 10), C)
    n = 0
    for i in range(11):                                           # everybody, with their knees up round their ears
        t = t0 - 0.046 - 0.0335 * i
        p, u, f, s = on(t)
        n += 1
        hue = (B, C, A)[i % 3]
        w.part = "truck"
        w.plate(p + u * 27, u, f, (26, 10, 60), hue)
        for e in (-1, 1):
            for g in (-1, 1):
                w.plate(p + f * 20 * e + s * 14 * g + u * 14, s, f, (13, 6, 13), W.BLUE)
        o = p + u * 32
        w.part = "sitter"
        shirt = (C, W.BLUE, B, A)[i % 4]
        for m in range(3):
            w.plate(o + u * (12 + 15 * m), f, u, (30 + 2 * m, 19, 14), shirt)
        for g in (-1, 1):
            knee = o + s * 27 * g + f * 14 + u * 46
            stick(w, o + s * 12 * g + u * 7, knee, 13, 12, W.BLUE)
            stick(w, knee + u * -1 + s * 5 * g, o + s * 32 * g + f * 6 - u * 14, 10, 10, W.BLUE)
            w.plate(o + s * 33 * g + f * 13 - u * 18, u, f, (10, 6, 25), C)
            up = (i + (g > 0)) % 5 == 2
            stick(w, o + s * 20 * g + u * 46, o + s * (34 if up else 22) * g + u * (92 if up else 20) + f * (4 if up else 24), 9, 9, shirt)
        w.part = "face"
        w.plate(o + u * 66, f, u, (19, 18, 21), W.BLUE)
        w.part = "hat"
        w.plate(o + u * 79, u, f, (27, 4, 27), hue if hue != shirt else B)
        w.plate(o + u * 85, u, f, (17, 8, 17), hue if hue != shirt else B)


def tunnel(w):
    """through the compost"""
    for m in range(9):
        p, u, f, s = on(0.735 + 0.0125 * m)
        w.part = "tunnel"
        for i in range(9):
            a = math.pi * (i + 0.5) / 9
            v = s * math.cos(a) + u * math.sin(a)
            for lay in range(2):
                r = 82 + 24 * lay
                w.plate(p + v * r, v, W.unit(-s * math.sin(a) + u * math.cos(a)), (25, 13, math.pi * r / 9 * 0.94), (B if lay == 0 else (A if (m + i) % 3 else B)))


def garden_(w):
    w.part = "bed"
    for i in range(5):
        z = 74 * (i - 2)
        L = 5 if abs(i - 2) < 2 else 4
        for j in range(L):
            x = 58 * (j - (L - 1) / 2)
            w.plate(G(x, 3, z), UP, F, (46, 11, 55), C)
            w.part = "veg"
            c = G(x, 8, z)
            if i == 0:                                            # cabbages
                for h in range(3):
                    hoop(w, c + UP * (8 + 9 * h), UP, F, (22, 17, 9)[h], (8, 7, 5)[h], 15, 5, (A, A, W.BLUE), tilt=(-0.6, 0.1, 0.6)[h])
            elif i == 1:                                          # beans, up their sticks
                for g in (-1, 1):
                    stick(w, c + S * 17 * g, c + UP * 118 - S * 2 * g, 5, 5, W.BLUE)
                    for h in range(4):
                        w.plate(c + S * (15 - 3.4 * h) * g + UP * (20 + 24 * h) + F * 6 * (-1) ** h, F, UP, (19, 7, 19), A)
            elif i == 2:                                          # marrows
                for h in range(4):
                    hoop(w, c + F * (13 * (h - 1.5)) + UP * 18, F, UP, (10, 16, 16, 10)[h], 8, 12.5, 5, (A, B), tilt=(-0.3, 0, 0, 0.3)[h])
            elif i == 3:                                          # carrots
                for e in (-1, 1):
                    for g in (-1, 1):
                        w.plate(c + F * 14 * e + S * 11 * g + UP * 6, UP, F, (13, 13, 13), C)
                        w.plate(c + F * 14 * e + S * 11 * g + UP * 25, W.unit(F + S * g), UP, (13, 5, 26), A)
            else:                                                 # and the sunflowers, that he did not plant
                w.plate(c + UP * 56, F, UP, (6, 6, 102), A)
                hoop(w, c + UP * 122 + F * 4, F, UP, 20, 10, 13, 5, (C,), tilt=0.3)
                w.plate(c + UP * 122 + F * 6, F, UP, (24, 8, 24), B)
            w.part = "bed"


def shed(w):
    p, u, f, s = on(0.52)
    c = p - UP * ((p @ UP) - BASE) + s * 92 * (1 if s @ W.unit(p - UP * (p @ UP)) > 0 else -1)
    v = W.unit((p - c) - UP * ((p - c) @ UP))
    t = np.cross(UP, v)
    w.part = "shed"
    for m in range(4):
        for g in (-1, 1):
            w.plate(c + t * 28 * (m - 1.5) + v * 40 * g + UP * 52, v, t, (100, 6, 26), B if m % 2 else W.BLUE)
    for g in (-1, 1):
        w.plate(c + t * 58 * g + UP * 52, t, v, (100, 6, 74), B)
        for m in range(3):
            w.plate(c + v * 26 * g + UP * 118 + t * 42 * (m - 1), W.unit(UP + v * g * 0.6), t, (58, 6, 40), C)
    w.part = "signal"
    o = p + f * 96 + s * 46
    w.plate(o + UP * 72, f, UP, (8, 8, 148), W.BLUE)
    w.plate(o + UP * 132 + s * 24, f, s, (15, 5, 46), C)
    e = p + f * 60 - s * 44                                       # she has used it twice
    person(w, e - UP * ((p @ UP) - BASE - 2), UP, W.unit(-f), A, W.BLUE, (0.5, 2.5), 1.2)
    w.part = "redflag"
    q = e + UP * 140 - UP * ((p @ UP) - BASE)
    r = np.cross(UP, W.unit(-f))
    for g in (-1, 1):
        w.plate(q + r * 48 * g + UP * 14, f, UP, (30, 4, 24), C)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        c = d * (rise(d) + 4)
        f = turned(d, UP)
        if k % 3 == 1:
            w.part = "tree"
            w.plate(c + d * 28, f, d, (15, 15, 54), C)
            for m in range(4):
                hoop(w, c + d * (70 + 27 * m), d, f, (32, 44, 40, 22)[m], 8, 28, 10, (A,), tilt=(-0.4, 0, 0.3, 0.8)[m])
        else:
            home(w, d, f, (W.BLUE, B)[k % 2], (C, B, C)[k % 3], 1.25, 1 + k % 2, A)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("lawn", A if (i + h) % 4 else W.BLUE, (i + h) % 4 == 0, 0)
        return ("land", (B if d @ S > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * q + 3 * lat) > -0.4 else (C, 0))


def build(w):
    train(w)
    line(w)
    tunnel(w)
    garden_(w)
    shed(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    train(w)
    line(w)
    tunnel(w)
    garden_(w)
    shed(w)
    city(w)
    core(w)
    air.fill(w, "flower", "train", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="mushroom")
    land.first(w, "spoon", "funnel", "engine", "truck", "sitter", "face", "hat", "arm", "man", "redflag", "signal", "veg", "rail", "sleeper", "trestle", "steam", "bed", "shed", "tunnel", "tree", "window", "house", "wall", "roof", "lawn", "land", "core", "core")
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
    "whole": look(S * 680 + F * 420 + UP * 1090, UP * 640, 104, UP),
    "train": look(on(0.205)[0] * 1.0 + UP * 130 - S * 60, on(0.06)[0] + UP * 50, 106, UP),
    "ride": look(on(0.02)[0] + UP * 175 + F * 60, on(0.13)[0] + UP * 60, 104, UP),
    "tunnel": look(on(0.70)[0] + UP * 62, on(0.80)[0] + UP * 40, 108, UP),
    "veg": look(G(-190, 110, 30), G(120, 40, -20), 106, UP),
    "far": look(-S * 760 - F * 420 + UP * 960, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Viaduct", "cytoplasm": ("Cinders", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Charge", 4), ("Latimeria", "Space", 4), ("Lepas", "Time", 4), ("Axolotl", "Mass", 2), ("Beaver", "Time", 2))]
HIVES = []

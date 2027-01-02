"""White lines being painted down the middle of a road at night by three people and a very slow lorry.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodyisinthedark"
SEED = 4414
NAME = "Wet Until Morning"
DESCRIPTION = "At two in the morning somebody has to paint the line down the middle of the road. A lorry goes in front at the speed of a tired person, with an arrow of lamps on its back. One man walks beside it with the machine and one puts down cones, and a third comes along after and picks them up again. Behind them is a hedgehog who did not wait."
ORIGIN = {
    "maker": "three people who work when it is dry",
    "today": "a road, a lorry and a great deal of paint",
    "needs": "the middle of the night",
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


HALF_ = 92.0


def road(t, z=0.0, h=0.0):
    """t is how far round the world, z across the road, h above it"""
    u = UP * math.cos(t) + F * math.sin(t)
    return u * (R + 20 + h) + S * z


def ways(t):
    u = UP * math.cos(t) + F * math.sin(t)
    return u, F * math.cos(t) - UP * math.sin(t)


def rise(d):
    a = abs(d @ S) * R
    if a < 112:
        return R + 4
    return R + 8 + 34 * smooth(112, 260, a) * (0.6 + 0.4 * math.sin(7 * (d @ F) + 5 * (d @ UP)))


def surface(w):
    w.part = "tar"
    n = 58
    for k in range(n):
        t = math.tau * k / n
        u, f = ways(t)
        for j in range(4):
            w.plate(road(t, HALF_ / 2 * (j - 1.5), -4), u, f, (HALF_ / 2 * 0.96, 8, math.tau * (R + 20) / n * 0.96), B if (k + j) % 7 else W.BLUE)
    w.part = "line"
    m = 74
    for k in range(m):                                            # behind them, and not in front
        t = -0.36 - (math.tau - 0.95) * k / m
        u, f = ways(t)
        if k % 2 == 0:
            w.plate(road(t, 0, 4), u, f, (13, 5, 40), C)
        for g in (-1, 1):
            w.plate(road(t, 82 * g, 4), u, f, (7, 5, 37), C)
    for k in range(9):                                            # this bit was a sneeze
        t = -0.13 - 0.026 * k
        u, f = ways(t)
        w.plate(road(t, 15 * math.exp(-((k - 5) / 1.6) ** 2), 4), u, W.unit(f + S * 0.5 * (k - 5) / 3 * math.exp(-((k - 5) / 1.6) ** 2) * -1), (13, 5, 12), C)


def lorry(w):
    t0 = 0.12
    u, f = ways(t0)
    P = lambda a, y, z=0.0: road(t0, z, 0) + f * a + u * y
    w.part = "arrow"                                              # go round
    for a, b in [(-54 + 18 * k, 0) for k in range(6)] + [(36, 0), (22, 16), (22, -16), (8, 32), (8, -32), (54, 0)]:
        w.plate(P(-82, 128 + b, a), -f, u, (14, 9, 14), C)
    w.part = "board"
    for i in range(4):
        for j in range(3):
            w.plate(P(-74, 128 + 34 * (j - 1), 36 * (i - 1.5)), -f, u, (33, 6, 31), W.BLUE)
    for g in (-1, 1):
        stick(w, P(-70, 34, 44 * g), P(-70, 78, 44 * g), 8, 8, B)
    w.part = "bed"
    for i in range(4):
        w.plate(P(-62 + 34 * i, 34, 0), u, f, (108, 9, 31), A)
        for g in (-1, 1):
            w.plate(P(-62 + 34 * i, 48, 56 * g), S * g, f, (22, 7, 31), A if i % 2 else W.BLUE)
    w.part = "tank"
    for h in range(4):
        hoop(w, P(-46 + 24 * h, 72, 0), f, u, 28, 10, 22, 7, (C,) if h % 2 else (W.BLUE,), off=0.5 * (h % 2))
    w.part = "cab"
    for h, (hue, y) in enumerate(((A, 40), (W.BLUE, 74), (A, 100))):
        for g in (-1, 1):
            w.plate(P(98, y, 54 * g), S * g, f, ((36, 26, 14)[h], 7, 54), hue)
        for e in (-1, 1):
            w.plate(P(98 + 30 * e, y, 0), f * e, S, ((36, 26, 14)[h], 7, 100), hue)
    w.plate(P(98, 111, 0), u, f, (112, 8, 66), A)
    hoop(w, P(98, 124, 0), u, f, 11, 7, 15, 6, (C,))
    w.part = "beam"
    for g in (-1, 1):
        w.plate(P(134, 34, 38 * g), f, u, (17, 5, 17), C)
        for k in range(5):
            w.plate(P(164 + 36 * k, 26 - 3 * k, (38 + 4 * k) * g), f, S, (6 + 4 * k, 5, 14 + 8 * k), W.BLUE)
    w.part = "tyre"
    for a in (-46, -12, 98):
        for g in (-1, 1):
            hoop(w, P(a, 16, 55 * g), S, u, 16, 9, 13, 8, (W.BLUE, B))
    person(w, P(92, 40, 24), u, f, C, W.BLUE, (1.4, 1.4), 0.62)


def crew(w):
    u, f = ways(-0.12)
    c = road(-0.12, -34, 3)
    person(w, c, u, f, C, A, (1.3, 1.3), 1.0)                     # he is walking
    w.part = "machine"
    o = road(-0.12, 0, 3) + f * 42
    for h in range(2):
        w.plate(o + u * (24 + 25 * h), u, f, (42 - 12 * h, 22, 58 - 16 * h), A if h == 0 else C)
    for g in (-1, 1):
        for a in (-20, 20):
            hoop(w, o + u * 9 + f * a + S * 25 * g, S, u, 10, 7, 7, 5, (W.BLUE,))
        stick(w, o - f * 26 + u * 38 + S * 10 * g, o - f * 58 + u * 62 - S * (24 - 8 * g), 5, 5, W.BLUE)
    for t, z, a, v in ((-0.40, 58, (2.0, 1.2), -1), (-0.70, 60, (1.2, 0.8), 1)):
        u, f = ways(t)
        c = road(t, z, 3)
        person(w, c, u, f * v, C, A, a, 0.96)
        w.part = "cone"                                           # she has got nine of them
        for k in range(6 if v > 0 else 3):
            hoop(w, c + u * (46 + 12 * k) + f * 27 * v, u, f, 11, 6, 11, 4, (C, W.BLUE) if k % 2 else (C,), tilt=0.45)
    w.part = "cone"
    for k in range(15):
        t = -0.03 - 0.047 * k
        u, f = ways(t)
        c = road(t, 46, 2)
        w.plate(c + u * 2, u, f, (25, 4, 25), W.BLUE)
        for h in range(3):
            hoop(w, c + u * (11 + 14 * h), u, f, 10 - 2.9 * h, 6, 14, 5, (C,) if h != 1 else (W.BLUE,), tilt=0.25)
    # and somebody who did not wait
    t = -0.60
    u, f = ways(t)
    c = road(t, -66, 4)
    w.part = "hedgehog"
    for h in range(3):
        for k in range(9):
            q = math.pi * (k + 0.5) / 9
            v = W.unit(S * math.cos(q) + u * math.sin(q) + f * 0.6 * (h - 1))
            w.plate(c + u * 6 + v * 21 - S * 0, W.unit(np.cross(v, f) + f * 0.01), v, (5, 5, 19), A if k % 2 else B)
    w.plate(c - S * 25 + u * 11, -S, u, (13, 13, 13), W.BLUE)
    w.plate(c - S * 34 + u * 9, -S, u, (6, 6, 6), C)
    w.part = "foot"
    for k in range(17):                                           # all the way across
        w.plate(road(t + 0.006 * (-1) ** k, 52 - 7 * k + 10, 3), u, S, (5, 4, 6), C)


def queue(w):
    for k in range(10):                                           # it has been like this for some time
        t = -1.05 - 0.215 * k
        u, f = ways(t)
        c = road(t, -44 + 5 * math.sin(3 * k), 2)
        hue = (A, C, W.BLUE)[k % 3]
        w.part = "tyre"
        for a in (-24, 24):
            for g in (-1, 1):
                hoop(w, c + u * 11 + f * a + S * 23 * g, S, u, 11, 7, 7, 5, (W.BLUE,) if hue != W.BLUE else (A,))
        w.part = "car"
        w.plate(c + u * 23, u, f, (42, 17, 86), hue)
        w.plate(c + u * 41 - f * 4, u, f, (36, 15, 44), W.BLUE if hue != W.BLUE else A)
        w.part = "beam"
        for g in (-1, 1):
            w.plate(c + u * 23 + f * 47 + S * 14 * g, f, u, (9, 5, 9), C)
        if k % 4 == 1:                                            # he has got out to have a look
            person(w, c + S * 42 + f * 12, u, f, (B, A)[k % 2], C, (2.2, 0.4), 0.76)


def lamps(w):
    n = 26
    for k in range(n):
        t = math.tau * (k + 0.5) / n
        u, f = ways(t)
        g = 1 if k % 2 else -1
        w.part = "pole"
        for h in range(3):
            stick(w, road(t, 116 * g, 60 * h), road(t, 116 * g, 60 * h + 57), 10 - 2 * h, 10 - 2 * h, A)
        for h in range(4):
            q0, q1 = 0.5 * math.pi * h / 4, 0.5 * math.pi * (h + 1) / 4
            stick(w, road(t, (116 - 62 * math.sin(q0) * 1.0) * g, 180 + 34 * (1 - math.cos(q0)) * 0 + 34 * math.sin(q0)), road(t, (116 - 62 * math.sin(q1)) * g, 180 + 34 * math.sin(q1)), 7, 7, A)
        w.part = "lamp"
        w.plate(road(t, 42 * g, 210), u, S, (13, 9, 30), C)
        w.plate(road(t, 42 * g, 200), u, S, (22, 5, 40), W.BLUE)


def night(w):
    def clear(d, x, z):
        return abs(d @ S) * R < 178

    def put(k, d, x, z):
        f = turned(d, W.unit(d * 0.0 - S * math.copysign(1, d @ S) + UP * 0.1))
        if k % 3 == 0:
            home(w, d, f, (B, W.BLUE, A)[k // 3 % 3], (A, C, B)[k // 3 % 3], 1.1, 1 + k // 3 % 2, C if k % 4 == 0 else W.BLUE)
            return
        c = d * (rise(d) + 2)
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (56 + 27 * h), d, f, (26, 35, 21)[h], 8, 28, 7, (A,) if d @ S > 0 else (B,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
        stick(w, c, c + d * 46, 11, 11, C)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        if abs(d @ S) * R < 98:
            return None
        return ("land", A if d @ S > 0 else C, (i + h) % 2 == 0 and abs(d @ S) > 0.6, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    lorry(w)
    crew(w)
    surface(w)
    queue(w)
    lamps(w)
    night(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lorry(w)
    crew(w)
    surface(w)
    queue(w)
    lamps(w)
    night(w)
    core(w)
    air.fill(w, "lamp", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "hat", "arm", "man", "hedgehog", "foot", "arrow", "machine", "cone", "beam", "board", "tank", "cab", "bed", "tyre", "car", "lamp", "pole", "line", "tar", "tree", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * -560 + S * 860 + UP * 900, UP * 440, 104, UP),
    "behind": look(road(-0.52, -20, 120), road(0.10, 6, 70), 104, ways(-0.4)[0]),
    "lamps": look(road(-1.0, 6, 150), road(-1.8, 0, 120), 104, ways(-1.1)[0]),
    "front": look(road(0.72, 60, 150), road(0.05, 0, 60), 104, ways(0.6)[0]),
    "hedgehog": look(road(-0.76, -86, 60), road(-0.48, -50, 16), 104, ways(-0.6)[0]),
    "far": look(F * 860 - S * 860 + UP * 300, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Midnight", "even"), "sky": "Knockingoff"}
FLORA = [
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Charge", 4), ("Anteater", "Space", 4), ("Whale", "Mass", 1), ("Hedgehog", "Time", 3), ("Apteryx", "Space", 4))]
HIVES = []

"""The weather is worked from underneath by people with sticks, like a puppet.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "workedfromunderneath"
SEED = 4644
NAME = "Hold the Rain Up a Bit, Alan"
DESCRIPTION = "There are thirty people under a sheet as big as a county and each has a pole. One lot are the thunder and they have tin trays. The lightning is a man with a ladder and he has only got the one. They walk it over the hills very slowly and all the cows sit down. When they stop for lunch it is dull with bright intervals. The one at the back cannot see and has walked the wind into a church. Fly along under the cloth, between the poles, to the front where they are doing the sun."
ORIGIN = {
    "maker": "thirty people, and one of them is Alan",
    "today": "the weather, on sticks",
    "needs": "somebody to say when it is lunch",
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
    return R + 9 + 10 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z))


T0, T1, SIDE = -1.12, 1.02, 296


def cloth(t, z):
    """how high it is off the ground, and it is never the same"""
    m = 192 + 40 * math.sin(3.1 * t + z / 80) + 24 * math.sin(7 * t - z / 60)
    e = max(abs(z) / SIDE, 0)
    return m - 64 * e ** 4


def weather(w):
    n, m = 32, 15
    for i in range(n):
        for j in range(m):
            t = T0 + (T1 - T0) * (i + 0.5) / n
            z = -SIDE + 2 * SIDE * (j + 0.5) / m
            c = at_(t, z, cloth(t, z))[0]
            a = at_(t + 0.02, z, cloth(t + 0.02, z))[0] - at_(t - 0.02, z, cloth(t - 0.02, z))[0]
            b = at_(t, z + 8, cloth(t, z + 8))[0] - at_(t, z - 8, cloth(t, z - 8))[0]
            nn = W.unit(np.cross(a, b))
            dark = math.sin(3.1 * t + z / 80) < -0.1
            w.part = "cloth"
            w.plate(c, nn, W.unit(b), (math.dist(at_(t, z)[0], at_(t + (T1 - T0) / n, z)[0]) * 1.32, 8, 2 * SIDE / m * 1.2), (B if dark else W.BLUE) if (i + 2 * j) % 9 else (A if dark else B))
    w.part = "puff"                                               # it is only cushions
    for i in range(25):
        t = T0 + 0.1 + (T1 - T0 - 0.2) * ((i * 0.618) % 1)
        z = (SIDE - 60) * math.sin(2.4 * i)
        p, d, f, s = at_(t, z, cloth(t, z) + 26)
        r = 40 + 8 * (i % 4)
        for h, k in ((0, 1.0), (1, 0.7)):
            hoop(w, p + d * r * 0.6 * h, d, f, r * k, 8, r * 0.62, 9, (W.BLUE, W.BLUE, B), tilt=0.7 * h)
    w.part = "rain"                                               # hold it up a bit
    for i in range(150):
        t = -0.62 + 0.62 * ((i * 0.618) % 1)
        z = 250 * math.sin(2.4 * i)
        if abs(z) < 34:
            continue
        p, d, f, s = at_(t, z, cloth(t, z) - 20 - 74 * ((i * 0.37) % 1))
        w.plate(p, f, d, (6, 6, 26), A if i % 3 else W.BLUE)


def pole(w, p, d, t, z, f, s):
    w.part = "pole"
    a, b = p + d * 119 + f * 9, at_(t, z, cloth(t, z) - 20)[0]
    m = max(1, int(np.linalg.norm(b - a) / 42))
    for h in range(m):
        w.plate(a + (b - a) * (h + 0.5) / m, turned(W.unit(b - a), f), b - a, (7, 7, float(np.linalg.norm(b - a)) / m * 0.84), C)


def crew(w):
    n = 0
    for i in range(8):
        for z in (-205, -75, 75, 205):
            t = T0 + 0.13 + 0.265 * i + 0.05 * math.sin(3 * i + z)
            n += 1
            p, d, f, s = at_(t, z, 0)
            c = d * (rise(d) + 5)
            w.part = "crew"
            if n % 8 == 3:                                        # they are the thunder
                person(w, c, d, W.unit(s * -np.sign(z) + f * 0.3), C, B, (1.5, 1.5), 1.1)
                g = W.unit(s * -np.sign(z) + f * 0.3)
                w.part = "tray"
                for e in (-1, 1):
                    q = c + d * 74 + g * 42 + np.cross(d, g) * 17 * e
                    w.plate(q, W.unit(np.cross(d, g) * e + g * 0.3), d, (44, 6, 44), W.BLUE if e > 0 else A)
                continue
            person(w, c, d, f, (A, C, B)[n % 3], (B, B, C)[n % 3], (2.8, 2.6), 1.1)
            pole(w, c, d, t, z, f, s)
    p, d, f, s = at_(0.36, 8, 0)                                  # and there is only the one
    c = d * rise(d)
    w.part = "bolt"
    a = at_(0.36, 8, cloth(0.36, 8) - 16)[0]
    for x, y in ((-34, 104), (12, 90), (-22, 50)):
        b = c + d * y + f * x + s * 14
        stick(w, a, b, 21, 9, C)
        a = b
    w.part = "ladder"
    q0, v = c - s * 54, W.unit(d + s * 0.22)
    for h in range(6):
        w.plate(q0 + v * (14 + 21 * h), turned(v, s), f, (7, 7, 32), W.BLUE)
    for e in (-1, 1):
        for h in range(3):
            w.plate(q0 + f * 19 * e + v * (22 + 43 * h), f, v, (7, 7, 42), C)
    w.part = "crew"
    person(w, q0 + v * 66 - s * 13, d, s, B, C, (2.3, 1.7), 0.95)


def sunny(w):
    """at the front, where they are doing this"""
    p, d, f, s = at_(1.32, 0, 236)
    w.part = "sun"
    for h in (-1, 0, 1):
        r = 60 * (1 if h == 0 else 0.68)
        hoop(w, p + d * 41 * h, d, f, r, 9 if h == 0 else 7, 38, 9, (C,), tilt=0.75 * h)
    for i in range(12):
        q = math.tau * i / 12
        o = d * math.cos(q) + s * math.sin(q)
        w.plate(p + o * 94, f, o, (17, 7, 42 if i % 2 else 27), C if i % 2 else W.BLUE)
    g = at_(1.32, 0, 0)[1]
    c = g * rise(g)
    w.part = "pole"
    for h in range(3):
        w.plate(c + d * (72 + 34 * h) + f * 0, f, d, (9, 9, 33), W.BLUE if h % 2 else C)
    w.part = "crew"
    for i in range(4):
        q = math.tau * i / 4 + 0.4
        o = f * math.cos(q) + s * math.sin(q)
        person(w, c + o * 48 + d * 4, d, -o, (A, B)[i % 2], C, (2.2, 2.2), 1.0)
    w.part = "cow"                                                # they have all sat down
    for i in range(15):
        t = 1.0 + 0.95 * ((i * 0.618) % 1)
        z = 270 * math.sin(2.4 * i + 1)
        if abs(z) < 88 and t < 1.6:
            z = 150 * (1 if i % 2 else -1)
        p, d, f, s = at_(t, z, 0)
        c = d * rise(d)
        g = W.unit(f * math.cos(i) + s * math.sin(i))
        for h in range(3):
            w.plate(c + d * 21 + g * (24 * h - 24), d, g, (36, 27, 23), W.BLUE if (h + i) % 2 else B)
        w.plate(c + d * 35 + g * 46, d, g, (18, 19, 23), B if i % 2 else W.BLUE)
        for e in (-1, 1):
            w.plate(c + d * 48 + g * 38 + np.cross(d, g) * 13 * e, g, W.unit(d + np.cross(d, g) * e), (5, 5, 14), C)
    p, d, f, s = at_(-1.38, 40, 0)                                # that one has walked it into the church
    c = d * rise(d)
    w.part = "church"
    for h in range(6):
        for a, v in ((f, s), (s, f), (-f, s), (-s, f)):
            w.plate(c + d * (24 + 44 * h) + a * 31, a, d, (54, 9, 42), (B, W.BLUE)[h % 2] if h != 4 else C)
    for h in range(3):
        hoop(w, c + d * (282 + 27 * h), d, f, 31 - 11 * h, 6, 30, 8, (C,), tilt=0.42)
    for h in range(3):
        for e in (-1, 1):
            w.plate(c - f * (56 + 40 * h) + s * 33 * e + d * 38, s, d, (38, 9, 70), W.BLUE if h % 2 else B)
            w.plate(c - f * (56 + 40 * h) + s * 20 * e + d * 88, W.unit(d + s * e), f, (52, 9, 39), C)


def country(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -1.72 < t < 2.05 and abs(z) < 330

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, B, C)[k // 3 % 3], (C, C, B)[k // 3 % 3], 1.0, 1 + k % 2, C if k // 3 % 3 != 2 else A)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 30), (2, 18)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        return ("land", (A, C, B, W.BLUE, A)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (q % (math.tau / 6)) < 0.35 else (W.BLUE if int((lat + 2) * 4) % 2 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    crew(w)
    sunny(w)
    weather(w)
    country(w)
    core(w)
    air.fill(w, "broom", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "crew", "bolt", "tray", "ladder", "sun", "pole", "cow", "rain", "church", "window", "door", "house", "roof", "tree", "puff", "cloth", "land", "core", "core")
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
    "whole": look(S * 980 + UP * 560 + F * 330, UP * 330 + F * 120, 104, UP),
    "under": look(at_(-0.71, 122, 64)[0], at_(0.0, 0, 110)[0], 106, at_(-0.5)[1]),
    "bolt": look(at_(-0.19, -123, 107)[0], at_(0.4, 10, 100)[0], 104, at_(0.2)[1]),
    "rain": look(at_(0.0, 130, 70)[0], at_(-0.7, 60, 120)[0], 106, at_(-0.3)[1]),
    "sun": look(at_(1.85, 90, 190)[0], at_(1.2, 0, 160)[0], 106, at_(1.5)[1]),
    "top": look(at_(-1.3, -120, 420)[0], at_(-0.2, 0, 180)[0], 104, at_(-0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Upperiscope", "cytoplasm": ("Puddle", "streams"), "sky": "Lattice"}
FLORA = [
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DragonTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rhamphorhynchus", "Charge", 4), ("Microraptor", "Space", 4), ("Yi", "Mass", 4), ("Sagittarius", "Time", 4), ("Archaeopteryx", "Mass", 4))]
HIVES = []

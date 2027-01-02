"""A street that goes all the way round the world, where it is a different time at every house.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sixoclockisonyourleft"
SEED = 4599
NAME = "It Is Always Teatime at Number Nineteen"
DESCRIPTION = "The sun does not move here, you do. At number one they are having breakfast, and if you walk along you get to lunch, and people carry on walking if they like lunch. At the far end it is the middle of the night and they have to whisper. Nobody is ever late, they are only in the wrong part of the road. The postman has not been to bed since he was nineteen. Fly along the roofs from the morning into the dark."
ORIGIN = {
    "maker": "whoever left the sun switched on",
    "today": "one street, twenty-four houses",
    "needs": "a pair of very long curtains",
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


HOURS = 24


def rise(d):
    q = abs(math.asin(max(-1.0, min(1.0, d @ S))))
    return R + 10 + smooth(0.5, 0.75, q) * (24 + 12 * math.sin(5 * (d @ F)) * math.cos(4 * (d @ UP)))


def when(n):
    """house n: midday is on the top, under the sun"""
    return math.tau * (n + 0.5) / HOURS - math.pi


def hue_of(t):
    """what colour the light is"""
    a = abs(t)
    return C if a < 0.95 else A if (t < 0 and a < 2.0) else B if a > 2.0 else (C if a < 1.25 else B)


def houses(w):
    for n in range(HOURS):
        t = when(n)
        for e in (-1, 1):
            p, d, f, s = at_(t, 122 * e, 0)
            g = -s * e                                            # it looks at the street
            q = np.cross(d, g)
            fl = 2 + (n + (e > 0)) % 2
            wall = hue_of(t) if (n + (e > 0)) % 2 else W.BLUE
            night = abs(t) > 2.0
            w.part = "door"
            w.plate(p + g * 41 + d * 26, g, d, (19, 7, 46), A if wall != A else C)
            w.plate(p + g * 52 + d * 4, d, q, (18, 7, 30), W.BLUE)
            w.part = "window"
            for h in range(fl):
                for x in (-33, 33):
                    lit = C if (night and (n * 3 + h + (x > 0)) % 4 == 0) or not night else W.BLUE
                    w.plate(p + g * 41 + q * x + d * (30 + 48 * h), g, d, (19, 6, 27), lit if wall != C else A)
            w.part = "house"
            for h in range(fl):
                for x in (-1, 1):
                    w.plate(p + g * 32 * x + d * (25 + 48 * h), g, q, (46, 9, 108), wall)
                    w.plate(p + q * 52 * x + d * (25 + 48 * h), q, g, (46, 9, 53), wall)
            w.part = "roof"
            for x in (-1, 1):
                w.plate(p + g * 23 * x + d * (48 * fl + 17), W.unit(d + g * x * 0.75), q, (58, 9, 118), B if wall != B else C)
            w.part = "chimney"
            w.plate(p + q * 40 + d * (48 * fl + 54), g, d, (17, 17, 36), W.BLUE)
            for i in range(4):                                    # the back garden
                w.part = "garden"
                w.plate(p - g * (70 + 34 * i) + q * 48 + d * 12, q, g, (22, 6, 31), W.BLUE if i % 2 else wall)


def clocks(w):
    """one at every house, and all of them are right"""
    for n in range(HOURS):
        t = when(n) + math.tau / HOURS / 2
        e = 1 if n % 2 else -1
        p, d, f, s = at_(t, 60 * e, 0)
        w.part = "post"
        for h in range(3):
            w.plate(p + d * (18 + 32 * h), f, d, (9, 9, 30), W.BLUE if h % 2 else C)
        c = p + d * 122
        w.part = "clock"
        hoop(w, c, f, d, 24, 9, 11, 7, (C,))
        w.plate(c, f, d, (27, 6, 27), W.BLUE)
        hour = (t / math.tau * 24 + 12) % 24
        w.part = "hand"
        for g in (-1, 1):                                         # it can be read from both sides
            a = math.tau * hour / 12
            side = np.cross(d, f * g)
            o = d * math.cos(a) + side * math.sin(a)
            w.plate(c + f * g * 7 + o * 7, f, o, (5, 5, 16), B)


def shadows(w):
    """long in the morning, and there are not any at lunch"""
    w.part = "road"
    m = 96
    for i in range(m):
        t = math.tau * (i + 0.5) / m
        for z in (-26, 26):
            p, d, f, s = at_(t, z, 0)
            w.plate(p + d * 3, d, f, (49, 8, math.tau * (R + 12) / m * 0.96), W.BLUE if i % 4 == 0 and z > 0 else (B if abs((t + math.pi) % math.tau - math.pi) > 2.0 else A))


def lives(w):
    n = 0
    for h in range(HOURS):
        t = when(h)
        a = (t / math.tau * 24 + 12) % 24
        for e in (-1, 1):
            p, d, f, s = at_(t + 0.03 * e, 40 * e, 7)
            n += 1
            hue, hat = (A, C, B)[n % 3], (C, B, A)[(n // 2) % 3]
            if a > 21 or a < 5.5:                                 # everybody is in bed, and one is not
                if n % 5 == 0:
                    w.part = "walker"
                    person(w, p, d, f, W.BLUE, W.BLUE, (1.5, 1.5), 0.85)
                continue
            if 6 < a < 9 or 11.5 < a < 14 or 15 < a < 17.5:       # a table, outside
                w.part = "table"
                hoop(w, p + d * 32, d, f, 17, 7, 9, 19, (W.BLUE, C))
                w.plate(p + d * 16, f, d, (8, 8, 28), C)
                w.part = "meal"
                for g in (-1, 1):
                    w.plate(p + d * 39 + f * 12 * g, d, f, (10, 6, 10), A if a < 9 else B)
                w.plate(p + d * 45, f, d, (8, 8, 15), W.BLUE)
                w.part = "eater"
                for g in (-1, 1):
                    person(w, p + f * 42 * g - d * 9, d, -f * g, hue, hat, (1.2, 1.2), 0.78)
            else:
                w.part = "walker"
                person(w, p, d, f if e > 0 else -f, hue, hat, (0.5, -0.4), 0.85)
        if a > 17.5 or a < 7:
            w.part = "lamp"
            p, d, f, s = at_(t, -56, 0)
            for g in range(3):
                w.plate(p + d * (18 + 30 * g), f, d, (6, 6, 28), W.BLUE)
            hoop(w, p + d * 104, d, f, 11, 6, 20, 6, (C,), tilt=-0.2)
    w.part = "postman"                                            # who has not been to bed
    p, d, f, s = at_(-0.62, 4, 8)
    for x in (-24, 24):
        hoop(w, p + f * x + d * 18, s, d, 16, 9, 5, 5, (C, W.BLUE))
    stick(w, p + f * 22 + d * 20, p + d * 40, 5, 5, C)
    stick(w, p - f * 22 + d * 20, p + d * 40, 5, 5, C)
    person(w, p + d * 26, d, f, C, B, (1.2, 1.2), 0.85)
    w.plate(p + d * 62 - f * 21, f, d, (27, 14, 27), W.BLUE)


def lights(w):
    w.part = "sun"                                                # it does not move here, you do
    c = UP * 985
    for h in range(7):
        a = math.pi * ((h + 0.5) / 7 - 0.5)
        hoop(w, c + S * 78 * math.sin(a), S, F, 78 * math.cos(a), max(5, int(12 * math.cos(a) + 1)), 34, 12, (C,), tilt=max(-3, min(3, math.tan(a))), off=0.5 * (h % 2))
    for k in range(12):
        q = math.tau * k / 12
        o = F * math.cos(q) + UP * math.sin(q)
        w.plate(c + o * 113, S, o, (15, 9, 35), C if k % 2 else W.BLUE)
    w.part = "moon"
    c = -UP * 960
    for h in range(9):                                            # a thin one
        a = (h - 4) * 0.42
        for z in (-1, 0, 1):
            r = 76 - 9 * abs(z)
            w.plate(c + (F * math.cos(a) + S * math.sin(a)) * r + UP * 19 * z, W.unit(F * math.cos(a) + S * math.sin(a) + UP * 0.5 * z), UP, (31 - 5 * abs(h - 4) * 0.8, 12, 18), W.BLUE if z else A)
    w.part = "star"
    for i in range(70):
        q = 2.4 * i
        x = 1 - 0.95 * (i + 0.5) / 70
        d = W.unit(-UP * x + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - x * x))
        p = d * (800 + 190 * ((43758.5 * math.sin(12.99 * i)) % 1))
        f = turned(d, F + S * 0.3)
        for g in range(3):
            v = f * math.cos(math.pi * g / 3) + np.cross(d, f) * math.sin(math.pi * g / 3)
            if g == 0:
                w.plate(p, d, v, (7, 6, 26), W.BLUE if i % 3 else C)
            else:
                for e in (-1, 1):
                    w.plate(p + v * 11 * e, d, v, (5, 6, 10), W.BLUE if i % 3 else C)


def fields(w):
    def clear(d, x, z):
        return abs(z) < 325

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (B, B, W.BLUE) if k % 2 else (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if abs(d @ S) < 0.115:
            return None
        return ("land", W.BLUE if (i + 2 * h) % 4 == 0 else hue_of(t), (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if math.cos(q - math.pi / 2) > 0 else B, 0) if int((lat + 2) * 6) % 2 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lives(w)
    clocks(w)
    houses(w)
    shadows(w)
    lights(w)
    fields(w)
    core(w)
    air.fill(w, "clock", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="house")
    land.first(w, "hand", "postman", "eater", "walker", "meal", "table", "lamp", "clock", "post", "door", "window", "chimney", "house", "roof", "garden", "star", "moon", "sun", "road", "tree", "land", "core", "core")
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
    "whole": look(F * -480 + S * 1010 + UP * 420, UP * 60, 100, UP),
    "breakfast": look(at_(-1.62, 0, 150)[0], at_(-1.05, 0, 50)[0], 104, at_(-1.4)[1]),
    "noon": look(at_(-0.3, 6, 90)[0], UP * 760, 108, at_(-0.2)[1]),
    "supper": look(at_(1.35, -10, 190)[0], at_(1.95, 0, 70)[0], 104, at_(1.6)[1]),
    "night": look(at_(2.75, 20, 230)[0], at_(-2.9, 0, 40)[0], 106, at_(3.0)[1]),
    "far": look(F * 900 - S * 620 - UP * 460, UP * -40, 100, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Ranuptheclock", "cytoplasm": ("Birdsong", "streams"), "sky": "Veil"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Mass", 3), ("Myrmecobius", "Space", 4), ("Raccoon", "Charge", 2), ("Uroplatus", "Time", 4), ("Hedgehog", "Charge", 3))]
HIVES = []

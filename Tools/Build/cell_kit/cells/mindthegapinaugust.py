"""The months laid end to end as a street, with a door between every two of them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindthegapinaugust"
SEED = 4614
NAME = "You Cannot Get to March from Here"
DESCRIPTION = "They are all on the one side, twelve houses, and every one has got its own weather. You go through the kitchen. It is snowing in the first one and there is a man in the fourth who always gets wet. The people in July have never met the people in January but they have heard them, through the wall, coughing. February is very small. It was like that when they bought it, and every fourth year they get a cupboard. Fly in at the front of the first, and straight through all of the kitchens."
ORIGIN = {
    "maker": "twelve different builders",
    "today": "twelve rooms, and one kitchen table each",
    "needs": "a bigger one for February",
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
    return R + 8


STEP = math.tau / 12
WIDE, HIGH = 112, 214


def M(k, x, y, z):
    """in the room of month k, x from -1 to 1 along it"""
    t = STEP * (k + 0.5 * x)
    p, d, f, s = at_(t, 0, y)
    return p + s * z, d, f, s


def rooms(w):
    for k in range(12):
        small = k == 1
        wide, high = (82, 158) if small else (WIDE, HIGH)
        hue = (A, A, B, A, B, C, C, C, B, C, B, A)[k]
        w.part = "wall"                                           # the wall between, with a way through
        for z in (-92, -66, 66, 92):
            for h in range(5):
                p, d, f, s = M(k, 1, 20 + 43 * h, z)
                w.plate(p, f, d, (25, 13, 41), hue if (h + (z > 0)) % 3 else W.BLUE)
        for z in (-39, -13, 13, 39):
            p, d, f, s = M(k, 1, 190, z)
            w.plate(p, f, d, (25, 13, 44), hue)
        w.part = "frame"
        for e in (-1, 1):
            for h in range(3):
                p, d, f, s = M(k, 1, 26 + 50 * h, 49 * e)
                w.plate(p, f, d, (8, 23, 48), C if hue != C else A)
        w.part = "wall"
        for i in range(5):                                        # the side with the window in
            for h in range(5):
                y = 20 + (high - 14) / 5 * h
                if 1 <= i <= 3 and h in (2, 3):
                    continue
                p, d, f, s = M(k, -0.78 + 0.39 * i, y, -wide)
                w.plate(p, s, f, ((high - 14) / 5 * 0.95, 11, 0.195 * STEP * (R + 12 + y) * 0.96), hue if (i + h) % 4 else W.BLUE)
        w.part = "frame"
        for i in range(4):
            p, d, f, s = M(k, -0.585 + 0.39 * i, 20 + (high - 14) / 5 * 2.5, -wide)
            w.plate(p, s, d, (7, 7, (high - 14) / 5 * 1.8), W.BLUE)
        w.part = "roof"
        for e in (-1, 1):
            for i in range(4):
                for j in range(2):
                    p, d, f, s = M(k, -0.7 + 0.467 * i, high + 62 - 41 * j, e * (24 + 45 * j) * (0.75 if small else 1))
                    if (i + 2 * j + k) % 5 == 0:
                        continue
                    w.plate(p, W.unit(d + s * e * 0.85), f, (58 * (0.75 if small else 1), 9, 0.233 * STEP * (R + high) * 0.96), (W.BLUE if k in (0, 1, 11) else (C if hue != C else B)) if (i + j) % 3 else hue)
        w.part = "post"
        for x in (-0.86, 0, 0.86):
            for h in range(4):
                p, d, f, s = M(k, x, 24 + (high - 10) / 4 * h, wide)
                w.plate(p, f, d, (10, 10, (high - 10) / 4 * 0.95), W.BLUE if h % 2 else C)


def tables(w):
    for k in range(12):
        w.part = "table"
        z0 = -52 if k != 1 else -46
        p, d, f, s = M(k, -0.42, 44, z0)
        for i in (-1, 0, 1):
            w.plate(p + s * 17 * i, d, f, (16, 7, 74), C if k % 2 else B)
        for a in (-1, 1):
            w.plate(p + f * 30 * a - d * 22, f, d, (30, 7, 35), B if k % 2 else C)
        w.part = "cup"
        hoop(w, p + d * 12 + f * 17, d, f, 7, 6, 13, 4, (W.BLUE, A), tilt=-0.2)
        w.part = "person"
        q = M(k, -0.05, 2, z0 + 6)
        person(w, q[0], q[1], W.unit(-q[2] + q[3] * 0.4), (C, B, A)[k % 3], (A, C, B)[k % 3], (1.4, 1.5) if k % 3 else (0.5, 2.6), 0.62 if k == 1 else 0.88)


def bits(w, k, n, put):
    for i in range(n):
        x = -0.85 + 1.7 * ((i * 0.618) % 1)
        y = 34 + 165 * ((43758.5 * math.sin(12.99 * i + k)) % 1)
        z = 84 * math.sin(2.4 * i)
        p, d, f, s = M(k, x, y, z)
        put(i, p, d, f, s)


def weather(w):
    """every one has got its own"""
    def flake(i, p, d, f, s):
        for g in range(3):
            a = math.pi * g / 3 + i
            if g:
                for e in (-1, 1):
                    w.plate(p + (f * math.cos(a) + d * math.sin(a)) * 7 * e, s, f * math.cos(a) + d * math.sin(a), (4, 4, 9), W.BLUE)
            else:
                w.plate(p, s, f * math.cos(a) + d * math.sin(a), (4, 4, 23), A if i % 3 else W.BLUE)
    w.part = "snow"
    bits(w, 0, 26, flake)
    bits(w, 11, 12, flake)
    w.part = "gust"
    bits(w, 2, 26, lambda i, p, d, f, s: w.plate(p, d, W.unit(f + s * 0.3 * math.sin(i)), (6, 4, 38), A if i % 2 else W.BLUE))
    w.part = "rain"
    bits(w, 3, 44, lambda i, p, d, f, s: w.plate(p, s, W.unit(d + f * 0.25), (4, 4, 22), A if i % 3 else W.BLUE))
    w.part = "petal"
    bits(w, 4, 30, lambda i, p, d, f, s: w.plate(p, W.unit(d + s * math.sin(i)), f, (10, 4, 14), W.BLUE if i % 2 else B))
    w.part = "leaf"
    bits(w, 9, 36, lambda i, p, d, f, s: w.plate(p, W.unit(d + f * math.sin(i)), W.unit(s + f * math.cos(i) * 0.4), (11, 4, 18), C if i % 3 else B))
    w.part = "spark"                                              # November is all noise
    for i in range(3):
        p, d, f, s = M(10, -0.55 + 0.55 * i, 132 + 24 * (i % 2), 30 * (-1) ** i)
        for j in range(12):
            a = math.tau * j / 12
            o = f * math.cos(a) + d * math.sin(a)
            for h in range(2):
                w.plate(p + o * (17 + 21 * h), s, o, (5, 5, 15), (C, A, B)[i] if h else W.BLUE)


def things(w):
    w.part = "snowman"
    p, d, f, s = M(0, 0.4, 4, 56)
    for h, r in ((22, 25), (57, 18), (84, 12)):
        for a in (-1, 0, 1):
            hoop(w, p + d * (h + 0.6 * r * a), d, f, r * (1 if a == 0 else 0.66), 8, r * 0.62, 7, (W.BLUE, A), tilt=0.7 * a)
    w.plate(p + d * 84 - f * 17, d, f, (5, 5, 15), C)
    w.part = "bulb"                                               # March, and May
    for i in range(9):
        p, d, f, s = M(2, -0.7 + 0.17 * i, 2, 72 + 13 * (i % 2))
        w.plate(p + d * 17, f, d, (5, 5, 32), A)
        hoop(w, p + d * 40, d, f, 7, 6, 13, 4, (C,), tilt=-0.4)
    p, d, f, s = M(4, 0.35, 0, 46)
    w.part = "maypole"
    for h in range(4):
        w.plate(p + d * (22 + 42 * h), f, d, (9, 9, 40), C if h % 2 else W.BLUE)
    for j in range(6):
        a = math.tau * j / 6
        o = f * math.cos(a) + s * math.sin(a)
        stick(w, p + d * 172 + o * 6, p + d * 60 + o * 44, 5, 4, (C, A, B)[j % 3])
    w.part = "umbrella"                                           # a man in the fourth, and he always gets wet
    p, d, f, s = M(3, 0.45, 4, 40)
    person(w, p, d, -f, B, C, (0.5, 2.6), 0.86)
    c = p + d * 128 + s * 24
    hoop(w, c, d, f, 27, 8, 34, 5, (C, W.BLUE), tilt=1.0)
    w.part = "sun"                                                # June has got it, and will not give it back
    p, d, f, s = M(5, 0.4, 156, 36)
    for a in (-1, 0, 1):
        hoop(w, p + d * 17 * a, d, f, 25 if a == 0 else 16, 8, 17, 7, (C,), tilt=0.7 * a)
    for j in range(8):
        a = math.tau * j / 8
        w.plate(p + (f * math.cos(a) + d * math.sin(a)) * 46, s, f * math.cos(a) + d * math.sin(a), (7, 6, 19), W.BLUE if j % 2 else C)
    w.part = "chair"
    for k, x in ((5, 0.35), (6, 0.1), (6, 0.5)):
        p, d, f, s = M(k, x, 4, 62)
        for h in range(5):
            w.plate(p + d * (18 + 14 * h) + f * (22 - 13 * h), W.unit(d + f * 0.9), s, (17, 5, 34), (B, W.BLUE)[h % 2])
    w.part = "parasol"
    p, d, f, s = M(6, 0.3, 4, 24)
    for h in range(3):
        w.plate(p + d * (24 + 42 * h), f, d, (6, 6, 40), W.BLUE)
    hoop(w, p + d * 132, d, f, 38, 9, 46, 5, (C, W.BLUE, B), tilt=1.1)
    w.part = "sheaf"                                              # August
    for i in range(4):
        p, d, f, s = M(7, -0.6 + 0.4 * i, 2, 74)
        for j in range(7):
            a = math.tau * j / 7
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(p + d * 30 + o * 11, o, W.unit(d + o * 0.25), (9, 6, 56), C if j % 3 else W.BLUE)
    w.part = "apple"                                              # September
    p, d, f, s = M(8, 0.4, 4, 48)
    for h in range(3):
        w.plate(p + d * (20 + 34 * h), f, d, (13, 13, 33), C)
    for h, r in ((104, 30), (134, 40), (164, 26)):
        hoop(w, p + d * h, d, f, r, 9, 29, 7, (A, A, B), tilt=(h - 134) / 60)
    for i in range(9):
        a = 2.4 * i
        w.plate(p + (f * math.cos(a) + s * math.sin(a)) * 53 + d * (104 + 8 * i), d, f, (11, 11, 11), C)
    w.part = "pumpkin"                                            # October
    for i in range(3):
        p, d, f, s = M(9, -0.2 + 0.42 * i, 4, 62 - 20 * (i % 2))
        for a in (-1, 0, 1):
            hoop(w, p + d * (20 + 13 * a), d, f, 22 if a == 0 else 14, 8, 14, 8, (C, C, B), tilt=0.7 * a)
    w.part = "fire"
    p, d, f, s = M(10, 0.35, 4, 50)
    for j in range(9):
        a = math.tau * j / 9
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(p + o * 20 + d * 25, o, W.unit(d - o * 0.6), (9, 9, 52), B if j % 2 else C)
    for j in range(6):
        w.plate(p + d * (62 + 11 * j) + f * 8 * math.sin(2 * j), s, d, (13 - 1.6 * j, 6, 17), C if j % 2 else W.BLUE)
    w.part = "fir"                                                # and the last of them
    p, d, f, s = M(11, 0.35, 4, 46)
    w.plate(p + d * 12, f, d, (11, 11, 22), C)
    for h in range(5):
        hoop(w, p + d * (32 + 27 * h), d, f, 38 - 7.5 * h, 10 - 1 * h, 25, 7, (B, B, C), tilt=0.7)
    w.part = "bulb"
    for g in range(3):
        a = math.pi * g / 3
        v = d * math.cos(a) + f * math.sin(a)
        if g == 0:
            w.plate(p + d * 174, s, v, (6, 7, 26), C)
        else:
            for e in (-1, 1):
                w.plate(p + d * 174 + v * 10 * e, s, v, (5, 7, 11), C)


def outside(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.36

    def put(k, d, x, z):
        m = int((math.atan2(d @ F, d @ UP) / STEP + 0.5) % 12)
        f = turned(d, S * (d @ S) + UP * 0.1)
        c = d * rise(d)
        if k % 4 == 0:
            home(w, d, f, (B, C, W.BLUE)[k // 4 % 3], (C, A, C)[k // 4 % 3], 1.1, 1 + k % 3 % 2, C if k // 4 % 3 != 1 else A)
            return
        w.part = "tree"                                           # their gardens
        w.plate(c + d * 18, f, d, (11, 11, 34), C)
        if m in (0, 1, 11):
            for j in range(5):
                a = math.tau * j / 5 + k
                o = f * math.cos(a) + np.cross(d, f) * math.sin(a)
                w.plate(c + d * 52 + o * 15, np.cross(d, o), W.unit(d + o * 0.7), (7, 7, 38), W.BLUE)
            return
        hue = (B, B, W.BLUE, A, A, A, A, C, C, C)[m - 2 if m > 1 else 0]
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (46 + 23 * h), d, f, r, 7, 25, 8, (hue, hue, W.BLUE if hue != W.BLUE else B), tilt=(h - 1) * 0.6)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        m = int((math.atan2(d @ F, d @ UP) / STEP + 0.5) % 12)
        if abs(d @ S) < 0.25:
            return ("floor", (B if m % 2 else C) if (i + h) % 2 else W.BLUE, (i + h) % 3 == 0, 0)
        hue = (W.BLUE, W.BLUE, A, A, B, A, C, C, B, C, B, W.BLUE)[m]
        return ("land", hue if (i + 2 * h) % 4 else (A if hue != A else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, A, B, A, B, C, C, C, B, C, B, A)[int(q / STEP) % 12] if abs(lat) < 0.75 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tables(w)
    things(w)
    weather(w)
    rooms(w)
    outside(w)
    core(w)
    air.fill(w, "leaf", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="key")
    land.first(w, "cup", "person", "snowman", "bulb", "maypole", "umbrella", "sun", "chair", "parasol", "sheaf", "apple", "pumpkin", "fire", "fir", "table", "spark", "snow", "gust", "rain", "petal", "leaf", "frame", "post", "wall", "window", "door", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(S * 960 + UP * 640, UP * 120, 104, UP),
    "january": look(M(11, 0.86, 126, 14)[0], M(1, 0, 90, 10)[0], 108, M(0, 0, 0, 0)[1]),
    "april": look(M(3, 0.7, 120, 20)[0], M(5, 0, 90, 10)[0], 108, M(4, 0, 0, 0)[1]),
    "summer": look(M(6, 0.2, 170, 380)[0], M(6, 0, 90, 0)[0], 104, M(6, 0, 0, 0)[1]),
    "october": look(M(8, 0.86, 120, 10)[0], M(10, 0, 100, 10)[0], 108, M(9, 0, 0, 0)[1]),
    "far": look(S * 900 - UP * 640 + F * 260, -UP * 120, 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Rails", "cytoplasm": ("Petal", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 3), ("Squirrel", "Space", 2), ("Raccoon", "Mass", 2), ("Babirusa", "Charge", 4), ("Mouse", "Mass", 4))]
HIVES = []

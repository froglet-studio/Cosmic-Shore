"""A whole town washed and pegged out to dry on a line between two mountains.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyaretobehungoutontuesdays"
SEED = 4606
NAME = "It Will Have Shrunk a Bit"
DESCRIPTION = "It was the mud that did it. They took it down to the river, one street at a time, and gave it a good scrub, and wrung out the church. Now it is all up there in the wind by its roofs, with a peg at each end, and the people have stayed in, so there is a lot of leaning out of the window. The town hall has gone rather pink. It has got to be in before the dew. Fly along under the line between the front doors."
ORIGIN = {
    "maker": "some people who are good at pegs",
    "today": "one town, one river, one line",
    "needs": "a warmer wind",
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


E0 = 0.98                                                         # how far along to each of the mountains


def rise(d):
    t = math.atan2(d @ F, d @ UP)
    z = math.asin(max(-1.0, min(1.0, d @ S))) * R
    river = smooth(66, 30, abs(z - 235 - 40 * math.sin(3 * t))) * 16
    return R + 22 + 12 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z)) - river


def peg_top(e):
    p, d, f, s = at_(E0 * e, 0, 0)
    return d * (R + 470)


LINES = (-96, 0, 96)


def rope(q, z):
    """q from one mountain to the other"""
    a, b = peg_top(-1), peg_top(1)
    c = a + (b - a) * q + S * z * (0.35 + 0.65 * math.sin(math.pi * q))
    return c + UP * (212 * math.sin(math.pi * q) - 46 * math.sin(math.pi * q) ** 2)


def mountains(w):
    for e in (-1, 1):
        p, d, f, s = at_(E0 * e, 0, 0)
        b = d * (R + 8)
        for h in range(11):
            r0 = 205 * (1 - h / 11) ** 0.9 + 12
            y = 20 + 41 * h
            m = max(6, int(math.tau * r0 / 43))
            for j in range(m):
                q = math.tau * (j + 0.5 * (h % 2)) / m
                o = f * math.cos(q) + s * math.sin(q)
                r = r0 * (1 + 0.13 * math.sin(3 * q + h * 0.5 + e))
                snow = h > 7 or (h == 7 and j % 2)
                w.part = "snow" if snow else "rock"
                w.plate(b + d * y + o * r, W.unit(o + d * 0.45), np.cross(d, o), (43, 14, math.tau * r / m * 0.95), (W.BLUE if (j + h) % 4 else A) if snow else (B if (j + 2 * h) % 4 else (W.BLUE if h % 2 else C)))
        w.part = "hook"
        t = peg_top(e)
        for i in range(6):
            a = math.pi * (i + 0.5) / 5
            w.plate(t + d * (4 + 24 * math.sin(a)) - f * e * 24 * math.cos(a), s, W.unit(d * math.cos(a) + f * e * math.sin(a)), (12, 12, 17), C)
        for h in range(2):
            w.plate(t - d * (14 + 24 * h), f, d, (17, 17, 24), C)
    w.part = "line"
    for z in LINES:
        n = 34
        for i in range(n):
            a, c = rope(i / n, z), rope((i + 1) / n, z)
            stick(w, a, c, 6, 6, W.BLUE if i % 4 else A)


def hung(w):
    n = 0
    for k, z in enumerate(LINES):
        for i in range(9):
            q = 0.13 + 0.092 * i + 0.02 * (k == 1)
            p = rope(q, z)
            f = W.unit(rope(q + 0.01, z) - rope(q - 0.01, z))
            u = W.unit(UP - f * (UP @ f))
            blow = 0.16 * math.sin(1.9 * i + 2 * k)
            u = W.unit(u + S * blow)
            s = np.cross(u, f)
            n += 1
            church = k == 1 and i == 4
            hall = k == 0 and i == 5
            fl = 1 + (n * 5) % 3 % 2 + (1 if hall else 0)
            m = 0.92 if not hall else 1.05
            top = p - u * 26
            hue = C if hall else (B, W.BLUE, A, W.BLUE, B)[n % 5]
            tile = (C, C, B)[n % 3] if not hall else B
            w.part = "peg"
            for e in (-1, 1):
                w.plate(p + f * 31 * e * m - u * 4, s, u, (11, 15, 32), C if n % 2 else A)
            if church:                                            # they wrung it out
                w.part = "church"
                for h in range(5):
                    a = 0.17 * h
                    g = f * math.cos(a) + s * math.sin(a)
                    hoop(w, top - u * (18 + 26 * h), u, g, 9 + 5.4 * h, 4, 26, 8, (C,), tilt=0.22, off=0.5)
                for h in range(5):
                    a = 0.85 + 0.17 * h
                    g = f * math.cos(a) + s * math.sin(a)
                    hoop(w, top - u * (150 + 34 * h), u, g, 33, 4, 33, 9, (B, W.BLUE), off=0.5)
                w.part = "drip"
                for h in range(5):
                    w.plate(top - u * (322 + 27 * h) + f * 14 * math.sin(2 * h), f, u, (6, 6, 17), A)
                continue
            w.part = "roof"
            for e in (-1, 1):
                w.plate(top + (f * 0 + s * 23 * e - u * 14) * m, W.unit(u + s * 0.75 * e), f, (56 * m, 9, 98 * m), tile)
            base = top - u * (38 + 48 * fl) * m
            w.part = "door"
            for e in (-1, 1):
                w.plate(base + (s * 41 * e + f * 0 + u * 22) * m, s, u, (19 * m, 6, 40 * m), A if hue != A else C)
            w.part = "window"
            for h in range(fl):
                for e in (-1, 1):
                    for x in (-27, 27):
                        w.plate(base + (s * 41 * e + f * x + u * (28 + 48 * h)) * m, s, u, (17 * m, 6, 24 * m), C if hue != C else A)
            w.part = "house"
            for h in range(fl):
                for e in (-1, 1):
                    w.plate(base + (s * 32 * e + u * (25 + 48 * h)) * m, s, f, (46 * m, 9, 86 * m), hue)
                    w.plate(base + (f * 41 * e + u * (25 + 48 * h)) * m, f, s, (46 * m, 9, 52 * m), hue)
            w.part = "neighbour"                                  # there is a lot of leaning out
            if n % 3 == 0:
                e = 1 if n % 2 else -1
                person(w, base + (s * 45 * e + f * 27 + u * (48 * fl - 38)) * m, W.unit(u + s * e * 0.6), s * e, (C, A)[n % 2], B, (1.8, 2.6), 0.4)
            w.part = "drip"
            if n % 2:
                for h in range(3):
                    w.plate(base - u * (20 + 34 * h) + f * 21 * math.sin(3 * h + n), f, u, (6, 6, 17), A)


def below(w):
    w.part = "washer"                                             # one street at a time
    for i in range(12):
        t = -0.75 + 0.135 * i
        z = 235 + 40 * math.sin(3 * t) + (74 if i % 2 else -74)
        p, d, f, s = at_(t, z, 0)
        c = d * rise(d)
        g = s if i % 2 == 0 else -s
        w.part = "washer"
        person(w, c, d, g, (C, B, A)[i % 3], (A, C, W.BLUE)[i % 3], (1.3, 1.3), 1.0)
        w.part = "tub"
        q = c + g * 46
        hoop(w, q + d * 15, d, f, 25, 9, 27, 7, (C, W.BLUE), tilt=-0.15)
        for j in range(4):
            a = 1.6 * j
            hoop(w, q + d * (31 + 6 * (j % 2)) + (f * math.cos(a) + s * math.sin(a)) * 11, d, f, 8, 5, 9, 4, (W.BLUE,))
    w.part = "ladder"
    for e in (-1, 1):
        a = at_(0.3 * e, -30 * e, 0)[0]
        a = W.unit(a) * rise(W.unit(a))
        b = rope(0.5 + 0.13 * e, LINES[1] - 30 * e) - UP * 150
        for g in (-1, 1):
            for h in range(8):
                stick(w, a + S * 14 * g + (b - a) * h / 8, a + S * 14 * g + (b - a) * (h + 1) / 8, 7, 7, C)
        for h in range(11):
            w.plate(a + (b - a) * (h + 0.5) / 11, UP, S, (6, 6, 22), W.BLUE)
    w.part = "gap"                                                # and there is where it goes back
    for i in range(27):
        t, z = -0.52 + 0.13 * (i % 9), -150 + 95 * (i // 9)
        if i % 9 in (2, 6):
            continue
        p, d, f, s = at_(t, z, 0)
        c = d * (rise(d) + 5)
        for g in range(4):
            o = f * math.cos(math.pi * g / 2) + s * math.sin(math.pi * g / 2)
            w.plate(c + o * 27, d, np.cross(d, o), (10, 8, 46), C if i % 2 else B)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.62 or abs(z - 235 - 40 * math.sin(3 * t)) < 80 or max(d @ at_(E0)[1], d @ at_(-E0)[1]) > 0.88

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h in range(3):
            hoop(w, c + d * (36 + 23 * h), d, f, (25, 17, 8)[h], (7, 6, 4)[h], 25, 7, (B, B, W.BLUE) if k % 2 else (A, A, W.BLUE), tilt=0.75)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z - 235 - 40 * math.sin(3 * t)) < 46:
            return ("river", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("land", (C, W.BLUE, A, C, B)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 2) * 5) % 2 else ((C, A, B)[int(q * 3 / math.tau) % 3], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hung(w)
    mountains(w)
    below(w)
    core(w)
    air.fill(w, "sock", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="broom")
    land.first(w, "peg", "neighbour", "door", "window", "church", "roof", "house", "drip", "hook", "line", "snow", "rock", "washer", "tub", "ladder", "gap", "tree", "river", "land", "core", "core")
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
    "whole": look(-S * 1010 + UP * 860, UP * 700, 104, UP),
    "under": look(rope(0.16, 81) - UP * 205, rope(0.6, 48) - UP * 110, 106, UP),
    "up": look(G(-60, 60, -50), rope(0.5, 0) - UP * 60, 108, F),
    "line": look(rope(0.1, 0) + UP * 90, rope(0.5, 0), 104, UP),
    "river": look(at_(-0.95, 300, 130)[0], at_(0, 100, 260)[0], 106, UP),
    "far": look(S * 900 + F * 560 + UP * 800, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Cactushotel", "cytoplasm": ("Bubbles", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Mass", 4), ("Dachshund", "Space", 4), ("Snakefly", "Time", 4), ("Starling", "Charge", 5), ("Tipula", "Time", 4))]
HIVES = []

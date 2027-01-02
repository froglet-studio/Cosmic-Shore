"""A lift goes sideways through all the front rooms in the country.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sidewayslift"
SEED = 4671
NAME = "Do Not Get Up, We Are Only Passing"
DESCRIPTION = "It stops for a minute in each. There is a bell. They have been told to carry on with their tea. Some of them have put a cushion out for it. A boy has gone through three hundred front rooms with his nose on the glass and says they have all got the same clock. The man who works it says good evening every time, and mind the dog. In one of them there was an argument and it has had to be finished on the platform. They dust more than they did. Fly along the rails through wall after wall, over the tea, and out by the chimney of the last one."
ORIGIN = {
    "maker": "a man who says good evening every time",
    "today": "one lift, and it goes along",
    "needs": "mind the dog",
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


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


def rise(d):
    return R + 9


N, T0, STEP = 15, -1.95, 0.27                                     # so many front rooms, end to end
WIDE, HIGH = 172.0, 196.0


def rooms_(w):
    for i in range(N + 1):                                        # the walls in between, and it has gone through
        p, d, f, s = at_(T0 + STEP * i, 0, 0)
        for z in range(-4, 5):
            for h in range(4):
                x, y = 38.5 * z, 25 + 49 * h
                if abs(x) < 66 and h < 3:
                    continue
                w.part = "party"
                w.plate(p + s * x + d * y, f, d, (37.5, 11, 48), ((A, B, C)[i % 3]) if (z + h) % 3 else W.BLUE)
        w.part = "frame"
        for e in (-1, 1):
            for h in range(3):
                w.plate(p + s * 60 * e + d * (26 + 49 * h), s, d, (20, 10, 47), W.BLUE if h % 2 else C)
    for i in range(N):
        hue = (A, B, C)[i % 3]
        for j in range(3):
            t = T0 + STEP * (i + (j + 0.5) / 3)
            p, d, f, s = at_(t, 0, 0)
            L = STEP / 3 * (R + 90) * 0.93
            for e in (-1, 1):
                for h in range(4):
                    win = j == 1 and h in (1, 2) and (i + e) % 2 == 0
                    w.part = "pane" if win else "wall"
                    w.plate(p + s * WIDE * e + d * (25 + 49 * h), s, f, (47, 6 if win else 10, L), C if win else (hue if (h + j) % 3 else W.BLUE))
                w.part = "roof"
                for h in range(3):
                    if i == N - 1 and h == 2:
                        continue
                    w.plate(p + s * e * (155 - 56 * h) + d * (HIGH + 22 + 38 * h), W.unit(d + s * e * 0.68), f, (64, 10, L * 1.08), (B, C, A)[i % 3] if (h + j) % 4 else W.BLUE)
        chimney(w, i, hue)
        home_(w, i, hue)


def chimney(w, i, hue):
    if i % 2:
        return
    p, d, f, s = at_(T0 + STEP * i, 96, 0)
    w.part = "stack"
    for h in range(3):
        w.plate(p + d * (HIGH + 62 + 33 * h), f, d, (38, 38, 32), W.BLUE if h % 2 else C)
    hoop(w, p + d * (HIGH + 168), d, f, 13, 6, 14, 22, (B,))


def home_(w, i, hue):
    """they have been told to carry on with their tea"""
    t = T0 + STEP * (i + 0.5)
    e = (-1) ** i
    p, d, f, s = at_(t, 126 * e, 0)
    n = -s * e
    w.part = "sofa"
    sc = (B, C, A)[i % 3]
    w.plate(p + d * 20, d, f, (40, 26, 92), sc)
    w.plate(p + d * 46 - n * 22, n, f, (46, 13, 92), sc)
    for g in (-1, 1):
        w.plate(p + d * 32 + f * 52 * g, f, n, (32, 13, 42), W.BLUE)
    w.part = "man"
    for g in (-1, 1):
        person(w, p + d * 12 + f * 23 * g + n * 6, d, n, (C, A, W.BLUE)[(i + g) % 3], (A, B, C)[(i + g) % 3], (1.2, 1.2) if i != 6 else (2.6, 2.6), 0.78)
    q = p + n * 48
    w.part = "tea"
    w.plate(q + d * 25, d, f, (28, 6, 48), W.BLUE)
    for g in (-1, 1):
        w.plate(q + d * 12 + f * 18 * g, f, d, (6, 6, 20), C)
    for g in range(3):
        w.plate(q + d * 33 + f * (14 * g - 14), d, f, (9, 9, 9), (C, A, B)[g])
    p, d, f, s = at_(t, -(WIDE - 13) * e, 0)                      # and they have all got this clock
    n = s * e
    w.part = "fire"
    for g in (-1, 1):
        w.plate(p + d * 36 + f * 34 * g, n, d, (17, 17, 66), W.BLUE)
    w.plate(p + d * 76, n, f, (13, 26, 94), C)
    w.plate(p + d * 26 + n * 2, n, d, (42, 8, 42), C if i % 2 else B)
    w.part = "clock"
    hoop(w, p + d * 98 + n * 6, n, d, 13, 7, 13, 9, (C,), tilt=9)
    w.plate(p + d * 98 + n * 6, n, d, (15, 6, 15), W.BLUE)
    w.part = "dog"
    if i % 3 == 1:
        c = p + n * 52 + f * 36
        w.plate(c + d * 20, d, f, (17, 17, 34), B if hue != B else C)
        w.plate(c + d * 33 + f * 20, d, f, (14, 14, 17), B if hue != B else C)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + d * 6 + f * 12 * a + n * 6 * b, f, d, (5, 5, 11), W.BLUE)
    w.part = "lamp"
    p, d, f, s = at_(t + STEP * 0.36, 138 * e, 0)
    for h in range(2):
        w.plate(p + d * (24 + 44 * h), f, d, (6, 6, 42), W.BLUE)
    hoop(w, p + d * 100, d, f, 17, 7, 24, 6, (C,), tilt=-0.4)


def lift(w):
    """we are only passing"""
    for i in range(62):
        t = T0 - 0.12 + (STEP * N + 0.24) * (i + 0.5) / 62
        p, d, f, s = at_(t, 0, 0)
        w.part = "rail"
        for e in (-1, 1):
            w.plate(p + s * 27 * e + d * 5, d, f, (7, 9, (STEP * N + 0.24) / 62 * (R + 12) * 0.95), C)
        w.part = "sleeper"
        w.plate(p + d * -1, d, s, (13, 5, 82), W.BLUE)
    for t, hue in ((T0 + STEP * 7.5, C),):
        p, d, f, s = at_(t, 0, 0)
        w.part = "car"
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(p + f * 47 * a + s * 45 * b + d * 74, f, d, (9, 9, 122), hue)
        for y, h2 in ((14, W.BLUE), (138, hue)):
            for b in (-1, 1):
                w.plate(p + s * 23 * b + d * y, d, f, (44, 8, 98), h2)
        for a in (-1, 1):
            for k in range(5):
                w.plate(p + f * 47 * a + s * (15 * k - 30) + d * 46, f, d, (4, 4, 50), W.BLUE)
        w.part = "man"
        person(w, p + d * 19 + s * 22 - f * 14, d, f, W.BLUE, B, (0.4, 2.7), 0.85)
        person(w, p + d * 19 - s * 20 + f * 12, d, -s, A, C, (0.4, 0.4), 0.6)
        person(w, p + d * 19 - s * 18 - f * 25, d, f, B, C, (0.5, 1.3), 0.8)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return T0 - 0.2 < t < T0 + STEP * N + 0.2 and abs(z) < 262

    def put(k, d, x, z):
        f = turned(d, S * (1 if d @ S < 0 else -1) + F * 0.1)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (W.BLUE, B, A)[k // 3 % 3], C, 1 + k % 2, 1.0)
        elif k % 3 == 1:                                          # waiting for it, on the platform
            w.part = "man"
            person(w, c + d * 3, d, f, (A, C, B)[k // 3 % 3], (C, B, W.BLUE)[k // 3 % 3], (0.4, 2.4), 0.95)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 31), (2, 19)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if T0 < t < T0 + STEP * N and abs(z) < 168:
            k = int((t - T0) / STEP)
            return ("carpet", (B, A, C)[k % 3] if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("land", (A, B, C, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, B, C)[int(q * 15 / math.tau) % 3] if abs(lat) < 0.5 else W.BLUE if int((lat + 2) * 6) % 2 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lift(w)
    rooms_(w)
    rest(w)
    core(w)
    air.fill(w, "case", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "dog", "clock", "tea", "man", "lamp", "sofa", "fire", "car", "rail", "sleeper", "pane", "frame", "party", "wall", "stack", "roof", "window", "door", "house", "tree", "carpet", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 760 - F * 240, UP * 460, 104, UP),
    "along": look(at_(-1.82, 0, 84)[0], at_(-1.0, 0, 80)[0], 108, at_(-1.4)[1]),
    "room": look(at_(-0.68, 30, 110)[0], at_(-0.42, -120, 50)[0], 106, at_(-0.55)[1]),
    "car": look(at_(-0.30, 4, 150)[0], at_(0.08, 0, 70)[0], 104, at_(-0.1)[1]),
    "doors": look(at_(1.2, 0, 96)[0], at_(1.9, 0, 84)[0], 108, at_(1.5)[1]),
    "roofs": look(at_(2.05, 190, 400)[0], at_(1.3, 0, 240)[0], 104, at_(1.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Oneofyoumustgetout", "cytoplasm": ("Kitchen", "even"), "sky": "Onthree"}
FLORA = [
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kangaroo", "Charge", 2), ("Deathstalker", "Mass", 4), ("Hornet", "Time", 4), ("Cockroach", "Time", 3), ("Bactrianus", "Space", 2))]
HIVES = []

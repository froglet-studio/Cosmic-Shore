"""All the weather is kept in a zoo, and it is feeding time.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "weatherzoo"
SEED = 4665
NAME = "Do Not Put Your Hand in With the Fog"
DESCRIPTION = "The thunder has got the big cage with the double door. Fog is in with the drizzle and they have not been told apart. Somebody has let a child ride on a breeze. The hail is a nocturnal house and you have to wear a hat. There is a very old heat wave asleep on a rock. The keeper has a bucket of leaves for the wind. One cage is empty and it says Back Soon and everyone is looking at the sky. The frost has pressed its hand on the glass. Fly along between the cages, through the one that is empty, and over the pool with the wave in it."
ORIGIN = {
    "maker": "a keeper, with a bucket of leaves",
    "today": "all the weather there is, less one",
    "needs": "whoever left that door open",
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
    return R + 9 + 6 * math.sin(6 * (d @ X)) * math.cos(6 * (d @ Z))


def cage(w, t, e, k, kind):
    """do not put your hand in"""
    p, d, f, s = at_(t, 168 * e, 0)
    n = -s * e
    c = p - d * 2
    w.part = "bar"
    hue = (B, C, A)[k % 3]
    for a, v, m in ((n, f, 7), (-n, f, 5), (f, n, 4), (-f, n, 4)):
        for i in range(m):
            x = 122.0 * ((i + 0.5) / m - 0.5) * 1.12
            if kind == 6 and a is n and i in (2, 3, 4):           # somebody has left that open
                continue
            w.plate(c + a * 68 + v * x + d * 78, a, d, (5, 5, 136), hue)
        for y in (6, 150):
            w.plate(c + a * 68 + v * 0 + d * y, a, v, (12, 12, 132), W.BLUE)
    w.part = "lid"
    for i in range(3):
        w.plate(c + f * (45 * i - 45) + d * 162, d, n, (43, 7, 140), hue if i != 1 else W.BLUE)
    w.part = "card"
    w.plate(c + n * 84 + f * 88 + d * 40, W.unit(n + d * 0.4), f, (24, 6, 38), C)
    w.plate(c + n * 84 + f * 88 + d * 16, n, d, (6, 6, 28), W.BLUE)
    w.part = "beast"
    if kind == 0:                                                 # it is quite friendly really
        for i in range(5):
            a = 1.26 * i
            hoop(w, c + d * (102 + 8 * math.sin(2 * i)) + (f * math.cos(a) + n * math.sin(a)) * 27, d, f, 19, 7, 22, 15, (B, W.BLUE), tilt=0.5)
        for i in range(3):
            q = c + f * (26 * i - 26) + d * 72
            for h in range(3):
                w.plate(q - d * 21 * h + f * 5 * (-1) ** h, n, W.unit(d + f * 0.7 * (-1) ** h), (8, 5, 25), C)
    elif kind == 1:                                               # fog, or it may be drizzle
        for h in range(5):
            for i in range(3):
                w.plate(c + d * (22 + 27 * h) + f * (38 * i - 38 + 9 * (-1) ** h) + n * 14 * math.sin(2 * i + h), d, f, (74, 5, 34), W.BLUE if (h + i) % 3 else A)
    elif kind == 2:                                               # wear a hat
        for i in range(34):
            w.plate(c + f * 48 * math.sin(2.4 * i) + n * 46 * math.cos(3.7 * i) + d * (10 + 4 * i), W.unit(d + f * math.sin(i)), n, (11, 11, 11), W.BLUE if i % 3 else A)
    elif kind == 3:                                               # and that is why there are leaves
        for i in range(30):
            a, y = 0.62 * i, 14 + 4.4 * i
            r = 14 + 0.26 * y
            o = f * math.cos(a) + n * math.sin(a)
            w.plate(c + o * r + d * y, W.unit(o + d * 0.5), W.unit(np.cross(d, o) + d * 0.2), (13, 5, 20), (C, A)[i % 2])
    elif kind == 4:                                               # it is very old, and asleep
        for i in range(4):
            w.plate(c + f * (32 * i - 48) + d * (17 + 6 * (i % 2)), W.unit(d + f * 0.3 * (-1) ** i), n, (34, 26, 78), B)
        for i in range(11):
            x = 11.0 * (i - 5)
            for j in range(3):
                w.plate(c + f * x + n * (26 * j - 26) + d * (48 + 11 * math.sin(0.9 * i)), W.unit(d - f * 0.8 * math.cos(0.9 * i)), n, (13, 7, 25), C)
    elif kind == 5:                                               # it has pressed its hand on the glass
        for i in range(6):
            a = math.pi / 3 * i
            o = d * math.cos(a) + f * math.sin(a)
            v = np.cross(n, o)
            w.plate(c + n * 44 + d * 78 + o * 34, n, o, (8, 7, 48), W.BLUE)
            for g in (-1, 1):
                w.plate(c + n * 44 + d * 78 + o * 42 + v * 12 * g, n, W.unit(o + v * g), (6, 6, 22), A)
    elif kind == 7:                                               # and one has been drawn by children
        for j, hue2 in enumerate((C, A, B)):
            r = 58 - 13 * j
            for i in range(9):
                a = math.pi * (i + 0.5) / 9
                o = f * math.cos(a) + d * math.sin(a)
                w.plate(c + d * 30 + o * r, o, np.cross(n, o), (30, 9, math.pi * r / 9 * 1.0), hue2)


def aviary(w):
    """double doors, for the thunder"""
    for i in range(9):
        t = 1.18 + 0.105 * i
        big = 218 * math.sqrt(max(0.12, 1 - ((i - 4) / 5.2) ** 2))
        for h in range(13):
            a = -1.62 + 3.24 * (h + 0.5) / 13
            if i in (0, 8) and abs(a) < 0.45 and False:
                continue
            p, d, f, s = at_(t, 0, 20)
            o = d * math.cos(a) + s * math.sin(a)
            w.part = "rib"
            w.plate(p + o * big, o, np.cross(o, f), (15, 13, 3.24 * big / 13 * 0.96), C if h % 3 else W.BLUE)
            if h % 2 == 0 and i < 8:
                p2 = at_(t + 0.0525, 0, 20)[0]
                b2 = 218 * math.sqrt(max(0.12, 1 - ((i + 0.5 - 4) / 5.2) ** 2))
                w.plate(p2 + o * b2, o, f, (9, 9, 46), W.BLUE)
    p, d, f, s = at_(1.6, 0, 170)
    w.part = "thunder"
    for i in range(11):
        a = 2.4 * i
        c = p + (f * math.cos(a) * 1.3 + s * math.sin(a)) * 25 * math.sqrt(i) + d * 14 * math.sin(1.7 * i)
        hoop(w, c, d, f, 27, 8, 26, 21, (B, B, W.BLUE), tilt=0.5 * (-1) ** i)
    for k in range(5):
        c = p + f * (42 * k - 84) + s * 40 * (-1) ** k - d * 40
        for h in range(4):
            w.plate(c - d * 29 * h + s * 9 * (-1) ** h, f, W.unit(d + s * 0.7 * (-1) ** h), (13, 7, 34), C)


def pool(w):
    """and there is only the one in it"""
    p, d, f, s = at_(-1.95, 0, 0)
    c = d * R
    w.part = "pool"
    for i in range(8):
        for j in range(8):
            x, z = 42 * (i - 3.5), 42 * (j - 3.5)
            if math.hypot(x, z) > 168:
                continue
            w.plate(c + f * x + s * z + d * 24, d, f, (40, 8, 40), A if (i + j) % 4 else W.BLUE)
    hoop(w, c + d * 27, d, f, 186, 30, 38, 24, (W.BLUE, C), tilt=0.1)
    w.part = "wave"
    for i in range(12):
        a = -0.6 + 0.36 * i
        r = 74 - 4.6 * i
        q = c + d * (102 - r * math.cos(a)) + f * r * math.sin(a) - f * 20
        v = W.unit(f * math.cos(a) + d * math.sin(a))
        for j in range(5):
            w.plate(q + s * (36 * j - 72), np.cross(v, s), s, (max(12, 0.36 * r), 8, 34), (A if i < 9 else W.BLUE) if (i + j) % 5 else W.BLUE)


def visitors(w):
    for i in range(24):
        t = -1.55 + 0.116 * i
        p, d, f, s = at_(t, 50 * (-1) ** i + 16 * math.sin(3 * i), -4)
        g = W.unit(s * (-1) ** i + f * 0.5 * math.sin(2 * i))
        w.part = "man"
        person(w, p, d, g, (C, A, W.BLUE, B)[i % 4], (B, C, A)[i % 3], ((0.4, 0.4), (2.0, 0.4), (2.7, 0.4))[i % 3], 0.95 if i % 4 else 0.6)
    p, d, f, s = at_(-1.62, 0, -4)
    w.part = "man"
    person(w, p, d, f, B, C, (0.9, 0.3), 1.3)
    w.part = "bucket"
    hoop(w, p + s * 42 + d * 34, d, f, 15, 7, 26, 7, (W.BLUE, C), tilt=-0.2)
    for h in range(4):
        w.plate(p + s * 42 + d * (52 + 6 * h) + f * 5 * (-1) ** h, W.unit(d + f * 0.3 * h), s, (13, 5, 17), (C, A)[h % 2])
    p, d, f, s = at_(-0.3, 0, 128)                                # somebody has let a child ride on this
    w.part = "breeze"
    for j in range(3):
        for i in range(9):
            x = 24 * (i - 4)
            w.plate(p + f * x + s * (22 * j - 22) + d * 9 * math.sin(0.8 * i + j), W.unit(d - f * 0.3 * math.cos(0.8 * i + j)), f, (8, 5, 24), A if j != 1 else W.BLUE)
    w.part = "man"
    person(w, p + d * 15, d, f, C, B, (2.7, 2.7), 0.6)


def zoo(w):
    order = (3, 1, 2, 5, 4, 0, 7, 6, 1, 3, 5, 2, 0, 4, 6, 7, 2, 3, 4, 1, 0, 5)
    for i in range(11):
        for e in (-1, 1):
            k = 2 * i + (e > 0)
            cage(w, -1.46 + 0.262 * i * 0.94, e, k, order[k])


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -2.42 < t < 2.2 and abs(z) < 300

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 0:
            home(w, d, f, (W.BLUE, B)[k // 4 % 2], C, 0.95, 1, C)
        else:                                                     # and none of these are moving
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 31), (2, 19)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -1.75 < t < 2.1 and abs(z) < 84:
            return ("path", C if (i + h) % 3 else W.BLUE, False, 0)
        return ("land", (A, B, C, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat - 0.35 * math.sin(3 * q)) < 0.14 else ((B if int((lat + 2) * 5) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    visitors(w)
    aviary(w)
    pool(w)
    zoo(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "man", "bucket", "card", "beast", "breeze", "thunder", "wave", "rib", "bar", "lid", "pool", "tree", "window", "door", "house", "roof", "path", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 720 - F * 200, UP * 440, 104, UP),
    "walk": look(at_(-1.7, 0, 170)[0], at_(-0.8, 0, 90)[0], 106, at_(-1.2)[1]),
    "cages": look(at_(-0.1, 40, 110)[0], at_(0.35, -160, 80)[0], 106, at_(0.1)[1]),
    "thunder": look(at_(1.0, 0, 130)[0], at_(1.6, 0, 150)[0], 106, at_(1.3)[1]),
    "inside": look(at_(1.32, 60, 70)[0], at_(1.7, -20, 190)[0], 108, at_(1.5)[1]),
    "pool": look(at_(-1.5, 110, 230)[0], at_(-1.95, 0, 70)[0], 104, at_(-1.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Trellis", "cytoplasm": ("Oakfall", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Time", 4), ("Microraptor", "Mass", 4), ("Colugo", "Charge", 4), ("Tipula", "Space", 4), ("Quetzalcoatlus", "Charge", 2))]
HIVES = []

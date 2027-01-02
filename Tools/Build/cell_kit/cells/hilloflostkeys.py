"""Every key that was ever lost has gone to the same hill, and the locks have started coming to look.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hilloflostkeys"
SEED = 4694
NAME = "It Is Not Any of Those"
DESCRIPTION = "The keys got there first and lay down. The hill is made of them right through. The locks come up the road at night, front doors mostly, with the letter box open. A diary has got a very small one and cannot see. A castle has come and it is taking up all of the lane. They try each other and say sorry. There is one key as long as a street and nobody has ever dared ask. Sometimes there is a click and the whole hill goes quiet. A piano is waiting, and a tin of sardines. Fly up the road with the doors, over the hill where it all glitters, and through the biggest keyhole."
ORIGIN = {
    "maker": "everybody, and it was in the other coat",
    "today": "one hill, and a queue of doors",
    "needs": "it to be the one for the diary",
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
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 10 + 212 * (1 - smooth(0.06, 0.62, a)) ** 1.15


def key(w, c, u, v, k, hue, part="key"):
    """it is not any of those"""
    s = np.cross(u, v)
    w.part = part
    hoop(w, c - v * 22 * k, u, v, 13 * k, 7, 13 * k, 7 * k, (hue,), tilt=9)
    n = 2 if k < 2 else 6
    for i in range(n):
        L = 44 * k / n
        w.plate(c + v * (-6 * k + L * (i + 0.5)), u, v, (8 * k, 8 * k, L * 0.94), hue)
    for i in range(2):
        w.plate(c + v * (22 + 12 * i) * k + s * (11 - 1.5 * i) * k, u, s, (7 * k, 7 * k, (13 - 3 * i) * k), hue)


def hill(w):
    """they got there first, and lay down"""
    for k in range(250):
        a = 0.62 * math.sqrt((k + 1.5) / 251)
        q = 2.39996 * k
        d = UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a)
        if abs(math.atan2(d @ F, d @ UP) + 0.2) < 0.07 and abs(d @ S) < 0.36:
            continue
        c = d * (rise(d) + 18)
        t = turned(d, F * math.cos(3.1 * k) + S * math.sin(3.1 * k))
        n = W.unit(d + turned(d, UP) * -0.75 * smooth(0.1, 0.4, a))
        key(w, c, n, turned(n, t), 0.95 + 0.25 * ((k * 0.618) % 1), (C, W.BLUE, C, A)[k % 4])
    d = W.unit(UP - F * 0.2)                                      # nobody has ever dared ask
    c = d * (rise(d) + 40)
    key(w, c + S * 20, W.unit(d), S, 5.4, C, "great")


def door(w, c, u, f, k, hue, nob):
    """it has come with the letter box open"""
    s = np.cross(u, f)
    w.part = "door_"
    for e in (-1, 1):
        for h in range(3):
            w.plate(c + (s * 15.5 * e + u * (30 + 37 * h)) * k, f, u, (29 * k, 9 * k, 35 * k), hue)
    w.part = "knob"
    w.plate(c + (u * 62 + f * 8) * k, f, s, (9 * k, 6 * k, 24 * k), W.BLUE)
    w.plate(c + (u * 58 + s * 23 + f * 9) * k, f, u, (8 * k, 9 * k, 8 * k), nob)
    w.plate(c + (u * 45 + s * 23 + f * 8) * k, f, u, (6 * k, 6 * k, 10 * k), W.BLUE)
    w.part = "foot"
    for e in (-1, 1):
        w.plate(c + (s * 13 * e + u * 5 + f * 8) * k, u, f, (13 * k, 8 * k, 24 * k), nob)


def queue(w):
    """front doors, mostly"""
    n = 0
    for k in range(24):
        t = 0.66 + 0.082 * k
        for e in ((-1, 1) if k % 3 else (0,)):
            if 0.98 < t < 1.36 and e >= 0:                        # a castle has come
                continue
            n += 1
            p, d, f, s = at_(t, 46 * e + 9 * math.sin(3 * k))
            c = d * (rise(d) + 1)
            v = W.unit(d - s * 0.07 * (-1) ** k)
            door(w, c, v, turned(v, -f), 0.86 + 0.3 * ((n * 0.37) % 1), (B, A, C, B, W.BLUE)[n % 5], (C, C, A, W.BLUE, B)[n % 5])


def callers(w):
    p, d, f, s = at_(1.17, 86, 0)                                 # it is taking up all of the lane
    w.part = "castle"
    for e in (-1, 1):
        for h in range(5):
            hoop(w, p + s * 74 * e + d * (22 + 40 * h), d, f, 38, 10, 37, 11, (B,) if h % 2 else (B, W.BLUE), tilt=0)
        for a in range(5):
            o = f * math.cos(a * 1.257) + s * math.sin(a * 1.257)
            w.plate(p + s * 74 * e + d * 224 + o * 36, o, d, (20, 11, 22), B)
    for i in range(3):
        w.plate(p + s * 31 * (i - 1) + d * 158, f, s, (76, 13, 30), W.BLUE)
    w.part = "bars"
    for i in range(5):
        for h in range(2):
            w.plate(p + s * 14 * (i - 2) + d * (32 + 56 * h), f, d, (6, 7, 54), C)
    p, d, f, s = at_(1.62, -150, 0)                               # a piano is waiting
    c = d * (rise(d) + 2)
    w.part = "piano"
    for i in range(3):
        w.plate(c + s * 36 * (i - 1) + d * 58, f, d, (34, 32, 88), A)
        w.plate(c + s * 36 * (i - 1) - f * 34 + d * 56, d, s, (28, 9, 34), W.BLUE)
    p, d, f, s = at_(1.9, 150, 0)                                 # and a tin of sardines
    c = d * (rise(d) + 2)
    w.part = "tin"
    for e in (-1, 1):
        w.plate(c + s * 44 * e + d * 20, s, f, (34, 8, 116), W.BLUE)
        w.plate(c + f * 62 * e + d * 20, f, s, (34, 8, 78), W.BLUE)
    for i in range(4):
        w.plate(c + s * (18 * i - 27) + d * 22, d, f, (15, 13, 98), A if i % 2 else C)
    p, d, f, s = at_(0.75, -132, 0)                               # the diary cannot see
    c = d * (rise(d) + 2)
    w.plate(c + d * 27, f, d, (36, 16, 46), C)
    w.plate(c + d * 27 - f * 11, f, d, (9, 7, 11), W.BLUE)


def keyhole(w):
    """and the biggest one of all has only come to have a look"""
    p, d, f, s = at_(2.45, 0, 0)
    c = d * (R + 8)
    w.part = "plate_"
    for i in range(-5, 6):
        for h in range(10):
            x, y = 42 * i, 22 + 42 * h
            hole = math.hypot(x, y - 262) < 74 or (y < 262 and y > 66 and abs(x) < 30 + (262 - y) * 0.2)
            if hole or (abs(i) == 5 and h in (0, 9)):
                continue
            edge = math.hypot(x, y - 262) < 122 or (66 < y < 262 and abs(x) < 92)
            w.plate(c + s * x + d * y, f, d, (39, 22, 39), C if edge else (B if (i + h) % 4 else W.BLUE))
    w.part = "knob"
    for e in (-1, 1):
        for y in (60, 360):
            hoop(w, c + s * 168 * e + d * y - f * 15, f, d, 13, 6, 15, 9, (A,), tilt=9)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.78 or (abs(z) < 235 and 0.4 < t < 2.75)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:                                            # they would like to be let in as well
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1 + k % 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 26), (1, 20), (2, 12)):
                hoop(w, c + d * (32 + 24 * h), d, f, r, 7, 27, 8, (A, A, W.BLUE), tilt=0.6)
            w.plate(c + d * 12, f, d, (10, 10, 22), C)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if d @ UP > 0.82:
            return ("heap", B if (i + h) % 3 else W.BLUE, False, 0)
        if abs(z) < 82 and t > 0:
            return ("road", W.BLUE, False, 0)
        return ("land", (A, B, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if (abs(math.sin(q / 2)) < 0.16 and lat < 0.25) or (abs(math.sin(q / 2)) < 0.3 and 0.1 < lat < 0.75) else (C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    callers(w)
    queue(w)
    keyhole(w)
    hill(w)
    rest(w)
    core(w)
    air.fill(w, "key", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="post")
    land.first(w, "knob", "foot", "door_", "bars", "castle", "piano", "tin", "great", "key", "plate_", "window", "door", "house", "roof", "tree", "heap", "road", "land", "core", "core")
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
    "whole": look(UP * 760 + F * 700 + S * 420, UP * 420 + F * 160, 104, UP),
    "road": look(at_(2.05, 8, 100)[0], at_(1.2, 0, 90)[0], 106, at_(1.6)[1]),
    "hill": look(at_(0.78, -60, 270)[0], at_(-0.05, 0, 230)[0], 106, at_(0.4)[1]),
    "great": look(at_(-0.62, -190, 330)[0], at_(-0.2, 40, 240)[0], 104, at_(-0.4)[1]),
    "castle": look(at_(0.86, -20, 120)[0], at_(1.2, 90, 100)[0], 106, at_(1.0)[1]),
    "keyhole": look(at_(1.86, 0, 230)[0], at_(2.45, 0, 190)[0], 104, at_(2.15)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itwasbyatree", "cytoplasm": ("Pockets", "layers"), "sky": "Hewentthatway"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Groundsel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Anteater", "Time", 4), ("Phyllosoma", "Space", 4), ("Latimeria", "Mass", 4), ("Chlamydoselachus", "Charge", 4), ("Tapirus", "Mass", 2))]
HIVES = []

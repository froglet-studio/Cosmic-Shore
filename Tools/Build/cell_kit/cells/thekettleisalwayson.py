"""A hundred painted wagons drawn up on a hill for the horse fair, with a chimney smoking on every one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thekettleisalwayson"
SEED = 4455
NAME = "They Will Be Gone by Friday"
DESCRIPTION = "For fifty-one weeks this is an empty hill with some sheep on it. Then one evening the wagons begin to come up the lane, with round green roofs and gold on the wheels, and by morning there is a town here. It has got streets. Every wagon has a stove the size of a hat, and lace, and the best plates, which are only for looking at. They wash the horses in the river and run them up and down the road to show how well they go, and a horse is sold when two people slap hands. By Friday it is a hill again."
ORIGIN = {
    "maker": "people who are only here for a week",
    "today": "paint, brass and a very small stove",
    "needs": "one hill, and it has to be this one",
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


def horse(w, c, d, f, k, hue, trim, n, coat=None):
    # going as fast as it can
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "horse"
    for i in range(3):
        w.plate(at(-30 + 27 * i, 0, 60 + (2, 0, 3)[i]), d, f, ((24, 22, 25)[i] * k, (27, 25, 29)[i] * k, 26 * k), hue)
    w.plate(at(50, 0, 80), W.unit(f - d * 0.8), W.unit(d + f * 0.8), (16 * k, 19 * k, 40 * k), hue)
    w.plate(at(73, 0, 95), W.unit(d + f * 0.35), W.unit(f - d * 0.35), (14 * k, 15 * k, 34 * k), hue)
    w.part = "mane"
    w.plate(at(39, 0, 95), W.unit(d - f * 0.9), W.unit(d + f * 0.9), (6 * k, 10 * k, 38 * k), trim)
    w.plate(at(-58, 0, 63), W.unit(d + f * 0.4), W.unit(-f + d * 0.1), (8 * k, 8 * k, 36 * k), trim)
    w.part = "horse"
    a = (0.9, 0.5, -0.7, -1.0) if n % 2 else (-0.8, 1.0, 0.7, -0.5)
    for i, (x, z) in enumerate(((24, 8), (24, -8), (-32, 8), (-32, -8))):
        v = W.unit(-d * math.cos(a[i]) + f * math.sin(a[i]))
        p = at(x, z, 48)
        w.plate(p + v * 13 * k, np.cross(v, s), v, (9 * k, 10 * k, 25 * k), hue)
        g = W.unit(v - f * (0.9 if i < 2 else 0.2) * (1 if a[i] > 0 else 0.5))
        w.plate(p + (v * 26 + g * 12) * k, np.cross(g, s), g, (7 * k, 8 * k, 24 * k), trim)
    if coat is not None:                                          # it is wearing a tent
        w.part = "coat"
        for m in (-1, 1):
            for i in range(3):
                w.plate(at(-31 + 29 * i, m * 18, 49), W.unit(s * m + d * 0.15), f, (43 * k, 6 * k, 27.5 * k), coat if i % 2 == 0 else trim)


RIVER = 1.18                                                      # how far down the hill the river goes


def way(q):
    return F * math.cos(q) + S * math.sin(q)


def rise(d):
    p = math.acos(max(-1, min(1, d @ UP)))
    return R + 8 + 118 * smooth(1.05, 0.0, p) - (0 if abs(p - RIVER) > 0.085 else 8) + 5 * math.sin(7 * (d @ F)) * math.sin(6 * (d @ S))


def wagon(w, d, f, k, hue, trim, wheel, n):
    s = np.cross(d, f)
    c = d * (rise(d) + 4)

    def at(x, y, z):
        return c + (f * x + d * y + s * z) * k
    w.part = "wheel"
    for x, r in ((-34, 21), (34, 16)):
        for g in (-1, 1):
            p = at(x, r + 1, 31 * g)
            hoop(w, p, s, d, (r - 3) * k, 9, 7 * k, 5 * k, (wheel,))
            w.plate(p, s, d, (5 * k, 5 * k, (2 * r - 13) * k), C if wheel != C else W.BLUE)
    w.part = "body"
    for g in (-1, 1):
        for x in range(2):
            w.plate(at(25 * (2 * x - 1), 55, 25 * g), W.unit(s * g - d * 0.18), f, (41 * k, 6 * k, 47 * k), hue)
        w.part = "gold"
        w.plate(at(0, 38, 29 * g), W.unit(s * g - d * 0.18), f, (5 * k, 5 * k, 96 * k), trim)
        w.plate(at(0, 74, 34 * g), W.unit(s * g - d * 0.18), f, (6 * k, 5 * k, 98 * k), trim)
        w.plate(at(8, 57, 31 * g), W.unit(s * g - d * 0.18), d, (18 * k, 4 * k, 20 * k), C if hue != C else A)
        w.part = "body"
    w.plate(at(-48, 58, 0), f, d, (50 * k, 6 * k, 44 * k), hue)
    w.part = "door"
    w.plate(at(49, 56, 0), f, d, (20 * k, 5 * k, 44 * k), trim)
    for m in range(3):
        w.plate(at(60 + 11 * m, 30 - 10 * m, 0), d, s, (10 * k, 4 * k, 24 * k), W.BLUE)
    w.part = "bow"                                                # as round as a loaf, and green
    for m in range(5):
        q = math.pi * (m + 0.5) / 5
        v = s * math.cos(q) + d * math.sin(q)
        for x in range(2):
            w.plate(at(29 * (2 * x - 1), 78, 0) + (s * math.cos(q) * 35 + d * math.sin(q) * 33) * k, v, f, (21 * k, 6 * k, 56 * k), A)
    w.part = "stove"
    stick(w, at(-20, 106, 17), at(-20, 134, 17), 8 * k, 8 * k, C if trim != C else B)
    w.plate(at(-20, 137, 17), d, f, (13 * k, 5 * k, 13 * k), B)
    w.part = "smoke"
    for m in range(3):
        w.plate(at(-24 - 13 * m, 152 + 19 * m, 17 + 8 * math.sin(n + m)), W.unit(d + f * 0.4 * math.sin(m + n)), W.unit(f + s * math.cos(m + n)), ((9 + 3 * m) * k, 6 * k, (12 + 3 * m) * k), W.BLUE)


def camp(w):
    n = 0
    wagon(w, UP, turned(UP, F), 1.75, C, B, C, 0)
    for ring, (p, m) in enumerate(((0.36, 8), (0.60, 13), (0.84, 18), (1.52, 17), (1.86, 15))):
        for k in range(m):
            if ring < 3 and (k + 0.5) / m * math.tau % math.tau < 0.36:
                continue                                          # the lane, for running horses up
            n += 1
            d = spot(math.tau * (k + 0.5) / m, p)
            f = turned(d, UP if ring % 2 else -UP)
            f = W.unit(f + np.cross(d, f) * 0.3 * math.sin(2.7 * n))
            wagon(w, d, f, 1.0, (C, B, W.BLUE, C, B)[n % 5], (B, C, C, W.BLUE, W.BLUE)[n % 5], (C, W.BLUE, C, B)[n % 4], n)


def fires(w):
    n = 0
    for p, m in ((0.48, 7), (0.72, 10), (1.69, 11)):
        for k in range(m):
            n += 1
            d = spot(math.tau * (k + 0.25) / m + 0.3, p)
            if abs(math.atan2(d @ S, d @ F) - 0.18) < 0.24 and p < 1:
                continue
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (rise(d) + 4)
            w.part = "kettle"
            hoop(w, c + d * 27, d, f, 7, 7, 13, 4, (B,))
            for m_ in range(3):
                q = math.tau * m_ / 3
                v = f * math.cos(q) + s * math.sin(q)
                stick(w, c + v * 26, c + v * 3 + d * 56, 4, 4, W.BLUE)
                w.part = "flame"
                w.plate(c + v * 7 + d * 9, W.unit(v + d * 0.3), W.unit(d + v * 0.2), (9, 5, 18), C)
                w.part = "kettle"
            for e in range(3):
                q = 0.9 + 2.0 * e
                v = f * math.cos(q) + s * math.sin(q)
                person(w, c + v * 44, d, -v, (A, B, W.BLUE)[(n + e) % 3], (C, W.BLUE, B)[(n + e) % 3], ((0.6, 1.4), (1.3, 1.3), (0.5, 0.5))[(n + e) % 3], 0.6)


def horses(w):
    n = 0
    for k in range(6):                                            # up the lane and down again
        n += 1
        d = spot(0.18 + 0.05 * (-1) ** k, 0.30 + 0.105 * k)
        f = turned(d, UP if k % 2 else -UP)
        horse(w, d * (rise(d) + 5), d, f, 0.92, (W.BLUE, C, B)[k % 3], (C, W.BLUE, C)[k % 3], n)
        person(w, d * (rise(d) + 5) + np.cross(d, f) * 34 + f * 48, d, f, (B, A)[k % 2], C, (1.8, 0.8), 0.62)
    for k in range(17):                                           # and in for a wash
        n += 1
        d = spot(math.tau * k / 17 + 0.1, RIVER + 0.02 * math.sin(3 * k))
        f = W.unit(np.cross(d, turned(d, UP)) * (-1) ** (k // 3) + turned(d, UP) * 0.3)
        c = d * (rise(d) - 10)
        horse(w, c, d, f, 0.85, (C, W.BLUE, B, W.BLUE)[k % 4], (W.BLUE, C, W.BLUE, B)[k % 4], n)
        if k % 2:
            person(w, c + d * 44, d, f, (B, C)[k // 2 % 2], W.BLUE, (1.4, 1.8), 0.55)


def ground_(w):
    def paint(d, i, h):
        p = math.acos(max(-1, min(1, d @ UP)))
        if abs(p - RIVER) < 0.085:
            return ("river", A, False, 0)
        if p < 1.05 and abs(math.atan2(d @ S, d @ F) - 0.18) < 0.10 and p > 0.2:
            return ("lane", W.BLUE, False, 0)
        if p < RIVER:
            return ("land", B if (i + h) % 6 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("land", (C if d @ S > 0 else B) if (i + h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    camp(w)
    fires(w)
    horses(w)
    ground_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    camp(w)
    fires(w)
    horses(w)
    ground_(w)
    core(w)
    air.fill(w, "wheel", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, 26, 6, second="teapot")
    land.first(w, "kettle", "flame", "hat", "arm", "man", "stove", "wheel", "door", "gold", "mane", "horse", "smoke", "bow", "body", "lane", "river", "land", "core", "core")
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
    "whole": look(F * 760 + S * 260 + UP * 960, UP * 400, 104, UP),
    "hill": look(spot(0.4, 0.75) * 760, UP * 640, 104, UP),
    "wagon": look(UP * 690 + F * 190 + S * 70, UP * 650, 104, UP),
    "street": look(spot(2.0, 0.46) * 670, spot(3.0, 0.52) * 610, 108, spot(2.0, 0.46)),
    "river": look(spot(1.3, 1.16) * 590, spot(1.75, 1.18) * 500, 104, spot(1.3, 1.1)),
    "far": look(-F * 760 - S * 700 + UP * 560, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Trojanhorse", "cytoplasm": ("Meadow", "streams"), "sky": "Notontheboilnow"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Time", 4), ("Catfish", "Charge", 4), ("Buceros", "Mass", 4), ("Badger", "Space", 4), ("Anhinga", "Charge", 4))]
HIVES = []

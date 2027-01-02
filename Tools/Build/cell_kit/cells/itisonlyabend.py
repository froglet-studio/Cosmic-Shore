"""The kitchen and dining car of an express train going round a bend, with all of the soup on one side.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisonlyabend"
SEED = 4490
NAME = "It Is Only a Bend, It Will Be Over Soon"
DESCRIPTION = "There are three cooks in a kitchen the shape of a corridor, and it is doing ninety. They know every bend on the line. Just before one, all three of them lift up what they are doing, lean, and put it down again on the other side, without a word. Out in the dining car the lamps all swing together and the soup climbs up one side of the plate and looks over. The waiter goes along with five dinners up one arm, leaning like a sailor. The people at the end table have never been on a train before. They are holding on to the table, and the table is not fixed."
ORIGIN = {
    "maker": "a railway company that was proud of its soup",
    "today": "three cooks, one corridor and a bend",
    "needs": "a waiter who walks like a sailor",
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


RC = 700.0                                                        # how far up the middle of the carriage is


def rise(d):
    return R + 10 + 8 * math.sin(5 * (d @ F)) * math.sin(4 * (d @ S))


LEAN = 0.20
HALF = 92.0                                                       # half as wide as it is. it is a very big train


def at_(t, z=0.0, y=0.0):
    """t along the train, z to the side, y up from the floor, and all of it leaning"""
    d = W.unit(UP * math.cos(t) + F * math.sin(t))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    u = W.unit(d + S * LEAN)
    s = W.unit(np.cross(u, f))
    return d * RC + u * y + s * z, u, f, s


def carriage(w):
    T0, T1, M = -0.98, 0.98, 32
    for m in range(M):
        t = T0 + (T1 - T0) * (m + 0.5) / M
        c, u, f, s = at_(t)
        L = (RC + 40) * (T1 - T0) / M
        kitchen = t < -0.12
        w.part = "floor"
        for g in (-1, 1):
            w.plate(c + s * 46 * g - u * 4, u, f, (90, 8, L * 0.92), W.BLUE if kitchen and (m + (g > 0)) % 2 else (C if not kitchen else A))
        for g in (-1, 1):
            w.part = "side"
            w.plate(c + s * HALF * g + u * 26, s, f, (48, 7, L * 0.94), B)
            if m % 4 != 2 and (m % 3 == 0 or kitchen):            # the rest is windows, with nothing in them but the weather
                w.plate(c + s * HALF * g + u * 91, s, u, (L * (0.94 if kitchen else 0.4), 7, 80), W.BLUE if kitchen else B)
            w.plate(c + s * HALF * g + u * 146, s, f, (24, 7, L * 1.0), B)
        w.part = "ceiling"
        for i in range(4):
            a = math.pi * (i + 0.5) / 4
            if i in (1, 2) and m % 2:
                continue                                          # skylights
            w.plate(c + u * (158 + 46 * math.sin(a)) + s * HALF * math.cos(a), W.unit(u * math.sin(a) * 1.4 + s * math.cos(a) * 0.7), f, (54, 7, L * 1.06), W.BLUE if i in (1, 2) else B)
        w.part = "under"
        if m % 4 == 1:
            for g in (-1, 1):
                for e in (-1, 1):
                    hoop(w, c + s * 62 * g + f * 24 * e - u * 40, s, u, 27, 10, 13, 9, (C, W.BLUE))
        w.plate(c - u * 14, u, f, (34, 10, L * 0.95), B)
    w.part = "door"
    for t in (-0.12,):
        c, u, f, s = at_(t)
        for g in (-1, 1):
            w.plate(c + s * 60 * g + u * 66, f, u, (56, 7, 124), B)
        w.plate(c + u * 142, f, s, (24, 7, 168), B)


def kitchen(w):
    for m in range(11):                                           # a kitchen, the shape of a corridor
        t = -0.94 + 0.074 * m
        c, u, f, s = at_(t)
        w.part = "range"
        w.plate(c + s * 68 + u * 24, u, f, (40, 46, 48), W.BLUE if m % 3 else C)
        w.plate(c - s * 70 + u * 26, u, f, (34, 6, 48), C)
        w.part = "pot"
        r = (13, 17, 11)[m % 3]
        for h in range(2):
            hoop(w, c + s * 66 + u * (57 + 13 * h), u, f, r, 9, 12, 4, (C,))
        w.part = "soup"                                           # all of it on one side
        w.plate(c + s * 66 + u * 65, W.unit(u - s * 0.42), f, (r * 1.3, 4, r * 1.3), A)
        w.part = "pan"                                            # these are hanging, so they are the only thing that is straight
        a = c + s * 34 + u * 156
        v = W.unit(UP * math.cos(t) + F * math.sin(t))
        w.plate(a - v * 22, f, v, (4, 4, 34), W.BLUE)
        hoop(w, a - v * 52, s, v, 14, 9, 7, 5, (C, C, B))
        w.part = "plate"
        for h in range(4):
            w.plate(c - s * 70 + u * (36 + 8 * h), u, f, (24, 5, 24), W.BLUE if h % 2 else A)
    for m, t in enumerate((-0.80, -0.56, -0.32)):                 # all three of them lift up what they are doing
        c, u, f, s = at_(t, -4, 2)
        u2 = W.unit(u - s * 0.42)
        person(w, c, u2, s, W.BLUE, C, (1.9, 1.9), 1.18)
        w.part = "chefhat"
        hoop(w, c + u2 * 141, u2, s, 13, 8, 32, 5, (W.BLUE,), tilt=-0.2)
        w.part = "tray"
        w.plate(c + u2 * 112 + s * 56, u, f, (30, 5, 44), C)
        hoop(w, c + u2 * 122 + s * 56, u, f, 10, 8, 14, 4, (A,))


def diner(w):
    n = 0
    for m in range(6):
        t = 0.02 + 0.165 * m
        for g in (-1, 1):
            c, u, f, s = at_(t)
            o = c + s * 56 * g
            w.part = "cloth"
            w.plate(o + u * 46, u, f, (56, 6, 46), W.BLUE)
            w.plate(o + u * 32 - s * 28 * g, s, f, (24, 5, 46), W.BLUE)
            w.plate(o + u * 20, f, u, (10, 10, 44), C)
            for e in (-1, 1):
                n += 1
                p = o + f * 49 * e
                w.part = "seat"
                w.plate(p + u * 22, u, s, (28, 9, 46), A)
                w.plate(p + f * 19 * e + u * 52, f, s, (56, 8, 46), A)
                w.part = "guest"                                  # it will be over soon
                b = W.unit(u - s * 0.40)
                q = p + u * 28
                for h in range(3):
                    w.plate(q + b * (10 + 15 * h), f, b, (29, 17, 14), (B, C, W.BLUE)[n % 3])
                w.plate(q + b * 58, f, b, (18, 17, 20), W.BLUE if n % 3 != 2 else C)
                for k in (-1, 1):
                    stick(w, q + b * 40 + s * 16 * k, o + u * 54 + f * 20 * e + s * 13 * k, 8, 8, (B, C, W.BLUE)[n % 3])
                w.part = "plate"
                w.plate(o + f * 11 * e + u * 52, u, f, (18, 4, 18), C)
                w.part = "soup"
                w.plate(o + f * 11 * e + u * 57 + s * 5, W.unit(u - s * 0.6), f, (13, 4, 13), A)
        w.part = "lampshade"                                      # and all of them swing together
        c, u, f, s = at_(t)
        v = W.unit(UP * math.cos(t) + F * math.sin(t))
        a = c + u * 196
        w.plate(a - v * 20, f, v, (4, 4, 34), W.BLUE)
        hoop(w, a - v * 48, v, f, 16, 9, 20, 5, (C,), tilt=0.5)
        w.plate(a - v * 58, v, f, (12, 9, 12), A)
    for m, t in enumerate((0.12, 0.70)):                          # the waiter, with five dinners up one arm
        c, u, f, s = at_(t, 0, 3)
        u2 = W.unit(u - s * 0.45)
        person(w, c, u2, -f, B, W.BLUE, (1.6, 1.6), 1.12)
        w.part = "tray"
        for i in range(5):
            w.plate(c + u2 * (84 + 6 * i) - f * (22 + 15 * i) - s * 22, u, f, (20, 4, 14), W.BLUE if i % 2 else A)


def outside(w):
    w.part = "bridge"                                             # it is on this, going round
    for m in range(24):
        t = -1.12 + 2.24 * (m + 0.5) / 24
        d = W.unit(UP * math.cos(t) + F * math.sin(t))
        f = W.unit(F * math.cos(t) - UP * math.sin(t))
        L = RC * 2.24 / 24
        for g in (-1, 1):
            w.plate(d * (RC - 82) + S * (62 * g - 14), W.unit(d + S * LEAN), f, (28, 9, L * 0.95), C)
        if m % 3 == 1:
            c = d * (R + 10)
            H = RC - 96 - R - 10
            for h in range(3):
                for g in (-1, 1):
                    w.plate(c + d * H * (h + 0.5) / 3 + S * (54 + 7 * (2 - h)) * g, f, d, (24, 30, H / 3 * 0.95), W.BLUE if (h + m) % 2 else C)
            w.plate(c + d * H * 0.5, f, S, (18, 20, 100), C)

    def clear(d, x, z):
        return abs(d @ S) < 0.28 and d @ UP > -0.1

    def put(k, d, x, z):
        c = d * (rise(d) + 4)
        f = turned(d, F)
        if k % 3:
            w.part = "tree"
            w.plate(c + d * 22, f, d, (12, 12, 42), C)
            for m in range(4):
                hoop(w, c + d * (48 + 25 * m), d, f, (36, 29, 20, 10)[m], (8, 7, 6, 5)[m], 28, 9, (A,), tilt=0.6, off=0.5 * (m % 2))
        else:
            home(w, d, f, W.BLUE, (B, C)[k % 2], 1.15, 1, C)
    spread(w, 112, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.14 and d @ UP > -0.2:
            return ("river", A if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (B if d @ S > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(3 * q)) > 0.3 else (B, 0))


def build(w):
    diner(w)
    kitchen(w)
    carriage(w)
    outside(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    diner(w)
    kitchen(w)
    carriage(w)
    outside(w)
    core(w)
    air.fill(w, "teapot", "train", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "soup", "plate", "tray", "chefhat", "pot", "pan", "lampshade", "guest", "hat", "arm", "man", "seat", "cloth", "range", "door", "under", "floor", "side", "ceiling", "bridge", "tree", "window", "house", "wall", "roof", "river", "land", "core", "core")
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
    "whole": look(-S * 860 + F * 320 + UP * 1040, UP * 640, 104, UP),
    "kitchen": look(at_(-0.93, -14, 118)[0], at_(-0.35, 0, 84)[0], 108, at_(-0.7)[1]),
    "diner": look(at_(0.93, 0, 130)[0], at_(0.35, 0, 84)[0], 108, at_(0.7)[1]),
    "waiter": look(at_(-0.03, 6, 120)[0], at_(0.5, 0, 88)[0], 108, at_(0.2)[1]),
    "outside": look(at_(0.80, -420, 190)[0], at_(-0.05, 0, 60)[0], 104, UP),
    "far": look(S * 940 - F * 420 + UP * 900, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Rails", "cytoplasm": ("Kitchen", "streams"), "sky": "Nearlycalm"}
FLORA = [
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Charge", 2), ("Panda", "Space", 2), ("Koala", "Space", 2), ("Myrmecobius", "Mass", 4), ("Mouse", "Time", 3))]
HIVES = []

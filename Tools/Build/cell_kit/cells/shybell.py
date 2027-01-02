"""a church bell too shy to ring, coaxed out of its tower
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shybell"
SEED = 4754
NAME = "It Will Do It if Nobody Looks"
DESCRIPTION = "There is a very big bell in the tower and it is shy. It has never rung in front of people. The whole town has turned round and is looking at the hills. The ringer has said take as long as you like. Somebody has got a cake ready for afterwards."
ORIGIN = {
    "maker": "a bell, that had always wanted to",
    "today": "a tower to itself, and all the time it needs",
    "needs": "everybody to look at the hills",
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
    return R + 12


HB = 330


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def tower(w):
    """open on four sides, so that it can come out if it likes"""
    A2 = 142
    for i in range(10):
        z = 20 + 43 * i
        arch = z > 128
        for k in range(4):
            n = (F, S, -F, -S)[k]
            x = np.cross(UP, n)
            for j in range(-3, 4):
                if arch and abs(j) < 3 and z < 380:
                    if not (z > 330 and abs(j) == 2):
                        continue
                w.part = "tower"
                door = k == 0 and abs(j) < 1 and z < 110
                if door:
                    continue
                w.plate(UP * (R + 14 + z) + n * A2 + x * 41.5 * j, n, UP, (40, 17, 42), C if (i + j) % 4 else W.BLUE)
    for i in range(6):                                            # a pointed hat
        r = 172 * (1 - i / 6.0) + 6
        for k in range(4):
            n = (F, S, -F, -S)[k]
            x = np.cross(UP, n)
            g_ = max(26, 2 * (r - 30))
            m = max(1, round(g_ / 52))
            for j in range(m):
                w.part = "spire"
                w.plate(UP * (R + 14 + 452 + 37 * i) + n * (r - 14) + x * (g_ / m) * (j - (m - 1) / 2), W.unit(n + UP * 0.66), W.unit(UP - n * 0.66), (g_ / m * 0.95, 14, 46), B if (i + j) % 3 else W.BLUE)
    for k in range(4):
        n = (F, S, -F, -S)[k]
        x = np.cross(UP, n)
        for j in range(-3, 4):
            w.part = "ledge"
            w.plate(UP * (R + 14 + 124) + n * 156 + x * 45 * j, UP, x, (32, 14, 44), W.BLUE)


def bell(w):
    """it would like to"""
    u = W.unit(UP + F * 0.10)
    top = P(0, 0, 400)
    prof = ((0, 26), (26, 48), (56, 60), (90, 67), (124, 76), (156, 92), (180, 112))
    for i in range(len(prof) - 1):
        z = (prof[i][0] + prof[i + 1][0]) / 2
        r = (prof[i][1] + prof[i + 1][1]) / 2
        dz, dr = prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]
        w.part = "bell"
        hoop(w, top - u * z, u, F, r, 14, math.hypot(dz, dr) * 0.93, 13, (A,) if i % 2 else (A, A, W.BLUE), tilt=math.atan2(dr, dz))
    w.part = "bell"
    w.plate(top + u * 10, u, F, (50, 14, 50), A)
    w.part = "beam"
    for j in range(-3, 4):
        w.plate(P(0, 38 * j, 426), UP, S, (24, 24, 37), B)
    for i in range(5):                                            # quite a small voice
        w.part = "tongue"
        w.plate(top - u * (44 + 32 * i), F, u, (12, 12, 31), C)
    hoop(w, top - u * 212, u, F, 19, 7, 27, 14, (C,), tilt=0)
    for e in (-1, 1):                                             # looking at its feet
        p = top - u * 104 + F * 79 + S * 25 * e
        n = W.unit(F - UP * 0.25)
        w.part = "eye"
        w.plate(p, n, UP, (27, 13, 31), W.BLUE)
        w.plate(p + F * 11 - UP * 9, n, UP, (11, 9, 12), B)
        w.plate(p + UP * 24 + F * 2, n, W.unit(S * e - UP * 0.5), (8, 12, 28), B)
        for i in range(2):
            w.plate(top - u * (134 + 9 * i) + F * (90 + 4 * i) + S * 47 * e, n, W.unit(S + UP * 0.6), (6, 12, 21), C)
    for i in (-1, 0, 1):
        w.plate(top - u * (144 + 3 * abs(i)) + F * 99 + S * 12 * i, W.unit(F - UP * 0.25), W.unit(S + UP * 0.3 * i), (8, 12, 13), B)
    for h in range(9):                                            # the rope
        w.part = "rope"
        w.plate(P(16, 62, 360 - 38 * h), F, UP, (9, 9, 36), W.BLUE if h % 4 else C)
    w.part = "folk"
    person(w, P(34, 88, 138) * 1.0, UP, W.unit(F * 0.2 - S), C, B, (1.6, 1.5), 1.1)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if abs(i) + abs(j) > 1:
                w.part = "floor"
                w.plate(P(39 * i, 39 * j, 132), UP, F, (38, 12, 38), B if (i + j) % 3 else W.BLUE)


def backs(w):
    """the whole town has turned round"""
    n = 0
    for ring in range(5):
        a = 0.46 + 0.125 * ring
        m = 11 + 4 * ring
        for i in range(m):
            q = math.tau * (i + 0.5 * (ring % 2)) / m
            if abs(math.sin(q)) < 0.16 and math.cos(q) > 0:       # a way through
                continue
            d = W.unit(UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a))
            g = W.unit(-turned(d, UP))
            w.part = "crowd"
            person(w, d * (R + 14), d, g, (C, B, A)[(i + ring) % 3], (A, C, B, W.BLUE)[(i * 3 + ring) % 4], (-0.5, -0.5) if n % 5 else (0.2, 2.8), 0.92 + 0.14 * math.sin(n))
            n += 1
    c, d, f, s = at_(0.56, 74, 0)                                 # a cake for afterwards
    for i in range(3):
        for j in (-1, 1):
            w.part = "table"
            w.plate(c + f * 42 * (i - 1) + s * 21 * j + d * 60, d, f, (41, 11, 41), W.BLUE)
    for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        w.part = "table"
        w.plate(c + f * 48 * i + s * 28 * j + d * 27, f, d, (10, 10, 52), B)
    for h in range(3):
        w.part = "cake"
        hoop(w, c + d * (80 + 30 * h), d, f, 39 - 9 * h, 9 - h, 27, 14, (C, C, W.BLUE) if h % 2 else (A, A, W.BLUE), tilt=0)
        w.plate(c + d * (96 + 30 * h), d, f, (44 - 14 * h, 7, 44 - 14 * h), W.BLUE)
    w.part = "cherry"
    w.plate(c + d * 172, d, f, (14, 16, 14), C)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.48

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if d @ UP > 0.05:                                         # houses, with their curtains drawn
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k % 3], (B, C, B)[k % 3], 1 + k % 3, 0.95, W.BLUE)
        elif k % 2:                                               # the hills that they are looking at
            for h in range(4):
                q = (h + 0.5) / 4
                r = 78 * (1 - q * q) + 6
                w.part = "hill"
                hoop(w, c + d * (10 + 84 * q), d, f, r, max(5, round(math.tau * r / 44)), 36, 13, ((A, B, C)[k // 2 % 3], (A, B, C)[k // 2 % 3], W.BLUE), tilt=0.45 + 0.6 * q)
        else:
            for h, r in ((0, 27), (1, 20), (2, 12)):
                w.part = "tree"
                hoop(w, c + d * (34 + 25 * h), d, f, r, 7 - h, 27, 9, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 195, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.48:
            return ("square", B if (i // 2 + h) % 2 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", ((A if d @ UP > -0.35 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.25 else ((A if math.sin(4 * q) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tower(w)
    bell(w)
    backs(w)
    rest(w)
    core(w)
    air.fill(w, "bell", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "eye", "cherry", "rope", "tongue", "cake", "table", "folk", "crowd", "beam", "bell", "ledge", "floor", "spire", "tower", "hill", "window", "door", "house", "roof", "tree", "square", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 900 + S * 340, UP * 600, 104, UP),
    "backs": look(at_(0.92, -30, 170)[0], P(0, 0, 230), 108, at_(0.6)[1]),
    "bell": look(P(400, -110, 320), P(0, 0, 280), 100, UP),
    "inside": look(P(-104, -104, 158), P(20, 10, 310), 112, UP),
    "cake": look(at_(0.80, 190, 190)[0], at_(0.52, 60, 100)[0], 106, at_(0.7)[1]),
    "side": look(at_(0.2, 470, 210)[0], P(0, 0, 220), 108, at_(0.1, 300)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Score", "cytoplasm": ("Birdsong", "clumps"), "sky": "Quarterpast"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koala", "Space", 2), ("Mouse", "Mass", 3), ("Phyllosoma", "Charge", 4), ("Apteryx", "Time", 4), ("Myrmecobius", "Charge", 4))]
HIVES = []

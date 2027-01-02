"""A storm that has followed a boy home and wants to be let in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thunderdog"
SEED = 4821
NAME = "Can We Keep It"
DESCRIPTION = "It followed him home. It is quite a small storm. It is sitting on the step in a puddle and it has got its ears down. Can we keep it, he says. It has already done the washing-up and the cat is on the curtain rail. They have put down some newspaper."
ORIGIN = {
    "maker": "a storm, by itself",
    "today": "one boy and one front door",
    "needs": "somebody to say yes",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def rise(d):
    return R + 12


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def storm(w):
    """it is quite a small one"""
    at = 190
    puffs = ((0, 0, 92, 92), (-46, 44, 70, 66), (-46, -44, 70, 66), (22, 30, 150, 68), (22, -30, 150, 68), (-20, 0, 176, 74))
    for k, (x, y, z, r) in enumerate(puffs):
        orb(w, P(at + x, y, z), W.unit(UP + S * 0.2 * (-1) ** k), F, r, ((A,), (A, A, W.BLUE)), "storm", 0, 33)
    g = -F                                                        # it is looking up at the door
    h = P(at - 46, 0, 286)
    orb(w, h, W.unit(UP + g * 0.2), g, 80, ((A,), (A, A, A, W.BLUE)), "head", 0, 31)
    orb(w, h + g * 70 - UP * 16, g, UP, 40, ((W.BLUE,), (A, W.BLUE)), "head", 0, 25)
    w.part = "face"
    w.plate(h + g * 116 - UP * 4, g, UP, (30, 14, 22), B)
    for e in (-1, 1):
        w.plate(h + g * 78 + S * 34 * e + UP * 30, W.unit(g + S * 0.3 * e), UP, (24, 11, 28), W.BLUE)
        w.plate(h + g * 86 + S * 34 * e + UP * 34, W.unit(g + S * 0.3 * e), UP, (12, 9, 15), B)
        w.plate(h + g * 76 + S * 36 * e + UP * 58, W.unit(g + UP * 0.4), W.unit(S * e - UP * 0.5), (9, 10, 34), B)
        for m in range(4):                                        # ears down
            c = h + S * (76 + 15 * m) * e + UP * (42 - 30 * m) - g * 8
            w.part = "ear"
            hoop(w, c, W.unit(UP - S * 0.45 * e), S, 22 + 4 * (m == 2) - 6 * (m == 3), 7, 29, 9, (B, B, W.BLUE), tilt=0)
        for m in range(3):                                        # paws, on the step
            orb(w, P(at - 92, 38 * e, 17), UP, F, 24, ((A,), (W.BLUE,)), "paw", 3, 20) if m == 0 else None
    c = P(at + 96, 20, 52)                                        # its tail
    for m, (a, b) in enumerate((((0, 0), (52, 46)), ((40, 60), (100, 84)), ((84, 94), (146, 160)))):
        p, q = c + F * a[0] + UP * a[1], c + F * b[0] + UP * b[1]
        v = W.unit(q - p)
        w.part = "bolt"
        w.plate((p + q) / 2, W.unit(np.cross(v, S)), v, (34 - 8 * m, 14, float(np.linalg.norm(q - p))), C)
    for k in range(26):                                           # a puddle, and it is still doing it
        a = 2.39996 * k
        r = 40 + 24 * math.sqrt(k)
        w.part = "rain"
        x, y = at + r * math.cos(a), r * math.sin(a)
        if x < 78:
            continue
        w.plate(P(x, y, 34 + 23 * (k % 5)), W.unit(F * math.cos(a) + S * math.sin(a)), UP, (6, 6, 22), W.BLUE if k % 3 else A)
    for m, r in enumerate((60, 100, 140, 178)):
        n = round(math.tau * r / 40)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            p = W.unit(P(at + 10, 0, 0) + o * r)
            if p @ F * R < 74:
                continue
            w.part = "puddle"
            w.plate(p * (R + 23), W.unit(p + o * 0.12), W.unit(np.cross(o, p)), (37, 8, math.tau * r / n * 0.95), A if m % 2 == 0 else W.BLUE)


def home(w):
    for j in range(-6, 7):
        for h in range(11 if abs(j) < 6 else 10):
            y, z = 43 * j, 22 + 41 * h
            if abs(j) < 2 and h < 6:                              # the door, which is open
                continue
            win = abs(abs(j) - 4) < 1 and h in (3, 4, 7, 8) or abs(j) < 1 and h in (8,)
            drop = -0.0011 * y * y
            w.part = "pane" if win else "wall"
            w.plate(P(-6, y, z + (drop if h == 0 else 0)), F, UP, (41, 14 if not win else 8, 39), C if win else (B if (j + 2 * h) % 5 else W.BLUE))
    for h in range(6):
        for e in (-1, 1):
            w.part = "frame"
            w.plate(P(14, 72 * e, 22 + 41 * h), F, UP, (18, 24, 40), C)
        w.part = "leaf"
        for m in range(3):                                        # swung in
            w.plate(P(-30 - 40 * m, 76, 22 + 41 * h), S, UP, (38, 11, 39), A if h not in (2, 5) else W.BLUE)
    for m in range(-2, 3):
        w.part = "frame"
        w.plate(P(14, 34 * m, 270), F, S, (22, 26, 33), C)
    for i in range(3):                                            # two steps
        for j in range(-4, 5):
            w.part = "step"
            w.plate(P(36 + 36 * i, 38 * j, 14 - 7 * i), UP, F, (36, 16 if i < 2 else 9, 34), W.BLUE if (i + j) % 3 == 0 else C)
    for i in range(12):                                           # the roof
        for e in (-1, 1):
            for r in range(6):
                q = (i + 0.5) / 12
                y, z = 300 * (1 - q), 452 + 176 * q
                if i % 2 or r in (0, 5) or True:
                    if i > 6 and r % 6 > 4:
                        continue
                    if i % 2 == 0:
                        w.part = "roof"
                        w.plate(P(16 - 46 * r, y * e, z), W.unit(UP * 300 + S * 176 * e), W.unit(S * -300 * e + UP * 176), (44, 13, 56), C if (i // 2 + r) % 4 else W.BLUE)
    for j in range(-5, 6):                                        # inside
        for i in range(5):
            w.part = "floor"
            w.plate(P(-34 - 42 * i, 42 * j, 6), UP, F, (40, 9, 40), W.BLUE if abs(j) < 2 and i < 4 else (A if (i + j) % 2 else B))
        for h in range(7):
            w.part = "wall"
            w.plate(P(-244, 42 * j, 24 + 41 * h), F, UP, (40, 12, 39), B if (j + h) % 4 else W.BLUE)
    for m in range(5):                                            # the news, and nobody has read it yet
        w.part = "news"
        w.plate(P(-52 - 34 * m, -14 + 26 * math.sin(2 * m), 14 + 2 * (m % 2)), UP, W.unit(F + S * 0.4 * math.sin(3 * m)), (46, 5, 34), W.BLUE)
    for m in range(8):                                            # the cat
        w.part = "rail"
        w.plate(P(-226, 30 * (m - 3.5), 262), F, S, (9, 9, 29), C)
    c = P(-206, 52, 268)
    w.part = "cat"
    for m in range(5):
        a = math.pi * m / 4
        w.plate(c + S * 27 * math.cos(a) + UP * (12 + 32 * math.sin(a)), F, W.unit(-S * math.sin(a) + UP * math.cos(a) + S * 0.01), (18, 18, 23), B)
    w.plate(c - S * 36 + UP * 34, F, UP, (24, 22, 22), B)
    for m in range(3):
        w.plate(c + S * (34 + 3 * m) + UP * (42 + 20 * m), F, UP, (12 + 6 * m, 12, 19), C)
    w.part = "folk"                                               # can we keep it
    person(w, P(-26, -36, 8), UP, W.unit(-F - S * 0.2), C, A, (0.7, 1.7), 1.35)
    person(w, P(-128, 10, 12), UP, F, W.BLUE, C, (0.9, 2.5), 2.0)
    person(w, P(-150, -96, 12), UP, W.unit(F + S * 0.3), B, C, (2.4, 0.5), 1.75)


def rest(w):
    home(w)
    storm(w)
    for k in range(12):                                           # it did leave a bit of a trail
        t = 0.86 + 0.20 * k
        c, d, f, s = at_(t, 34 * math.sin(1.7 * k), 0)
        w.part = "paw"
        for e in (-1, 1):
            p = c + s * 26 * e + f * 22 * e + d * 9
            w.plate(p, d, f, (30, 8, 30), W.BLUE)
            for m in range(3):
                w.plate(p - f * 27 + s * 15 * (m - 1), d, f, (11, 8, 14), A)
    for k in range(6):                                            # the neighbours have been told
        c, d, f, s = at_(0.98 + 0.10 * (k % 2), (150 + 44 * (k // 2)) * (1 if k % 2 else -1), 0)
        w.part = "folk"
        person(w, c, d, W.unit(turned(d, UP)), (B, W.BLUE, C)[k % 3], (C, B, B)[k % 3], (0.5, 2.6), 1.1)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.62 or t > 0 and abs(y) < 105 or 0 < t < 1.2 and abs(y) < 270

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3 == 2:
            for h, r in ((0, 38), (1, 30), (2, 18)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (B, C, C)[k % 3], 1 + k % 2, 1.05, A)
    spread(w, 158, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        if t > 0 and abs(y) < 92:
            return ("land", C if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (B if d @ UP > -0.3 else A) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "cloud", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="drop")
    land.first(w, "face", "bolt", "folk", "cat", "rail", "news", "ear", "head", "paw", "storm", "rain", "frame", "leaf", "pane", "step", "puddle", "floor", "wall", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(900, 340, 440), P(40, 0, 230), 104, UP),
    "front": look(P(650, -120, 260), P(0, 0, 230), 106, UP),
    "face": look(P(-60, -10, 170), P(190, 0, 250), 108, UP),
    "room": look(P(-171, 172, 152), P(120, 20, 150), 112, UP),
    "side": look(P(260, 420, 220), P(150, 0, 190), 104, UP),
    "trail": look(at_(1.70, 40, 170)[0], P(150, 0, 170), 108, at_(1.1)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Drizzle", "cytoplasm": ("Puddle", "layers"), "sky": "Lattice"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Podiceps", "Space", 4), ("Macrochelys", "Charge", 4), ("Chelodina", "Time", 4), ("Drongo", "Mass", 4), ("Quetzalcoatlus", "Time", 2))]
HIVES = []

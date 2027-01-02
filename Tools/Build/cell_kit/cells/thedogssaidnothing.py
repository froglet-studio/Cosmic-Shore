"""A temple on top of a cliff, in the middle of the night, with an army climbing up the back and only the geese awake.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thedogssaidnothing"
SEED = 4368
NAME = "The Dogs Did Not Say a Word"
DESCRIPTION = "The guards are asleep and so are the dogs. There are a great many men on the cliff, and they are being very quiet. They have forgotten that somebody keeps geese up here. Fly up the cliff with the ladders and in between the columns, and mind the big one, who has just stood up."
ORIGIN = {
    "maker": "somebody who likes geese",
    "today": "a cliff, a temple and one goose",
    "needs": "a long ladder and no noise",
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


TALL = 150.0                                              # the top of the cliff, over the table


def edge(q, y):
    """how far out the cliff is, at an angle and a height"""
    return 232 + 13 * math.sin(3 * q) + 9 * math.sin(7 * q + 0.03 * y) - 0.10 * y


def rise(d):
    return R + 8 + 9 * math.sin(7 * (d @ F)) * math.sin(6 * (d @ S))


def goose(w, c, u, f, K, cry, wings):
    """c is between its feet"""
    s = np.cross(u, f)
    P = lambda a, y, b=0.0: c + (f * a + u * y + s * b) * K
    V = lambda a, y, b=0.0: W.unit(f * a + u * y + s * b)
    if cry:
        w.part = "beak"
        w.plate(P(47, 121), V(-0.25, 1), V(1, 0.25), (12 * K, 5 * K, 26 * K), C)
        w.plate(P(44, 104), V(0.45, 1), V(1, -0.45), (11 * K, 5 * K, 22 * K), C)
    else:
        w.part = "beak"
        w.plate(P(43, 111), u, f, (11 * K, 8 * K, 22 * K), C)
    if K > 1.5:
        w.part = "eye"
        for g in (-1, 1):
            w.plate(P(27, 119, 13 * g), s, f, (8 * K, 5 * K, 8 * K), C)
    w.part = "neck"
    w.plate(P(24, 113), f, u, (21 * K, 22 * K, 21 * K), W.BLUE)
    for a, y, t in ((23, 92, 0.10), (21, 74, 0.0), (23, 56, -0.25)):
        w.plate(P(a, y), V(1, t), V(-t, 1), (15 * K, 14 * K, 19 * K), W.BLUE)
    w.part = "body"
    n = 6 if K > 1.5 else 4
    for i, (a, r) in enumerate(((24, 13), (10, 20), (-7, 22), (-24, 18), (-38, 11))):
        if K > 1.5:
            hoop(w, P(a, 33 + 0.10 * (i - 2) ** 2), f, u, r * K, n + 2, 16.5 * K, 5 * K, (W.BLUE,), tilt=(0.75, 0.3, 0, -0.35, -0.6)[i])
        elif i % 2:
            w.plate(P(a - 3, 33), u, f, (1.5 * r * K, 1.6 * r * K, 33 * K), W.BLUE)
    w.plate(P(-51, 40), V(0.4, 1), V(-1, 0.4), (17 * K, 5 * K, 22 * K), W.BLUE)
    w.part = "wing"
    for g in (-1, 1):
        if wings:
            for m in range(6):                                    # like a hand
                t = 0.30 + 0.26 * m
                v = V(-0.35 + 0.05 * m, math.sin(t), g * math.cos(t))
                L = (62, 70, 74, 74, 68, 56)[m]
                w.plate(P(6 - 7 * m, 45, 20 * g) + v * (13 + L / 2) * K, W.unit(np.cross(v, u + f * 0.4)), v, (15 * K, 3.5 * K, L * K), W.BLUE if m % 2 else A)
        else:
            w.plate(P(-10, 39, 21 * g), W.unit(s * g + u * 0.3), f, (23 * K, 4 * K, 46 * K), A)
    w.part = "leg"
    for g in (-1, 1):
        w.plate(P(-2, 9, 10 * g), f, u, (6 * K, 6 * K, 16 * K), C)
        w.plate(P(5, 1.5, 11 * g), u, f, (17 * K, 3 * K, 20 * K), C)


def geese(w):
    goose(w, G(0, TALL + 6, 148), UP, S, 1.75, True, True)        # the one who heard it
    for k in range(17):
        q = 0.25 + math.tau * k / 17
        r = 168 + 20 * math.sin(2.7 * k)
        x, z = r * math.cos(q), r * math.sin(q)
        if (abs(x) < 104 and z > 60) or (abs(x) < 82 and -175 < z < 70):
            continue
        goose(w, G(x, TALL + 6, z), UP, W.unit(F * math.cos(q) + S * math.sin(q)), 0.42, k % 2 == 0, k % 3 == 0)


def temple(w):
    y0 = TALL + 6
    w.part = "step"
    for h in range(3):
        for g in (-1, 1):
            a, b = 82 - 8 * h, 122 - 8 * h
            w.plate(G(a * g, y0 + 5 + 9 * h, -52), UP, S, (9, 9, 2 * b), W.BLUE if h % 2 else C)
            w.plate(G(0, y0 + 5 + 9 * h, -52 + b * g), UP, F, (9, 9, 2 * a - 12), W.BLUE if h % 2 else C)
    w.plate(G(0, y0 + 24, -52), UP, S, (112, 6, 196), C)
    y1 = y0 + 28
    w.part = "column"
    where = [(g * 52, -146 + 31.4 * i) for g in (-1, 1) for i in range(7)] + [(g * 18, z) for g in (-1, 1) for z in (-146, 42)]
    for k, (x, z) in enumerate(where):
        for h in range(3):
            w.plate(G(x, y1 + 14 + 28 * h, z), F, UP, (14, 14, 27), C)
        w.part = "capital"
        w.plate(G(x, y1 + 88, z), UP, F, (22, 6, 22), W.BLUE)
        w.part = "column"
    w.part = "beam"
    for g in (-1, 1):
        w.plate(G(52 * g, y1 + 100, -52), F, S, (15, 17, 222), C)
        w.plate(G(0, y1 + 100, -52 + 105 * g), S, F, (15, 12, 84), C)
    w.part = "roof"
    for g in (-1, 1):
        n = W.unit(UP * 2 + F * g)
        for j in range(7):
            for m in range(2):
                w.plate(G(g * (50 - 31 * m), y1 + 115 + 15.5 * m, -148 + 32 * j), n, S, (33, 6, 30.5), B if (j + m) % 3 else C)
    w.part = "pediment"
    for g in (-1, 1):
        for m in range(3):
            w.plate(G(0, y1 + 114 + 9 * m, -52 + 106 * g), S, F, (8, 7, 74 - 28 * m), W.BLUE)
    w.part = "god"                                                # who has not noticed either
    for h, (a, b) in enumerate(((34, 26), (26, 22), (30, 20))):
        w.plate(G(0, y1 + 12 + 21 * h, -100), S, F, (20, b, a), A)
    w.plate(G(0, y1 + 73, -99), S, UP, (17, 17, 18), C)


def asleep(w):
    for k in range(9):                                            # the guards, and the dogs
        q = 0.8 + math.tau * k / 9
        r = 138 + 16 * math.sin(5 * k)
        x, z = r * math.cos(q), r * math.sin(q)
        if abs(x) < 96:
            x = math.copysign(114, x if x else 1)
        c = G(x, TALL + 12, min(z, 78))
        v = W.unit(F * math.cos(2 * k) + S * math.sin(2 * k))
        if k % 2:
            person(w, c + UP * 7, v, UP, C, B, (0.2, 1.2), 0.55)
            w.part = "spear"
            w.plate(c + np.cross(UP, v) * 30 + v * 24, UP, v, (3, 3, 74), C)
        else:
            w.part = "dog"
            for m in range(5):
                a = 0.9 * m
                w.plate(c + (F * math.cos(a) + S * math.sin(a)) * 13 + UP * 3, UP, S * math.cos(a) - F * math.sin(a), (12, 12 - m, 15), B)
            w.plate(c + (F * math.cos(4.6) + S * math.sin(4.6)) * 15 + UP * 5, UP, S, (10, 8, 15), B)


def ladders(w):
    n = 0
    for j, q in enumerate((0.62, 1.08, 1.42, 1.72, 2.08, 2.52, 3.9, 5.2)):
        o = F * math.cos(q) + S * math.sin(q)
        t = S * math.cos(q) - F * math.sin(q)
        P = lambda y, a=0.0: UP * (BASE + y) + o * (edge(q, y) + 25 + 0.16 * (TALL - y)) + t * a
        u = W.unit(P(TALL) - P(-60))
        w.part = "ladder"
        for g in (-1, 1):
            stick(w, P(-84, 15 * g), P(TALL + 16, 15 * g), 5, 5, C)
        for h in range(9):
            w.plate(P(-70 + 26 * h), W.unit(o), t, (5, 5, 26), C)
        for h in range(4):
            n += 1
            y = -72 + 56 * h + 9 * math.sin(3 * n)
            c = P(y) + o * 13
            person(w, c, u, -o, A, B, (2.3, 1.7), 0.56)
            w.part = "shield"
            w.plate(c + o * 13 + u * 32, o, u, (25, 5, 36), A if n % 3 else C)
    for k in range(30):                                           # and everybody who is waiting for a go
        q = 0.45 + 2.3 * (k % 15) / 14
        r = 330 + 40 * (k // 15) + 9 * math.sin(4 * k)
        d = W.unit(UP * (R - 4) + (F * math.cos(q) + S * math.sin(q)) * r)
        person(w, d * (rise(d) + 11), d, W.unit(UP - d * (UP @ d)), A, B, (0.4, 0.5 + 1.6 * (k % 2)), 0.6)


def cliff(w):
    w.part = "cliff"
    for h in range(9):
        y = -112 + 30.5 * h
        n = 26
        for j in range(n):
            q = math.tau * (j + 0.5 * (h % 2)) / n
            o = F * math.cos(q) + S * math.sin(q)
            t = S * math.cos(q) - F * math.sin(q)
            r = edge(q, y) + 4 * math.sin(2.3 * j + 5 * h)
            w.plate(UP * (BASE + y) + o * r, W.unit(o + UP * 0.10), t, (29.5, 11, math.tau * r / n * 0.93), C if (j + 2 * h) % 5 else W.BLUE)
    w.part = "top"
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = 41 * i, 41 * j
            if math.hypot(x, z) > edge(math.atan2(z, x), TALL) - 26:
                continue
            w.plate(G(x, TALL - 2, z), UP, F, (39, 8, 39), B if (i + j) % 3 else W.BLUE)
            if (i + j) % 2 and abs(x) > 90:
                w.sow(G(x, TALL + 5, z), UP, W.BED)


def camp(w):
    def clear(d, x, z):
        return d @ UP > math.cos(0.98)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.02)
        c = d * (rise(d) + 4)
        s = np.cross(d, f)
        if k % 5 == 2:                                            # what they have for a fire
            w.part = "fire"
            for m in range(5):
                a = math.tau * m / 5
                w.plate(c + (f * math.cos(a) + s * math.sin(a)) * 9 + d * 20, W.unit(f * math.cos(a) + s * math.sin(a) + d * 0.3), d, (13, 5, 38), C)
            for m in range(3):
                a = math.tau * m / 3 + 0.4 * k
                o = f * math.cos(a) + s * math.sin(a)
                person(w, c + o * 40 + d * 5, d, -o, A, B, (0.9, 0.9), 0.62)
            return
        w.part = "tent"
        hoop(w, c + d * 24, d, f, 37, 7, 52, 6, (A if k % 3 else C, W.BLUE), tilt=0.55, off=0.5)
        hoop(w, c + d * 58, d, f, 15, 5, 26, 5, (A if k % 3 else C,), tilt=0.9)
        w.part = "spear"
        stick(w, c + d * 66, c + d * 108, 4, 4, W.BLUE)
        w.plate(c + d * 96 + f * 13, s, f, (15, 3, 24), C if k % 3 else A)
    spread(w, 104, clear, put)


def fields(w):
    def paint(d, i, h):
        if d @ UP > math.cos(0.36):
            return None
        return ("land", (A if d @ S + 0.12 * math.sin(5 * (d @ F)) > 0 else B if d @ UP > -0.3 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    geese(w)
    temple(w)
    asleep(w)
    ladders(w)
    cliff(w)
    camp(w)
    fields(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    geese(w)
    temple(w)
    asleep(w)
    ladders(w)
    cliff(w)
    camp(w)
    fields(w)
    core(w)
    air.fill(w, "lantern", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "hat", "head", "arm", "man", "beak", "eye", "neck", "body", "leg", "wing", "dog", "spear", "shield", "ladder", "capital", "column", "god", "beam", "pediment", "roof", "step", "fire", "tent", "cliff", "top", "land", "core", "core")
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
    "whole": look(S * 900 + F * 420 + UP * 780, UP * 620, 104, UP),
    "goose": look(G(70, 250, 370), G(0, 245, 130), 104, UP),
    "climb": look(G(60, -10, 370), G(20, 130, 200), 104, UP),
    "in": look(G(0, 214, 20), G(0, 214, -110), 104, UP),
    "top": look(G(-230, 330, 200), G(0, 200, 20), 104, UP),
    "far": look(-S * 860 - F * 620 + UP * 620, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Sunkencity", "cytoplasm": ("Halfandhalf", "clumps"), "sky": "Onlybit"}
FLORA = [
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Mass", 4), ("Echidna", "Mass", 3), ("Harlequin", "Time", 4), ("CombJelly", "Space", 4), ("Octopus", "Charge", 4))]
HIVES = []

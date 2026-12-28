"""The top of a church spire, with ladders tied to it, and two people taking the gold cockerel down for a clean.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "heisupforagoodpolish"
SEED = 4461
NAME = "It Is a Great Deal Bigger Up Close"
DESCRIPTION = "From the ground it looks about as big as a chicken. Up here it is as big as a cow. There are nineteen ladders tied one on top of another to the outside of the spire, and an old man and his daughter have come up all of them with a sandwich. They have undone the cockerel. It has got a bullet hole in it, a dent from a jackdaw, and a letter inside from the last person who did this. It goes round the town on a cart, and every child is allowed to jump over it, and then it goes back up for another hundred years."
ORIGIN = {
    "maker": "an old man, his daughter and a sandwich",
    "today": "nineteen ladders and a very long rope",
    "needs": "a bird that has not been down for a hundred years",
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


def rise(d):
    return R + 6 + 3 * math.sin(9 * (d @ F)) * math.sin(8 * (d @ S))


def P(x, y, z):
    return UP * (R + 10 + y) + F * x + S * z


TW = 62.0                                                         # half the church tower
TH = 210.0
SH = 380.0                                                        # and how much spire there is on top


def tower(w):
    w.part = "tower"
    for h in range(4):
        y = TH * (h + 0.5) / 4
        for v, t in ((F, S), (-F, S), (S, F), (-S, F)):
            for e in (-1, 0, 1):
                if e == 0 and h == 3:
                    continue
                w.plate(P(0, y, 0) + v * TW + t * 40 * e, v, UP, (38, 10, TH / 4 * 0.95), W.BLUE if (h + e) % 2 else B)
            if h == 3:
                w.part = "louvre"
                for m in range(4):
                    w.plate(P(0, y - 18 + 12 * m, 0) + v * TW, W.unit(v + UP * 0.7), t, (12, 4, 34), C)
                w.part = "tower"
    w.part = "pinnacle"
    for a in (-1, 1):
        for b in (-1, 1):
            for h in range(4):
                hoop(w, P(TW * a, TH + 12 + 22 * h, TW * b), UP, F, 13 - 3 * h, 6, 21, 6, (C,), tilt=0.12)
    for v, t in ((F, S), (-F, S), (S, F), (-S, F)):
        for m in range(3):
            w.plate(P(0, TH + 11, 0) + v * (TW + 3) + t * 32 * (m - 1), v, t, (22, 8, 20), C)
    w.part = "spire"
    for h in range(10):
        y0 = TH + 8 + SH * h / 10
        r = 54 * (1 - (h + 0.5) / 10.6)
        hoop(w, P(0, y0 + SH / 20, 0), UP, F, r, 8, SH / 10 * 0.97, 7, (B,) if h % 3 else (C,), tilt=0.14)
    stick(w, P(0, TH + SH + 6, 0), P(0, TH + SH + 58, 0), 8, 8, C)
    hoop(w, P(0, TH + SH + 14, 0), UP, F, 14, 8, 15, 6, (C,))


def nave(w):
    w.part = "nave"
    for i in range(5):
        x = -TW - 34 - 60 * i
        for g in (-1, 1):
            for h in range(2):
                w.plate(P(x, 30 + 54 * h, 66 * g), S, UP, (56, 9, 51), W.BLUE)
            w.part = "pane"
            w.plate(P(x, 60, 73 * g), S, UP, (22, 5, 66), C if i % 2 else A)
            w.part = "nave"
            w.plate(P(x - 30, 36, 82 * g), F, UP, (22, 9, 72), B)
            for m in range(2):
                w.plate(P(x, 122 + 38 * m, (52 - 34 * m) * g), W.unit(UP + S * g * 1.05), F, (50, 8, 57), B if (i + m) % 3 else W.BLUE)
    for m in range(4):
        w.plate(P(-TW - 330, 30 + 44 * (m // 2), 32 * (2 * (m % 2) - 1)), F, UP, (60, 9, 42 + 20 * (m // 2)), W.BLUE)


def ladders(w):
    """nineteen, one on top of another"""
    w.part = "ladder"
    a, b = P(TW + 24, 4, 0), P(TW + 10, TH + 18, 0)
    e = P(9, TH + SH - 14, 0)
    for p, q, n in ((a, b, 6), (P(56, TH + 16, 0), e, 10)):
        v = W.unit(q - p)
        L = float(np.linalg.norm(q - p))
        for g in (-1, 1):
            for m in range(n):
                w.plate(p + v * L * (m + 0.5) / n + S * 12 * g + F * (13 + 3 * (m % 2)), S, v, (5, 5, L / n * 0.93), C)
        for m in range(int(L / 17)):
            w.plate(p + v * (9 + 17 * m) + F * 15, F, S, (4, 4, 20), W.BLUE)
    w.part = "plank"                                              # and a bit of floor, at the top
    y = TH + SH - 74
    for v, t in ((F, S), (-F, S), (S, F), (-S, F)):
        w.plate(P(0, y, 0) + v * 36, UP, t, (28, 6, 96), A)
        w.plate(P(0, y + 34, 0) + v * 50, v, t, (5, 4, 96), C)
        for e in (-1, 1):
            stick(w, P(0, y - 40, 0) + v * 17 + t * 9 * e, P(0, y - 5, 0) + v * 46 + t * 36 * e, 6, 6, A)
    person(w, P(40, y + 4, 30), UP, W.unit(S + F), A, W.BLUE, (2.5, 2.4), 0.72)
    person(w, P(34, y + 4, -36), UP, W.unit(S * 0.6 + F), C, B, (1.7, 2.6), 0.72)
    person(w, P(TW + 42, 120, 0), UP, -F, B, C, (2.4, 1.6), 0.6)


def cockerel(w):
    """as big as a cow. well, two cows"""
    c = P(150, TH + SH - 18, 74)
    f = W.unit(F * 0.5 - S)
    u = W.unit(UP + f * 0.10)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    k = 1.25

    def q(x, y, z=0.0):
        return c + (f * x + u * y + s * z) * k
    w.part = "bird"
    for m, (x, y, r) in enumerate(((-40, 8, 17), (-22, 0, 27), (0, -3, 32), (21, 3, 29), (37, 17, 22), (46, 36, 16), (50, 53, 13))):
        v = W.unit(f + u * (-0.45, -0.2, 0.05, 0.4, 1.0, 2.0, 2.4)[m])
        hoop(w, q(x, y), v, s, r * k, 10, 19 * k, 6, (C,), flat=1.0)
    w.plate(q(54, 71), f, u, (20 * k, 24 * k, 21 * k), C)
    w.part = "comb"
    for m in range(4):
        w.plate(q(38 + 9 * m, 90 + 3 * (m % 2)), s, W.unit(u + f * 0.18 * (m - 1.5)), (8 * k, 5 * k, 21 * k), B)
    for g in (-1, 1):
        w.plate(q(66, 51, 4 * g), s, u, (8 * k, 5 * k, 19 * k), B)
        w.plate(q(60, 75, 12 * g), s, u, (6 * k, 4 * k, 6 * k), A)
    w.plate(q(77, 70), W.unit(u + f * 0.2), f, (9 * k, 8 * k, 22 * k), W.BLUE)
    w.part = "tail"
    for m in range(7):
        a0 = 1.72 + 0.17 * m
        p = q(-44, 14, 0)
        for j in range(5):
            a = a0 + 0.27 * j
            v = f * math.cos(a) + u * math.sin(a)
            n = s
            w.plate(p + v * 14 * k + s * (m % 3 - 1) * 5 * k, n, v, ((13 - 1.4 * j) * k, 4 * k, 26 * k), C if m % 2 else W.BLUE)
            p = p + v * 27 * k
    w.part = "wing"
    for g in (-1, 1):
        for row in range(3):
            for m in range(4):
                w.plate(q(16 - 15 * m, 10 - 10 * row, (33 + 2 * row) * g), W.unit(s * g + u * 0.1), W.unit(-f - u * 0.35), (10 * k, 5 * k, 19 * k), W.BLUE if row == 1 else C)
    w.part = "rope"
    for g in (-1, 1):
        a, b = q(-14 * g + 4, 36, 0), P(6, TH + SH + 54, 0)
        for m in range(4):
            stick(w, a + (b - a) * (m + 0.03) / 4, a + (b - a) * (m + 0.95) / 4, 4, 4, W.BLUE)
    a = q(4, -34)
    b = P(230, 60, 90)
    for m in range(8):
        stick(w, a + (b - a) * (m + 0.03) / 8, a + (b - a) * (m + 0.95) / 8, 4, 4, W.BLUE)


def square(w):
    n = 0
    w.part = "cart"                                               # it goes round the town on this
    c = P(236, 0, 92)
    w.plate(c + UP * 30, UP, S, (54, 8, 104), B)
    for g in (-1, 1):
        for e in (-1, 1):
            hoop(w, c + UP * 18 + F * 32 * g + S * 32 * e, F, UP, 15, 9, 8, 5, (C,))
    for m in range(5):
        w.plate(c + UP * 38 + S * 20 * (m - 2), W.unit(UP + S * math.sin(2 * m)), F, (13, 8, 46), W.BLUE)
    for k in range(46):
        q, p = 2.39996 * k, 0.40 + 0.075 * math.sqrt(k)
        d = spot(q, p)
        if d @ F < -0.12 and abs(d @ S) < 0.32:
            continue
        n += 1
        f = turned(d, UP)
        lean = W.unit(d - f * 0.2)
        person(w, d * (rise(d) + 5), lean, W.unit(f + d * 0.2), (A, B, W.BLUE, C)[n % 4], (C, W.BLUE, B)[n % 3], ((0.4, 0.4), (0.4, 2.7), (2.6, 2.6))[n % 3], 0.72)
    w.part = "daw"
    for k in range(24):
        a = 2.4 * k
        c = P(0, TH + 60 + 13 * k, 0) + (F * math.cos(a) + S * math.sin(a)) * (120 + 40 * math.sin(3 * k))
        f = W.unit(-F * math.sin(a) + S * math.cos(a))
        s = np.cross(UP, f)
        w.plate(c, UP, f, (8, 7, 21), B)
        for g in (-1, 1):
            w.plate(c + s * 14 * g + UP * 4, W.unit(UP - s * g * 0.4), W.unit(s * g - f * 0.3), (11, 3, 23), B)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.60 or (d @ F < 0 and abs(d @ S) < 0.3 and d @ UP > 0.36)

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, C, W.BLUE, B)[k % 4], (C, A, B, C)[k % 4], 1.2, 1 + k % 3, A if k % 4 else C)
    spread(w, 128, clear, put)
    for k in range(26):
        d = W.unit(UP + F * -(0.16 + 0.12 * (k % 6)) + S * 0.27 * (-1) ** k * (1 + 0.3 * (k // 6 % 3)))
        w.part = "grave"
        w.plate(d * (rise(d) + 15), turned(d, F), d, (17, 6, 28), W.BLUE if k % 3 else B)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("square", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("land", (A if d @ F > 0 else B) if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    cockerel(w)
    ladders(w)
    tower(w)
    nave(w)
    square(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cockerel(w)
    ladders(w)
    tower(w)
    nave(w)
    square(w)
    town(w)
    core(w)
    air.fill(w, "ladder", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "comb", "hat", "arm", "man", "rope", "wing", "tail", "bird", "ladder", "plank", "daw", "cart", "pinnacle", "louvre", "spire", "tower", "pane", "nave", "grave", "window", "house", "roof", "square", "land", "core", "core")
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
    "whole": look(F * 860 - S * 460 + UP * 1090, UP * 760, 104, UP),
    "bird": look(P(330, TH + SH + 40, -60), P(110, TH + SH - 20, 50), 104, UP),
    "top": look(P(-130, TH + SH + 30, 120), P(80, TH + SH - 60, 10), 104, UP),
    "up": look(P(190, 40, -30), P(40, TH + SH, 20), 108, F),
    "down": look(P(60, TH + SH + 70, -50), P(60, 0, 0), 108, F),
    "far": look(-F * 800 + S * 760 + UP * 700, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Cliffmonastery", "cytoplasm": ("Northbyabit", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Space", 2), ("Balistoides", "Charge", 4), ("Gallus", "Time", 4), ("Gurnard", "Mass", 4), ("Hymenocera", "Mass", 4))]
HIVES = []

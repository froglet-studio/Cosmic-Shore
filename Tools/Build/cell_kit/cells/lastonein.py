"""An empty swimming pool behind a house in a hot summer, with children on skateboards going round the walls.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lastonein"
SEED = 4481
NAME = "The Last One In Has to Sweep It"
DESCRIPTION = "There has been no water for two summers and somebody noticed that the deep end has no corners. They come over the fence at four. The first one drops in by the steps, goes down the blue slope, up the far wall, touches the tiles with one hand and comes back with a noise like a train. The rest sit along the edge with their feet hanging over and keep the score. There is a diving board, and nobody has. The man who owns the pool knows all about it. He leaves out a broom and a jug of lemonade and looks out of the other window."
ORIGIN = {
    "maker": "somebody who noticed that the deep end has no corners",
    "today": "tiles, a diving board, a fence and no water",
    "needs": "a broom and a jug of lemonade",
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
    return table(d, 470, 1.0)


LIP = 176.0                                                       # the pool stands up out of the world, so that it can be deep
HL, HW, RR = 300.0, 178.0, 96.0                                   # half as long, half as wide, and how round the bottom of the wall is


def deep(x):
    """how far down the floor is. x from the steps to the board"""
    return LIP - (62 + 96 * smooth(-60, 150, x))


def edge(t):
    """round the pool, a rectangle with very round corners. t from 0 to 1. where, and which way is out"""
    a = math.tau * t
    ca, sa = math.cos(a), math.sin(a)
    p = 4.0
    r = (abs(ca) ** p + abs(sa) ** p) ** (-1 / p)
    x, z = r * ca, r * sa
    nx, nz = math.copysign(abs(x) ** (p - 1), x) / HL, math.copysign(abs(z) ** (p - 1), z) / HW
    k = math.hypot(nx, nz)
    return x * HL, z * HW, nx / k, nz / k


def pool(w):
    M = 60
    pts = [edge(m / M) for m in range(M + 1)]
    for m in range(M):
        x, z, nx, nz = edge((m + 0.5) / M)
        x0, z0 = pts[m][:2]
        x1, z1 = pts[m + 1][:2]
        L = math.hypot(x1 - x0, z1 - z0)
        out = F * nx + S * nz
        along = W.unit(F * (x1 - x0) + S * (z1 - z0))
        bot = deep(x)
        rr = min(RR, (LIP - bot) * 0.9)
        w.part = "wall"
        for h in range(4):                                        # the round bit
            a = math.pi / 2 * (h + 0.5) / 4
            k = 1 - rr * (1 - math.sin(a)) / max(60, math.hypot(x, z))
            c = G(x, bot + rr * (1 - math.cos(a)), z) - out * rr * (1 - math.sin(a))
            n = W.unit(UP * math.cos(a) - out * math.sin(a))
            w.plate(c, n, along, (rr * math.pi / 8 * 0.95, 8, L * k * 0.95), A)
        top = LIP - (bot + rr)
        if top > 8:
            w.plate(G(x, bot + rr + top / 2, z), -out, along, (top * 0.94, 8, L * 0.95), W.BLUE)
        w.part = "coping"
        w.plate(G(x, LIP + 5, z) + out * 14, UP, along, (30, 11, L * 0.95), C if m % 2 else W.BLUE)
    w.part = "floor"
    X_, Z_ = 13, 6
    for i in range(X_):
        for j in range(Z_):
            x, z = HL * 1.0 * ((i + 0.5) / X_ * 2 - 1), HW * ((j + 0.5) / Z_ * 2 - 1)
            bot = deep(x)
            rr = min(RR, (LIP - bot) * 0.9)
            if (abs(x) / (HL - rr * 0.94)) ** 4 + (abs(z) / (HW - rr * 0.94)) ** 4 > 0.93:
                continue
            slope = (deep(x + 5) - deep(x - 5)) / 10
            u = W.unit(UP - F * slope)
            w.plate(G(x, bot, z), u, W.unit(F + UP * slope), (2 * HW / Z_ * 0.95, 8, 2 * HL / X_ * 0.95 * math.sqrt(1 + slope * slope)), B if j in (1, 4) else (A if (i + j) % 5 else W.BLUE))
    w.part = "drain"
    hoop(w, G(200, deep(200) + 7, 0), UP, F, 13, 8, 7, 7, (C,))


def deck(w):
    w.part = "deck"
    for x in range(-460, 461, 58):
        for z in range(-460, 461, 58):
            if math.hypot(x, z) > 452 or (abs(x) / (HL + 58)) ** 4 + (abs(z) / (HW + 58)) ** 4 < 1:
                continue
            w.plate(G(x, LIP - 3, z), UP, F, (55, 9, 55), W.BLUE)
    w.part = "bank"
    for m in range(46):
        a = math.tau * (m + 0.5) / 46
        d = F * math.cos(a) + S * math.sin(a)
        for h in range(3):
            w.plate(G(0, 28 + 56 * h, 0) + d * (478 - 0 * h), d, UP, (62, 10, 53), C if (m + h) % 3 else B)
    w.part = "fence"                                              # they come over it at four
    for m in range(70):
        a = math.tau * (m + 0.5) / 70
        if math.cos(a - math.pi) > 0.80:
            continue
        d = F * math.cos(a) + S * math.sin(a)
        w.plate(G(0, LIP + 38 + 5 * (m % 2), 0) + d * 446, d, UP, (28, 6, 72), W.BLUE if m % 5 else C)
    w.part = "board"                                              # and nobody has
    for m in range(3):
        w.plate(G(HL + 62 - 46 * m, LIP + 62, 0), UP, F, (34, 6, 44), C)
    for g in (-1, 1):
        w.plate(G(HL + 74, LIP + 30, 15 * g), S, UP, (13, 7, 56), W.BLUE)
        for m in range(3):
            stick(w, G(-HL - 20 + 24 * m, LIP + 40, -56 + 24 * g), G(-HL + 2 + 24 * m, LIP + 40 - (22 if m else 0), -56 + 24 * g), 5, 5, C)
    w.part = "step"
    for m in range(4):
        w.plate(G(-HL + 22 + 17 * m, LIP - 8 - 14 * m, -56), UP, S, (16, 9, 44), W.BLUE)


def skater(w, x, z, u, f, k, hue, arms):
    c = G(x[0], x[1], x[2]) if isinstance(x, tuple) else x
    s = np.cross(u, f)
    w.part = "skateboard"
    w.plate(c + u * 11, u, f, (17, 5, 60), C)
    for e in (-1, 1):
        w.plate(c + u * 14 + f * 34 * e, W.unit(u - f * e * 0.7), f, (16, 5, 14), C)
        for g in (-1, 1):
            w.plate(c + u * 5 + f * 20 * e + s * 7 * g, s, f, (9, 5, 9), W.BLUE)
    person(w, c + u * 14, u, W.unit(s + f * 0.4), hue, W.BLUE, arms, k)


def children(w):
    for m, t in enumerate((0.03, 0.115, 0.19, 0.27, 0.36, 0.60, 0.69, 0.77, 0.87, 0.95)):
        x, z, nx, nz = edge(t)                                    # one behind the other, all of the way round the wall
        out = F * nx + S * nz
        bot = deep(x)
        rr = min(RR, (LIP - bot) * 0.9)
        a = (1.22, 0.75, 1.1, 0.5, 1.3)[m % 5]
        c = G(x, bot + rr * (1 - math.cos(a)), z) - out * rr * (1 - math.sin(a))
        n = W.unit(UP * math.cos(a) - out * math.sin(a))
        x2, z2 = edge(t + 0.01)[:2]
        f = W.unit(F * (x2 - x) + S * (z2 - z))
        f = W.unit(f - n * (f @ n))
        skater(w, c + n * 5, 0, n, f, 1.22, (B, C, B)[m % 3], (1.5, 1.9))
    x, z, nx, nz = edge(0.485)
    skater(w, G(x + 40, LIP + 80, z), 0, W.unit(UP * 0.6 + F * 0.8), W.unit(UP * 0.8 - F * 0.6), 1.2, B, (2.6, 1.4))      # touches the sky with one hand
    for m in range(26):                                           # the rest, with their feet over
        t = (m + 0.5) / 26
        x, z, nx, nz = edge(t)
        if abs(x) > HL * 0.93:
            continue
        out = F * nx + S * nz
        person(w, G(x, LIP + 12, z) + out * 17, UP, -out, (B, C, W.BLUE, B)[m % 4], (C, W.BLUE, A)[m % 3], ((0.4, 0.4), (0.4, 2.6), (2.6, 2.6))[m % 3], 0.74)


def house_(w):
    """he knows all about it"""
    c = G(-405, LIP, 0)
    w.part = "villa"
    for h in range(2):
        for m in range(6):
            z = 52 * (m - 2.5)
            w.plate(c + S * z + UP * (32 + 74 * h) + F * 10, F, UP, (20 if m % 2 else 49, 9, 66), C)
            if m % 2:
                w.part = "pane"
                w.plate(c + S * z + UP * (34 + 74 * h) + F * 4, F, UP, (26, 5, 50), A)
                w.part = "villa"
        w.plate(c + UP * (70 + 74 * h) + F * 18, UP, S, (44, 8, 330), W.BLUE)
    w.part = "blind"
    for m in range(6):
        w.plate(c + S * 52 * (m - 2.5) + UP * 62 + F * 52, W.unit(UP + F * 0.4), S, (34, 5, 46), B if m % 2 else W.BLUE)
    person(w, c + UP * 78 + S * 26 + F * 26, UP, S, W.BLUE, B, (0.4, 0.4), 0.72)
    w.part = "jug"
    t = c + F * 92 + S * 130
    w.plate(t + UP * 27, UP, F, (44, 5, 44), W.BLUE)
    w.plate(t + UP * 13, F, UP, (8, 8, 22), W.BLUE)
    hoop(w, t + UP * 40, UP, F, 8, 7, 18, 4, (C,))
    stick(w, t + S * 34 + UP * 2, t + S * 28 + UP * 74, 5, 5, C)
    w.plate(t + S * 34 + UP * 5, S, F, (12, 9, 26), B)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.60

    def put(k, d, x, z):
        c = d * (rise(d) + 4)
        f = turned(d, UP)
        if k % 4 == 1:                                            # palms
            w.part = "palm"
            for m in range(4):
                w.plate(c + d * (22 + 40 * m) + f * 3 * m, f, d, (14, 14, 38), C)
            for m in range(7):
                a = math.tau * m / 7
                v = f * math.cos(a) + np.cross(d, f) * math.sin(a)
                w.plate(c + d * 176 + v * 36, W.unit(d + v * 0.25), W.unit(v - d * 0.25), (20, 5, 56), A)
                w.plate(c + d * 158 + v * 82, W.unit(d + v * 0.9), W.unit(v - d * 0.9), (17, 5, 44), A)
        elif k % 4 == 3:                                          # other people's pools, with water in
            w.part = "water"
            for m in range(2):
                w.plate(c + d * 4 + f * 34 * (m - 0.5), d, f, (52, 6, 32), A)
            hoop(w, c + d * 7, d, f, 58, 12, 9, 12, (W.BLUE,))
        else:
            home(w, d, f, (W.BLUE, C)[k // 4 % 2], (B, B, C)[k % 3], 1.2, 1, A)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("under", W.BLUE, False, 0)
        return ("land", (C if d @ S > 0.1 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(5 * q) > 0.3 else (W.BLUE, 0))


def build(w):
    children(w)
    pool(w)
    house_(w)
    deck(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    children(w)
    pool(w)
    house_(w)
    deck(w)
    city(w)
    core(w)
    air.fill(w, "chair", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="duck")
    land.first(w, "skateboard", "hat", "arm", "man", "jug", "drain", "step", "board", "blind", "pane", "villa", "coping", "floor", "wall", "fence", "deck", "bank", "palm", "water", "window", "house", "roof", "under", "land", "core", "core")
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
    "whole": look(F * 640 + S * 480 + UP * 1130, UP * 640, 104, UP),
    "in": look(G(-150, LIP + 34, 20), G(240, LIP - 90, -10), 108, UP),
    "deep": look(G(120, deep(120) + 74, 0), G(-260, LIP + 10, 0), 112, UP),
    "board": look(G(HL + 120, LIP + 120, 90), G(0, LIP - 90, -20), 106, UP),
    "house": look(G(-250, LIP + 120, 250), G(20, LIP - 60, -40), 106, UP),
    "far": look(-F * 640 - S * 700 + UP * 980, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Airyinhere", "cytoplasm": ("Hedgerow", "even"), "sky": "Reedtip"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lycosa", "Mass", 4), ("Warthog", "Time", 4), ("FrilledLizard", "Charge", 3), ("AntLion", "Space", 4), ("Myrmeleon", "Charge", 4))]
HIVES = []

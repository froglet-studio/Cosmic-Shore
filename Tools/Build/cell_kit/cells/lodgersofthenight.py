"""Night has been let out to lodgers and there is a different person in every hour.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lodgersofthenight"
SEED = 4686
NAME = "The Three O'Clock Has Been Crying Again"
DESCRIPTION = "Eleven is a couple who are always just going up. Twelve has the big room and clocks. One is a man with a van. Two is a nurse. Three cannot sleep and walks up and down and the whole of the rest of them can hear it. Four has the birds in the attic and is not allowed to let them go. Five is a baker and has flour on the stairs. Six rents it by the week. The landlady is the moon and she comes round with a lamp to see who is still up. Fly up the stairs from eleven to six with your lamp out, past the one who is walking, and through the attic when the birds go."
ORIGIN = {
    "maker": "the moon, it is her house",
    "today": "eight hours, and one each",
    "needs": "four to stop crying",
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


WX, WZ, FH = 176.0, 104.0, 77.0


def rise(d):
    return table(d, 330, 0.5)


HUE = (C, A, B, C, A, B, C)


def shell(w):
    for n in range(8):
        y = 6 + FH * n
        w.part = "deck"
        for i in range(8):
            for j in range(4):
                if n and i in (6, 7) and j in (0, 1):             # the stairs go up through here
                    continue
                w.plate(G(-WX + 22 + 44 * i, y, -WZ + 26 + 52 * j), UP, F, (49, 8, 41), W.BLUE if (i + j) % 3 else B)
        if n == 7:
            break
        w.part = "wall"
        for i in range(8):
            if i % 3 == 1:
                w.part = "window"
                w.plate(G(-WX + 22 + 44 * i, y + 41, WZ + 4), S, UP, (25, 7, 40), C if HUE[n] != C else A)
                w.part = "wall"
            else:
                w.plate(G(-WX + 22 + 44 * i, y + 41, WZ + 4), S, UP, (41, 9, 70), HUE[n])
        for e in (-1, 1):
            for j in range(4):
                if e > 0 and j < 2:
                    continue
                w.plate(G((WX + 5) * e, y + 41, -WZ + 26 + 52 * j), F, UP, (48, 9, 70), HUE[n] if j % 3 else W.BLUE)
        w.part = "wall"
        w.plate(G(76, y + 41, 52), F, UP, (92, 7, 70), W.BLUE)
        w.part = "stair"                                          # past the one who is walking
        for i in range(9):
            w.plate(G(98 + 9 * i, y + 8 + 8.8 * i, -WZ + 24 if n % 2 else -WZ + 74), UP, S, (8.5, 7, 44), W.BLUE if i % 2 else HUE[(n + 1) % 7])
        for i in range(4):
            w.plate(G(100 + 22 * i, y + 42 + 20 * i, -WZ - 2), S, UP, (5, 5, 36), C)
    w.part = "roof"
    y = 6 + FH * 7
    for i in range(8):
        for e in (-1, 1):
            for h in range(3):
                if e < 0 and 2 <= i <= 4 and h < 2:               # and out they go
                    continue
                v = W.unit(UP * 0.62 - S * e)
                w.plate(G(-WX + 22 + 44 * i, y + 2, (WZ + 14) * e) + v * (22 + 42 * h), W.unit(UP + S * 0.62 * e), F, (40, 9, 42), B if (i + h) % 4 else W.BLUE)


def lodgers(w):
    """eleven, twelve, one, two, three, four, five"""
    fl = lambda n: 10 + FH * n
    P = lambda x, n, z, c1, c2, arms=(0.4, 0.4), f=None, k=0.56: person(w, G(x, fl(n), z), UP, -S if f is None else f, c1, c2, arms, k)
    w.part = "lodger"
    P(60, 0, -60, B, A, f=F)                                      # always just going up
    P(20, 0, -50, W.BLUE, C, f=F)
    w.part = "thing"
    for k in range(9):                                            # twelve has all of the clocks
        w.plate(G(-150 + 27 * k, fl(1) + 24 + 7 * (k % 3), 80), S, UP, (19, 14, 40 + 10 * (k % 3)), B if k % 2 else C)
        w.plate(G(-150 + 27 * k, fl(1) + 48 + 10 * (k % 3), 71), S, UP, (12, 5, 12), W.BLUE)
    w.part = "lodger"
    P(-60, 1, -20, C, B, (3.0, 3.0))
    w.part = "thing"                                              # one is a man with a van, or some of it
    for k in range(7):
        w.plate(G(-140 + 30 * k, fl(2) + 16 + 24 * (k % 2), 50 - 40 * (k % 3)), UP, F, (26, 24, 26), A if k % 2 else C)
    w.part = "lodger"
    P(-20, 2, -76, A, W.BLUE, (1.5, 1.5), f=F)
    P(-96, 3, -40, W.BLUE, W.BLUE, (1.4, 0.4), f=F)               # two is a nurse
    w.part = "thing"
    for k in range(3):
        w.plate(G(-110 + 64 * k, fl(3) + 18, 52), UP, S, (36, 14, 74), W.BLUE if k % 2 else C)
        w.plate(G(-110 + 64 * k, fl(3) + 30, 78), UP, S, (28, 8, 18), B)
    w.part = "lodger"                                             # three cannot sleep
    for k in range(6):
        if k in (0, 3, 5):
            P(-140 + 36 * k, 4, -58 + 10 * (k % 2), B, C, (0.6, 0.6), f=F if k % 2 else -F)
    w.part = "tear"
    for k in range(12):
        w.plate(G(-150 + 19 * k, fl(4) + 4, -84 + 9 * (k % 3)), UP, F, (11, 5, 14), A)
    w.part = "cage"                                               # four has got the birds
    for k in range(4):
        c = G(-134 + 58 * k, fl(5) + 34, 30 - 50 * (k % 2))
        for i in range(8):
            a = math.tau * i / 8
            w.plate(c + F * 20 * math.cos(a) + S * 20 * math.sin(a), F * math.cos(a) + S * math.sin(a), UP, (4, 4, 40), C)
        w.plate(c - UP * 24, UP, F, (42, 6, 42), B)
        w.part = "bird"
        for e in (-1, 1):
            w.plate(c + F * 7 * e, W.unit(UP + F * 0.5 * e), S, (13, 4, 11), W.BLUE)
        w.part = "cage"
    w.part = "lodger"
    P(-20, 5, -70, A, B, (1.6, 2.8))
    w.part = "thing"                                              # five is a baker
    for k in range(15):
        w.plate(G(-150 + 33 * (k % 5), fl(6) + 14 + 23 * (k // 5), 72), UP, F, (30, 13, 27), C if k % 4 else W.BLUE)
    w.plate(G(-70, fl(6) + 26, -16), UP, F, (46, 9, 150), W.BLUE)
    w.part = "lodger"
    P(-70, 6, -72, W.BLUE, W.BLUE, (1.3, 1.3), f=S)
    w.part = "bird"                                               # and he has let them go
    for k in range(44):
        q = k / 44
        a = 5.2 * q + 2.4 * k
        c = G(-60 - 150 * q * math.sin(3 * q), 6 + FH * 7 + 52 - 60 * q, -96 - 470 * q) + (F * math.cos(a) + UP * math.sin(a)) * (26 + 84 * q)
        v = W.unit(-S + UP * 0.3 + F * math.sin(5 * q))
        s = np.cross(UP, v)
        for e in (-1, 1):
            w.plate(c + s * 10 * e, W.unit(UP + s * 0.6 * e * (-1) ** k), v, (18, 4, 13), W.BLUE if k % 3 else C)


def landlady(w):
    """to see who is still up"""
    c = G(-362, 320, -170)
    look_ = W.unit(G(0, 330, 0) - c)
    w.part = "moon"
    for h in range(-3, 4):
        r = 118 * math.sqrt(max(0.02, 1 - (h / 3.5) ** 2))
        hoop(w, c + UP * 33 * h, UP, look_, r, max(6, round(math.tau * r / 42)), 32, 12, (C,), tilt=0.33 * h, off=0.2 * h)
    s = np.cross(UP, look_)
    w.part = "face"
    for e in (-1, 1):
        w.plate(c + look_ * 122 + s * 36 * e + UP * 22, look_, s, (15, 9, 25), W.BLUE)
        w.plate(c + look_ * 124 + s * 36 * e + UP * 44, look_, W.unit(s + UP * 0.3 * e), (7, 9, 32), B)
    w.plate(c + look_ * 124 - UP * 34, look_, s, (9, 9, 42), B)
    w.part = "scarf"
    for i in range(7):
        a = 0.5 * (i - 3)
        w.plate(c + UP * (112 * math.cos(a) + 18) + s * 122 * math.sin(a) + look_ * 24, W.unit(UP * math.cos(a) + s * math.sin(a)), look_, (50, 9, 84), A if i % 2 else W.BLUE)
    w.part = "lamp"
    q = c + look_ * 176 - UP * 62 + s * 40
    for i in range(3):
        w.plate(c + (q - c) * (0.62 + 0.13 * i), UP, W.unit(q - c), (13, 13, 21), C)
    hoop(w, q, UP, F, 20, 6, 38, 5, (W.BLUE,), tilt=9)
    w.plate(q, F, UP, (18, 18, 25), C)
    w.plate(q + UP * 28, UP, F, (38, 9, 38), A)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.72

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4:
            hs(w, c + d * 3, d, f, (B, W.BLUE, B, A)[k % 4], (B, A, B)[k // 2 % 3], 1 + k % 3, 1.0, C if k % 5 == 0 else W.BLUE)
        else:
            w.part = "lamp"
            for h in range(4):
                w.plate(c + d * (20 + 38 * h), f, d, (8, 8, 36), W.BLUE)
            w.plate(c + d * 172, d, f, (30, 9, 30), A)
            w.plate(c + d * 156, f, d, (18, 18, 22), C)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        if abs(math.sin(2.5 * math.atan2(d @ S, d @ F))) < 0.13:
            return ("road", W.BLUE, False, 0)
        return ("land", (C, B, C, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    """he is not due until seven"""
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat > 0.15 else (B if int(q * 10 / math.pi) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lodgers(w)
    landlady(w)
    shell(w)
    rest(w)
    core(w)
    air.fill(w, "bed", "steps", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="star")
    land.first(w, "tear", "bird", "face", "cage", "lamp", "lodger", "thing", "stair", "scarf", "moon", "window", "wall", "deck", "door", "house", "roof", "road", "land", "core", "core")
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
    "whole": look(-S * 860 + UP * 860 + F * 420, UP * 700, 104, UP),
    "front": look(G(-40, 300, -560), G(-10, 320, 0), 100, UP),
    "stairs": look(G(240, 70, -160), G(110, 330, -40), 106, UP),
    "three": look(G(-250, 372, -130), G(20, 366, 10), 104, UP),
    "birds": look(G(80, 470, -470), G(-60, 590, -60), 106, UP),
    "landlady": look(G(-100, 380, -400), G(-372, 340, -170), 102, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Midnight", "layers"), "sky": "Drifters"}
FLORA = [
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Acherontia", "Mass", 4), ("Orthocone", "Time", 4), ("MoonMoth", "Charge", 4), ("Bathypterois", "Space", 4), ("Whale", "Space", 2))]
HIVES = []

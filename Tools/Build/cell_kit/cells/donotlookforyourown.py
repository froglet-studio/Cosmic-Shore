"""A town square with eight people in it, throwing enormous flags as high as the bell tower and catching each other's.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "donotlookforyourown"
SEED = 4464
NAME = "Do Not Look Up for Your Own One"
DESCRIPTION = "There are eight of them and they are all wearing tights. A drum goes, and eight flags as big as bedsheets go straight up past the third floor windows, turning over and over, and for about four seconds nobody in the square has got anything in their hands. The thing is not to look for your own one. Yours is coming down on somebody else. You look for the one that is coming down on you, and you put your hand out as if you were asking for change. Everybody's granny is leaning out of a window. One of the flags has gone round a chimney."
ORIGIN = {
    "maker": "eight people in tights and everybody's granny",
    "today": "silk, lead in the handles and a drum",
    "needs": "eight people who trust each other",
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


def way(q):
    return F * math.cos(q) + S * math.sin(q)


def pattern(m, i, j):
    """a flag for each street, and no two streets are speaking"""
    a, b = i - 2, j - 2
    return ((a + b) % 2 == 0, abs(a) == abs(b), abs(a) + abs(b) == 2, max(abs(a), abs(b)) == 2, a == 0 or b == 0, (i + 2 * j) % 5 < 2, abs(a) + abs(b) < 2, j % 2 == 0)[m % 8]


HUES = ((C, B), (A, W.BLUE), (B, C), (C, W.BLUE), (B, A), (A, C), (C, A), (B, W.BLUE))


def flag(w, c, u, v, m, side=30):
    """hung from its stick along u, blowing out along v"""
    v = W.unit(v - u * (u @ v))
    n = np.cross(u, v)
    w.part = "stick"
    for g in range(3):
        w.plate(c + u * (-side * 2.9 + side * 2.0 * g), n, u, (7, 7, side * 1.9), W.BLUE)
    w.plate(c - u * side * 4.1, n, u, (11, 11, 14), C)
    w.plate(c + u * side * 2.45 , n, u, (12, 12, 12), C)
    w.part = "flag"
    for j in range(5):
        a = 0.55 * math.sin(1.25 * j + m)
        for i in range(5):
            p = c + u * side * (i - 2) * 0.98 - u * 2.0 * j + v * (side * (j + 0.5) + 6) + n * 13 * math.sin(1.25 * j - 1.2 + m)
            w.plate(p, W.unit(n - v * a), W.unit(v + n * a), (side * 0.95, 4, side * 0.98), HUES[m % 8][0 if pattern(m, i, j) else 1])


def air(w):
    for m in range(8):
        q = 2 * math.pi * (m + 0.5) / 8 + 0.2
        p = G(0, (292, 380, 330, 424)[m % 4], 0) + way(q) * (112 + 30 * (m % 2))
        t = way(q + math.pi / 2)
        a = 0.9 * m + 0.4
        u = W.unit(UP * math.cos(a) + t * math.sin(a))
        flag(w, p, u, W.unit(way(q) * 0.7 + t * math.cos(a) - UP * math.sin(a)), m)
    p = G(0, 0, 0) + way(0.38) * 372 + UP * 296                    # and one of them went round a chimney
    flag(w, p, W.unit(UP + way(0.38) * 0.9), way(0.38 + math.pi / 2), 3, 23)


def throwers(w):
    for m in range(8):
        q = 2 * math.pi * (m + 0.5) / 8 + 0.2
        c = G(0, 3, 0) + way(q) * 156
        person(w, c, UP, -way(q), HUES[m][0], HUES[m][1], (2.6, 2.1 + 0.1 * (m % 4)), 1.15)
    w.part = "drum"
    for m in range(6):
        c = G(0, 3, 0) + way(2.98 + 0.13 * m) * 226
        f = -way(2.98 + 0.13 * m)
        s = np.cross(UP, f)
        person(w, c, UP, f, B if m % 2 else C, W.BLUE, (1.2, 1.2), 0.82)
        w.part = "drum"
        for h in range(2):
            hoop(w, c + f * 26 + UP * (34 + 13 * h), UP, f, 13, 7, 12, 5, (C,) if h else (A,))


SIDES = [(0.38, 4), (0.98, 3), (1.62, 4), (2.24, 3), (3.66, 3), (4.30, 4), (4.92, 3), (5.54, 4)]


def palaces(w):
    for k, (q, floors) in enumerate(SIDES):
        v, t = way(q), way(q + math.pi / 2)
        f = -v
        c = G(0, 0, 0) + v * 334
        hue = (B, W.BLUE, B, C)[k % 4]
        w.part = "arch"
        for m in range(5):
            x = 44 * (m - 2)
            w.plate(c + t * (x - 22) + UP * 25, f, UP, (11, 13, 48), C if hue != C else B)
            if m == 4:
                w.plate(c + t * (x + 22) + UP * 25, f, UP, (11, 13, 48), C if hue != C else B)
            for g in (-1, 1):
                w.plate(c + t * (x + 10 * g) + UP * 55, f, W.unit(t - UP * 0.75 * g), (9, 13, 24), W.BLUE)
        w.part = "wall"
        for h in range(floors):
            y = 70 + 52 * h
            for m in range(5):
                x = 44 * (m - 2)
                w.part = "wall"
                w.plate(c + t * x + UP * (y + 44), f, t, (15, 12, 42), hue)
                for g in (-1, 1):
                    w.plate(c + t * (x + 16 * g) + UP * (y + 18), f, UP, (11, 12, 35), hue)
                w.part = "pane"
                w.plate(c + t * x + UP * (y + 18) + v * 3, f, UP, (18, 5, 33), A)
                if (m + h + k) % 4 == 0:                          # granny
                    w.part = "granny"
                    p = c + t * x + UP * (y + 6) + f * 15
                    w.plate(p + UP * 7, f, UP, (15, 12, 16), (C, B, W.BLUE)[(m + k) % 3])
                    w.plate(p + UP * 22, f, UP, (10, 10, 11), W.BLUE)
                    for g in (-1, 1):
                        w.plate(p + t * 11 * g + f * 9 + UP * 6, UP, f, (5, 5, 16), C)
            w.part = "sill"
            for m in range(3):
                w.plate(c + t * 74 * (m - 1) + UP * (y - 4) + f * 7, UP, t, (16, 6, 70), W.BLUE)
        y = 70 + 52 * floors
        w.part = "battlement"
        for m in range(8):
            w.plate(c + t * 28 * (m - 3.5) + UP * (y + 11), f, UP, (17, 12, 24), hue)
        w.part = "tiles"
        for m in range(4):
            w.plate(c + v * 48 + t * 55 * (m - 1.5) + UP * (y + 4), W.unit(UP + f * 0.25), t, (74, 8, 52), C if hue != C else B)
        for m in range(2):
            w.part = "chimney"
            w.plate(c + v * 52 + t * 80 * (2 * m - 1) + UP * (y + 28), f, UP, (17, 17, 42), W.BLUE)


def belltower(w):
    """somebody is up there as well"""
    q = 3.0
    c = G(0, 0, 0) + way(q) * 372
    v, t = way(q), way(q + math.pi / 2)
    w.part = "tower"
    for h in range(8):
        for a, b in ((v, t), (-v, t), (t, v), (-t, v)):
            for g in (-1, 1):
                w.plate(c + a * 34 + b * 18 * g + UP * (27 + 53 * h), a, UP, (33, 10, 51), C if h % 2 else B)
    w.part = "belfry"
    y = 430
    w.plate(c + UP * y, UP, v, (96, 10, 96), W.BLUE)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(c + v * 32 * a + t * 32 * b + UP * (y + 36), v, UP, (12, 12, 62), C)
    for m in range(3):
        hoop(w, c + UP * (y + 50 - 13 * m), UP, v, 11 + 5 * m, 7, 13, 5, (A,), tilt=-0.2)
    for m in range(4):
        hoop(w, c + UP * (y + 80 + 17 * m), UP, v, 44 - 11 * m, 8, 21, 7, (B,), tilt=0.7)
    w.plate(c + UP * (y + 158), v, UP, (7, 7, 34), C)
    w.part = "clock"
    for m in range(12):
        a = 2 * math.pi * m / 12
        w.plate(c - v * 44 + (UP * math.cos(a) + t * math.sin(a)) * 24 + UP * 350, v, UP, (6, 5, 6), W.BLUE)
    w.plate(c - v * 45 + UP * 358, v, UP, (5, 5, 20), A)
    w.plate(c - v * 45 + UP * 350 - t * 7, v, t, (5, 5, 13), A)


def crowd(w):
    n = 0
    for k in range(74):
        q = 2.39996 * k
        r = 238 + 62 * ((k * 5) % 7) / 7
        if abs((q - 3.3 + math.pi) % (2 * math.pi) - math.pi) < 0.52:
            continue
        n += 1
        person(w, G(0, 3, 0) + way(q) * r, UP, W.unit(UP * 0.0 - way(q)), (A, W.BLUE, B, C)[n % 4], (C, B, W.BLUE)[n % 3], ((0.4, 0.4), (2.6, 2.6), (0.4, 2.7))[n % 3], 0.66)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.60

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (B, W.BLUE, C)[k % 3], (C, C, B)[k % 3], 1.25, 1 + k % 3, A)
    spread(w, 118, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            q = math.atan2(d @ S, d @ F)
            return ("square", W.BLUE if int((q + math.pi) / (2 * math.pi) * 18) % 2 else A, False, 0)
        return ("land", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * q) > -0.2 else (B, 0))


def build(w):
    air(w)
    throwers(w)
    belltower(w)
    palaces(w)
    crowd(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    air(w)
    throwers(w)
    belltower(w)
    palaces(w)
    crowd(w)
    town(w)
    core(w)
    land.first(w, "clock", "granny", "pane", "stick", "flag", "drum", "hat", "arm", "man", "arch", "belfry", "sill", "chimney", "battlement", "wall", "tower", "tiles", "window", "house", "roof", "square", "land", "core", "core")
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
    "whole": look(-F * 520 + S * 640 + UP * 1160, UP * 600, 104, UP),
    "throw": look(G(250, 110, 60), G(-120, 260, -30), 108, UP),
    "up": look(G(40, 34, 60), G(-10, 400, -10), 112, F),
    "among": look(G(-20, 350, 20), G(-330, 330, -40), 108, UP),
    "belfry": look(G(-290, 545, 140), G(40, 230, 0), 104, UP),
    "far": look(F * 940 + UP * 1000 - S * 300, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Cupfinal", "cytoplasm": ("Parade", "streams"), "sky": "Jugglers"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Charge", 4), ("Lyrebird", "Mass", 4), ("Cicada", "Time", 4), ("Tapejara", "Space", 2), ("Centrocercus", "Time", 4))]
HIVES = []

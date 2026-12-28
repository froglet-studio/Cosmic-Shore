"""A walled town at sunset with its one big gate being pushed shut, and everybody who is still outside running.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "beforetheyshutthegate"
SEED = 4474
NAME = "Wait, I Only Went to Look at a Cow"
DESCRIPTION = "They shut it when the sun goes, and they do not open it until the morning, and it does not matter who you are or what you have got under your arm. There is a bell. When it starts to go you have as long as it takes four men to push. Look at them all coming down the hill. There is somebody with a goose, and a bride, and a whole family on one donkey, and a man who only went out to look at a cow. The left half is shut already. There is an inn outside the wall for the ones who are late, and it is not at all nice, and it belongs to the man who rings the bell."
ORIGIN = {
    "maker": "four men who do this every night",
    "today": "two very big doors and one bell",
    "needs": "an innkeeper who also rings the bell",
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


CX = -140.0                                                       # the middle of the town
WR = 292.0                                                        # and how far off its wall is
GX = CX + WR


def turret(w, c, r, floors, hue, tile):
    w.part = "turret"
    n = max(7, int(2 * math.pi * r / 38))
    for h in range(floors):
        hoop(w, c + UP * (27 + 53 * h), UP, F, r, n, 51, 11, (hue, hue, W.BLUE) if h % 2 else (hue,), tilt=0.02, off=0.5 * (h % 2))
    y = 53 * floors
    w.part = "merlon"
    for m in range(8):
        a = 2 * math.pi * (m + 0.5) / 8
        v = F * math.cos(a) + S * math.sin(a)
        w.plate(c + v * (r + 5) + UP * (y + 13), v, UP, (18, 9, 26), hue)
    w.part = "cone"
    for m in range(4):
        hoop(w, c + UP * (y + 34 + 24 * m), UP, F, (r - 4) * (1 - m / 4.2), max(5, 9 - m), 27, 8, (tile,), tilt=0.75)
    w.plate(c + UP * (y + 140), F, UP, (5, 5, 44), W.BLUE)
    w.plate(c + UP * (y + 150) + S * 16, F, S, (18, 4, 28), C if tile != C else A)


def gate(w):
    for g in (-1, 1):
        turret(w, G(GX, 0, 122 * g), 46, 5, B, C)
    w.part = "arch"
    for m in range(9):
        a = math.pi * (m + 0.5) / 9
        for x in (-22, 14):
            w.plate(G(GX + x, 156 + 76 * math.sin(a), 76 * math.cos(a)), W.unit(UP * math.sin(a) + S * math.cos(a)), W.unit(-S * math.sin(a) + UP * math.cos(a)), (33, 13, 27), C if m % 2 else W.BLUE)
    w.part = "over"
    for i in range(5):
        w.plate(G(GX - 4, 262, 32 * (i - 2)), F, UP, (30, 16, 34), B)
        w.plate(G(GX - 4, 294, 32 * (i - 2)), F, UP, (17, 14, 24), B)
    w.part = "bell"                                               # you have as long as this takes
    c = G(GX - 4, 0, 0)
    for g in (-1, 1):
        w.plate(c + UP * 346 + S * 42 * g, F, UP, (11, 11, 76), W.BLUE)
    w.plate(c + UP * 388, UP, S, (11, 11, 100), W.BLUE)
    for m in range(4):
        hoop(w, c + UP * (372 - 15 * m) + S * 6 * m, W.unit(UP - S * 0.4), F, 9 + 7 * m, 8, 16, 7, (C,), tilt=-0.35)
    w.part = "door"
    hinge = G(GX + 6, 0, 0)
    for g, a in ((-1, 0.0), (1, 0.86)):                           # half of it is shut already
        h = hinge + S * 72 * g
        t = W.unit(-S * g * math.cos(a) + F * math.sin(a))
        n = W.unit(np.cross(UP, t))
        for i in range(3):
            for j in range(4):
                top = 206 if i == 2 else 190 if i == 1 else 160
                hh = top / 4
                w.plate(h + t * (13 + 23 * i) + UP * (6 + hh * (j + 0.5)), n, UP, (21.5, 11, hh * 0.95), A if (i + j) % 2 else W.BLUE)
        w.part = "man"
        if a:
            for k in range(4):
                p = h + t * (16 + 17 * k) + W.unit(F * math.cos(a) + S * g * math.sin(a)) * (34 + 8 * (k % 2))
                push = -W.unit(F * math.cos(a) + S * g * math.sin(a))
                u = W.unit(UP + push * 0.4)
                person(w, p, u, W.unit(push - u * (push @ u)), C if k % 2 else B, W.BLUE, (1.6, 1.6), 0.8)
        w.part = "door"


def ring(w):
    n = 22
    for m in range(1, n):
        a = 2 * math.pi * m / n
        v = F * math.cos(a) + S * math.sin(a)
        if abs(math.sin(a)) < 0.45 and math.cos(a) > 0:
            continue
        c = G(CX, 0, 0) + v * WR
        t = np.cross(UP, v)
        w.part = "wall"
        for h in range(3):
            w.plate(c + UP * (25 + 48 * h), v, t, (46, 18, 2 * math.pi * WR / n * 0.95), B if (h + m) % 4 else W.BLUE)
        w.part = "merlon"
        for e in (-1, 1):
            w.plate(c + UP * 160 + t * 20 * e, v, UP, (20, 12, 24), B)
        if m in (5, 9, 13, 17):
            turret(w, c + v * 8, 34, 4, B, C)


def inside(w):
    k = 0
    for r, n in ((62, 5), (142, 10), (216, 14)):
        for m in range(n):
            a = 2 * math.pi * (m + 0.5) / n
            if math.cos(a) > 0 and abs(math.sin(a)) * r < 44:
                continue
            c = G(CX, 0, 0) + (F * math.cos(a) + S * math.sin(a)) * r
            f = W.unit(-F * math.cos(a) - S * math.sin(a))
            t = np.cross(UP, f)
            k += 1
            fl = 2 + (k * 5) % 3
            hue = (W.BLUE, A, C)[k % 3]
            for h in range(fl):
                for g in (-1, 1):
                    w.part = "house"
                    w.plate(c + f * 24 * g + UP * (26 + 50 * h), f, UP, (52, 8, 48), hue)
                    w.plate(c + t * 30 * g + UP * (26 + 50 * h), t, UP, (38, 8, 48), hue)
                    w.part = "window"
                    w.plate(c + f * 31 * g + UP * (28 + 50 * h), f, UP, (16, 5, 22), C if hue != C else A)
            w.part = "roof"
            for g in (-1, 1):
                w.plate(c + t * 18 * g + UP * (50 * fl + 22), W.unit(UP + t * g * 0.9), f, (50, 8, 62), C if hue != C else B)
    w.part = "keep"
    for h in range(7):
        hoop(w, G(CX, 27 + 53 * h, 0), UP, F, 30, 6, 51, 9, (A, W.BLUE) if h % 2 else (A,), off=0.5 * (h % 2))
    for m in range(4):
        hoop(w, G(CX, 382 + 24 * m, 0), UP, F, 38 - 10 * m, 7, 28, 8, (C,), tilt=0.8)


def road(t, z):
    """down the hill, from the gate"""
    d = W.unit(UP * math.cos(t) + F * math.sin(t) + S * z)
    f = W.unit(-F * math.cos(t) + UP * math.sin(t))
    f = W.unit(f - d * (f @ d))
    return d * (rise(d) + 3), d, f, np.cross(d, f)


def runners(w):
    n = 0
    for k in range(64):
        t = 0.40 + 1.15 * k / 64
        z = 0.07 * math.sin(2.7 * k)
        if k in (9, 10, 11, 25, 26, 27, 41, 42, 43):
            continue
        c, d, f, s = road(t, z)
        n += 1
        u = W.unit(d + f * 0.35)
        person(w, c + d * 5 * (n % 2), u, W.unit(f - u * (f @ u)), (C, A, B, W.BLUE)[n % 4], (W.BLUE, B, C)[n % 3], ((2.6, 1.0), (1.0, 2.4), (2.6, 2.6), (1.4, 2.0))[n % 4], 0.86)
        if n % 6 == 0:
            w.part = "goose"
            p = c + d * 56 + s * 22
            w.plate(p, d, f, (13, 13, 26), W.BLUE)
            w.plate(p + d * 14 + f * 13, f, W.unit(d + f * 0.4), (5, 5, 22), W.BLUE)
            w.plate(p + d * 25 + f * 24, d, f, (5, 5, 10), C)
        if n % 9 == 4:
            w.part = "bundle"
            hoop(w, c + d * 84, d, f, 13, 6, 18, 8, (B if n % 2 else A,))
    for t, hue in ((0.578, C), (0.866, W.BLUE), (1.154, C)):      # a whole family, on one
        c, d, f, s = road(t, 0.0)
        w.part = "donkey"
        for m in range(3):
            hoop(w, c + d * 46 + f * (-20 + 20 * m), f, d, (14, 16, 14)[m], 7, 19, 6, (hue,))
        for x in (-20, 22):
            for g in (-1, 1):
                w.plate(c + f * (x + 6 * g) + s * 9 * g + d * 16, f, W.unit(d + f * 0.3 * g), (8, 8, 31), hue)
        w.plate(c + d * 66 + f * 36, f, W.unit(d + f * 0.6), (13, 13, 26), hue)
        w.plate(c + d * 80 + f * 53, d, f, (14, 13, 28), hue)
        for g in (-1, 1):
            w.plate(c + d * 97 + f * 42 + s * 6 * g, f, d, (6, 4, 22), hue)
        for m in range(3):
            person(w, c + d * (60 + 2 * m) + f * (12 - 17 * m), d, f, (A, B, A)[m], B, (1.4, 1.4), 0.66 - 0.1 * m)
    c, d, f, s = road(0.50, -0.10)                                # the bride
    w.part = "veil"
    for m in range(5):
        w.plate(c + d * (72 - 9 * m) - f * (18 + 18 * m), W.unit(d + f * 0.6), s, (20, 4, 24 + 6 * m), W.BLUE)


def inn(w):
    """it is not at all nice"""
    c = G(330, 0, -216)
    for h in range(2):
        for g in (-1, 1):
            for m in range(3):
                w.part = "house"
                w.plate(c + S * 40 * g + F * 42 * (m - 1) + UP * (28 + 54 * h), S, UP, (39, 9, 51), W.BLUE if h else A)
        for g in (-1, 1):
            w.plate(c + F * 64 * g + UP * (28 + 54 * h), F, UP, (66, 9, 51), W.BLUE if h else A)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + S * 25 * g + UP * 136, W.unit(UP + S * g), F, (72, 9, 140), B)
    w.part = "sign"
    w.plate(c + S * 70 + F * 30 + UP * 88, F, S, (6, 6, 44), W.BLUE)
    w.plate(c + S * 78 + F * 30 + UP * 66, F, UP, (28, 5, 32), C)
    person(w, c + S * 74 - F * 20, UP, S, C, B, (0.6, 2.4), 0.95)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.62 or (d @ F > 0 and abs(d @ S) < 0.22)

    def put(k, d, x, z):
        c = d * rise(d)
        f = turned(d, F)
        if k % 5 == 0:
            home(w, d, turned(d, UP), W.BLUE, C, 1.0, 1, A)
            return
        w.part = "tree"
        w.plate(c + d * 20, f, d, (11, 11, 40), W.BLUE)
        for m in range(4):
            hoop(w, c + d * (48 + 17 * m), d, f, (21, 28, 25, 13)[m], 7, 18, 9, (A if k % 3 else B,), tilt=(-0.3, 0, 0.3, 0.7)[m])
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ F > 0 and abs(d @ S) < 0.135 and d @ UP < 0.92 or (d @ F > 0.24 and abs(d @ S) < 0.13):
            return ("road", W.BLUE if (i + h) % 4 == 0 else B, False, 0)
        if d @ W.unit(G(CX, 0, 0)) > 0.86:
            return ("street", W.BLUE if (i + h) % 2 else A, False, 0)
        return ("land", (C if (int(3 * math.atan2(d @ S, d @ F)) + int(4 * (d @ UP))) % 2 else A) if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat < 0 else (C, 0))


def build(w):
    runners(w)
    gate(w)
    ring(w)
    inside(w)
    inn(w)
    country(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    runners(w)
    gate(w)
    ring(w)
    inside(w)
    inn(w)
    country(w)
    core(w)
    air.fill(w, "lantern", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="key")
    land.first(w, "goose", "bundle", "veil", "hat", "arm", "man", "donkey", "bell", "door", "sign", "merlon", "arch", "over", "turret", "cone", "wall", "window", "house", "roof", "keep", "tree", "road", "street", "land", "core", "core")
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
    "whole": look(F * 760 - S * 560 + UP * 1050, UP * 520, 104, UP),
    "run": look(G(430, 120, 60), G(GX, 150, 0), 104, UP),
    "gate": look(G(GX + 175, 120, 10), G(GX - 60, 130, -30), 108, UP),
    "late": look(road(1.30, 0.16)[0] * 1.24, road(0.75, 0.0)[0] * 1.06, 104, road(1.0, 0)[1]),
    "wall": look(G(CX - 60, 470, 210), G(GX, 120, 0), 104, UP),
    "far": look(F * 940 + S * 300 + UP * 560, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Brambles", "cytoplasm": ("Oakfall", "streams"), "sky": "Twilight"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Charge", 4), ("Gazelle", "Time", 4), ("Chlamyphorus", "Mass", 4), ("Elephant", "Charge", 2), ("Kangaroo", "Space", 2))]
HIVES = []

"""A hundred people making a giant's bed, with a sheet as big as a field.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisonlymeturningover"
SEED = 4610
NAME = "Do the Corners Properly"
DESCRIPTION = "He is only out for an hour. You want forty on each side, and somebody has to call it, and then you all lift together and run, and it goes up in the air like a circus and comes down over the lot of you. There are always four people still underneath. The pillows come by crane. They found a cow in it last week, and he had not said anything. He likes it turned down on the left. Fly in under the sheet while it is still up."
ORIGIN = {
    "maker": "somebody who has to be told twice",
    "today": "one bed, and forty on each side",
    "needs": "him to stay out for another ten minutes",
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


def rise(d):
    return table(d, 470, 1.1)


HX, HZ, TOPY = 312, 192, 112


def sheet_y(x, z):
    q = 1 - min(1.0, (z / 268) ** 2)
    return 104 + 262 * q * (0.55 + 0.45 * math.cos(math.pi * (x - 30) / 660)) + 15 * q * math.sin(0.022 * x + 0.03 * z) + 9 * math.sin(0.05 * x)


def bed(w):
    w.part = "mattress"
    for i in range(13):
        x = -HX + (2 * HX) * (i + 0.5) / 13
        for j in range(8):
            z = -HZ + 2 * HZ * (j + 0.5) / 8
            w.plate(G(x, TOPY + 4 * math.cos(2.4 * i) * math.cos(1.9 * j), z), UP, F, (47, 11, 46), W.BLUE if (i + j) % 3 else A)
    for h in range(3):
        for i in range(13):
            x = -HX + (2 * HX) * (i + 0.5) / 13
            for e in (-1, 1):
                w.plate(G(x, 22 + 32 * h, e * (HZ + 6)), S, F, (30, 11, 46), B if i % 2 else W.BLUE)
        for j in range(8):
            z = -HZ + 2 * HZ * (j + 0.5) / 8
            for e in (-1, 1):
                w.plate(G(e * (HX + 6), 22 + 32 * h, z), F, S, (30, 11, 46), B if j % 2 else W.BLUE)
    w.part = "board"                                              # the end his head goes
    for h in range(8):
        for j in range(7):
            z = -200 + 400 * (j + 0.5) / 7
            if h == 7 and j in (0, 6):
                continue
            w.plate(G(-HX - 34, 24 + 47 * h, z), F, S, (44, 17, 55), C if (h + j) % 5 else W.BLUE)
    for j in range(7):                                            # and his feet
        for h in range(3):
            w.plate(G(HX + 34, 24 + 47 * h, -200 + 400 * (j + 0.5) / 7), F, S, (44, 17, 55), C if (h + j) % 5 else W.BLUE)
    w.part = "knob"
    for x, high in ((-HX - 34, 9), (HX + 34, 4)):
        for e in (-1, 1):
            for h in range(high):
                w.plate(G(x, 24 + 44 * h, e * 222), F, UP, (28, 28, 42), C)
            for h in (-1, 0, 1):
                hoop(w, G(x, 44 * high + 24 + 17 * h, e * 222), UP, F, 23 if h == 0 else 14, 7, 17, 9, (A, W.BLUE), tilt=0.7 * h)


def sheet(w):
    """as big as a field"""
    w.part = "sheet"
    for i in range(15):
        for j in range(14):
            x, z = -232 + 41 * i, -266 + 41 * j - 0
            y = sheet_y(x, z)
            a = W.unit(F * 8 + UP * (sheet_y(x + 4, z) - sheet_y(x - 4, z)))
            b = W.unit(S * 8 + UP * (sheet_y(x, z + 4) - sheet_y(x, z - 4)))
            n = W.unit(np.cross(b, a))
            edge = i in (0, 14) or j in (0, 13)
            slope = 8 / max(4.0, math.hypot(8, sheet_y(x, z + 4) - sheet_y(x, z - 4)))
            w.plate(G(x, y, z), n, W.unit(b - n * (b @ n)), (39, 6, min(74, 40 / slope)), C if edge else (A if (i // 3 + j // 3) % 2 else W.BLUE))


def hands(w):
    n = 0
    for e in (-1, 1):                                             # forty on each side, and some of them are small
        for i in range(15):
            x = -232 + 40 * i
            n += 1
            w.part = "maker"
            k = (0.92, 0.74, 0.98, 0.86)[(i * 3 + (e > 0)) % 4]
            person(w, G(x, 6, e * 292), W.unit(UP + S * e * 0.18), -S * e, (A, B, C)[n % 3], (B, C, W.BLUE)[n % 3], (2.2, 2.2), k)
            if i % 2:
                person(w, G(x + 18, 6, e * 352), UP, -S * e, (C, A, B)[n % 3], (W.BLUE, B, A)[n % 3], (2.6, 0.5) if i % 4 == 1 else (0.5, 1.0), k * 0.86)
    w.part = "maker"
    for i, (x, z, q) in enumerate(((-120, 40, 0.4), (-30, -70, 2.2), (80, 60, 4.0), (170, -30, 5.2))):
        g = F * math.cos(q) + S * math.sin(q)                     # these are the four that are always underneath
        person(w, G(x, TOPY + 7, z), UP, g, (C, B, A, C)[i], (A, C, B, W.BLUE)[i], (2.6, 2.4) if i % 2 else (0.7, 2.7), 0.95)
    w.part = "cow"                                                # and he had not said anything
    c = G(210, TOPY + 8, 96)
    f, s = -F, -S
    for h in range(3):
        hoop(w, c + UP * 48 + f * (24 * h - 24), f, UP, 21, 8, 24, 9, (W.BLUE, W.BLUE, B))
    for x in (-24, 24):
        for e in (-1, 1):
            w.plate(c + f * x + S * 11 * e + UP * 15, F, UP, (9, 9, 28), W.BLUE)
    w.plate(c + f * 52 + UP * 64, f, W.unit(f - UP * 0.6), (18, 17, 32), B)
    for e in (-1, 1):
        w.plate(c + f * 40 + S * 15 * e + UP * 80, f, W.unit(S * e + UP), (5, 5, 17), C)
    w.part = "caller"                                             # somebody has to call it
    for g in (-1, 1):
        for h in range(5):
            w.plate(G(408 - 9 * h, 22 + 34 * h, 17 * g), F, W.unit(UP - F * 0.26), (8, 8, 34), C)
    for h in range(7):
        w.plate(G(406 - 6 * h, 24 + 23 * h, 0), UP, S, (7, 7, 28), W.BLUE)
    person(w, G(376, 176, 0), UP, -F, B, C, (2.8, 1.8), 1.0)


def pillow(w, c, u, f, k, hue):
    s = np.cross(u, f)
    for i in range(4):
        for j in range(3):
            x, z = (i - 1.5) * 41, (j - 1) * 39
            m = 26 * math.cos(x / 100) * math.cos(z / 74)
            for e in (-1, 1):
                n = W.unit(u * e + s * x / 150 + f * z / 100)
                a = W.unit(s - n * (s @ n))
                w.plate(c + (s * x + f * z + u * e * m) * k, n, a, (38 * k, 9 * k, 40 * k), hue if (i + j) % 3 else W.BLUE)


def crane(w):
    w.part = "pillow"
    pillow(w, G(-252, TOPY + 38, 92), UP, F, 1.0, C)              # that one is on
    c = G(-252, 372, -70)
    pillow(w, c, W.unit(UP + S * 0.24), F, 1.0, C)
    w.part = "crane"
    m = G(-392, 0, -232)
    for h in range(9):
        for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            w.plate(m + UP * (24 + 50 * h) + F * 17 * a + S * 17 * b, F, UP, (8, 8, 48), C)
        q = -1 if h % 2 else 1
        stick(w, m + UP * (4 + 50 * h) - F * 17 * q + S * 17, m + UP * (48 + 50 * h) + F * 17 * q + S * 17, 5, 5, W.BLUE)
        stick(w, m + UP * (4 + 50 * h) - F * 17 * q - S * 17, m + UP * (48 + 50 * h) + F * 17 * q - S * 17, 5, 5, W.BLUE)
    a, b = m + UP * 462, G(-252, 512, -70)
    v = W.unit(b - a)
    for i in range(-2, 6):
        for e in (-1, 1):
            w.plate(a + v * (42 * i + 20) + np.cross(UP, v) * 11 * e, UP, v, (8, 9, 41), C)
        w.plate(a + v * (42 * i + 20) + UP * 13, UP, np.cross(UP, v), (8, 7, 20), W.BLUE)
    w.plate(a - v * 88 - UP * 20, UP, v, (30, 34, 30), B)
    w.part = "rope"
    for h in range(3):
        w.plate(c + UP * (60 + 32 * h), F, UP, (6, 6, 30), W.BLUE)


def room_(w):
    w.part = "slipper"                                            # he is only out for an hour
    for k in (0, 1):
        c = G(60 + 104 * k, 4, 428 - 24 * k)
        f = W.unit(S * -1 + F * (0.15 - 0.4 * k))
        s = np.cross(UP, f)
        for i in range(5):
            w.plate(c + f * (30 * i - 60) + UP * 5, UP, f, (52 - 5 * abs(i - 2), 9, 29), B)
        for i in range(3):
            for j in range(5):
                a = math.pi * (j + 0.5) / 5
                w.plate(c + f * (10 + 26 * i) + (s * 31 * math.cos(a) + UP * 36 * math.sin(a) * (1 - 0.2 * i)), W.unit(s * math.cos(a) + UP * math.sin(a) + f * 0.2), f, (20, 7, 25), C if i % 2 else W.BLUE)
    w.part = "stand"                                              # his water, and his other teeth
    c = G(-330, 0, 330)
    for h in range(3):
        for a, b in ((F, S), (S, F)):
            for e in (-1, 1):
                w.plate(c + UP * (22 + 40 * h) + a * 48 * e, a, b, (37, 9, 86), B if h % 2 else C)
    w.plate(c + UP * 128, UP, F, (116, 10, 116), C)
    w.part = "glass"
    for h in range(3):
        hoop(w, c + UP * (146 + 25 * h) - F * 20, UP, S, 25 + 2 * h, 9, 22, 5, (A, W.BLUE) if h < 2 else (W.BLUE,))
    for i in range(7):
        a = math.pi * i / 6
        w.plate(c + F * 34 + UP * 141 + S * 21 * math.cos(a) + F * 17 * math.sin(a), UP, S, (8, 13, 8), W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            home(w, d, f, (B, C, W.BLUE)[k // 3 % 3], (C, A, C)[k // 3 % 3], 1.1, 1 + k % 2, C if k // 3 % 3 != 1 else A)
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            x, z = (d @ F) / (d @ UP), (d @ S) / (d @ UP)
            if abs(z) > 0.98 or abs(x) > 1.05:
                return ("floor", W.BLUE, False, 0)
            return ("floor", B if int((x + 5) * 7) % 2 else C, (i + h) % 3 == 0, 0)
        return ("land", (A, W.BLUE, B, A)[(i // 2 + h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 2) * 4) % 2 and int(q * 5) % 2 else (B if int(q * 5) % 2 else A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hands(w)
    bed(w)
    sheet(w)
    crane(w)
    room_(w)
    core(w)
    air.fill(w, "pillow", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bed")
    land.first(w, "maker", "cow", "caller", "rope", "pillow", "knob", "crane", "sheet", "board", "mattress", "slipper", "glass", "stand", "window", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(F * 900 + S * 480 + UP * 940, UP * 620, 104, UP),
    "under": look(G(330, 215, 20), G(-120, 190, -10), 108, UP),
    "side": look(G(120, 150, 440), G(-60, 170, 60), 104, UP),
    "crane": look(G(-60, 470, 170), G(-290, 300, -90), 104, UP),
    "back": look(G(-210, 200, 10), G(300, 180, 0), 108, UP),
    "far": look(-F * 880 + S * 620 + UP * 900, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bunting", "cytoplasm": ("Feather", "clumps"), "sky": "Twilight"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SwordBill", "Charge", 4), ("Hornet", "Time", 4), ("Chauliodus", "Mass", 4), ("Shieldbug", "Space", 4), ("Deinopis", "Charge", 4))]
HIVES = []

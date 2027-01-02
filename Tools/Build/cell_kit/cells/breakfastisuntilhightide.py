"""A wide staircase with a red carpet, going down the beach and into the sea, to a very good hotel.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "breakfastisuntilhightide"
SEED = 4587
NAME = "Please Wipe Your Fins"
DESCRIPTION = "The stairs do not stop at the water. They go on down, with brass rods and a hand rail, past the sign and past the weeds, to a front door that goes round and round very slowly. It has got five floors and a ballroom and a man at the desk who is a lobster. Some of the guests are fish and some of them are not. If you want hot water you have to ask. Fly down the stairs and in through the door and up the middle to the glass roof."
ORIGIN = {
    "maker": "a hotel company that did not read the map",
    "today": "five floors, a ballroom and a glass roof",
    "needs": "a lift that is not full of herring",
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
    return table(d, 440, 0.8) + smooth(0.75, 0.5, d @ UP) * (20 + 16 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z)))


SEA = 402                                                         # the top of the water, over the floor
TOP_ = 300                                                        # and the top of the hotel
HALF = 150


def stairs(w):
    """down the beach, under the water and on to the front door"""
    n = 21
    for i in range(n):
        x = 235 + 12.2 * i
        y = 18 + 18.0 * i
        w.part = "stair"
        for z in (-62, 0, 62):
            w.plate(G(x, y, z), UP, S, (24, 12, 60 if z else 60), C if z == 0 else W.BLUE)
        w.part = "carpetrod"
        if i % 2:
            w.plate(G(x - 9, y + 11, 0), UP, S, (5, 5, 66), A)
        w.part = "rail"
        for z in (-98, 98):
            if i % 2 == 0:
                w.plate(G(x, y + 26, z), S, UP, (8, 8, 48), A)
            if i % 3 == 0:
                stick(w, G(x, y + 56, z), G(x + 36.6, y + 110, z), 10, 10, A)
    w.part = "pier"                                               # something has to hold it up
    for i in (6, 13, 19):
        x, y = 235 + 12.2 * i, 18 * i
        for z in (-60, 60):
            for h in range(int(y / 42)):
                hoop(w, G(x, 18 + 42 * h, z), UP, F, 13, 6, 40, 7, (B, W.BLUE), off=0.5 * (h % 2))


def beach(w):
    """up there it is a nice day"""
    w.part = "beach"
    for i in range(4):
        for j in range(9):
            x, z = 510 + 37 * i, -180 + 45 * j
            w.plate(G(x, SEA + 12 + 12 * i + 4 * math.sin(i + j), z), W.unit(UP - F * 0.3), S, (37, 14, 43), C if (i + 2 * j) % 4 else W.BLUE)
    w.part = "cliff"
    for h in range(3):
        for j in range(8):
            w.plate(G(530 + 30 * math.sin(j) + 12 * h, SEA - 24 - 62 * h, -165 + 47 * j), W.unit(-F + UP * 0.2), UP, (45, 22, 59), B if (h + j) % 3 else W.BLUE)
    w.part = "bather"
    for i, (x, z) in enumerate(((530, -130), (560, -78), (545, 94), (575, 146), (590, 40), (604, -30))):
        y = SEA + 20 + 0.33 * (x - 510)
        person(w, G(x, y, z), UP, -F, (A, B, C)[i % 3], (C, A, B)[i % 3], (0.7, 0.3 + 0.5 * i), 0.6)
        if i < 4:
            w.part = "shade"
            for k in range(2):
                w.plate(G(x + 26, y + 20 + 30 * k, z + 26), F, UP, (6, 6, 29), W.BLUE)
            hoop(w, G(x + 26, y + 77, z + 26), UP, F, 25, 8, 40, 6, (A, W.BLUE), tilt=1.7)
            w.part = "bather"


def water(w):
    """the top of the sea, from underneath"""
    w.part = "sea"
    for i in range(18):
        for j in range(19):
            x, z = -430 + 58 * i, -520 + 58 * j
            if math.hypot(x * 0.93, z) > 560 or x > 492 or (abs(z) < 130 and 400 < x) or (i * 7 + j * 5) % 6 == 0:
                continue
            w.plate(G(x, SEA + 9 * math.sin(0.02 * x + 0.03 * z) + 6 * math.sin(0.05 * z), z), W.unit(UP + F * 0.16 * math.sin(0.02 * x) + S * 0.14 * math.cos(0.03 * z)), F, (52, 6, 52), A if (i + j) % 3 else W.BLUE)


def hotel(w):
    w.part = "floor"
    for i in range(7):
        for j in range(7):
            w.plate(G(-129 + 43 * i, 8, -129 + 43 * j), UP, F, (41, 9, 41), (C if (i + j) % 2 else W.BLUE))
    for fl in range(4):                                           # and a gallery round each floor
        y = 72 * (fl + 1) + 2
        w.part = "gallery"
        for k in range(4):
            q = math.pi * k / 2
            o, t = F * math.cos(q) + S * math.sin(q), -F * math.sin(q) + S * math.cos(q)
            for j in range(5 if k % 2 else 7):
                a = (j - (2 if k % 2 else 3)) * 42
                w.plate(G(0, y, 0) + o * 124 + t * a, UP, t, (44, 8, 40), W.BLUE if j % 2 else B)
            w.part = "rail"
            for j in range(5):
                a = (j - 2) * 40
                w.plate(G(0, y + 32, 0) + o * 100 + t * a, UP, t, (7, 7, 38), C)
                w.plate(G(0, y + 17, 0) + o * 100 + t * a, o, UP, (6, 6, 22), C)
            w.part = "gallery"
    w.part = "wall"
    for fl in range(4):
        y = 72 * fl + 40
        for k in range(4):
            q = math.pi * k / 2
            o, t = F * math.cos(q) + S * math.sin(q), -F * math.sin(q) + S * math.cos(q)
            for j in range(4):
                a = (j - 1.5) * 78
                if k == 0 and fl == 0 and abs(a) < 60:
                    continue
                c = G(0, y, 0) + o * (HALF + 7) + t * a
                w.part = "wall"
                for e in (-1, 1):
                    w.plate(c + t * 28 * e, o, UP, (18, 12, 69), B)
                w.plate(c - UP * 26, o, t, (17, 12, 35), B)
                w.plate(c + UP * 29, o, t, (11, 12, 35), W.BLUE)
                w.part = "window"
                w.plate(c + UP * 3, o, UP, (30, 5, 36), C if (j + fl + k) % 3 else A)
                w.part = "balcony"
                if fl and (j + fl) % 2:
                    w.plate(c + o * 22 - UP * 32, UP, t, (28, 7, 46), W.BLUE)
                    w.plate(c + o * 34 - UP * 18, o, t, (17, 5, 46), C)
    w.part = "glass"                                              # the roof is a dome of glass
    for h in range(4):
        a = 0.2 + 0.33 * h
        r = 142 * math.cos(a)
        hoop(w, G(0, TOP_ + 92 * math.sin(a), 0), UP, F, r, (20, 18, 14, 8)[h], 9, 9, (C,), tilt=0.4)
    for k in range(10):
        q = math.tau * k / 10
        o = F * math.cos(q) + S * math.sin(q)
        for h in range(4):
            a, b = 0.24 + 0.33 * h, 0.5 + 0.33 * h
            stick(w, G(0, TOP_ + 92 * math.sin(a), 0) + o * 142 * math.cos(a), G(0, TOP_ + 92 * math.sin(b), 0) + o * 142 * math.cos(b), 7, 7, W.BLUE if h % 2 else C)


def door(w):
    """it goes round and round, very slowly"""
    w.part = "door"
    c = G(HALF + 12, 0, 0)
    for k in range(4):
        q = math.pi * k / 2 + 0.4
        o = F * math.cos(q) + S * math.sin(q)
        for h in range(2):
            w.plate(c + o * 24 + UP * (28 + 37 * h), np.cross(UP, o), UP, (35, 6, 35), A if h else W.BLUE)
    hoop(w, c + UP * 92, UP, F, 48, 14, 11, 12, (C,))
    w.part = "awning"
    for j in range(7):
        w.plate(G(HALF + 78, 112, -90 + 30 * j), W.unit(UP + F * 0.5), F, (28, 7, 74), C if j % 2 else W.BLUE)
    w.part = "sign"
    for j in range(9):
        w.plate(G(HALF + 26, 304, -112 + 28 * j), F, UP, (17, 9, (30, 38, 30, 44, 30, 38, 26, 38, 30)[j]), A)
    w.part = "porter"
    for e in (-1, 1):
        person(w, G(HALF + 96, 8, 78 * e), UP, F, C, C, (0.2, 2.6) if e > 0 else (0.2, 0.2), 0.98)


def desk(w):
    """a lobster"""
    w.part = "desk"
    for j in range(5):
        w.plate(G(-66, 34, -64 + 32 * j), F, UP, (30, 15, 42), W.BLUE if j % 2 else B)
        w.plate(G(-62, 59, -64 + 32 * j), UP, S, (31, 7, 31), C)
    c = G(-98, 10, 0)
    w.part = "lobster"
    for h in range(4):
        hoop(w, c + UP * (18 + 19 * h), UP, F, 19 + 2 * h, 8, 18, 8, (C, C, W.BLUE), tilt=-0.15)
    hoop(w, c + UP * 95, UP, F, 17, 7, 20, 9, (C,), tilt=0.5)
    for e in (-1, 1):
        stick(w, c + UP * 74 + S * 27 * e, c + UP * 82 + S * 58 * e + F * 14, 11, 11, C)
        w.plate(c + UP * 104 + S * 66 * e + F * 22, S, UP, (22, 11, 42), C)
        w.plate(c + UP * 110 + S * 66 * e + F * 42, S, W.unit(UP + F * 0.3), (12, 10, 30), C)
        stick(w, c + UP * 108 + S * 7 * e + F * 6, c + UP * 178 + S * 34 * e + F * 34, 4, 4, A)
        w.plate(c + UP * 112 + S * 9 * e + F * 13, F, UP, (8, 8, 10), A)
    w.part = "key"
    for j in range(8):
        for h in range(3):
            w.plate(G(-141, 30 + 26 * h, -84 + 24 * j), F, UP, (6, 5, 17), A if (j + h) % 3 else C)


def guests(w):
    w.part = "guest"
    n = 0
    for fl in range(5):
        for k in range(3):
            q = 2.1 * fl + math.tau * k / 3
            o = F * math.cos(q) + S * math.sin(q)
            t = np.cross(UP, o)
            y = 72 * fl + 12
            r = 78 if fl == 0 else 117
            m = max(abs(o @ F), abs(o @ S))
            p = G(0, y, 0) + o * (r if fl == 0 else 112 / m)
            n += 1
            if n % 2:
                person(w, p, UP, -o, (A, C)[n % 4 == 1], (B, A)[n % 3 == 0], (0.4, 1.3), 0.62)
            else:
                fish(w, p + UP * 34, t, UP, 0.72, (A, C, B)[n % 3])
    w.part = "shoal"                                              # and up the middle
    for i in range(30):
        q = 0.62 * i
        o = F * math.cos(q) + S * math.sin(q)
        fish(w, G(0, 96 + 9 * i, 0) + o * (40 + 10 * math.sin(i)), W.unit(np.cross(UP, o) + UP * 0.35), UP, 0.42, A if i % 4 else C)
    for i in range(46):
        q = 2.4 * i
        o = F * math.cos(q) + S * math.sin(q)
        r = 225 + 210 * ((i * 0.618) % 1)
        if (o * r) @ F > 190 and abs((o * r) @ S) < 130:
            continue
        fish(w, G(0, 60 + 300 * ((i * 0.37) % 1), 0) + o * r, W.unit(np.cross(UP, o) + UP * 0.2 * math.sin(i)), UP, 0.8 + 0.7 * ((i * 0.29) % 1), (A, C, B)[i % 3])


def fish(w, c, f, u, k, hue):
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    w.plate(c + f * 17 * k, s, f, (22 * k, 13 * k, 24 * k), hue)
    w.plate(c - f * 7 * k, s, f, (30 * k, 15 * k, 22 * k), W.BLUE)
    w.plate(c - f * 28 * k, s, f, (17 * k, 11 * k, 18 * k), hue)
    w.plate(c - f * 47 * k, s, u, (17 * k, 6 * k, 38 * k), hue)
    w.plate(c - f * 4 * k + u * 22 * k, s, f, (12 * k, 5 * k, 23 * k), hue)


def bottom(w):
    def clear(d, x, z):
        p = d * (BASE / max(0.2, d @ UP)) if d @ UP > 0.2 else d * 9999
        a, b = p @ F, p @ S
        return (abs(a) < 215 and abs(b) < 205) or (150 < a < 640 and abs(b) < 150)

    def put(k, d, x, z):
        c = d * (rise(d) - 3)
        f = turned(d, UP + F * 0.3)
        s = np.cross(d, f)
        if k % 3 == 0:                                            # weed, and it leans
            w.part = "weed"
            for h in range(7):
                e = 9 * math.sin(0.9 * h + k)
                w.plate(c + d * (18 + 31 * h) + s * e, W.unit(f + s * 0.3 * math.sin(k)), W.unit(d + s * 0.3 * math.cos(0.9 * h + k)), (19 - 1.7 * h, 6, 31), B if h % 3 else A)
        elif k % 3 == 1:                                          # a fan
            w.part = "fan"
            for j in range(7):
                a = (j - 3) * 0.4
                v = d * math.cos(a) + s * math.sin(a)
                w.plate(c + v * 42 + d * 8, f, v, (13, 6, 48), C)
                w.plate(c + v * 78 + d * 8, f, v, (20, 6, 21), C if j % 2 else A)
        else:
            w.part = "rock"
            for h in range(3):
                hoop(w, c + d * (13 + 25 * h), d, f, (38, 31, 18)[h], 8, 27, 11, (B, W.BLUE, B), tilt=0.25 * h)
    spread(w, 250, clear, put)

    def paint(d, i, h):
        return ("sand", (W.BLUE, C, C, B, W.BLUE, C, B)[(i + 2 * h) % 7], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(3 * lat + 0.5 * math.sin(4 * q))) < 0.25 else (B if int(q * 2) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hotel(w)
    door(w)
    desk(w)
    guests(w)
    stairs(w)
    beach(w)
    water(w)
    bottom(w)
    core(w)
    air.fill(w, "cup", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="crab")
    land.first(w, "lobster", "key", "desk", "guest", "shoal", "porter", "bather", "shade", "door", "sign", "awning", "window", "balcony", "rail", "carpetrod", "stair", "pier", "gallery", "floor", "glass", "wall", "beach", "cliff", "sea", "weed", "fan", "rock", "sand", "core", "core")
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
    "whole": look(F * 260 - S * 960 + UP * 780, UP * 640 + F * 150, 104, UP),
    "stairs": look(G(466, SEA + 84, 10), G(170, 60, 0), 104, UP),
    "desk": look(G(69, 66, 44), G(-120, 60, 0), 106, UP),
    "up": look(G(1, 56, -47), G(0, 430, 10), 110, F),
    "beach": look(G(395, SEA + 74, -215), G(560, SEA + 18, 20), 104, UP),
    "far": look(-F * 820 - S * 420 + UP * 860, UP * 690, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bulrushes", "cytoplasm": ("Reef", "even"), "sky": "Trench"}
FLORA = [
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solaster", "Time", 4), ("Tapirus", "Charge", 2), ("Shark", "Space", 2), ("Pagurus", "Mass", 4), ("Enhydra", "Time", 4))]
HIVES = []

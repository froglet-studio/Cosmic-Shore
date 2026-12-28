"""The moon has been carried home and it will not go round the corner of the stairs.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "moonfitting"
SEED = 4659
NAME = "To Me, To You, No, to Me"
DESCRIPTION = "It was cheap because there was a bit missing. It is stuck between the second floor and the third and has been since the spring. They have taken the banister off, and a wall. The tides come up as far as the hall. The people upstairs climb over it to go to work. There is a cow on it that they had not been told about. Somebody has put a clock on it so that it looks as if it was meant. Fly up the stairs, squeeze round the side of the moon, and out of the skylight."
ORIGIN = {
    "maker": "it was cheap",
    "today": "one moon, on the stairs",
    "needs": "the door to come off",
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


HALF = 604.0                                                      # so wide, and not an inch more
LOW, HIGH = -570.0, 600.0


def rise(d):
    """and there is a bit missing"""
    a = math.acos(max(-1.0, min(1.0, d @ W.unit(F * 0.5 + UP * 0.75 - S * 0.6))))
    dent = sum(9 * smooth(r, 0.6 * r, math.acos(max(-1.0, min(1.0, d @ v)))) for v, r in PITS)
    return R + 14 - dent + 5 * smooth(0.5, 0.45, a) * 0


PITS = [(W.unit(X * v[0] + Y * v[1] + Z * v[2]), 0.14 + 0.05 * (i % 3)) for i, v in enumerate(W.fibonacci(26))]
SIDES = ((F, S), (S, -F), (-F, -S), (-S, F))                      # which wall, and which way is along


def flight(q):
    """round and round, and up: q is how many walls"""
    k = int(math.floor(q)) % 4
    n, v = SIDES[k]
    u = q - math.floor(q)
    return n, v, (2 * u - 1), LOW + 40 + 142 * q


def stairs(w):
    for i in range(7 * 18):
        q = i / 18
        n, v, u, y = flight(q)
        if y > HIGH - 60:
            break
        gone = 3.1 < q < 3.75                                     # they have taken the banister off
        c = n * 545 + v * u * 548 + UP * y
        w.part = "tread"
        w.plate(c, UP, n, (55, 9, 96), C if i % 2 else W.BLUE)
        w.part = "carpet"
        w.plate(c + UP * 8, UP, n, (52, 6, 44), B)
        if not gone:
            w.part = "rail"
            p = n * 501 + v * u * 548 + UP * y
            if n @ (p / np.linalg.norm(p)) and np.linalg.norm(p + UP * 30) > 500:
                w.plate(p + UP * 34, n, UP, (9, 9, 50), W.BLUE)
                w.plate(p + UP * 64, n, W.unit(v * 61 + UP * 8), (15, 10, 58), C)


def walls(w):
    m = 15
    for k, (n, v) in enumerate(SIDES):
        for i in range(m):
            for j in range(15):
                x = -HALF + 2 * HALF * (i + 0.5) / m
                y = LOW + (HIGH - LOW) * (j + 0.5) / 15
                p = n * (HALF + 12) + v * x + UP * y
                if k == 0 and (abs(x) < 440 and -330 < y < 420 or y < -420 and abs(x) < 100):  # and a wall
                    if abs(abs(x) - 440) < 60:
                        w.part = "rough"
                        w.plate(p + v * 30 * math.sin(3 * j), n, UP, (44, 22, 40), W.BLUE)
                    continue
                w.part = "wall"
                win = (i + 2 * k) % 5 == 2 and j % 4 == 2
                if win:
                    w.part = "pane"
                    w.plate(p, n, UP, (60, 6, 60), C)
                else:
                    w.plate(p, n, UP, (78, 9, 75), (B if k % 2 else A) if i % 3 or j % 2 == 0 else W.BLUE)
        for e in (-1, 1):
            w.part = "corner"
            for j in range(9):
                w.plate(n * HALF + v * HALF * e * 0.985 + UP * (LOW + (HIGH - LOW) * (j + 0.5) / 9), n, UP, (20, 20, (HIGH - LOW) / 9 * 0.96), W.BLUE)
        w.part = "frame"                                          # that one is of somebody's uncle
        for h in range(3):
            c = n * (HALF - 3) + v * (330 * (h - 1) + 90) + UP * (LOW + 250 + 330 * h)
            if k == 0:
                continue
            for e in (-1, 1):
                w.plate(c + v * 36 * e, n, UP, (9, 10, 92), C)
                w.plate(c + UP * 46 * e, n, v, (9, 10, 64), C)
            w.plate(c, n, UP, (58, 6, 78), B)
            w.plate(c + UP * 8 - n * 7, n, UP, (26, 7, 32), W.BLUE)


def movers(w):
    """to me, to you"""
    n = 0
    for i in range(20):
        q = 0.45 + 0.335 * i
        nn, v, u, y = flight(q)
        if y > HIGH - 150:
            break
        c = nn * 545 + v * u * 548 + UP * (y + 12)
        n += 1
        w.part = "man"
        if n % 4:
            person(w, c - nn * 6, UP, -nn, (B, C, W.BLUE)[n % 3], (C, B, A)[n % 3], (1.5, 1.5), 0.9)
        else:
            person(w, c, UP, v, (A, W.BLUE)[n // 4 % 2], C, (0.4, 2.5), 0.8)
    for i in range(9):                                            # upstairs have to climb over
        t = -0.9 + 0.23 * i
        d = W.unit(UP * math.cos(t) + S * math.sin(t) + F * 0.42)
        g = turned(d, S)
        w.part = "man"
        person(w, d * (rise(d) + 6), d, g, (C, B)[i % 2], (B, A)[i % 2], (0.4, 0.4), 0.8)
        w.part = "case"
        w.plate(d * (rise(d) + 24) + np.cross(d, g) * 48, np.cross(d, g), g, (22, 10, 31), (B, C)[i % 2])


def cow(w):
    """they had not been told about this"""
    d = W.unit(F * 0.85 + UP * 0.5 + S * 0.35)
    f = turned(d, S)
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    w.part = "cow"
    for h in range(3):
        w.plate(c + d * 56 + f * (29 * h - 29), d, f, (42, 39, 28), C if h != 1 else W.BLUE)
    for x in (-32, 32):
        for e in (-1, 1):
            w.plate(c + f * x + s * 14 * e + d * 18, f, d, (11, 11, 35), W.BLUE)
    w.plate(c + f * 58 + d * 77, d, f, (27, 27, 32), C)
    w.plate(c + f * 78 + d * 70, d, f, (22, 19, 12), B)
    for e in (-1, 1):
        w.plate(c + f * 54 + d * 98 + s * 14 * e, f, W.unit(d + s * e), (6, 6, 19), W.BLUE)
    w.plate(c - f * 48 + d * 44, f, W.unit(d + f * 0.2), (6, 6, 43), B)


def clock(w):
    """so that it looks as if it was meant"""
    d = W.unit(F * 1.0 - UP * 0.12)
    u = W.unit(UP - d * (UP @ d))
    s = np.cross(d, u)
    c = d * 494
    w.part = "clock"
    for i in range(12):
        a = math.tau * i / 12
        o = u * math.cos(a) + s * math.sin(a)
        w.plate(c + o * 128, d, o, (13 if i % 3 else 21, 14, 34), C)
    hoop(w, c, d, u, 164, 20, 16, 14, (B,), tilt=9)
    w.plate(c + W.unit(u * 0.6 + s) * 38 + d * 8, d, W.unit(u * 0.6 + s), (17, 9, 74), B)
    w.plate(c + W.unit(u - s * 0.2) * 56 + d * 18, d, W.unit(u - s * 0.2), (12, 8, 108), B)
    w.part = "rope"
    for e in (-1, 1):                                             # and this is taking most of it
        for i in range(26):
            a = math.tau * (i + 0.5) / 26
            o = UP * math.cos(a) + S * math.sin(a)
            p = W.unit(o + F * (0.42 * e)) * 494
            w.plate(p, W.unit(p), np.cross(F, o), (12, 11, 110), C if i % 2 else W.BLUE)


def hall(w):
    """the tides come up as far as here"""
    m = 15
    for i in range(m):
        for j in range(m):
            x, z = -HALF + 2 * HALF * (i + 0.5) / m, -HALF + 2 * HALF * (j + 0.5) / m
            y = LOW + 9 + 9 * math.sin(0.9 * i) * math.cos(0.8 * j)
            w.part = "tide"
            w.plate(F * x + S * z + UP * y, W.unit(UP + F * 0.2 * math.cos(0.9 * i)), F, (76, 9, 74), A if (i + j) % 4 else W.BLUE)
            if abs(x) > 400 or abs(z) > 400:
                w.part = "tile"
                if (i + j) % 2:
                    w.plate(F * x + S * z + UP * (HIGH + 16), UP, F, (76, 8, 74), W.BLUE if i % 3 else B)
    w.part = "brolly"
    for k in range(7):                                            # it floats about
        a = 0.9 * k
        c = (F * math.cos(a) + S * math.sin(a)) * (330 + 30 * (k % 3)) + UP * (LOW + 40)
        w.plate(c, UP, W.unit(F * math.sin(k) + S), (30, 14, 74), C if k % 2 else B)
        w.plate(c + UP * 18, UP, F, (20, 14, 22), W.BLUE)
    w.part = "skylight"
    for e in (-1, 1):
        for i in range(8):
            x = -350 + 100 * i
            w.plate(F * x + S * 190 * e + UP * (HIGH + 88), W.unit(UP + S * 0.4 * e), W.unit(S - UP * 0.4 * e), (10, 10, 390), C if i % 2 else W.BLUE)
        for h in range(3):
            for i in range(7):
                w.plate(F * (-300 + 100 * i) + S * e * (60 + 125 * h) + UP * (HIGH + 140 - 50 * h), W.unit(UP + S * 0.4 * e), F, (8, 8, 86), W.BLUE)


def moon(w):
    w.part = "pit"
    for v, r in PITS:
        if v @ F > 0.8:
            continue
        hoop(w, v * (R + 14), v, turned(v, UP), R * r, 12, 16, 16, (W.BLUE, C), tilt=0.6)

    def paint(d, i, h):
        for v, r in PITS:
            if d @ v > math.cos(r):
                return ("moon_", B, False, 0)
        return ("moon_", W.BLUE if (i + h) % 5 else C, (i + h) % 4 == 0, 0)
    ground(w, rise, 50, paint, UP)
    for k, v in enumerate(W.fibonacci(170)):
        w.sow(W.unit(X * v[0] + Y * v[1] + Z * v[2]) * (R + 22), W.unit(X * v[0] + Y * v[1] + Z * v[2]), (W.BED, W.CLIMB, W.LEDGE)[k % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 2) * 6) % 3 else (C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cow(w)
    clock(w)
    movers(w)
    stairs(w)
    hall(w)
    walls(w)
    moon(w)
    core(w)
    land.first(w, "cow", "man", "case", "clock", "rope", "brolly", "rail", "carpet", "tread", "pit", "frame", "pane", "rough", "corner", "skylight", "tide", "tile", "wall", "moon_", "core", "core")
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
    "whole": look(F * 1120 + UP * 150 + S * 90, UP * 0, 104, UP),
    "up": look(F * 540 - S * 250 + UP * -440, S * -545 + F * 200 + UP * 60, 106, UP),
    "stairs": look(S * 545 + F * 420 + UP * 60, S * 560 - F * 500 + UP * 60, 106, UP),
    "over": look(UP * 590 + F * 420 - S * 420, UP * 470 + F * 60, 106, UP),
    "tide": look(-F * 520 - S * 520 - UP * 380, F * 200 + S * 200 - UP * 470, 106, UP),
    "cow": look(F * 640 + UP * 380 + S * 420, W.unit(F * 0.85 + UP * 0.5 + S * 0.35) * 520, 100, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Clockwork", "cytoplasm": ("Midnight", "clumps"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Mass", 4), ("Zeus", "Time", 4), ("BarnOwl", "Space", 4), ("Fregata", "Charge", 4), ("Actias", "Time", 4))]
HIVES = []

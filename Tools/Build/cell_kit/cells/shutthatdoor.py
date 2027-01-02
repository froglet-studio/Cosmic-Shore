"""A door in the middle of the sea, and the tide goes through it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shutthatdoor"
SEED = 4649
NAME = "Shut That, There Is a Draught"
DESCRIPTION = "It is a very ordinary door but it is as high as a cliff. On this side it is six in the evening and on the other it is about eleven at night and raining. The fish go through and come back in jumpers. There is a mat. A postman has rowed out to it twice, and there is a dog behind it. Nobody knows who has the key, but there is one under a flowerpot, and the flowerpot is an island. Ships are asked to wipe their feet. Fly round it first, there is nothing behind it, and then fly through."
ORIGIN = {
    "maker": "nobody has liked to say",
    "today": "one door, with a sea on each side",
    "needs": "the key, which is under the flowerpot",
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
    t = d @ F
    return R + 9 + 11 * math.sin(9 * t + 3 * (d @ S)) * math.cos(5 * (d @ S)) + 5 * math.sin(17 * t)


HALF, TALL = 118, 452                                             # so wide, and as high as a cliff


def D(x, y, z):
    """x through it, y up, z across"""
    return UP * (R + 12 + y) + F * x + S * z


def frame(w):
    w.part = "frame"
    for e in (-1, 1):
        for h in range(11):
            y = TALL * (h + 0.5) / 11
            for x in (-1, 1):
                w.plate(D(17 * x, y, (HALF + 21) * e), F, UP, (42, 15, TALL / 11 * 0.95), C if h % 5 else B)
            w.plate(D(0, y, (HALF + 1) * e), S, UP, (48, 9, TALL / 11 * 0.95), W.BLUE)
    for i in range(7):
        z = -(HALF + 42) + (2 * HALF + 84) * (i + 0.5) / 7
        for x in (-1, 1):
            w.plate(D(17 * x, TALL + 20, z), F, S, (40, 15, (2 * HALF + 84) / 7 * 0.95), C if i % 3 else B)
        w.plate(D(0, TALL + 48, z), UP, S, (74, 12, (2 * HALF + 96) / 7 * 0.95), B)
    w.part = "step"
    for i in range(7):
        z = -(HALF + 42) + (2 * HALF + 84) * (i + 0.5) / 7
        for x in (-1, 1):
            w.plate(D(34 * x, 12, z), UP, S, (60, 14, 43), W.BLUE if i % 2 else C)
    w.part = "mat"                                                # ships are asked to
    for i in range(5):
        for j in range(3):
            w.plate(D(112 + 34 * j, 16, 42 * i - 84), UP, S, (32, 8, 40), B if (i + j) % 2 else A)
    w.part = "bell"
    hoop(w, D(38, 190, HALF + 21), F, UP, 13, 7, 14, 8, (W.BLUE, B), tilt=9)


def leaf(w):
    """a very ordinary door"""
    a = 1.05                                                      # so far open
    v = W.unit(S * math.cos(a) - F * math.sin(a))                 # it goes this way from the hinge
    n = np.cross(UP, v)
    hinge = D(-12, 0, -HALF + 6)
    wide = 2 * HALF - 14
    for i in range(6):
        for h in range(11):
            p = hinge + v * wide * (i + 0.5) / 6 + UP * (TALL - 10) * (h + 0.5) / 11 + UP * 4
            pane = 0 < i < 5 and h in (2, 3, 6, 7, 8, 9)
            w.part = "door"
            w.plate(p - n * (6 if pane else 0), n, UP, (wide / 6 * 0.95, 11, (TALL - 10) / 11 * 0.95), (W.BLUE if h > 5 else B) if pane else A)
    w.part = "bell"
    for e in (-1, 1):
        q = hinge + v * (wide - 26) + UP * 188 + n * 24 * e
        hoop(w, q, n, UP, 13, 7, 14, 17, (C,))
        for i in range(3):                                        # and for letters
            w.plate(hinge + v * (wide / 2 + 30 * i - 30) + UP * 205 + n * 13 * e, n, v, (18, 7, 29), C)
    w.part = "dog"                                                # and there is one behind it
    p = D(-150, 6, -76)
    g = W.unit(F + S * 0.5)
    s = np.cross(UP, g)
    for h in range(3):
        w.plate(p + UP * (30 + 17 * h) + g * (13 * h - 16), g, W.unit(UP + g * 0.5), (38 - 4 * h, 34, 30), B if h != 1 else W.BLUE)
    w.plate(p + UP * 86 + g * 26, UP, g, (32, 27, 36), B)
    w.plate(p + UP * 80 + g * 51, UP, g, (18, 16, 20), W.BLUE)
    for e in (-1, 1):
        w.plate(p + UP * 88 + g * 20 + s * 22 * e, s, UP, (18, 8, 30), C)
        w.plate(p + UP * 17 + g * 20 + s * 12 * e, g, UP, (12, 12, 32), W.BLUE)


def fish(w):
    """they go through, and come back in jumpers"""
    for i in range(26):
        u = i / 26
        x = 300 - 600 * u
        z = 66 * math.sin(2.4 * i)
        y = 62 + 74 * abs(math.sin(1.1 * i)) + 40 * (i % 3)
        back = i % 2                                              # this one is coming back
        g = W.unit(F * (1 if back else -1) + UP * 0.5 * math.cos(1.1 * i))
        c = D(x, y - x * x / 1900, z)
        k = 1.25
        w.part = "fish"
        w.plate(c + g * 21 * k, S, g, (15 * k, 11 * k, 17 * k), W.BLUE)
        w.plate(c, S, g, (24 * k, 15 * k, 23 * k), (C, A)[i // 2 % 2] if back else W.BLUE)
        w.plate(c - g * 27 * k, S, g, (20 * k, 7 * k, 12 * k), W.BLUE if back else A)
        if back:
            w.plate(c + g * 9 * k, g, UP, (28 * k, 19 * k, 5 * k), B)


def boat(w, d, f, k, hue, sail):
    s = np.cross(d, f)
    c = d * (rise(d) + 10)
    for h in range(5):
        x = (-56 + 28 * h) * k
        half = 24 * (1 - (abs(-56 + 28 * h) / 84) ** 2.2) * k
        w.part = "boat"
        w.plate(c + f * x, d, f, (max(10, half * 1.6), 8, 27 * k), W.BLUE)
        for e in (-1, 1):
            w.plate(c + f * x + s * e * half + d * 14 * k, W.unit(s * e - d * 0.45), f, (26 * k, 8, 27 * k), hue)
    if sail:
        w.part = "sail"
        for h in range(4):
            w.plate(c + d * (32 + 34 * h) * k, f, d, (8, 8, 33 * k), C)
        for h in range(3):
            w.plate(c + d * (56 + 34 * h) * k - f * (24 - 6 * h) * k, s, f, (31 * k, 6, (46 - 12 * h) * k), W.BLUE if h % 2 else hue)
    return c


def callers(w):
    for i in range(7):                                            # there is a queue
        t, z = 0.62 + 0.23 * i, 60 * math.sin(1.9 * i) + 20 * i
        p, d, f, s = at_(t, z, 0)
        boat(w, d, W.unit(-f + s * 0.2 * math.sin(i)), 1.25, (C, A, B)[i % 3], True)
    for t, z in ((-0.75, -90), (-1.35, 120), (-1.9, -60)):
        p, d, f, s = at_(t, z, 0)
        boat(w, d, f, 1.25, B, True)
        w.part = "lantern"
        hoop(w, d * (rise(d) + 72) + f * 52, d, f, 10, 6, 21, 7, (C,), tilt=0.2)
    p, d, f, s = at_(0.44, 140, 0)                                # it is his second go
    c = boat(w, d, W.unit(-f - s * 0.7), 1.1, C, False)
    w.part = "postman"
    g = W.unit(-f - s * 0.7)
    person(w, c + d * 4, d, g, B, C, (1.4, 1.4), 0.95)
    for e in (-1, 1):
        o = np.cross(d, g) * e
        w.plate(c + d * 32 + o * 50, g, W.unit(o - d * 0.35), (7, 7, 66), W.BLUE)
        w.plate(c + d * 14 + o * 88, g, W.unit(o - d * 0.35), (17, 6, 24), W.BLUE)
    d = W.unit(at_(0.55, -230)[1])                                # it is an island
    f = turned(d, -F)
    s = np.cross(d, f)
    c = d * rise(d)
    w.part = "pot"
    for h in range(4):
        hoop(w, c + d * (22 + 36 * h), d, f, 54 + 9 * h, 11, 35, 10, (C, C, W.BLUE) if h < 3 else (C,), tilt=-0.22 if h < 3 else 0)
    for i in range(5):
        a = math.tau * i / 5
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "flower"
        for h in range(3):
            w.plate(c + d * (142 + 32 * h) + o * (18 + 9 * h), s, W.unit(d + o * 0.28), (8, 8, 31), A)
        hoop(w, c + d * 240 + o * 45, W.unit(d + o), f, 19, 7, 18, 7, (B, A, W.BLUE), tilt=9)
    w.part = "key"
    for h in range(4):
        w.plate(c + f * (70 + 22 * h) + d * 8, d, f, (9, 7, 21), W.BLUE)
    hoop(w, c + f * 164 + d * 8, d, f, 16, 7, 14, 7, (W.BLUE,))


def night(w):
    """it is about eleven, on this side"""
    w.part = "rain"
    for i in range(330):
        y = 1 - 2 * (i + 0.5) / 330
        q = 2.39996 * i
        d = UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - y * y)
        if d @ F > -0.16:
            continue
        r = R + 90 + 440 * ((i * 0.618) % 1)
        w.plate(d * r, turned(d, S), W.unit(d + S * 0.12), (6, 6, 31), A if i % 3 else W.BLUE)
    w.part = "moon"
    c = -F * 760 + UP * 610 - S * 230
    v = W.unit(-c)
    for h in (0, 1):
        r = 26 + 36 * h
        for j in range(6 + 7 * h):
            a = math.tau * j / (6 + 7 * h)
            o = turned(v, UP) * math.cos(a) + np.cross(v, turned(v, UP)) * math.sin(a)
            w.plate(c + o * r, v, o, (math.tau * r / (6 + 7 * h) * 0.94, 10, 35), W.BLUE if (j + h) % 4 else C)

    w.part = "sunset"
    c = F * 800 + UP * 420 + S * 260
    v = W.unit(-c)
    for h in range(3):
        r = 24 + 37 * h
        m = 6 + 7 * h
        for j in range(m):
            a = math.tau * j / m
            o = turned(v, UP) * math.cos(a) + np.cross(v, turned(v, UP)) * math.sin(a)
            w.plate(c + o * r, v, o, (math.tau * r / m * 0.94, 10, 35), C)

    def paint(d, i, h):
        if d @ F > 0:
            return ("evening", (A, C, C, W.BLUE)[(h + i // 5) % 4], (i + h) % 2 == 0, 0)
        return ("night", (B, B, W.BLUE, A)[(h + i // 5) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 2) * 6) % 2 else A), 0) if math.cos(q) > 0 else ((B if int((lat + 2) * 6) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    fish(w)
    leaf(w)
    frame(w)
    callers(w)
    night(w)
    core(w)
    air.fill(w, "key", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "fish", "postman", "dog", "bell", "key", "flower", "lantern", "mat", "door", "step", "frame", "sail", "boat", "pot", "rain", "moon", "sunset", "evening", "night", "core", "core")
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
    "whole": look(F * 900 + S * 480 + UP * 740, UP * 560, 104, UP),
    "in": look(D(330, 130, 60), D(-60, 150, 0), 106, UP),
    "night": look(D(-390, 120, 90), D(0, 180, -20), 106, UP),
    "through": look(D(60, 250, 20), D(-400, 40, -20), 106, UP),
    "pot": look(at_(0.95, -120, 170)[0], at_(0.5, -210, 120)[0], 104, at_(0.7)[1]),
    "round": look(S * 760 + UP * 760 - F * 90, UP * 680, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tussock", "cytoplasm": ("Tideline", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FeatherStar", "Mass", 4), ("CoconutCrab", "Time", 4), ("Scallop", "Space", 4), ("Cucumaria", "Charge", 4), ("Thunnus", "Space", 4))]
HIVES = []

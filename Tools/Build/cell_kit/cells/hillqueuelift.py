"""A lift that only stops at weather.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillqueuelift"
SEED = 4729
NAME = "Third Floor, Hail"
DESCRIPTION = "The lift has eleven floors and every one is a kind of weather. The doors are open at snow, and somebody has got in with a sledge. You can see down past the rain to a fog that nobody ever gets out at. At the top there is a sunny afternoon and a chair."
ORIGIN = {
    "maker": "somebody who has got in with a sledge",
    "today": "a lift, with eleven floors, and all of them weather",
    "needs": "the doors to close",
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


BASEY = R + 14
STEP = 51


def rise(d):
    return R + 12 + 8 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z)) * smooth(0.96, 0.8, d @ UP)


def T(a, r, y):
    return UP * (BASEY + y) + (F * math.cos(a) + S * math.sin(a)) * r


def ways(a):
    return F * math.cos(a) + S * math.sin(a), S * math.cos(a) - F * math.sin(a)


FLOOR = (B, C, W.BLUE, A, B, C, A, B, W.BLUE, C, B)
CALLED = ("rain", "puddle", "fog", "hail", "wind", "thunder", "drizzle", "snow", "frost", "bow", "sunny")


def deck(w, k):
    y = STEP * k
    for r, n in ((72, 11), (112, 17), (152, 23)):                 # every floor goes all the way round
        for j in range(n):
            a = math.tau * (j + 0.5) / n
            o, g = ways(a)
            w.part = "deck"
            w.plate(T(a, r, y), UP, g, (38, 9, math.tau * r / n * 0.95), FLOOR[k] if r != 112 else W.BLUE)
    for j in range(6):
        a = math.tau * (j + 0.5) / 6
        o, g = ways(a)
        w.part = "post"
        w.plate(T(a, 54, y + STEP / 2), o, UP, (13, 10, STEP - 12), C)


def weather(w, k):
    y = STEP * k + 6
    what = CALLED[k]
    if what in ("rain", "drizzle"):
        for i in range(38 if what == "rain" else 26):
            a, r = 2.4 * i, 82 + 74 * ((i * 0.618) % 1)
            o, g = ways(a)
            w.part = "drop"
            w.plate(T(a, r, y + 14 + 27 * ((i * 0.38) % 1)), o, W.unit(UP + g * 0.2), (6, 6, 25 if what == "rain" else 12), A)
    elif what == "puddle":
        for i in range(7):
            a = math.tau * i / 7
            o, g = ways(a)
            w.part = "drop"
            for x in range(3):
                w.plate(T(a, 96 + 25 * x, y + 4), UP, g, (23, 6, 58 - 13 * abs(x - 1)), A)
        for i in (0, 3, 5):
            a = math.tau * (i + 0.5) / 7
            o, g = ways(a)
            w.part = "folk"
            person(w, T(a, 118, y + 4), UP, g, C, B, (2.0, 2.0), 0.42)
    elif what == "fog":                                           # that nobody ever gets out at
        for i in range(18):
            a = math.tau * i / 18
            o, g = ways(a)
            w.part = "fog"
            hoop(w, T(a, 92 + 48 * (i % 2), y + 25), g, UP, 18 + 3 * (i % 3), 6, 33, 8, (W.BLUE,), tilt=0)
    elif what == "hail":
        for i in range(40):
            a, r = 2.4 * i, 80 + 78 * ((i * 0.618) % 1)
            o, g = ways(a)
            w.part = "stone"
            w.plate(T(a, r, y + 8 + 34 * ((i * 0.38) % 1)), W.unit(o + UP * math.sin(i)), W.unit(g + UP * math.cos(2 * i)) if abs(math.sin(i)) < 0.2 else g, (13, 13, 13), W.BLUE)
    elif what == "wind":
        for i in range(46):
            a = math.tau * i / 23
            o, g = ways(a)
            r = 84 + 1.7 * i
            w.part = "gust"
            w.plate(T(a, r, y + 9 + 0.8 * i), W.unit(o + UP * 0.2), g, (17, 7, math.tau * r / 23 * 0.9), A if i % 4 else W.BLUE)
    elif what == "thunder":
        for i in range(12):
            a = math.tau * i / 12
            o, g = ways(a)
            w.part = "fog"
            hoop(w, T(a, 118, y + 33), g, UP, 13, 6, 54, 8, (B,), tilt=0)
            if i % 2:
                w.part = "bolt"
                for h in range(2):
                    w.plate(T(a, 156, y + 32 - 21 * h) + g * 6 * (-1) ** h, o, W.unit(UP + g * 0.7 * (-1) ** h), (9, 8, 23), C)
    elif what == "snow":
        for i in range(13):
            a = math.tau * i / 13
            o, g = ways(a)
            w.part = "snow"
            for x in range(3):
                h = 9 + 7 * ((i * 5 + x * 3) % 3)
                w.plate(T(a, 86 + 32 * x, y + h / 2 + 1), UP, g, (30, h, math.tau * (86 + 32 * x) / 13 * 0.93), W.BLUE)
        a = 0.2
        o, g = ways(a)                                            # with a sledge
        w.part = "sledge"
        c = T(a, 128, y + 27)
        for e in (-1, 1):
            w.plate(c + o * 11 * e, UP, g, (5, 7, 48), C)
        w.plate(c + UP * 8, UP, g, (30, 6, 38), C)
    elif what == "frost":
        for i in range(30):
            a = math.tau * i / 30
            o, g = ways(a)
            h = 15 + 8 * ((i * 7) % 4)
            w.part = "spike"
            w.plate(T(a, 92 + 30 * (i % 3), y + h / 2), o, W.unit(UP + o * 0.18 * math.sin(3 * i)), (9, 9, h), A if i % 3 else W.BLUE)
    elif what == "bow":
        for b, hue in enumerate((A, C, B)):
            for i in range(26):
                a = math.tau * i / 26
                o, g = ways(a)
                w.part = "bow"
                q = abs(math.sin(2 * a))
                w.plate(T(a, 98 + 22 * b, y + 7 + 31 * q), W.unit(UP + o * 0.2), W.unit(g + UP * 0.9 * math.copysign(1, math.sin(4 * a)) * abs(math.cos(2 * a))), (20, 7, 29), hue)
    else:                                                         # at the top there is a sunny afternoon and a chair
        for i in range(15):
            a = math.tau * i / 15
            o, g = ways(a)
            w.part = "grass"
            w.plate(T(a, 132, y + 9), o, W.unit(UP + g * 0.3 * (-1) ** i), (8, 7, 17), B)
        c = T(0.4, 112, y)
        o, g = ways(0.4)
        w.part = "chair"
        v = W.unit(UP - o * 0.7)
        for i in range(3):
            w.plate(c + UP * 15 - o * 4 + v * 17 * i, W.unit(o + UP * 0.7), v, (36, 6, 16), (C, W.BLUE)[i % 2])
        w.plate(c + UP * 14 + o * 17, UP, o, (36, 6, 30), C)
        c = UP * (BASEY + y + 96) - S * 40
        for i in range(4):
            a = -0.95 + 1.9 * i / 3
            w.part = "sun"
            hoop(w, c + UP * 44 * math.sin(a), UP, F, 46 * math.cos(a) + 3, 9, 28, 10, (C,), tilt=-a * 0.8)
        for i in range(10):
            a = math.tau * i / 10
            w.plate(c + (S * math.cos(a) + UP * math.sin(a)) * 78, F, S * math.cos(a) + UP * math.sin(a), (11, 9, 27), W.BLUE if i % 2 else C)


def tower(w):
    for k in range(11):
        deck(w, k)
        weather(w, k)
    y = STEP * 7 + 6                                              # the doors are open at snow
    w.part = "car"
    for j in range(8):
        a = math.tau * j / 8
        o, g = ways(a)
        w.plate(T(a, 25, y - 6), UP, g, (26, 7, 18), C)
        if abs(math.remainder(a - 0.2, math.tau)) > 0.6:
            w.plate(T(a, 40, y + 21), o, UP, (28, 6, 42), B if j % 2 else W.BLUE)
    w.part = "folk"
    person(w, T(0.2, 6, y - 1), UP, ways(0.2)[0], C, A, (0.4, 0.4), 0.4)
    for i in range(2, 9):
        w.part = "rope"
        w.plate(UP * (BASEY + y + 34 + 24 * i), F, UP, (6, 6, 23), W.BLUE)


def queue(w):
    """everybody has pressed the button"""
    for k in range(13):
        c, d, f, s = at_(0.46 + 0.075 * k, 26 * math.sin(0.9 * k), 0)
        c = d * rise(d)
        w.part = "folk"
        person(w, c, d, -f, (A, B, C)[k % 3], (C, W.BLUE, A)[k % 3], ((0.4, 0.4), (2.6, 0.4), (0.4, 1.2))[k % 3], 0.8)
        if k % 2 == 0:                                            # and has come dressed for one of them
            w.part = "umbrella"
            for h in range(2):
                w.plate(c + s * 26 + d * (66 + 24 * h), f, d, (6, 6, 23), W.BLUE)
            hoop(w, c + s * 26 + d * 114, d, f, 27, 8, 9, 31, ((A, C, B)[k // 2 % 3], W.BLUE), tilt=0.35)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return d @ UP > 0.88 or 0 < t < 1.5 and abs(y) < 90

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (A, C, A)[k % 3], 1 + (k * 5 % 4) // 2, 0.97, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        return ("land", ((A if d @ F > 0.3 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, W.BLUE, C, B)[int((lat + 1.6) * 3.4) % 4], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tower(w)
    queue(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, 26, 6, second="brolly")
    land.first(w, "sledge", "bolt", "drop", "stone", "spike", "chair", "rope", "car", "folk", "umbrella", "bow", "gust", "snow", "grass", "sun", "fog", "post", "deck", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 760 + UP * 1000 + S * 260, UP * 720, 104, UP),
    "up": look(UP * (BASEY + 84) + S * 6, UP * (BASEY + 330), 112, F),
    "snow": look(F * 320 + S * 120 + UP * (BASEY + 440), UP * (BASEY + 410), 106, UP),
    "fog": look(F * 330 - S * 150 + UP * (BASEY + 170), UP * (BASEY + 160), 108, UP),
    "top": look(F * 330 + S * 190 + UP * (BASEY + 700), UP * (BASEY + 600), 104, UP),
    "queue": look(at_(1.15, -170, 170)[0], at_(0.5, 0, 90)[0], 106, at_(0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisallintheneck", "cytoplasm": ("Puddle", "layers"), "sky": "Onthree"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Birch", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Archaeopteryx", "Mass", 4), ("Quetzalcoatlus", "Charge", 2), ("Narwhal", "Charge", 2), ("Merops", "Space", 4), ("Elasmotherium", "Time", 2))]
HIVES = []

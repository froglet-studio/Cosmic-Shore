"""An island made of pudding, and a harbour full of people who have come a long way with spoons.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodybringsaspoon"
SEED = 4630
NAME = "Leave Some for the Seagulls"
DESCRIPTION = "It wobbles when a boat bumps into it. There is a cherry on the top, which is about as big as a chapel, and nobody is allowed that until August. They are good about it. You start at the edge and you leave the middle. There is a hot spring of custard round the back and somebody has got a house there. It was higher than that in my gran's day. The seagulls walk about on it very slowly, and they do not fly much now. Fly round by the custard, up the side where it has been eaten, and in through the hole."
ORIGIN = {
    "maker": "nobody has asked for the recipe",
    "today": "one pudding, and a great many spoons",
    "needs": "somebody to do the washing up",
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
    return table(d, 350, 1.15) + smooth(0.8, 0.5, d @ UP) * 7 * math.sin(10 * (d @ X)) * math.cos(9 * (d @ Z))


#   how high, how wide, how deep the pleats are
TIER = [(0, 292, 17), (118, 224, 14), (222, 152, 11), (300, 84, 6)]


def side(y):
    for k in range(3):
        if y < TIER[k + 1][0]:
            u = (y - TIER[k][0]) / (TIER[k + 1][0] - TIER[k][0])
            return TIER[k][1] - 26 * u ** 2.4 * (1 + 0.2 * k), TIER[k][2], k
    return TIER[3][1], TIER[3][2], 3


def eaten(q, y):
    """you start at the edge, and you leave the middle"""
    a = abs(math.atan2(math.sin(q - 0.55), math.cos(q - 0.55)))
    return a < 0.6 - 0.0021 * y + 0.06 * math.sin(0.09 * y)


def pudding(w):
    n = 9
    for i in range(n):
        y = 304 * (i + 0.5) / n
        r, deep, k = side(y)
        m = int(math.tau * r / 40)
        m += m % 2
        for j in range(m):
            q = math.tau * (j + 0.5) / m
            if eaten(q, y):
                continue
            rr = r + deep * (1 if j % 2 else -1) * 0.6
            o = F * math.cos(q) + S * math.sin(q)
            w.part = "pudding"
            w.plate(G(0, y, 0) + o * rr, W.unit(o + UP * 0.1 + np.cross(UP, o) * 0.22 * (-1) ** j), UP, (math.tau * r / m * 0.96, 14, 304 / n * 0.96), (C, B, W.BLUE, C)[k] if (i + j) % 5 else W.BLUE)
    w.part = "shelf"                                              # on the top of each of the rounds
    for k in range(3):
        r0, r1, y = TIER[k][1] - 24, TIER[k + 1][1], TIER[k + 1][0]
        for ring in range(2):
            r = r1 + (r0 - r1) * (ring + 0.5) / 2 + 3
            m = int(math.tau * r / 40)
            for j in range(m):
                q = math.tau * j / m
                if eaten(q, y):
                    continue
                o = F * math.cos(q) + S * math.sin(q)
                w.plate(G(0, y, 0) + o * r, UP, o, (math.tau * r / m * 0.93, 11, (r0 - r1) / 2 * 0.95), W.BLUE if (j + ring) % 3 else (C, B, C)[k])
    w.part = "cut"                                                # you can see what it is like inside
    for e in (-1, 1):
        for i in range(8):
            y = 304 * (i + 0.5) / 8
            r, deep, k = side(y)
            a = 0.55 + e * (0.62 - 0.0021 * y)
            o = F * math.cos(a) + S * math.sin(a)
            t = np.cross(UP, o)
            m = max(1, int((r - 74) / 42))
            for j in range(m):
                if (i * 3 + j * 5 + e) % 7 == 0:
                    continue                                      # there are holes in it
                x = 74 + (r - 74) * (j + 0.5) / m
                w.plate(G(0, y, 0) + o * x, t, UP, ((r - 74) / m * 0.94, 10, 304 / 8 * 0.94), (C, W.BLUE, B, W.BLUE)[(i // 2) % 4])
    w.part = "sauce"
    for j in range(13):
        q = math.tau * j / 13
        if eaten(q, 260):
            continue
        o = F * math.cos(q) + S * math.sin(q)
        long_ = 2 + (j * 5) % 4
        w.plate(G(0, 308, 0) + o * 62, W.unit(UP + o * 0.2), o, (36, 12, 46), B)
        for h in range(long_):
            r = side(max(4, 290 - 31 * h))[0] + 17
            w.plate(G(0, 288 - 31 * h, 0) + o * r, o, UP, (27 - 3 * (h == long_ - 1), 10, 30), B)
    w.part = "cherry"                                             # nobody is allowed that until August
    for h in range(-2, 3):
        r = 46 * math.cos(0.62 * h)
        hoop(w, G(0, 362, 0) + UP * 46 * math.sin(0.62 * h), UP, F, r, max(5, int(math.tau * r / 27)), 28, 10, (C, C, C, W.BLUE), tilt=0.62 * h)
    for h in range(4):
        w.plate(G(5 * h * h * 0.8, 418 + 27 * h, 0), S, W.unit(UP + F * 0.3 * h), (8, 8, 27), A)


def spoon(w, c, u, f, k, hue):
    """a long way with one of these"""
    s = np.cross(u, f)
    w.plate(c + f * 16 * k, u, f, (6 * k, 5 * k, 52 * k), hue)
    w.plate(c + f * 53 * k, u, f, (20 * k, 6 * k, 25 * k), hue)


def eaters(w):
    n = 0
    for i in range(20):
        q = 0.55 + 0.9 * (i / 19 - 0.5) * 1.5 if i < 9 else 1.6 + 4.4 * (i - 9) / 11
        r = (205 + 20 * (i % 2)) if i < 9 else 334
        o = F * math.cos(q) + S * math.sin(q)
        g = -o
        c = G(0, 5, 0) + o * r
        n += 1
        w.part = "eater"
        person(w, c, UP, g, (A, B, C)[n % 3], (C, A, B)[n % 3], (1.7, 1.0) if i % 2 else (0.7, 1.9), 0.92)
        w.part = "spoon"
        spoon(w, c + UP * 74 + g * 22 + np.cross(UP, g) * 17, W.unit(UP - g * 0.3), W.unit(g + UP * 0.35), 1.0, W.BLUE)
    for i in range(5):                                            # they have got ladders for the second one
        q = 2.0 + 0.95 * i
        o = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, o)
        w.part = "ladder"
        for e in (-1, 1):
            for h in range(3):
                stick(w, G(0, 4, 0) + o * 352 + t * 13 * e + (UP * 124 - o * 72) * h / 3, G(0, 4, 0) + o * 352 + t * 13 * e + (UP * 124 - o * 72) * (h + 1) / 3, 6, 6, C)
        for h in range(5):
            w.plate(G(0, 14, 0) + o * 346 + (UP * 124 - o * 72) * h / 5, o, t, (6, 6, 20), W.BLUE)
        w.part = "gull"                                           # and they do not fly much now
        c = G(0, 126, 0) + (F * math.cos(q + 0.3) + S * math.sin(q + 0.3)) * 236
        hoop(w, c + UP * 17, UP, o, 15, 7, 16, 7, (W.BLUE,))
        w.plate(c + UP * 34 + t * 10, UP, t, (12, 13, 15), W.BLUE)
        w.plate(c + UP * 33 + t * 24, UP, t, (6, 6, 13), C)
        w.plate(c + UP * 20 - t * 21, UP, t, (12, 5, 17), A)


def custard(w):
    q = 3.7                                                       # a hot spring of it, round the back
    d = W.unit(UP * 0.62 + (F * math.cos(q) + S * math.sin(q)) * 0.78)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * rise(d)
    w.part = "custard"
    for ring in range(3):
        r = 18 + 30 * ring
        hoop(w, c + d * (22 - 6 * ring), d, f, r, max(5, int(math.tau * r / 32)), 28, 9, (C, C, W.BLUE), tilt=9)
    for h in range(6):
        hoop(w, c + d * (38 + 27 * h), d, f, 13 + 1.6 * h, 6, 26, 7, (C, W.BLUE) if h % 2 else (C,), tilt=-0.15)
    for j in range(9):
        a = math.tau * j / 9
        o = f * math.cos(a) + s * math.sin(a)
        for h in range(3):
            w.plate(c + d * (205 + 16 * h - 20 * h * h) + o * (22 + 25 * h), W.unit(d + o * (0.4 + 0.5 * h)), W.unit(o + d * (0.6 - 0.8 * h)), (13, 7, 25), C if h < 2 else W.BLUE)
    dd = W.unit(d + s * 0.33)
    home(w, dd, turned(dd, -s), W.BLUE, C, 1.0, 1, B)


def harbour(w):
    def clear(d, x, z):
        q = 3.7
        return d @ UP > 0.72 or d @ W.unit(UP * 0.62 + (F * math.cos(q) + S * math.sin(q)) * 0.78) > 0.87

    def put(k, d, x, z):
        f = turned(d, UP + (F * math.cos(k) + S * math.sin(k)) * 0.35)
        s = np.cross(d, f)
        c = d * (rise(d) + 9)
        if k % 4 == 3:
            w.part = "wave"
            for i in range(3):
                w.plate(c + s * (i - 1) * 36, W.unit(d - f * 0.6), s, (20, 7, 34), W.BLUE if i == 1 else A)
            return
        w.part = "boat"                                           # they are all coming here
        hue = (C, B, A)[k % 3]
        for h in range(5):
            x = -56 + 28 * h
            half = 24 * (1 - (abs(x) / 82) ** 2.4)
            w.plate(c + f * x, d, f, (half * 1.5, 7, 27), W.BLUE)
            for e in (-1, 1):
                w.plate(c + f * x + s * e * half + d * 14, W.unit(s * e - d * 0.45), f, (25, 7, 27), hue)
        w.part = "sail"
        for h in range(3):
            w.plate(c + d * (34 + 27 * h), f, d, (7, 7, 26), C)
            w.plate(c + d * (40 + 27 * h) - f * (22 - 6 * h) * 1.0, s, f, (25, 5, 38 - 11 * h), W.BLUE if hue != A else C)
        w.part = "eater"
        person(w, c + d * 4 + f * 34, d, f, (A, C, B)[k % 3], C, (0.5, 2.7), 0.62)
        w.part = "spoon"
        spoon(w, c + d * 78 + f * 34 + s * 15, f, d, 0.8, W.BLUE if k % 2 else C)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.79:
            return ("plate_", (W.BLUE if (i + h) % 3 else C), False, 0)
        return ("sea", (A, B, W.BLUE, A)[(i // 2 + h) % 4], (i + h) % 2 == 0, 0) if d @ UP > -0.45 else ("sea", (C, C, W.BLUE)[(i // 2 + h) % 3], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if int((lat + 2) * 5) % 3 == 0 else (W.BLUE if int(q * 6) % 2 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    eaters(w)
    pudding(w)
    custard(w)
    harbour(w)
    core(w)
    air.fill(w, "spoon", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="pumpkin")
    land.first(w, "eater", "spoon", "gull", "ladder", "cherry", "sauce", "custard", "cut", "shelf", "pudding", "sail", "boat", "wave", "window", "door", "house", "roof", "plate_", "sea", "core", "core")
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
    "whole": look(F * 860 + S * 520 + UP * 860, UP * 640, 104, UP),
    "hole": look(G(330, 130, 210), G(20, 130, 10), 106, UP),
    "inside": look(G(10, 60, 8), G(150, 210, 90), 108, UP),
    "custard": look(-F * 640 - S * 560 + UP * 470, W.unit(UP * 0.62 + (F * math.cos(3.7) + S * math.sin(3.7)) * 0.78) * 590, 104, UP),
    "cherry": look(G(190, 400, -190), G(0, 330, 0), 104, UP),
    "far": look(-F * 560 + S * 900 + UP * 800, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisquitesafe", "cytoplasm": ("Kitchen", "clumps"), "sky": "Pencil"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Balistoides", "Time", 4), ("Zanclus", "Space", 4), ("CoconutCrab", "Mass", 4), ("Torpedo", "Charge", 4), ("Physalia", "Time", 4))]
HIVES = []

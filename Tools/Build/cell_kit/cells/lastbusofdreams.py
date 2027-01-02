"""The last bus of the night goes round and picks up everybody's dreams, and they will not sit down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lastbusofdreams"
SEED = 4673
NAME = "Is This Seat Taken, or Is It a Horse"
DESCRIPTION = "There are eleven upstairs who can fly and will not leave the windows shut. One man has come in his pyjamas to sit an examination. The conductor has teeth, and then he has not. Somebody's grandmother is driving and she never learned. It goes by the sea to let the falling ones off. A corridor got on at the hospital and it is still getting on. You have to ring the bell and it makes no noise. They all have to be back in the right house by six. Fly in at the back, up the stairs and along between the seats, and out through the front into the sky."
ORIGIN = {
    "maker": "the one who rang for it, whoever that was",
    "today": "one bus, and it is the last",
    "needs": "another seat, for the horse",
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


LX, WZ, D1, D2 = 330.0, 98.0, 62.0, 212.0                         # how long, how wide, and the two floors


def rise(d):
    return table(d, 430, 0.42)


def shell(w):
    """it is the red one, and it is not red"""
    n = 11
    for i in range(n):
        x = -LX + 2 * LX * (i + 0.5) / n
        for e in (-1, 1):
            for y0 in (D1, D2):
                w.part = "panel"
                w.plate(G(x, y0 + 20, WZ * e), S, F, (42, 10, 58), C if i % 5 else W.BLUE)
                w.plate(G(x, y0 + 132, WZ * e), S, F, (18, 11, 58), C)
                w.part = "pillar"
                w.plate(G(x + 30, y0 + 82, WZ * e), S, UP, (8, 10, 80), W.BLUE)
            w.part = "wheel" if i in (2, 8) else "panel"
            if i in (2, 8):
                hoop(w, G(x, 34, (WZ - 4) * e), S, UP, 32, 10, 21, 26, (W.BLUE, B), tilt=0)
                hoop(w, G(x, 34, (WZ + 2) * e), S, UP, 13, 6, 14, 20, (C,), tilt=0)
            else:
                w.plate(G(x, 44, WZ * e), S, F, (18, 10, 58), W.BLUE)
        for j in range(4):
            z = 48 * (j - 1.5)
            w.part = "deck"
            w.plate(G(x, D1 - 4, z), UP, F, (46, 8, 58), B if (i + j) % 2 else W.BLUE)
            if not (i in (1, 2) and j == 3):                      # the stairs are there
                w.plate(G(x, D2 - 4, z), UP, F, (46, 8, 58), B if (i + j) % 2 else W.BLUE)
            w.part = "top"
            if i not in (4, 5):                                   # eleven of them have been out of this
                w.plate(G(x, D2 + 150 - 5 * (abs(j - 1.5) > 1), z), W.unit(UP + S * 0.16 * (j - 1.5)), F, (47, 9, 58), C if (i + j) % 4 else W.BLUE)
    w.part = "front"
    for y0 in (D1, D2):
        for j in range(4):
            w.plate(G(LX + 6, y0 + 18, 48 * (j - 1.5)), F, S, (44, 11, 46), C)
        for e in (-1, 1):
            w.plate(G(LX + 6, y0 + 86, 94 * e), F, UP, (13, 12, 84), W.BLUE)
            w.plate(G(-LX - 6, y0 + 76, 94 * e), F, UP, (13, 12, 130), W.BLUE)
    for j in range(5):                                            # it does say, but it changes
        w.plate(G(LX + 9, D2 - 22, 30 * (j - 2)), F, UP, (22, 10, 26), W.BLUE if j % 2 else A)
    for e in (-1, 1):
        hoop(w, G(LX + 14, 48, 66 * e), F, UP, 13, 7, 14, 10, (A,), tilt=9)


def aboard(w):
    """they will not sit down"""
    n = 0
    for deck, y0 in enumerate((D1, D2)):
        for i in range(7):
            for e in (-1, 1):
                x, z = -LX + 110 + 78 * i, 62 * e
                if deck and i == 0 and e > 0:
                    continue
                n += 1
                w.part = "seat"
                w.plate(G(x, y0 + 20, z), UP, S, (32, 12, 54), A)
                w.plate(G(x - 19, y0 + 44, z), F, S, (48, 9, 54), A if n % 3 else W.BLUE)
                if n % 5 == 4:
                    continue
                w.part = "dreamer"
                if deck and n % 4 == 0:                           # he can fly, and he will do it now
                    c = G(x + 10, y0 + 64 + 9 * math.sin(n), z + 46 * e)
                    v = W.unit(F * 0.5 + S * e + UP * 0.25)
                    person(w, c - v * 30, v, UP, (B, W.BLUE)[n % 2], C, (2.9, 2.9), 0.62)
                elif n == 9:                                      # is this seat taken
                    c = G(x, y0 + 58, z)
                    w.plate(c, UP, F, (30, 32, 44), C)
                    w.plate(c + F * 24 + UP * 28, S, W.unit(UP + F * 0.5), (17, 17, 44), C)
                    w.plate(c + F * 46 + UP * 44, S, W.unit(F - UP * 0.4), (15, 15, 34), C)
                    for a in (-1, 1):
                        w.plate(c + F * 34 + UP * 60 + S * 6 * a, F, UP, (6, 6, 15), W.BLUE)
                else:
                    person(w, G(x + 2, y0 + 9, z), UP, F, (B, W.BLUE, C)[n % 3], (C, B, A)[n % 3], ((1.2, 1.2), (0.3, 2.8), (2.6, 2.6))[n % 3], 0.78)
    w.part = "dreamer"
    person(w, G(LX - 46, D1 + 3, 54), UP, F, W.BLUE, B, (1.3, 1.3), 0.95)   # and she never learned
    hoop(w, G(LX - 14, D1 + 62, 54), W.unit(F + UP * 0.6), S, 17, 9, 13, 6, (W.BLUE,), tilt=9)
    person(w, G(-LX + 62, D2 + 3, 0), UP, F, B, B, (1.4, 0.4), 0.95)
    w.part = "teeth"
    for g in range(5):
        w.plate(G(-LX + 82, D2 + 100, 4 * g - 8), F, UP, (3.4, 5, 8), W.BLUE)


def corridor(w):
    """it got on at the hospital, and it is still getting on"""
    n = 30
    for i in range(n):
        t = -0.49 - 1.72 * (i + 0.5) / n
        y = 262 * smooth(-1.9, -0.5, t) + 8
        slope = 0.27 * (1 if -1.7 < t < -0.7 else 0.2)
        p, d, f, s = at_(t, 0, y)
        L = 1.72 / n * (R + y) * 1.0
        ff = W.unit(f + d * slope)
        nn = W.unit(d - f * slope)
        w.part = "corridor"
        for j in range(3):
            w.plate(p + s * 38 * (j - 1), nn, ff, (36, 8, L), W.BLUE if (i + j) % 2 else B)
            if i % 2:
                w.plate(p + s * 38 * (j - 1) + nn * 134, nn, ff, (36, 8, L), W.BLUE if j != 1 else A)
        for e in (-1, 1):
            door = i % 4 == 2
            for h in range(3):
                if door and h < 2:
                    continue
                w.part = "corridor"
                w.plate(p + s * 60 * e + nn * (24 + 44 * h), s, ff, (42, 8, L), B if h == 1 else W.BLUE)
            if door:
                w.part = "door_"
                w.plate(p + s * (60 + 14 * (i % 8 == 2)) * e + nn * 46, W.unit(s * e + ff * 0.5 * (i % 8 == 2)), nn, (L * 0.9, 7, 84), C)
        if i % 5 == 3:
            w.part = "dreamer"
            person(w, p + s * 26 * (-1) ** i + nn * 5, d, f * (1 if i % 2 else -1), W.BLUE, (A, B)[i % 2], (0.4, 1.6), 0.85)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.66 or (-2.35 < t < 2.3 and abs(z) < 130)

    def put(k, d, x, z):
        f = turned(d, S * (1 if d @ S < 0 else -1) + F * 0.1)
        c = d * rise(d)
        if k % 5 == 0:                                            # it goes by there to let these off
            w.part = "dreamer"
            person(w, d * (rise(d) + 210 + 70 * math.sin(k)), W.unit(-d + f * 0.4), f, (C, B)[k % 2], A, (2.7, 2.7), 1.0)
        elif k % 2:                                               # and they all have to be back in one of these
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 2 % 3], (B, C, B)[k // 2 % 3], 1 + (k // 2) % 2, 1.0)
        else:
            w.part = "lamp"
            for h in range(4):
                w.plate(c + d * (22 + 42 * h), f, d, (8, 8, 40), W.BLUE)
            w.plate(c + d * 176 + f * 20, d, f, (12, 9, 46), W.BLUE)
            w.plate(c + d * 164 + f * 38, d, f, (22, 15, 25), C)
    spread(w, 140, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 104 and -2.4 < t < 2.4:
            return ("road", W.BLUE if abs(z) > 14 or i % 3 else C, False, 0)
        if d @ S > 0.3 and d @ UP < 0.55:
            return ("sea", A if (i + 3 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (C, B, W.BLUE, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (lat - 0.3) ** 2 + (math.sin(q / 2) - 0.6) ** 2 < 0.09 else ((B if int((lat + 2) * 5) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    aboard(w)
    shell(w)
    corridor(w)
    rest(w)
    core(w)
    air.fill(w, "bed", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pillow")
    land.first(w, "teeth", "dreamer", "seat", "front", "pillar", "wheel", "panel", "top", "deck", "door_", "corridor", "lamp", "window", "door", "house", "roof", "road", "sea", "land", "core", "core")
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
    "whole": look(F * 760 + S * 720 + UP * 900, UP * 620, 100, UP),
    "upstairs": look(G(-318, D2 + 104, 0), G(160, D2 + 78, 0), 108, UP),
    "corridor": look(at_(-1.95, 0, 74)[0], at_(-1.2, 0, 190)[0], 108, at_(-1.6)[1]),
    "windows": look(G(60, 330, 330), G(20, 240, 60), 104, UP),
    "front": look(G(620, 190, -150), G(300, 170, 0), 100, UP),
    "below": look(G(290, D1 + 96, -6), G(-200, D1 + 60, 0), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Midnight", "streams"), "sky": "Tissue"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Space", 4), ("Owlfly", "Time", 4), ("Sagittarius", "Charge", 4), ("Archaeopteryx", "Mass", 4), ("Harlequin", "Charge", 4))]
HIVES = []

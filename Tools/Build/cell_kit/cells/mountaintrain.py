"""A mountain range that is leaving from platform two.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountaintrain"
SEED = 4823
NAME = "All Aboard for the North"
DESCRIPTION = "The mountains are going north for the summer. They leave from platform two. Each of them has got a ticket and a window seat, and the glacier is in the buffet car. Stand back please, says the guard. The valleys are staying here, and they have come to wave."
ORIGIN = {
    "maker": "the mountains, who go every year",
    "today": "five carriages and a guard",
    "needs": "a good summer up there",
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


def rise(d):
    return R + 12


SEATS = ((-1.02, 1.18, 0), (-0.60, 1.46, 1), (-0.18, 1.10, 2), (0.24, 1.36, 3))
LINE = -62                                                        # the train stands to one side


def mountain(w, c, d, f, s, k, i):
    hue = (C, B, A, C)[i]
    prof = [(18, 92), (62, 86), (106, 74), (150, 60), (194, 45), (238, 30), (276, 15)]
    for h, (a, b) in enumerate(zip(prof, prof[1:])):
        z, r = (a[0] + b[0]) / 2 * k, (a[1] + b[1]) / 2 * k
        w.part = "mountain"
        cols = (W.BLUE,) if h > 3 else ((hue, hue, hue, W.BLUE) if h % 2 else (hue,))
        hoop(w, c + d * (62 + z), d, f, r, max(6, round(math.tau * r / 40)), math.hypot(44, 14) * k * 0.96, 14, cols, tilt=math.atan2(b[1] - a[1], b[0] - a[0]), off=h % 2)
    g = s                                                         # it has got a window seat
    dark = B if hue != B else C
    p = c + d * (62 + 128 * k)
    for e in (-1, 1):
        n = W.unit(g + f * 0.42 * e + d * 0.24)
        w.part = "face"
        w.plate(p + n * 76 * k + d * 16, n, d, (24, 13, 28), W.BLUE)
        w.plate(p + n * 85 * k + d * 14, n, d, (12, 9, 15), dark)
    w.part = "nose"
    for m in range(2):
        w.plate(p + g * (78 + 13 * m) * k - d * (10 + 18 * m), g, d, (18 + 8 * m, 24, 18), hue)
    for m in range(5):
        n = W.unit(g + f * 0.16 * (m - 2))
        w.part = "face"
        w.plate(p + n * 88 * k + d * (-54 + 5 * (m - 2) ** 2), n, W.unit(f * -1 + d * -0.24 * (m - 2)), (10, 12, 18), dark)
    if i == 1:                                                    # a hat, for the journey
        w.part = "hat"
        hoop(w, c + d * (62 + 262 * k), d, f, 46, 9, 9, 32, (B,), tilt=0)
        hoop(w, c + d * (62 + 262 * k + 22), d, f, 27, 7, 40, 10, (B, C), tilt=0)


def wagon(w, t, i):
    c, d, f, s = at_(t, LINE, 0)
    hue = (B, C, B, A)[i]
    for a in range(5):
        for e in (-1, 1):
            for h in range(2):
                w.part = "wagon"
                y = 104
                win = h == 1 and a in (1, 3)
                w.plate(c + f * 40 * (a - 2) + s * y * e + d * (42 + 42 * h - 0.0012 * (40 * (a - 2)) ** 2), s, d, (38, 13, 40), W.BLUE if win else hue)
        w.plate(c + f * 40 * (a - 2) + d * 26, d, f, (194, 12, 38), W.BLUE if a % 2 else hue)
    for e in (-1, 1):
        for a in range(-2, 3):
            w.part = "wagon"
            w.plate(c + f * 102 * e + s * 41 * a + d * 60, f, d, (39, 12, 72), hue if a % 2 else W.BLUE)
        for g in (-1, 1):
            w.part = "wheel"
            hoop(w, c + f * 58 * e + s * 108 * g + d * 16, s, d, 23, 9, 11, 10, (A if hue != A else B, W.BLUE), tilt=0)


def engine(w):
    c, d, f, s = at_(0.70, LINE, 0)
    for h in range(6):
        w.part = "engine"
        hoop(w, c + f * (-40 + 36 * h) + d * (92 - 0.0011 * (36 * h - 40) ** 2), f, d, 62, 12, 35, 14, (B, B, B, W.BLUE) if h % 3 else (C,), tilt=0, off=h % 2)
    w.plate(c + f * 160 + d * 78, f, d, (92, 13, 92), W.BLUE)
    for h in range(4):
        w.part = "engine"
        hoop(w, c + f * 104 + d * (162 + 32 * h), d, f, 19 + 3 * h + 5 * (h == 3), 8, 31, 10, (C, W.BLUE) if h == 3 else (B,), tilt=0.08)
    for h in range(4):
        for e in (-1, 1):
            w.plate(c - f * 88 + s * 76 * e + d * (42 + 42 * h), s, d, (74, 13, 40), W.BLUE if h == 2 else B)
    for a in (-1, 0, 1):
        w.plate(c - f * 88 + s * 58 * a + d * 206, d, f, (56, 13, 94), C)
    for e in (-1, 1):
        for g in range(3):
            w.part = "wheel"
            hoop(w, c + f * (-90 + 82 * g) + s * 78 * e + d * 30, s, d, 34, 11, 12, 12, (C, W.BLUE), tilt=0)
    for m in range(8):                                            # and it is off
        p = c + f * (104 - 34 * m) + d * (308 + 25 * m)
        r = 24 + 7 * m
        w.part = "smoke"
        hoop(w, p, W.unit(d - f * 0.7), s, r, max(7, round(math.tau * r / 36)), 28, 12, (W.BLUE, A), tilt=0.3, off=m % 2)


def buffet(w):
    c, d, f, s = at_(-1.44, LINE, 0)                              # the glacier is in here
    for a in range(5):
        for e in (-1, 1):
            w.part = "wagon"
            w.plate(c + f * 40 * (a - 2) + s * 104 * e + d * 42, s, d, (38, 13, 40), C if a % 2 else W.BLUE)
        w.plate(c + f * 40 * (a - 2) + d * 26, d, f, (194, 12, 38), C)
        for h in range(3 - (a in (0, 4))):
            for m in range(-2, 3):
                w.part = "ice"
                q = 74 + 40 * h + 7 * math.sin(3 * a + 2 * m)
                w.plate(c + f * 40 * (a - 2) + s * 38 * m + d * q, W.unit(d + f * 0.3 * math.sin(a + m) + s * 0.2 * math.cos(2 * a + m)), f, (35, 32, 36), A if (a + m + h) % 3 else W.BLUE)
    w.part = "tea"
    hoop(w, c + d * 214 + s * 62, d, f, 19, 8, 26, 7, (C, W.BLUE), tilt=0.15)


def platform(w):
    for i in range(44):
        t = -1.70 + 2.70 * (i + 0.5) / 44
        for j in range(3):
            c, d, f, s = at_(t, 92 + 42 * j, 0)
            w.part = "edge" if j == 0 else "platform"
            w.plate(c + d * 24, d, f, (40, 26, 2.70 * R / 44 * 0.98), W.BLUE if j == 0 else (C if (i + j) % 5 else W.BLUE))
        c, d, f, s = at_(t, LINE, 0)
        for e in (-1, 1):
            w.part = "track"
            w.plate(c + s * 62 * e + d * 2, d, f, (11, 12, 2.70 * R / 44 * 0.98), W.BLUE)
    for i in range(5):                                            # lamps, and the name of the place
        t = -1.42 + 0.50 * i
        c, d, f, s = at_(t, 252, 0)
        for h in range(4):
            w.part = "post"
            w.plate(c + d * (24 + 41 * h), f, d, (12, 12, 40), W.BLUE if h % 2 else C)
        w.part = "roof"
        hoop(w, c + d * 194, d, f, 19, 7, 27, 9, (C, C, W.BLUE), tilt=0.2)
    c, d, f, s = at_(-0.42, 128, 0)                               # stand back please
    w.part = "folk"
    person(w, c + d * 37, d, W.unit(f - s * 0.4), B, C, (2.6, 0.5), 1.6)
    w.part = "flag"
    w.plate(c + d * 268 - s * 56, W.unit(f), d, (62, 7, 42), A)
    for k in range(14):                                           # the valleys have come to wave
        t = -1.55 + 0.176 * k
        if abs(t + 0.42) < 0.12:
            continue
        c, d, f, s = at_(t, 176 + 34 * (k % 2), 37)
        for m in range(5):
            a = (m - 2) * 0.62
            w.part = "valley"
            w.plate(c + f * 40 * math.sin(a) + d * (56 - 44 * math.cos(a)), W.unit(f * math.sin(a) - d * math.cos(a)), W.unit(f * math.cos(a) + d * math.sin(a)), (44, 11, 25), A if m != 2 else W.BLUE)
        for e in (-1, 1):
            w.part = "hanky"
            w.plate(c + f * 46 * e + d * (82 + 14 * (e > 0)), W.unit(s + f * 0.3 * e), W.unit(d + f * 0.4 * e), (7, 7, 44), A)
            if e > 0:
                w.plate(c + f * 60 * e + d * 124, s, W.unit(f + d * 0.4 * math.sin(k)), (24, 5, 26), W.BLUE)


def rest(w):
    for i, (t, k, j) in enumerate(SEATS):
        c, d, f, s = at_(t, LINE, 0)
        wagon(w, t, i)
        mountain(w, c, d, f, s, k, i)
    engine(w)
    buffet(w)
    platform(w)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return -1.95 < t < 1.5 and -200 < y < 330

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE)[k % 2], (B, C)[k % 2], 1 + k % 2, 1.05, A)
        elif k % 3 == 1:                                          # a gap, with a note in it
            w.part = "gap"
            hoop(w, c + d * 12, d, f, 60, 12, 26, 13, (B, B, W.BLUE), tilt=-0.5)
            w.plate(c + d * 52, W.unit(f + d * 0.3), d, (44, 7, 40), W.BLUE)
            w.plate(c + d * 18, f, d, (7, 7, 30), C)
        else:
            for h, r in ((0, 38), (1, 30), (2, 18)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
    spread(w, 150, clear, put)
    ground(w, rise, 50, lambda d, i, h: ("land", ((C if d @ UP < -0.15 else (A if d @ S < 0.05 else B)) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int(q * 7) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "case", "train", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="clock")
    land.first(w, "face", "nose", "hat", "folk", "flag", "hanky", "tea", "ice", "smoke", "wheel", "mountain", "engine", "wagon", "edge", "valley", "track", "post", "platform", "gap", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(at_(-0.25, 560, 560)[0], at_(-0.3, -40, 130)[0], 106, at_(-0.3)[1]),
    "platform": look(at_(-1.28, 152, 150)[0], at_(-0.2, 60, 130)[0], 108, at_(-0.8)[1]),
    "faces": look(at_(-0.40, 330, 330)[0], at_(-0.42, -40, 190)[0], 106, at_(-0.4)[1]),
    "engine": look(at_(1.34, 60, 260)[0], at_(0.5, -50, 130)[0], 106, at_(0.9)[1]),
    "over": look(at_(-1.75, -130, 480)[0], at_(-0.5, -50, 170)[0], 106, at_(-1.1)[1]),
    "buffet": look(at_(-1.92, 60, 190)[0], at_(-1.40, -60, 110)[0], 106, at_(-1.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Whatkeptyou", "cytoplasm": ("Pockets", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Time", 4), ("Styracosaurus", "Space", 2), ("WhaleShark", "Mass", 2), ("Puffer", "Charge", 4), ("Guitarfish", "Mass", 4))]
HIVES = []

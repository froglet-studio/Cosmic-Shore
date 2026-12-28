"""a river has come to the door selling brushes
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riveratthedoor"
SEED = 4752
NAME = "Would She Like to See a Trout"
DESCRIPTION = "A river has come to the front door with a suitcase. It would like to show the lady some fish. It has got one foot in the door already, and a bit of it has gone round the back to try there. All down the street people are standing very still behind their curtains."
ORIGIN = {
    "maker": "a river, in a clean collar",
    "today": "a foot in the door, and some samples",
    "needs": "one minute of the lady's time",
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


def body(w, pts, r0, r1, hue):
    """a river, standing up"""
    n = len(pts)
    for i in range(n - 1):
        v = W.unit(pts[i + 1] - pts[i])
        L = float(np.linalg.norm(pts[i + 1] - pts[i]))
        q = i / max(1, n - 2)
        r = r0 + (r1 - r0) * q
        w.part = "river"
        hoop(w, (pts[i] + pts[i + 1]) / 2, v, S if abs(v @ S) < 0.8 else UP, r, max(7, round(math.tau * r / 34)), L * 0.95, 14, (hue, hue, W.BLUE, hue, W.BLUE) if i % 2 else (hue, W.BLUE, hue, hue), tilt=0)


def front(w):
    """number eleven"""
    for h in range(11):
        for j in range(-6, 7):
            c, d, f, s = at_(0.16, 44 * j, 22 + 40 * h)
            K = (R + 34 + 40 * h) / R
            if abs(j) < 2 and h < 6:
                continue
            win = abs(j) in (4, 5) and h in (2, 3, 7, 8) or abs(j) < 2 and h in (7, 8)
            w.part = "wall"
            if win:
                w.plate(c - f * 9, f, d, (42 * K, 9, 38), W.BLUE)
            else:
                w.plate(c, f, d, (42 * K, 18, 38), C if (j + 2 * h) % 5 else W.BLUE)
    for j in range(-7, 8):
        for i in range(3):
            c, d, f, s = at_(0.18 - 0.085 * i, 44 * j, 474 + 27 * i)
            w.part = "roof"
            w.plate(c, W.unit(d + f * 0.6), W.unit(f - d * 0.6), (44 * 2.0, 14, 66), B if (i + j) % 4 else W.BLUE)
    for e in (-1, 1):
        for h in range(6):
            c, d, f, s = at_(0.185, 72 * e, 22 + 41 * h)
            w.part = "frame"
            w.plate(c, f, d, (22, 26, 40), W.BLUE)
    for j in (-1, 0, 1):
        c, d, f, s = at_(0.185, 50 * j, 272)
        w.part = "frame"
        w.plate(c, f, s, (26, 26, 74), W.BLUE)
    c, d, f, s = at_(0.17, 66, 0)                                 # the door is open that much
    x = W.unit(-s * 0.62 - f * 0.78)
    n = np.cross(x, d)
    for i in range(4):
        for h in range(6):
            w.part = "door"
            w.plate(c + x * (22 + 33 * i) + d * (22 + 41 * h), n, d, (32, 14, 39), A if not (i in (1, 2) and h in (1, 4)) else W.BLUE)
    w.part = "knob"
    w.plate(c + x * 118 + d * 122 + n * 16, n, d, (17, 17, 17), C)
    w.plate(c + x * 118 + d * 122 - n * 16, n, d, (17, 17, 17), C)
    c, d, f, s = at_(0.02, -34, 14)                               # the lady
    w.part = "folk"
    person(w, c, d, f, B, W.BLUE, (0.6, 1.5), 1.5)
    for j in range(-1, 2):                                        # step, and a mat
        c, d, f, s = at_(0.235, 50 * j, 8)
        w.part = "step"
        w.plate(c, d, f, (49, 16, 44), W.BLUE if j else B)


def river(w):
    pts = []
    for i in range(27):                                           # all the way up the street
        t = 1.95 - 0.056 * i
        c, d, f, s = at_(t, 34 * math.sin(4.2 * t) * smooth(0.5, 0.9, t), 38 + 16 * math.sin(9 * t) * smooth(0.6, 0.9, t))
        pts.append(c)
    c, d, f, s = at_(0.47, 0, 0)
    for k in range(1, 7):
        pts.append(c + d * (50 + 42 * k) + f * (12 * math.sin(0.8 * k)))
    body(w, pts, 34, 48, A)
    top = c + d * 336 + f * 6
    g = W.unit(-f)
    for i in range(5):                                            # and a hat to take off
        a = -1.1 + 2.2 * i / 4
        w.part = "head"
        hoop(w, top + d * 58 * math.sin(a), d, g, 60 * math.cos(a) + 3, 11, 33, 14, (A, W.BLUE) if i % 2 else (A,), tilt=-a * 0.8)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(top + g * 66 + d * 12 + s * 22 * e, g, d, (20, 12, 25), W.BLUE)
        w.plate(top + g * 74 + d * 11 + s * 22 * e, g, d, (9, 9, 11), B)
    for i in range(-3, 4):
        w.plate(top + g * (68 - 1.5 * abs(i)) - d * (22 - 2.4 * i * i) + s * 11 * i, g, W.unit(s + d * 0.36 * i), (8, 11, 12), C)
    q = top + d * 92 + s * 70 + g * 10
    v = W.unit(d + s * 0.5)
    x = W.unit(np.cross(v, g))
    w.part = "hat"
    hoop(w, q + v * 40, v, g, 34, 8, 50, 13, (B, B, W.BLUE), tilt=0)
    hoop(w, q + v * 10, v, g, 50, 10, 13, 32, (B,), tilt=0)
    w.plate(q + v * 70, v, g, (46, 13, 46), B)
    body(w, [top - d * 92 + s * (44 + 30 * k) + d * (50 * k * 0.9) for k in range(4)], 19, 14, A)
    body(w, [top - d * 104 - s * (44 + 26 * k) - d * 34 * k + g * 6 * k for k in range(5)], 19, 14, A)
    body(w, [at_(0.43 - 0.055 * k, -22 - 5 * k, 26)[0] for k in range(6)], 27, 21, A)   # one foot in
    c, d, f, s = at_(0.40, -192, 0)                               # with a suitcase
    for i in range(-2, 3):
        for j in range(-1, 2):
            w.part = "case"
            w.plate(c + s * 33 * i + f * 36 * j + d * 44, d, f, (32, 13, 35), B if (i + j) % 3 else W.BLUE)
            w.plate(c + s * 33 * i + d * (84 + 33 * (j + 1)) + f * 56, f, d, (32, 12, 32), B if (i + j) % 3 else W.BLUE)
        for e in (-1, 1):
            w.plate(c + s * 33 * i + f * 57 * e + d * 25, f, s, (30, 11, 32), B)
    for k in range(6):                                            # it would like to show her some fish
        p = c + s * 30 * (k % 3 - 1) + f * (24 * (k // 3) - 26) + d * (64 + 10 * (k % 2))
        w.part = "fish"
        w.plate(p, W.unit(d + s * 0.2), f, (17, 13, 32), (C, A, W.BLUE)[k % 3])
        w.plate(p - f * 22, W.unit(d + s * 0.2), f, (22, 9, 11), (C, A, W.BLUE)[k % 3])
    c = at_(0.34, -96, 170)[0]                                    # this one, for example
    w.plate(c, s, d, (34, 16, 34), C)
    w.plate(c + d * 28, s, d, (22, 13, 20), C)
    w.plate(c - d * 26, s, d, (16, 11, 18), C)
    w.plate(c - d * 42, s, f, (18, 9, 46), C)
    pts = [at_(1.02 - 0.115 * k, -118 * abs(math.sin(math.pi * k / 13)) ** 0.6 * 2.9 - 20, 20)[0] for k in range(14)]
    body(w, pts, 17, 17, A)                                       # and a bit has gone round the back
    pts = [at_(-0.475 + 0.02 * k, -8, 20 + 40 * k)[0] for k in range(5)]
    body(w, pts, 20, 26, A)
    c, d, f, s = at_(-0.38, -8, 214)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + f * 30 + s * 13 * e, f, d, (15, 11, 18), W.BLUE)


def street(w):
    n = 0
    for i in range(7):
        for e in (-1, 1):
            c, d, f, s = at_(0.62 + 0.21 * i, 262 * e, 2)
            hs(w, c, d, W.unit(-s * e), (B, C, W.BLUE)[n % 3], (C, B, C)[n % 3], 2 + n % 2, 1.25, W.BLUE)
            if n % 2:                                             # standing very still
                p = at_(0.62 + 0.21 * i + 0.09, 196 * e, 2)
                w.part = "lamp"
                for h in range(4):
                    w.plate(p[0] + p[1] * (17 + 33 * h), p[2], p[1], (10, 10, 32), W.BLUE)
                w.plate(p[0] + p[1] * 148, p[1], p[2], (25, 28, 25), C)
            n += 1
    for k in range(5):                                            # the ones it has done already, wet
        c, d, f, s = at_(1.95 - 0.24 * k, 150 * (-1) ** k, 2)
        w.part = "folk"
        person(w, c, d, W.unit(-s * (-1) ** k), (C, B, W.BLUE)[k % 3], (A, A, C)[k % 3], (0.6, 0.6), 1.1)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -0.62 < t < 2.2 and abs(y) < 370

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (62 + 27 * h), d, f, (25, 34, 22)[h], (6, 8, 6)[h], 27, 12, (C, C, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 24, f, d, (12, 12, 46), B)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 2 % 3], (B, B, C)[k // 2 % 3], 1 + k % 2, 0.95, A)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 0.2 < t < 2.3 and abs(z) < 120:
            return ("street", B if (i + h) % 5 else W.BLUE, False, 0)
        if 0.2 < t < 2.3 and abs(z) < 190:
            return ("street", W.BLUE, False, 0)
        return ("land", (C if d @ S > 0 else B) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(2 * lat - q)) < 0.4 else ((W.BLUE if lat > 0 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    front(w)
    river(w)
    street(w)
    rest(w)
    core(w)
    air.fill(w, "case", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="house")
    land.first(w, "eye", "knob", "fish", "hat", "lamp", "step", "folk", "case", "frame", "head", "river", "door", "wall", "window", "house", "roof", "tree", "street", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 760 + S * 300, UP * 480, 104, UP),
    "street": look(at_(1.95, 20, 190)[0], at_(0.75, 0, 190)[0], 108, at_(1.4)[1]),
    "door": look(at_(0.98, -110, 290)[0], at_(0.25, -20, 190)[0], 106, at_(0.6)[1]),
    "inside": look(at_(-0.24, 60, 230)[0], at_(0.42, -10, 210)[0], 108, at_(0.1)[1]),
    "case": look(at_(0.56, -330, 230)[0], at_(0.38, -140, 100)[0], 106, at_(0.45)[1]),
    "back": look(at_(-1.0, -40, 260)[0], at_(-0.30, -10, 170)[0], 106, at_(-0.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lilypads", "cytoplasm": ("Pond", "streams"), "sky": "Elder"}
FLORA = [
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aix", "Space", 4), ("TreeFrog", "Time", 4), ("Hydrochoerus", "Charge", 4), ("Calopteryx", "Mass", 4), ("Salamander", "Space", 4))]
HIVES = []

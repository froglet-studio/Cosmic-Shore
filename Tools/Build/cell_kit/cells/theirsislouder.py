"""Two orchestras on two mountains, playing at each other across a valley until somebody gives in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theirsislouder"
SEED = 4623
NAME = "They Started It"
DESCRIPTION = "It was about a trumpet. One of them has got forty of the violins and the other one has got the bells, and the valley in the middle has not slept since Whitsun. You can see it. It comes over in big rings, from both sides, and where it meets there is a wall of it, standing up, and the washing goes flat. A shepherd lives just there. He says that you do get a tune, if you stand on the one stone, and move your head. Fly from one of them to the other, straight through all of the rings."
ORIGIN = {
    "maker": "it was about a trumpet",
    "today": "one valley, and two conductors",
    "needs": "the interval",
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


TM, HI = 0.62, 318                                                # how far along each of them is, and how high


def rise(d):
    t = math.atan2(d @ F, d @ UP)
    return R + 10 + 8 * math.sin(7 * t) * math.cos(6 * (d @ S))


def seat(e):
    p, d, f, s = at_(TM * e, 0, 0)
    return d * (R + HI), d, -f * e, s


def hills(w):
    for e in (-1, 1):
        top, d, g, s = seat(e)
        b = d * (R + 4)
        n = 8
        for h in range(n):
            r = 218 - 13.5 * h
            m = int(math.tau * r / 50)
            for j in range(m):
                q = math.tau * (j + 0.5 * (h % 2)) / m
                o = g * math.cos(q) + s * math.sin(q)
                rr = r * (1 + 0.09 * math.sin(3 * q + e + 0.4 * h))
                w.part = "rock"
                w.plate(b + d * (20 + 38 * h) + o * rr, W.unit(o + d * 0.3), np.cross(d, o), (38, 14, math.tau * rr / m * 0.95), ((A if e < 0 else C) if (j + 2 * h) % 3 else B) if (j + h) % 4 else W.BLUE)
        w.part = "stage"
        for ring in range(4):
            r = 16 + 30 * ring
            m = max(4, int(math.tau * r / 34))
            for j in range(m):
                q = math.tau * j / m
                o = g * math.cos(q) + s * math.sin(q)
                w.plate(top + d * -6 + o * r, d, o, (math.tau * r / m * 0.93, 9, 28), W.BLUE if (ring + j) % 2 else (A if e < 0 else C))


def players(w):
    for e in (-1, 1):
        top, d, g, s = seat(e)
        hue, other = (B, C) if e < 0 else (A, B)
        w.part = "conductor"
        k = top + g * 82
        person(w, k + d * 22, d, -g, C, B, (2.6, 1.8), 1.0)
        w.plate(k + d * 10, d, g, (38, 18, 38), W.BLUE)
        n = 0
        for row in range(3):
            r = 62 + 38 * row
            for j in range(5 + 2 * row):
                q = 1.25 + (math.tau - 2.5) * (j + 0.5) / (5 + 2 * row)
                o = g * math.cos(q) + s * math.sin(q)
                c = top + g * 30 + o * r * 0.86 + d * (3 + 21 * row)
                n += 1
                v = W.unit(-o + g * 0.5)
                v = W.unit(v - d * (v @ d))
                p = np.cross(d, v)
                w.part = "player"
                person(w, c, d, v, hue if n % 3 else other, W.BLUE if n % 2 else C, (1.6, 1.3), 0.72)
                w.part = "tool"
                if e < 0:                                         # forty of the violins
                    m = c + d * 62 + v * 24 + p * 9
                    a = W.unit(v + p * 0.5)
                    for x, wd in ((0, 15), (15, 11), (28, 15)):
                        w.plate(m + a * x, d, a, (wd, 6, 13), C)
                    w.plate(m + a * 47, d, a, (5, 5, 25), B)
                    w.plate(m + a * 12 + d * 9, d, W.unit(p - a * 0.4), (4, 4, 46), W.BLUE)
                elif n % 2:                                       # and the other one has got the brass
                    a = W.unit(v + d * 0.25)
                    m = c + d * 72 + v * 14
                    w.plate(m + a * 20, p, a, (6, 6, 38), C)
                    hoop(w, m + a * 46, a, d, 11, 7, 12, 14, (C, W.BLUE), tilt=-0.7)
                else:
                    hoop(w, c + d * 44 + v * 27, d, v, 17, 8, 14, 17, (C, W.BLUE))
                if row:
                    w.part = "step"
                    w.plate(c - d * 9, d, v, (34, 14, 32), W.BLUE if n % 2 else (A if e < 0 else C))


def big(w):
    top, d, g, s = seat(1)                                        # the bells
    c = top - g * 118
    w.part = "bell"
    for k, (z, r) in enumerate(((-104, 34), (-24, 46), (74, 38))):
        for h in range(4):
            hoop(w, c + s * z + d * (214 - 0.55 * r * h), d, g, r * (0.42 + 0.2 * h), 10, 0.6 * r, 8, (C, C, W.BLUE) if h == 3 else (C,), tilt=0.35)
        w.plate(c + s * z + d * (214 - 2.2 * r), g, d, (11, 11, 24), B)
    w.part = "frame"
    for z in (-150, 28 - 0, 128):
        for h in range(7):
            w.plate(c + s * z + d * (12 + 38 * h), g, d, (13, 13, 37), B if h % 2 else W.BLUE)
    for i in range(7):
        w.plate(c + s * (-132 + 42 * i) + d * 268, d, s, (15, 15, 41), B)
    top, d, g, s = seat(-1)                                       # and on this side a harp, and two of the very large ones
    c = top - g * 112
    w.part = "frame"
    for h in range(6):
        w.plate(c + s * 52 + d * (22 + 38 * h), g, d, (15, 15, 37), C)
        w.plate(c + s * (52 - 21 * h - 12) + d * (12 + 30 * h), g, W.unit(d * 0.8 - s * 0.6), (19, 17, 37), C)
    for i in range(6):
        a = 0.2 + 0.5 * i
        w.plate(c + s * (52 - 24 * i - 8) + d * (242 - 9 * i + 14 * math.sin(1.2 * i)), g, W.unit(-s - d * 0.25), (17, 15, 27), C)
    w.part = "string"
    for i in range(7):
        z = 40 - 15 * i
        a, b = 26 + 1.42 * (52 - z), 236 - 0.4 * (52 - z)
        w.plate(c + s * z + d * (a + b) / 2, g, d, (4, 4, max(12, b - a - 12)), W.BLUE if i % 2 else A)
    w.part = "bass"
    for z in (-116, 118):
        q = c + s * z + g * 26
        for y, r in ((36, 34), (74, 23), (106, 28)):
            for m in (-1, 1):
                w.plate(q + d * y + g * 11 * m, g, s, (34, 8, 2 * r), B if y != 74 else W.BLUE)
        for h in range(3):
            w.plate(q + d * (140 + 33 * h) + g * 8, g, d, (11, 9, 31), C)


def sound(w):
    """it comes over in big rings"""
    a, b = seat(-1)[0] + seat(-1)[1] * 60, seat(1)[0] + seat(1)[1] * 60
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    for e, p0, x in ((-1, a, v), (1, b, -v)):
        for k in range(6):
            r = 44 + 25 * k
            c = p0 + x * (132 + 47 * k)
            m = int(math.tau * r / 38)
            w.part = "ring"
            for j in range(m):
                if (j * 3 + k) % 11 == 0:
                    continue
                q = math.tau * j / m
                o = UP * math.cos(q) + S * math.sin(q)
                w.plate(c + o * r, W.unit(o - x * 0.5), np.cross(x, o), (19, 6, math.tau * r / m * 0.93), ((B, W.BLUE) if e < 0 else (C, W.BLUE))[1 if (j + k) % 4 == 0 else 0])
    w.part = "meet"                                               # and here is where it meets
    c = (a + b) / 2
    for r in (30, 66, 102, 138, 174, 210):
        m = int(math.tau * r / 38)
        for j in range(m):
            q = math.tau * (j + 0.5) / m
            o = UP * math.cos(q) + S * math.sin(q)
            if (r == 30) or (j + r // 36) % 3 == 0:
                continue
            p = c + o * r + v * 11 * (-1) ** (j + r // 36)
            if np.linalg.norm(p) < R + 60:
                continue
            w.plate(p, W.unit(v + o * 0.5 * (-1) ** j), o, (27, 6, 32), A if (j + r // 36) % 2 else W.BLUE)


def valley(w):
    w.part = "shepherd"                                           # you do get a tune, on the one stone
    p, d, f, s = at_(0, 74, 0)
    c = d * rise(d)
    hoop(w, c + d * 12, d, f, 27, 8, 23, 12, (W.BLUE, B), tilt=0.4)
    w.plate(c + d * 25, d, f, (42, 9, 42), W.BLUE)
    person(w, c + d * 31, W.unit(d + f * 0.12), s, A, C, (0.5, 2.9), 0.95)
    w.part = "sheep"
    for i in range(13):
        p, d, f, s = at_(0.2 * math.sin(2.4 * i), 20 + 150 * ((i * 0.618) % 1) - 60, 0)
        g = f * math.cos(i) + s * math.sin(i)
        c = d * rise(d)
        q = np.cross(d, g)
        for x in (-9, 9):
            hoop(w, c + d * 25 + g * x, g, d, 12, 6, 17, 6, (W.BLUE,), off=0.03 * x)
        w.plate(c + d * 31 + g * 27, d, g, (11, 13, 16), B)
        for x in (-10, 10):
            for e in (-1, 1):
                w.plate(c + g * x + q * 6 * e + d * 7, g, d, (5, 5, 13), B)
    w.part = "washing"                                            # the washing goes flat
    for e in (-1, 1):
        p, d, f, s = at_(0.05 * e, -120, 0)
        c = d * rise(d)
        for z in (-72, 72):
            w.plate(c + s * z + d * 38, f, d, (8, 8, 74), C)
        for i in range(4):
            w.plate(c + s * (36 * i - 54) + d * 72, W.unit(d + f * 0.2 * (-1) ** i), f, (30, 5, 44), (B, W.BLUE, A, C)[i])
        for i in range(4):
            w.plate(c + s * (36 * i - 54) + d * 79, d, s, (4, 4, 34), W.BLUE)

    def clear(d, x, z):
        return any(d @ seat(e)[1] > math.cos(262 / R) for e in (-1, 1)) or abs(x) < 150 and abs(z) < 260

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, C, B)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1.05, 1 + k % 2, C if k // 3 % 3 != 1 else A)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h in range(3):
            hoop(w, c + d * (36 + 23 * h), d, f, (25, 17, 8)[h], (7, 6, 4)[h], 25, 7, (B, B, W.BLUE) if x < 0 else (A, A, W.BLUE), tilt=0.75)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        return ("land", ((A, W.BLUE, A, B) if t < 0 else (C, W.BLUE, C, B))[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if math.cos(q) < 0 else C) if int((lat + 2) * 5) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    players(w)
    big(w)
    sound(w)
    valley(w)
    hills(w)
    core(w)
    air.fill(w, "trumpet", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="drum")
    land.first(w, "conductor", "tool", "player", "string", "bell", "bass", "frame", "shepherd", "sheep", "washing", "step", "stage", "ring", "meet", "window", "door", "house", "roof", "tree", "rock", "land", "core", "core")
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
    "whole": look(S * 940 + UP * 780, UP * 560, 104, UP),
    "violins": look(at_(-0.2, 40, 330)[0], seat(-1)[0] + seat(-1)[1] * 40, 104, at_(-0.4)[1]),
    "rings": look(seat(-1)[0] + seat(-1)[1] * 78 + seat(-1)[2] * 128, seat(1)[0] + seat(1)[1] * 50, 108, UP),
    "bells": look(at_(0.24, -50, 330)[0], seat(1)[0] + seat(1)[1] * 80, 104, at_(0.4)[1]),
    "valley": look(at_(-0.21, -47, 113)[0], at_(0.05, 30, 200)[0], 106, UP),
    "far": look(-S * 900 + UP * 860 + F * 260, UP * 580, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Orbits", "cytoplasm": ("Note", "clumps"), "sky": "Afteryounow"}
FLORA = [
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Charge", 2), ("Kudu", "Space", 2), ("Tyrannosaurus", "Time", 2), ("Weta", "Mass", 4), ("Paradisaea", "Time", 4))]
HIVES = []

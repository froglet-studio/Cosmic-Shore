"""road works on the Milky Way
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "milkywayworks"
SEED = 4772
NAME = "There Is a Man With a Board"
DESCRIPTION = "They have dug up the Milky Way to look for a leak. It is down to one lane. There is a man with a board that says stop on one side, and eleven hundred comets waiting behind him with their engines on. He goes for his tea at four. The hole goes down a long way and you can see tomorrow in it."
ORIGIN = {
    "maker": "some men, looking for a leak",
    "today": "the Milky Way, and cones",
    "needs": "it to be down to one lane",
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


Q = R + 236
HOLE = 0.50


def rise(d):
    return R + 12


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def M(t, y, z=0.0):
    """on the Milky Way: t round it, y across, z up from it"""
    d = W.unit(UP * math.cos(t) + F * math.sin(t))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (Q + z) + S * y, d, f


def way(w):
    n = 104
    for i in range(n):
        t = math.tau * i / n
        for j in range(-3, 4):
            y = 40 * j
            c, d, f = M(t, y)
            k = abs((t - HOLE + math.pi) % math.tau - math.pi) * Q
            if math.hypot(k, y - 40) < 66:
                continue
            line = j == 0 and i % 3 != 1
            w.part = "line" if line else "way"
            w.plate(c + d * (4 if line else 0), d, f, (14 if line else 38, 13, math.tau / n * Q * (0.8 if line else 0.96)), W.BLUE if line else ((B if j < 0 else A) if (i * 3 + j) % 7 else W.BLUE))
        for e in (-1, 1):
            c, d, f = M(t, 144 * e, 14)
            w.part = "kerb"
            w.plate(c, W.unit(S * e), f, (30, 12, math.tau / n * Q * 0.97), C if i % 2 else W.BLUE)
    for i in range(26):                                           # stars, in the verge
        for e in (-1, 1):
            c, d, f = M(math.tau * (i + 0.3 * e) / 26, (176 + 22 * math.sin(3.7 * i)) * e, 8 * math.sin(2.3 * i))
            for a in range(4):
                o = f * math.cos(a * math.pi / 2 + i) + S * math.sin(a * math.pi / 2 + i)
                w.part = "star"
                w.plate(c + o * 15, d, o, (8, 8, 21), W.BLUE if (i + a) % 3 else C)


def hole(w):
    """it goes down a long way"""
    c, d, f = M(HOLE, 40)
    for h in range(6):
        w.part = "shaft"
        hoop(w, c - d * (14 + 33 * h), d, f, 62, 12, 32, 12, (C, C, W.BLUE) if h % 2 else (B, C), tilt=0)
    for a in range(8):                                            # and that is tomorrow
        o = f * math.cos(math.tau * a / 8) + S * math.sin(math.tau * a / 8)
        w.part = "tomorrow"
        w.plate(c - d * 205 + o * 27, d, o, (19, 11, 33), C)
    for k in range(9):                                            # what came out of it
        a = 2.4 * k
        q = 14 * math.sqrt(k)
        p, d1, f1 = M(HOLE + 0.17 + q * math.cos(a) / Q, 74 + q * math.sin(a), 14 + 34 * max(0, 1 - q / 40))
        w.part = "heap"
        w.plate(p, W.unit(d1 + f1 * 0.5 * math.cos(a) + S * 0.5 * math.sin(a)), W.unit(f1), (25, 22, 25), (B, A, W.BLUE)[k % 3])
    p, d1, f1 = M(HOLE - 0.17, 52)                                # the digger
    for i in (-1, 1):
        w.part = "digger"
        w.plate(p + S * 25 * i + d1 * 15, S, f1, (28, 18, 76), B)
    w.plate(p + d1 * 46, d1, f1, (52, 28, 60), C)
    w.plate(p + d1 * 82 - f1 * 6, d1, f1, (42, 40, 34), W.BLUE)
    w.plate(p + d1 * 107 - f1 * 6, d1, f1, (48, 9, 42), C)
    v = W.unit(f1 + d1 * 1.1)
    w.plate(p + d1 * 74 + f1 * 52 + v * 14, W.unit(np.cross(S, v)), v, (14, 15, 76), C)
    v2 = W.unit(f1 - d1 * 0.9)
    w.plate(p + d1 * 86 + f1 * 100, W.unit(np.cross(S, v2)), v2, (13, 14, 68), C)
    w.plate(p + d1 * 52 + f1 * 126, f1, d1, (40, 26, 30), B)
    for k in range(12):                                           # cones
        t = HOLE - 0.38 + 0.076 * k
        p, d1, f1 = M(t, -20 + 9 * math.sin(0.9 * k))
        for h, r in ((0, 13), (1, 7)):
            w.part = "cone"
            hoop(w, p + d1 * (14 + 17 * h), d1, f1, r, 6 - h, 18, 7, ((C,), (W.BLUE,))[h], tilt=0.35)


def comet(w, t, y, hue, k):
    p, d, f = M(t, y, 42 * k)
    orb(w, p, d, f, 30 * k, ((hue,), (hue, W.BLUE)), "comet", 5, 26)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(p + f * 33 * k + S * 11 * e * k + d * 7 * k, f, d, (9 * k, 10, 13 * k), W.BLUE if hue != W.BLUE else B)
    for m in range(5):                                            # with their engines on
        a = math.tau * m / 5
        o = d * math.cos(a) + S * math.sin(a)
        w.part = "tail"
        for h in range(3):
            w.plate(p - f * (44 + 27 * h) * k + o * (21 - 5 * h) * k, o, W.unit(-f - o * 0.2), ((15 - 4 * h) * k, 8, 26 * k), (hue, hue, W.BLUE)[h])


def queue(w):
    for k in range(13):
        t = HOLE - 0.72 - 0.232 * k
        comet(w, t, (-78, -74, 66)[k % 3] if k else -76, (C, B, A, C)[k % 4], 1.0 + 0.22 * ((k * 5) % 4) / 3)
    for k in range(3):                                            # the lucky ones
        comet(w, HOLE + 0.62 + 0.42 * k, -72, (A, C, B)[k], 1.1)
    p, d, f = M(HOLE - 0.47, -34)                                 # the man, with the board
    w.part = "folk"
    person(w, p + d * 6, d, W.unit(-f), C, B, (1.7, 0.4), 1.25)
    p = p - S * 58 + d * 6
    w.part = "board"
    for h in range(4):
        w.plate(p + d * (24 + 40 * h), f, d, (9, 9, 39), W.BLUE)
    c = p + d * 206
    for a in range(8):
        o = d * math.cos(math.tau * (a + 0.5) / 8) + S * math.sin(math.tau * (a + 0.5) / 8)
        w.plate(c + o * 38, f, o, (30, 11, 27), C)
    w.plate(c, f, d, (48, 11, 48), C)
    w.part = "letter"
    w.plate(c - f * 12, f, S, (15, 9, 58), W.BLUE)
    for k in range(3):
        p, d, f = M(HOLE + 0.12 * (k - 1) + 0.3, 104 - 20 * k)
        w.part = "folk"
        person(w, p + d * 6, d, W.unit(-f + S * 0.5 * (k - 1)), (C, W.BLUE, C)[k], A, (0.5, 0.4 + 0.6 * k), 1.0)


def rest(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.10 and d @ W.unit(UP * math.cos(HOLE) + F * math.sin(HOLE)) > 0.95

    def put(k, d, x, z):                                          # somebody's ceiling is wet
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k // 2 % 3], (C, B, A)[k // 2 % 3], 1 + k % 2, 0.95, A)
        else:
            for h, r in ((0, 28), (1, 21), (2, 13)):
                w.part = "tree"
                hoop(w, c + d * (34 + 26 * h), d, f, r, 7 - h, 28, 9, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 215, clear, put)
    ground(w, rise, 50, lambda d, i, h: ("land", (C if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(3 * q + 4 * lat)) < 0.3 else ((B if lat > 0 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hole(w)
    queue(w)
    way(w)
    rest(w)
    core(w)
    air.fill(w, "barrel", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, 18, 4, second="cone")
    land.first(w, "eye", "letter", "line", "cone", "star", "folk", "board", "tomorrow", "tail", "comet", "digger", "heap", "shaft", "kerb", "way", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(S * 1000 + UP * 620 + F * 300, UP * 160, 106, UP),
    "queue": look(M(HOLE - 1.5, 20, 170)[0], M(HOLE - 0.5, -40, 90)[0], 106, M(HOLE - 1.0, 0)[1]),
    "man": look(M(HOLE - 0.98, -100, 120)[0], M(HOLE - 0.42, -50, 110)[0], 104, M(HOLE - 0.7, 0)[1]),
    "hole": look(M(HOLE - 0.09, 20, 230)[0], M(HOLE + 0.01, 42, -140)[0], 104, M(HOLE, 0)[2]),
    "up": look(M(HOLE + 0.02, 230, -150)[0], M(HOLE - 0.12, 60, 20)[0], 108, M(HOLE, 0)[1]),
    "works": look(M(HOLE + 0.58, 60, 170)[0], M(HOLE - 0.05, 20, 30)[0], 106, M(HOLE + 0.2, 0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Withastraw", "cytoplasm": ("Midnight", "streams"), "sky": "Didyouhearthat"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Charge", 4), ("Panda", "Space", 2), ("VelvetWorm", "Time", 4), ("Vipera", "Mass", 4), ("Hylobates", "Mass", 4))]
HIVES = []

"""a town that the wind has turned round, so all the backs are at the front
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "backtofront"
SEED = 4795
NAME = "You Can See All Our Washing"
DESCRIPTION = "The wind turned the whole town round in the night. All of the backs are at the front now. You can see everybody's washing, and their bins, and Mr Tully in the bath with his hat on. The mayor is going down the high street behind a curtain. It goes back on Thursday if it is windy."
ORIGIN = {
    "maker": "the wind, in the night",
    "today": "a town, the other way about",
    "needs": "it to be windy on Thursday",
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


def back(w, t, e, i, hue):
    """the side of a house that nobody was going to see"""
    c, d, f, s = at_(t, 168 * e, 0)
    g = -s * e
    top = 5 + (i * 7 + (e > 0) * 2) % 3
    bath = i == 6 and e > 0
    for h in range(top):
        z = 27 + 52 * h
        k = (R + 12 + z) / R
        for j in (-1, 0, 1):
            hole = (h + j + i) % 3 == 0 and h
            if bath and h in (2, 3) and j < 1:
                continue
            w.part = "wall"
            if hole:
                w.part = "pane"
                w.plate(c + d * z + f * 39 * k * j - g * 4, g, d, (32, 8, 40), W.BLUE)
                w.part = "sill"
                w.plate(c + d * (z - 24) + f * 39 * k * j + g * 17, d, f, (15, 7, 34), C if hue != C else W.BLUE)
            else:
                w.plate(c + d * z + f * 39 * k * j, g, d, (38 * k, 14, 50), hue)
    for h in range(top):                                          # drainpipes
        w.part = "pipe"
        w.plate(c + d * (27 + 52 * h) + g * 17 + f * (56 + 0.09 * 52 * h) , g, d, (10, 11, 50), C if hue != C else W.BLUE)
    w.plate(c + d * (54 + 52 * (i % 3)) + g * 17 + f * 24, g, W.unit(f + d * 0.6), (9, 10, 58), C if hue != C else W.BLUE)
    z = 52 * top + 14
    w.part = "roof"
    for m in range(2):
        w.plate(c + d * (z + 26 * m) - g * (20 + 34 * m), W.unit(d + g * 0.75), f, (45, 12, 126 * (R + z) / R), W.BLUE if m else (B if hue == A else A))
    w.part = "chimney"
    w.plate(c + d * (z + 44) - g * 74 + f * 30 * (1 if i % 2 else -1), g, d, (28, 28, 62), C)
    for m in range(2 + i % 2):                                    # and their bins
        q = c + g * 32 + f * (30 * m - 44)
        w.part = "bin"
        hoop(w, q + d * 19, d, f, 14, 6, 33, 8, (W.BLUE, C) if m % 2 else (W.BLUE,), tilt=0.06)
        w.plate(q + d * 41, W.unit(d + f * 0.25 * m), f, (32, 6, 32), C)
    if bath:                                                      # Mr Tully
        q = c + d * 116 + g * 6 - f * 20
        for m in range(3):
            for x in (-1, 1):
                w.part = "bath"
                w.plate(q + f * 30 * (m - 1) + g * 26 * x + d * 18, W.unit(g * x - d * 0.3), f, (36, 9, 29), W.BLUE)
        for x in (-1, 1):
            w.plate(q + f * 48 * x + d * 20, f, d, (46, 9, 38), W.BLUE)
        w.plate(q - d * 3, d, f, (52, 9, 92), W.BLUE)
        w.part = "folk"
        w.plate(q + d * 40 - f * 16, f, d, (32, 20, 34), C)
        w.plate(q + d * 70 - f * 16, f, d, (24, 24, 24), C)
        w.plate(q + d * 86 - f * 16, d, f, (44, 6, 44), B)
        w.plate(q + d * 98 - f * 16, d, f, (25, 16, 25), B)
        for m in range(5):
            w.part = "suds"
            hoop(w, q + d * (44 + 7 * (m % 2)) + f * (8 + 9 * m) + g * (8 - 9 * (m % 3)), d, f, 9, 5, 12, 8, (W.BLUE,), tilt=0.4)


def lines(w):
    """everybody's washing"""
    for i in range(17):
        t = -1.10 + 0.1375 * i
        z = (168, 246, 208, 290)[i % 4]
        L = 292
        for k in range(8):
            y = L * ((k + 0.5) / 8 - 0.5)
            sag = 30 * (1 - (2 * y / L) ** 2)
            c, d, f, s = at_(t, y * R / (R + 12 + z), z - sag)
            w.part = "line"
            w.plate(c, d, W.unit(s + d * 0.41 * (2 * y / L)), (6, 6, 37), W.BLUE)
            if (i * 3 + k) % 7 == 0:
                continue
            kind = (i * 5 + k * 3) % 4
            hue = (C, W.BLUE, C, B, A)[(i + 2 * k) % 5]
            w.part = "wash"
            v = W.unit(-d + f * (0.34 + 0.12 * math.sin(i + k)))  # there is still a bit of it about
            nn = W.unit(f + d * 0.34)
            if kind == 0:                                         # a sheet
                for m in range(2):
                    w.plate(c + v * (22 + 34 * m), nn, v, (34, 6, 33), hue)
            elif kind == 1:                                       # a shirt
                w.plate(c + v * 24, nn, v, (24, 7, 36), hue)
                for x in (-1, 1):
                    w.plate(c + v * 15 + s * 17 * x, nn, W.unit(s * x + v * 0.8), (9, 6, 20), hue)
            elif kind == 2:                                       # long ones
                w.plate(c + v * 12, nn, s, (15, 7, 28), hue)
                for x in (-1, 1):
                    w.plate(c + v * 40 + s * 8 * x, nn, v, (11, 7, 40), hue)
            else:                                                 # socks
                for x in (-1, 1):
                    w.plate(c + v * 15 + s * 9 * x, nn, v, (10, 7, 22), hue)
                    w.plate(c + v * 29 + s * 9 * x + f * 6, nn, f, (8, 9, 18), hue)


def folk(w):
    c, d, f, s = at_(0.16, 0, 0)                                  # the mayor, behind a curtain
    w.part = "folk"
    person(w, c - f * 34, d, f, B, W.BLUE, (1.6, 1.6), 1.25)
    for x in (-1, 1):
        person(w, c + s * 84 * x, d, f, W.BLUE, B, (2.5, 2.5) if x < 0 else (2.5, 2.5), 1.25)
    w.part = "curtain"
    w.plate(c + d * 152, d, s, (9, 9, 196), W.BLUE)
    for k in range(7):
        for h in range(2):
            w.plate(c + s * 19 * (k - 3) + d * (124 - 47 * h) + f * (5 if k % 2 else -5), f, d, (18, 9, 46), C if k % 2 else W.BLUE)
    for k in range(14):
        t = -0.95 + 1.95 * (k + 0.5) / 14
        if abs(t - 0.16) < 0.14:
            continue
        c, d, f, s = at_(t, (-58, 62, 20, -24)[k % 4], 0)
        w.part = "folk"
        g = W.unit(s * (1 if k % 2 else -1) + f * 0.6)
        person(w, c, d, g, (A, C, W.BLUE, B)[k % 4], (C, W.BLUE, B, C)[k % 4], (0.6, 2.7) if k % 3 else (0.4, 0.4), 1.1)


def wind(w):
    """and there it goes"""
    c0, d, f, s = at_(-1.60, 0, 0)
    for k in range(13):
        r = 30 + 1.35 * k ** 1.85
        q = c0 + d * (24 + 34 * k) + f * 26 * math.sin(0.5 * k) + s * 22 * math.cos(0.6 * k)
        w.part = "wind"
        n = max(7, round(math.tau * r / 44))
        x = W.unit(d + f * 0.16 * math.cos(k) + s * 0.16 * math.sin(k))
        hoop(w, q, x, f, r, n, 25, 11, (A, A, W.BLUE) if k % 2 else (A, W.BLUE, A), tilt=0.35)


def rest(w):
    folk(w)
    lines(w)
    for e in (-1, 1):
        for i in range(12):
            back(w, -1.08 + 0.262 * i * 0.75 + 0.02, e, i, (B if e > 0 else A) if i % 4 != 3 else (A if e > 0 else B))
    wind(w)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -2.05 < t < 1.30 and abs(y) < 320

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            for h, r in ((0, 32), (1, 25), (2, 15)):
                w.part = "tree"
                hoop(w, c + d * (38 + 30 * h), d, W.unit(f + d * 0.1), r, 7 - h, 32, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (B, C, A)[k % 3], 1 + k % 3, 1.0, A)
    spread(w, 172, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(y) < 126:
            return ("road", C if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", ((C if d @ UP > -0.3 else A) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, W.BLUE, B)[int((lat + 1.6 + 0.4 * math.sin(2 * q)) * 2.2) % 3], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "suds", "folk", "bath", "curtain", "line", "wash", "bin", "pipe", "sill", "pane", "chimney", "wall", "wind", "window", "door", "house", "roof", "tree", "road", "land", "core", "core")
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
    "whole": look(F * 760 + UP * 960 + S * 420, UP * 560, 106, UP),
    "street": look(at_(1.0, 0, 120)[0], at_(0.2, 0, 150)[0], 110, at_(0.6)[1]),
    "mayor": look(at_(0.49, -25, 107)[0], at_(0.1, 0, 110)[0], 106, at_(0.3)[1]),
    "up": look(at_(-0.5, 20, 60)[0], at_(-0.1, -10, 330)[0], 112, at_(-0.4)[2]),
    "bath": look(at_(-0.06, -52, 201)[0], at_(0.12, 150, 150)[0], 104, at_(0.1)[1]),
    "wind": look(at_(-1.0, 19, 249)[0], at_(-1.6, 0, 250)[0], 112, at_(-1.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itwasonlydamp", "cytoplasm": ("Tideline", "streams"), "sky": "Drifters"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Fuchsia", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PowderPuff", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Pteridophora", "Mass", 4), ("Tipula", "Charge", 4), ("Casuarius", "Space", 2), ("Cassida", "Mass", 3))]
HIVES = []

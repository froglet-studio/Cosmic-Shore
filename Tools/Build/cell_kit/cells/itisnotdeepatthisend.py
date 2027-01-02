"""A swimming baths where the clouds come to be filled up before they go to work.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisnotdeepatthisend"
SEED = 4627
NAME = "No Diving off the Tall Ones"
DESCRIPTION = "They come in at six, all thin, and they have a shower. Then they get down into it by the steps, very slowly, and they sit there and go grey. A man goes along with a stick and prods them. Forty minutes for a light shower. The big black ones have to go up at the deep end, and there is a sign about it. They are not supposed to do any thunder in here, because of the roof, but there is always one. Fly under the glass roof, along the water between the clouds, and up the slide."
ORIGIN = {
    "maker": "a man with a stick",
    "today": "one bath, and forty minutes",
    "needs": "no thunder, because of the roof",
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
    return table(d, 470, 1.1)


L, HW, LV = 372, 128, 74                                          # half as long, half as wide, and where the water is


def arch(q):
    a = math.pi * q
    return 226 + 172 * math.sin(a), -226 * math.cos(a), W.unit(UP * math.sin(a) * 226 - S * math.cos(a) * 172)


def pool(w):
    w.part = "tile"
    for i in range(15):
        x = -L + 25 + 50 * i
        for e in (-1, 1):
            for h in range(2):
                w.plate(G(x, 22 + 36 * h, e * (HW + 8)), S, F, (34, 11, 47), W.BLUE if (i + h) % 2 else C)
            w.plate(G(x, 88, e * (HW + 24)), UP, F, (44, 9, 47), C if i % 2 else W.BLUE)
    for j in range(6):
        z = -HW + 21 + 42.6 * j
        for e in (-1, 1):
            for h in range(2):
                w.plate(G(e * (L + 8), 22 + 36 * h, z), F, S, (34, 11, 40), W.BLUE if (j + h) % 2 else C)
    w.part = "water"
    for i in range(18):
        for j in range(6):
            x, z = -L + 21 + 41.4 * i, -HW + 21 + 42.6 * j
            if (i * 5 + j * 3) % 8 == 0:
                continue
            w.plate(G(x, LV + 3 * math.sin(1.7 * i + j), z), W.unit(UP + F * 0.12 * math.cos(1.7 * i + j)), F, (40, 6, 39), A if (i + j) % 4 else W.BLUE)
    w.part = "number"                                             # so that you know
    for i, m in enumerate((1, 2, 3, 4)):
        for g in range(m):
            w.plate(G(-270 + 180 * i + 9 * g - 4.5 * m, 92, HW + 47), S, UP, (5, 5, 17), B)


def cloud(w, c, g, dark, k):
    """the bottom of it is under"""
    hues = ((W.BLUE, W.BLUE, A), (W.BLUE, A, W.BLUE), (B, W.BLUE, B), (B, B, B))[dark]
    for a, b, r in ((0, 0, 1.0), (0.85, 0.3, 0.68), (-0.8, -0.35, 0.72)):
        q = c + (F * a + S * b) * g
        for h in range(3):
            rr = g * r * (0.92, 0.8, 0.45)[h]
            hoop(w, q + UP * (8 + 0.5 * g * r * h + 0.15 * g), UP, F, rr, max(5, int(math.tau * rr / 28)), 0.56 * g * r, 8, hues, tilt=(0.1, 0.55, 1.1)[h], off=0.3 * k)


def bathers(w):
    w.part = "cloud"
    n = 0
    for i, (x, z, g, dark) in enumerate(((-300, -50, 27, 0), (-215, 62, 34, 0), (-140, -58, 42, 1), (-40, 52, 47, 1), (60, -52, 52, 2), (160, 50, 55, 2), (276, -44, 60, 3))):
        w.part = "cloud"
        cloud(w, G(x, LV, z), g, dark, i)
        n += 1
        w.part = "drop"                                           # and go grey
        for j in range(3 + dark):
            q = 2.4 * j + i
            w.plate(G(x, LV + 1.75 * g + 13 * j, z) + (F * math.cos(q) + S * math.sin(q)) * g * 0.6, F, UP, (5, 5, 14), A)
    w.part = "bolt"                                               # there is always one
    a = G(276, 214, -44)
    for x, y, z in ((-22, 40, 10), (6, 52, 4), (-20, 96, 12)):
        b = G(276, 214, -44) + F * x + UP * y + S * z
        stick(w, a, b, 10, 7, C)
        a = b
    w.part = "cloud"
    for i, x in enumerate((-330, -270)):                          # they come in all thin, and have a shower
        for h in range(3):
            hoop(w, G(x, 128 + 21 * h, -192), UP, F, 17 - 3 * abs(h - 1), 6, 21, 6, (W.BLUE, A))
    w.part = "shower"
    for i in range(4):
        c = G(-346 + 56 * i, 92, -214)
        for h in range(4):
            w.plate(c + UP * (18 + 34 * h), F, UP, (7, 7, 32), C)
        w.plate(c + UP * 150 + S * 13, UP, S, (7, 7, 30), C)
        hoop(w, c + UP * 142 + S * 28, UP, F, 11, 6, 13, 5, (C, W.BLUE), tilt=-0.4)
        w.part = "drop"
        for j in range(6):
            w.plate(c + UP * (128 - 17 * j) + S * 28 + F * 9 * math.sin(2 * j), F, UP, (4, 4, 13), A)
        w.part = "shower"
    w.part = "warden"                                             # a man goes along with a stick
    c = G(-20, 95, 158)
    person(w, c, UP, -S, C, B, (1.7, 1.7), 1.0)
    stick(w, c + UP * 74 - S * 30, c + UP * 40 - S * 74, 7, 7, W.BLUE)
    stick(w, c + UP * 40 - S * 74, c + UP * 22 - S * 96, 7, 7, W.BLUE)
    person(w, G(-250, 95, 160), UP, -S, B, C, (0.5, 0.9), 0.85)
    person(w, G(200, 95, 166), UP, W.unit(-S - F), A, C, (0.6, 2.7), 0.85)


def deep(w):
    w.part = "tower"                                              # no diving off this
    for e in (-1, 1):
        for h in range(7):
            w.plate(G(L + 40, 22 + 42 * h, 58 + 27 * e), F, UP, (11, 11, 40), C if h % 2 else W.BLUE)
    for h in range(11):
        w.plate(G(L + 40, 30 + 25 * h, 58), F, S, (6, 6, 42), C)
    for y, m in ((176, 3), (304, 4)):
        for i in range(m):
            w.plate(G(L + 22 - 31 * i, y, 58), UP, F, (46, 9, 29), C if i else B)
    w.part = "cloud"
    cloud(w, G(L - 44, 304, 58), 24, 0, 1)
    w.part = "slide"                                              # and there is this
    c = G(L - 24, 0, -96)
    for i in range(26):
        t = i / 26
        q = 0.6 + math.tau * 1.75 * t
        o = F * math.cos(q) + S * math.sin(q)
        v = W.unit(np.cross(UP, o) * 70 * 11 / 26 * 2 + UP * 300 / 26)
        p = G(L + 4, 92 + 296 * t, -150) + o * 66
        u = W.unit(np.cross(v, o))
        u = u if u @ UP > 0 else -u
        for j in (-1, 0, 1):
            w.plate(p + o * 17 * j + u * 8 * abs(j), W.unit(u - o * 0.55 * j), v, (18, 6, 31), (B if j else A) if i % 4 else W.BLUE)
    for h in range(9):
        w.plate(G(L + 4, 24 + 42 * h, -150), F, UP, (17, 17, 40), C if h % 2 else W.BLUE)


def hall(w):
    for i in range(10):
        x = -L - 36 + 90 * i
        w.part = "column"
        for e in (-1, 1):
            for h in range(5):
                w.plate(G(x, 24 + 42 * h, 226 * e), F, UP, (15, 17, 40), W.BLUE if h in (0, 4) else C)
        w.part = "rib"
        for j in range(13):
            y, z, o = arch((j + 0.5) / 13)
            w.plate(G(x, y, z), F, np.cross(F, o), (13, 13, 48), C if j % 3 else W.BLUE)
    w.part = "cabin"                                              # you leave your things in here
    for i in range(18):
        x = -L - 14 + 45 * i
        for e in (-1, 1):
            if (x < -170 and e < 0):
                continue
            w.plate(G(x, 128, 208 * e), S, UP, (36, 7, 68), (B, C, A)[i % 3])
            w.plate(G(x, 176, 208 * e), S, F, (17, 7, 40), W.BLUE)
            w.plate(G(x + 11, 126, 200 * e), S, UP, (6, 6, 8), W.BLUE)
    w.part = "pane"
    for i in range(9):
        x = -L + 9 + 90 * i
        for j in range(13):
            if (i * 3 + j * 5) % 4 == 0:
                continue
            y, z, o = arch((j + 0.5) / 13)
            for g in (-1, 1):
                if (i + j + g) % 3:
                    w.plate(G(x + 19 * g, y, z), o, F, (42, 4, 35), A if (i + j) % 2 else W.BLUE)


def outside(w):
    def clear(d, x, z):
        return d @ UP > 0.58

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 3 == 0:
            home(w, d, f, (B, C, W.BLUE)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1.05, 1 + k % 2, C if k // 3 % 3 != 1 else A)
            return
        c = d * rise(d)
        if k % 6 == 1:                                            # that one has gone to work
            w.part = "cloud"
            for h in range(2):
                hoop(w, c + d * (150 + 20 * h), d, f, 34 - 11 * h, 8, 22, 7, (B, W.BLUE), tilt=0.5 * h)
            w.part = "drop"
            for j in range(9):
                q = 2.4 * j
                w.plate(c + d * (112 - 11 * j) + (f * math.cos(q) + np.cross(d, f) * math.sin(q)) * 23, f, d, (4, 4, 17), A)
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.7:
            return ("floor", (B if (i + h) % 2 else W.BLUE), False, 0)
        return ("land", (C, A, W.BLUE, B, A)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 2) * 6) % 2 else W.BLUE) if lat < 0.3 else (W.BLUE if int(q * 3) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bathers(w)
    deep(w)
    pool(w)
    hall(w)
    outside(w)
    core(w)
    air.fill(w, "cloud", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="brolly")
    land.first(w, "warden", "bolt", "shower", "number", "drop", "cloud", "tower", "slide", "tile", "water", "column", "rib", "cabin", "pane", "window", "door", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(-F * 760 + S * 740 + UP * 900, UP * 640, 104, UP),
    "along": look(G(-355, 190, 6), G(200, 130, 0), 108, UP),
    "grey": look(G(120, 170, 20), G(276, 140, -44), 104, UP),
    "slide": look(G(210, 250, 60), G(390, 240, -140), 104, UP),
    "back": look(G(330, 330, 0), G(-250, 110, 0), 108, UP),
    "far": look(F * 940 - S * 420 + UP * 820, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Neverputmuchin", "cytoplasm": ("Bubbles", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Mass", 4), ("Spoonwing", "Time", 4), ("Snakefly", "Charge", 4), ("Tipula", "Space", 4), ("Draco", "Charge", 4))]
HIVES = []

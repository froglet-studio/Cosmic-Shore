"""A giant is learning the piano and there is a village on the lid.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "villageonthelid"
SEED = 4685
NAME = "He Has Got as Far as the Bit He Cannot Do"
DESCRIPTION = "He has a lesson on Thursdays. The village has been there since the piano was a tree. They take the plates off the shelf at ten to four. The low notes are bad for the chimneys. When he does the left hand on its own you can hang out washing. Everybody knows the bit he cannot do and they all stop what they are doing just before it. He stops as well. Then there is a very long quiet, and a dog. Last week he got through it and a woman dropped a tray. Fly along the keys as they go down, up over the strings inside, and out across the roofs on the lid."
ORIGIN = {
    "maker": "a giant, he has a lesson on Thursdays",
    "today": "one piano, and the village it has had since it was a tree",
    "needs": "him to get through it",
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


KX, TILT = 380.0, 0.42                                            # half the keyboard, and how far the lid is up


def rise(d):
    return table(d, 452, 0.42)


def lid(x, z, y=0.0):
    """on the lid, x along the keys, z away from him"""
    v = F * math.cos(TILT) + UP * math.sin(TILT)
    n = UP * math.cos(TILT) - F * math.sin(TILT)
    return G(-KX, 146, 0) + v * (x + KX) + S * z + n * y, n, v


def keys(w):
    n = 35
    for i in range(n):
        x = -KX + 21.7 * (i + 0.5)
        down = i in (9, 11, 13, 22, 25)
        w.part = "key"
        for j in range(3):
            v = W.unit(S + UP * (0.09 if down else 0))
            w.plate(G(x, 92 - (9 if down else 0) + (3 * j if down else 0), -104 + 40 * j), W.unit(np.cross(v, F) * (1 if np.cross(v, F) @ UP > 0 else -1)), v, (18.5, 13, 37), W.BLUE if not down else C)
        if i % 7 not in (2, 6) and i < n - 1:
            w.part = "black"
            for j in range(2):
                w.plate(G(x + 10.8, 108, -46 + 33 * j), UP, S, (11, 14, 31), B)


def case(w):
    w.part = "case"
    for i in range(16):
        x = -KX + 24.5 + 47.5 * i
        w.plate(G(x, 60, -128), S, F, (44, 12, 45), A if i % 4 else W.BLUE)
        w.plate(G(x, 122, 6), S, F, (40, 12, 45), A if i % 4 else W.BLUE)
        w.plate(G(x, 152, 8), S, F, (17, 6, 45), C if i % 3 else W.BLUE)
        deep = 300 - 150 * smooth(-60, KX, x)
        for h in range(2):
            w.plate(G(x, 52 + 47 * h, deep + 8), W.unit(S + F * 0.35 * (x > -60)), F, (44, 12, 49), A if (i + h) % 4 else W.BLUE)
        for j in range(6):                                        # where the sound comes from
            z = 34 + 48 * j
            if z < deep - 12:
                w.part = "board"
                w.plate(G(x, 44, z), UP, S, (44, 9, 45), C if (i + j) % 3 else W.BLUE)
                w.part = "case"
    for e in (-1, 1):
        for j in range(3 if e > 0 else 7):
            for h in range(2):
                w.plate(G((KX + 8) * e, 52 + 47 * h, -104 + 60 * j if e < 0 else -100 + 90 * j), F, S, (44, 12, 56 if e < 0 else 86), A if (j + h) % 3 else W.BLUE)
    w.part = "wire"                                               # and they keep the washing up off these
    for i in range(30):
        x = -KX + 24 + 25 * i
        deep = 292 - 150 * smooth(-60, KX, x)
        m = max(2, round((deep - 20) / 46))
        for j in range(m):
            w.plate(G(x, 96, 22 + (deep - 24) * (j + 0.5) / m), UP, S, (6 if i % 2 else 9, 6, (deep - 24) / m * 0.94), C if i % 3 else W.BLUE)
        w.part = "hammer"
        w.plate(G(x, 74 + (12 if i in (8, 9, 11, 19, 21) else 0), 40), F, UP, (17, 15, 14), B)
        w.part = "wire"


def top(w):
    """they take the plates off the shelf at ten to four"""
    w.part = "lid"
    for i in range(17):
        for j in range(6):
            x, z = -KX + 24 + 47 * i, 28 + 47 * j
            if z > 318 - 150 * smooth(-60, KX, x):
                continue
            p, n, v = lid(x, z)
            w.plate(p, n, v, (44, 11, 44), A if (i + j) % 4 else W.BLUE)
    p, n, v = lid(250, 150, -4)
    q = G(200, 100, 176)
    g = p - q
    for i in range(6):
        w.part = "prop"
        w.plate(q + g * (i + 0.5) / 6, S, W.unit(g), (13, 13, float(np.linalg.norm(g)) / 6 * 0.93), C)
    k = 0
    for i in range(12):
        for j in range(4):
            x, z = -KX + 52 + 64 * i, 36 + 76 * j
            if z > 286 - 150 * smooth(-60, KX, x) or j == 1:
                continue
            k += 1
            if k == 11:                                           # the church, of course
                p, n, v = lid(x, z, 6)
                w.part = "house"
                for h in range(5):
                    w.plate(p + UP * (24 + 44 * h), S, UP, (44, 44, 42), W.BLUE)
                w.part = "roof"
                hoop(w, p + UP * 250, UP, F, 17, 6, 54, 9, (C,), tilt=0.32)
                continue
            p, n, v = lid(x, z, 4)
            hs(w, p, UP, S * (1 if j > 1 else -1) if k % 3 else F, (B, W.BLUE, C)[k % 3], (C, B, B)[k % 3], 1 + (k % 4 == 1), 0.62)
    w.part = "folk"                                               # they all stop, just before it
    for i in range(12):
        p, n, v = lid(-KX + 70 + 58 * i, 112, 7)
        person(w, p, UP, -S if i % 3 else F, (C, B, W.BLUE)[i % 3], (B, C, A)[i % 3], (0.3, 0.3) if i % 4 else (1.7, 1.7), 0.55)
    w.part = "tray"
    p, n, v = lid(150, 86, 14)
    w.plate(p, n, F, (24, 4, 32), A)


def giant(w):
    """here it comes"""
    w.part = "giant"
    c = -30.0
    for h in range(5):
        r = (100, 112, 116, 104, 74)[h]
        hoop(w, G(c, 120 + 58 * h, -300), UP, F, r, 13, 54, 17, (B,) if h % 5 else (W.BLUE,), tilt=(h - 1) * 0.13)
    w.part = "face"
    H = G(c, 480, -282)
    for h, r in ((-1, 58), (0, 74), (1, 62)):
        hoop(w, H + UP * 50 * h, UP, F, r, 12, 48, 14, (C,), tilt=0.45 * h)
    w.plate(H + UP * 88, UP, F, (72, 14, 72), B)
    for e in (-1, 1):
        w.plate(H + S * 78 + F * 27 * e + UP * 12, S, UP, (17, 9, 22), W.BLUE)
        w.plate(H + S * 78 + F * 27 * e + UP * 36, S, W.unit(F + UP * 0.25 * e), (7, 10, 34), B)
    w.plate(H + S * 88 - UP * 10, S, UP, (19, 22, 27), C)
    w.plate(H + S * 78 - UP * 38, S, F, (9, 9, 26), W.BLUE)       # the tongue is out a bit
    for e, x in ((-1, -170.0), (1, 130.0)):
        a, b, g = G(c + 106 * e, 300, -270), G(x + 40 * e, 196, -190), G(x, 142, -92)
        w.part = "giant"
        for p, q, wd in ((a, b, 46), (b, g, 38)):
            v = q - p
            L = float(np.linalg.norm(v))
            m = max(2, round(L / 42))
            for i in range(m):
                w.plate(p + v * (i + 0.5) / m, turned(W.unit(v), UP), W.unit(v), (wd, wd, L / m * 0.9), B)
        w.part = "face"
        w.plate(g + S * 18, UP, S, (70, 24, 48), C)
        for i in range(5):
            tip = G(x - 34 + 17 * i, 116 - 6 * (i % 2), -44 + 5 * (i % 2))
            for h, v in ((0, W.unit(S + UP * 0.15)), (1, W.unit(S * 0.5 - UP))):
                w.plate(tip + UP * (26 - 18 * h) - S * (18 - 18 * h), F, v, (12, 14, 26), C)
    w.part = "stool"
    hoop(w, G(c, 70, -300), UP, F, 92, 12, 26, 20, (A,), tilt=0)
    for a in range(6):
        w.plate(G(c, 28, -300) + F * 60 * math.cos(a * 1.047) + S * 60 * math.sin(a * 1.047), F, UP, (17, 17, 50), A)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.63

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 5 == 0:                                            # it blew off the stand
            w.part = "sheet"
            for i in range(3):
                for j in range(2):
                    w.plate(c + d * (24 + 8 * math.sin(i + k)) + f * 37 * (i - 1) + np.cross(d, f) * 34 * (j - 0.5), W.unit(d + f * 0.3 * (i - 1)), f, (31, 5, 34), W.BLUE)
            for i in range(4):
                w.plate(c + d * 40 + f * (26 * i - 39) + np.cross(d, f) * 14 * (-1) ** i, d, np.cross(d, f), (12, 6, 16), B)
        elif k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 2 % 3], (C, B, C)[k // 2 % 3], 1 + k % 3 // 2, 1.0)
        else:
            w.part = "tree"
            for h, r in ((0, 26), (1, 20), (2, 12)):
                hoop(w, c + d * (32 + 24 * h), d, f, r, 7, 27, 8, (A, A, W.BLUE), tilt=0.6)
            w.plate(c + d * 12, f, d, (10, 10, 22), C)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.62 and rise(d) * (d @ UP) > BASE - 1:
            return ("carpet", (B, B, W.BLUE)[(i // 2 + h) % 3], False, 0)
        return ("land", (C, A, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    """tick"""
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(q / 2 + 0.3)) < 0.22 else ((B if lat > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    top(w)
    giant(w)
    keys(w)
    case(w)
    rest(w)
    core(w)
    air.fill(w, "note", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="house")
    land.first(w, "tray", "folk", "window", "door", "roof", "house", "hammer", "black", "key", "wire", "prop", "face", "giant", "stool", "lid", "case", "board", "sheet", "tree", "carpet", "land", "core", "core")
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
    "whole": look(-S * 860 + UP * 900 + F * 520, UP * 640, 102, UP),
    "keys": look(G(-352, 172, -104), G(60, 116, -70), 106, UP),
    "inside": look(G(348, 210, 190), G(-140, 96, 130), 106, UP),
    "lid": look(G(330, 640, 60), G(-150, 260, 130), 104, UP),
    "him": look(G(-20, 200, 200), G(-30, 400, -290), 104, UP),
    "street": look(lid(-330, 112, 62)[0], lid(200, 112, 40)[0], 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Score", "cytoplasm": ("Birdsong", "clumps"), "sky": "Veil"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Space", 4), ("ViolinBeetle", "Time", 4), ("Carnotaurus", "Charge", 2), ("Opisthocomus", "Mass", 4), ("PeacockSpider", "Charge", 4))]
HIVES = []

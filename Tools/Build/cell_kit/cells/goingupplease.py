"""An iron tower with a lift in it, standing by itself between two streets, one of them at the top of a cliff.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "goingupplease"
SEED = 4456
NAME = "The Next Street Is Six Floors Up"
DESCRIPTION = "This city is built on seven hills and nobody could be bothered to walk up them. So somebody put an iron tower at the bottom of the steepest one, as fancy as a wedding cake, with two wooden lifts inside it and a brass handle. You get in with your shopping, a man shuts the gate, and you get out six floors higher and walk along a bridge in the air to the next street. It used to run on steam. You can fly straight up the shaft past the lift, round the curly stair at the top, and over the bridge to the ruined church."
ORIGIN = {
    "maker": "somebody whose grandmother lived at the top",
    "today": "iron lace, two cabins and a steam engine",
    "needs": "seven hills",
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


def block(w, c, d, f, wide, deep, floors, hue, trim, glass=C):
    s = np.cross(d, f)
    nx, nz = max(2, round(wide / 46)), max(2, round(deep / 46))
    for h in range(floors):
        y = 28 + 56 * h
        for v, t, half, other, n in ((f, s, wide / 2, deep / 2, nx), (-f, s, wide / 2, deep / 2, nx), (s, f, deep / 2, wide / 2, nz), (-s, f, deep / 2, wide / 2, nz)):
            for k in range(n):
                x = 2 * half * ((k + 0.5) / n - 0.5)
                w.part = "wall"
                w.plate(c + v * other + t * x + d * y, v, d, (2 * half / n * 0.93, 9, 53), hue if (h + k) % 5 else W.BLUE)
                w.part = "pane"
                w.plate(c + v * (other + 7) + t * x + d * (y + 2), v, d, (20, 5, 32), glass if (h * 3 + k) % 4 else W.BLUE)
        if h == 0:
            w.part = "wall"
    w.part = "roof_"
    y = 56 * floors + 6
    for i in range(nx):
        for k in range(nz):
            w.plate(c + s * wide * ((i + 0.5) / nx - 0.5) + f * deep * ((k + 0.5) / nz - 0.5) + d * y, d, s, (deep / nz * 0.94, 9, wide / nx * 0.94), trim if (i + k) % 3 else W.BLUE)
    w.part = "edge"
    for v, t, half, other in ((f, s, wide / 2, deep / 2), (-f, s, wide / 2, deep / 2), (s, f, deep / 2, wide / 2), (-s, f, deep / 2, wide / 2)):
        w.plate(c + v * (other - 1) + d * (y + 14), v, t, (15, 7, 2 * half * 0.93), trim)
    return y


def rise(d):
    return table(d, 470, 1.0)


HA = 50.0                                                         # half as wide as the tower
ST = 60.0                                                         # one floor of it
CLIFF = 214.0                                                     # where the top of the town begins
HI = ST * 6


def faces():
    for g in range(4):
        q = g * math.pi / 2
        yield F * math.cos(q) + S * math.sin(q), S * math.cos(q) - F * math.sin(q), g


def tower(w):
    w.part = "column"
    for a in (-1, 1):
        for b in (-1, 1):
            for h in range(7):
                w.plate(G(HA * a, ST * h + 29, HA * b), F, UP, (17, 17, 56), C)
    for v, t, g in faces():
        for h in range(7):
            y = ST * h
            c = G(0, y, 0) + v * HA
            w.part = "band"
            w.plate(c + UP * 57 + v * 3, v, t, (9, 7, 2 * HA + 14), B if h % 2 else C)
            if h == 0 and g in (0, 2):
                continue                                          # the way in
            if h == 6:
                continue
            w.part = "lace"                                       # pointed arches, and a ring in the point
            for e in (-1, 1):
                w.plate(c + t * 23 * e + UP * 21, v, UP, (5, 6, 38), W.BLUE)
                for m in (-1, 1):
                    w.plate(c + t * (23 * e + 6.5 * m) + UP * 45, v, W.unit(UP - t * m * 0.75), (5, 6, 17), W.BLUE)
            w.plate(c + UP * 21, v, UP, (6, 6, 38), W.BLUE)
            w.plate(c + UP * 24, v, t, (5, 5, 80), A)
    w.part = "cabin"                                              # mind the gate
    for z, y in ((-24, 128), (24, 262)):
        c = G(0, y, z)
        w.plate(c - UP * 25, UP, F, (40, 6, 62), B)
        w.plate(c + UP * 27, UP, F, (40, 6, 62), B)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + F * 27 * a + S * 17 * b, F, UP, (6, 7, 44), C)
        person(w, c - UP * 21 - F * 10, UP, F, A, W.BLUE, (0.4, 0.4), 0.42)
        person(w, c - UP * 21 + F * 12, UP, -F, C, B, (0.4, 1.4), 0.42)
        w.part = "cable"
        stick(w, c + UP * 32, G(0, 415, z), 4, 4, W.BLUE)
        w.part = "cabin"


def top_(w):
    w.part = "deck"
    y = ST * 7 + 4
    for v, t, g in faces():
        for m in range(3):
            w.plate(G(0, y, 0) + v * 70 + t * 48 * (m - 1), UP, t, (40, 9, 45), B)
        for m in range(4):
            w.plate(G(0, y + 22, 0) + v * 90 + t * 47 * (m - 1.5), v, t, (6, 5, 43), C)
            stick(w, G(0, y + 4, 0) + v * 90 + t * 47 * (m - 1.5), G(0, y + 20, 0) + v * 90 + t * 47 * (m - 1.5), 5, 5, C)
        for e in (-1, 1):
            w.part = "bracket"
            stick(w, G(0, y - 46, 0) + v * 56 + t * 36 * e, G(0, y - 6, 0) + v * 84 + t * 36 * e, 9, 9, C)
        w.part = "deck"
    w.part = "stair"
    for m in range(26):                                           # the last bit you have to do yourself
        q = 0.42 * m
        v = F * math.cos(q) + S * math.sin(q)
        w.plate(G(0, y + 8 + 4.4 * m, 0) + v * 34, UP, v, (17, 4, 30), A if m % 2 else W.BLUE)
    stick(w, G(0, y + 4, 0), G(0, y + 160, 0), 9, 9, C)
    w.part = "deck"
    for m in range(8):
        q = math.tau * m / 8
        v = F * math.cos(q) + S * math.sin(q)
        w.plate(G(0, y + 130, 0) + v * 48, UP, np.cross(UP, v), (30, 6, 36), B)
        w.plate(G(0, y + 146, 0) + v * 62, v, np.cross(UP, v), (5, 5, 44), C)
    n = 0
    for k in range(9):
        n += 1
        q = math.tau * k / 9 + 0.2
        v = F * math.cos(q) + S * math.sin(q)
        person(w, G(0, y + 5, 0) + v * 72, UP, v, (A, W.BLUE, B)[k % 3], (C, B, W.BLUE)[k % 3], ((0.4, 2.5), (0.4, 0.4))[k % 2], 0.6)


def bridge(w):
    """in the air, to the next street"""
    w.part = "span"
    y = HI
    for m in range(4):
        x = 78 + 37 * m
        w.plate(G(x, y, 0), UP, F, (46, 8, 35), W.BLUE if m % 2 else A)
        for g in (-1, 1):
            w.plate(G(x, y + 22, 25 * g), S, F, (6, 5, 34), C)
            w.plate(G(x, y + 11, 25 * g), S, W.unit(F + UP * 0.5 * (-1) ** m), (4, 4, 32), C)
            w.plate(G(x, y - 19 + 7 * abs(m - 1.5), 19 * g), S, W.unit(F + UP * 0.2 * (m - 1.5)), (12, 7, 35), B)
    for k in range(4):
        person(w, G(80 + 34 * k, y + 5, 10 * (-1) ** k), UP, F * (-1) ** (k // 2), (C, A, B, W.BLUE)[k], W.BLUE, (0.4, 0.4), 0.56)


def upper(w):
    w.part = "rock"
    zs = [44 * (k - 8.5) for k in range(18)]
    for z in zs:
        if math.hypot(CLIFF, z) > 462:
            continue
        for h in range(6):
            w.plate(G(CLIFF + 6 * math.sin(z * 0.05 + h), 30 + 57 * h, z), W.unit(-F + UP * 0.05 * math.sin(3 * h + z)), UP, (42, 12, 54), B if (h + int(z / 44)) % 4 else W.BLUE)
    w.part = "street"
    for i in range(6):
        for z in zs:
            x = CLIFF + 26 + 42 * i
            if math.hypot(x, z) < 462:
                w.plate(G(x, HI - 5, z), UP, S, (39, 8, 41), A if (i + int(z / 44 + 20)) % 2 else W.BLUE)
    for k in range(9):                                            # round the back of the cliff
        q = -0.98 + 1.96 * (k + 0.5) / 9
        v = F * math.cos(q) + S * math.sin(q)
        w.part = "rock"
        for h in range(5):
            w.plate(G(0, 36 + 70 * h, 0) + v * 466, v, UP, (92, 9, 66), B if h % 2 else C)
    w.part = "church"                                             # it lost its roof in the earthquake, and they liked it better
    for i in range(4):
        x = CLIFF + 60
        z = 96 + 52 * i
        for m in range(9):
            q = math.pi * (m + 0.5) / 9
            w.plate(G(x + 60 + 56 * math.cos(q), HI + 76 + 66 * math.sin(q), z), S, UP * math.cos(q) - F * math.sin(q) * 0.9, (14, 17, 25), C)
        for e in (-1, 1):
            for h in range(2):
                w.plate(G(x + 60 + 56 * e, HI + 18 + 34 * h, z), S, UP, (15, 17, 32), C)
    for z in (-120, -214, -300):
        c = G(CLIFF + 92, HI, z)
        w.part = "shop"
        for v, t in ((-F, S), (F, S), (S, F), (-S, F)):
            for h in range(2):
                w.plate(c + v * 36 + UP * (24 + 46 * h), v, UP, (62, 8, 43), W.BLUE if h else C)
                w.plate(c + v * 42 + UP * (26 + 46 * h), v, UP, (20, 4, 26), A)
        for e in (-1, 1):
            w.plate(c + S * 20 * e + UP * 108, W.unit(UP + S * e * 0.75), F, (52, 7, 84), C)
    for k in range(9):
        person(w, G(CLIFF + 30 + 9 * (k % 3), HI, 62 * (k - 4) + 12), UP, W.unit(-F + S * math.sin(k)), (C, B, W.BLUE)[k % 3], (W.BLUE, A, C)[k % 3], ((0.4, 0.4), (0.4, 2.6))[k % 2], 0.6)


def lower(w):
    for k, (x, z, fl) in enumerate(((-250, -250, 4), (-330, -80, 3), (-330, 100, 4), (-240, 262, 5), (-60, 340, 3), (-60, -340, 4), (112, 330, 4), (112, -330, 3))):
        v = W.unit(-F * x - S * z)
        block(w, G(x, 0, z), UP, v, 134, 92, fl, (C, W.BLUE, B, W.BLUE)[k % 4], (B, C, A, C)[k % 4], A if k % 4 != 2 else C)
    w.part = "square"
    for i in range(14):
        for k in range(20):
            x, z = CLIFF - 24 - 47 * i, 47 * (k - 9.5)
            if math.hypot(x, z) < 452:
                w.plate(G(x, -4, z), UP, F, (44, 7, 44), A if (i + k) % 3 else W.BLUE)
    for k in range(13):                                           # the queue. it goes round the corner
        c = G(-84 - 20 * k + k * k, 1, 8 + 1.05 * k * k)
        person(w, c, UP, W.unit(F - S * 0.12 * k), (B, C, W.BLUE, A)[k % 4], (C, W.BLUE, B)[k % 3], ((0.4, 0.4), (0.4, 1.3))[k % 2], 0.7)
    w.part = "tram"
    c = G(-150, 0, -150)
    f = W.unit(S + F * 0.9)
    s = np.cross(UP, f)
    for m in range(3):
        for e in (-1, 1):
            w.plate(c + f * 36 * (m - 1) + s * 23 * e + UP * 26, s, f, (24, 6, 34), C)
            w.plate(c + f * 36 * (m - 1) + s * 23 * e + UP * 52, s, UP, (24, 4, 22), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 56 * e + UP * 38, f, s, (50, 6, 42), C)
    w.plate(c + UP * 68, UP, f, (52, 6, 118), W.BLUE)
    stick(w, c + UP * 72, c + UP * 118 - f * 22, 4, 4, B)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.38

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, C, W.BLUE)[k % 3], (C, B, C)[k % 3], 1.15, 1 + k % 3, A)
    spread(w, 108, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", W.BLUE, False, 0)
        return ("land", A if d @ F < 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    tower(w)
    bridge(w)
    top_(w)
    upper(w)
    lower(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tower(w)
    bridge(w)
    top_(w)
    upper(w)
    lower(w)
    town(w)
    core(w)
    air.fill(w, "gulls", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "cable", "cabin", "hat", "arm", "man", "stair", "span", "lace", "column", "band", "bracket", "deck", "tram", "church", "shop", "pane", "edge", "wall", "roof_", "rock", "street", "square", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(-F * 660 + S * 660 + UP * 1050, UP * 700, 104, UP),
    "tower": look(G(-230, 200, 110), G(40, 270, 0), 108, UP),
    "up": look(G(-30, 14, 26), G(10, 420, -4), 112, F),
    "bridge": look(G(330, 460, 60), G(0, 360, 0), 104, UP),
    "church": look(G(334, 420, 20), G(334, 420, 300), 108, UP),
    "far": look(F * 760 - S * 660 + UP * 860, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Grandhotel", "cytoplasm": ("Workbench", "layers"), "sky": "Lunchbreak"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Space", 4), ("Greyhound", "Charge", 4), ("Badger", "Mass", 4), ("Goose", "Time", 4), ("Corgi", "Mass", 4))]
HIVES = []

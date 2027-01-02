"""A block of flats with a whole tree on every balcony, and one more tree going up on a crane.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thetreesgotthelift"
SEED = 4486
NAME = "The Trees Did Not Want to Use the Stairs"
DESCRIPTION = "Nobody could agree about whether to have a wood or a block of flats, so they piled one on top of the other. There is an oak on the ninth floor. The people on the tenth have a view of the top of it, and a woodpecker. When the wind blows, all of it goes at once, from the bottom to the top, and everybody inside stops talking. The gardeners come down the outside on ropes twice a year with saws in their belts. The last tree is going up today, slowly, with its roots in a bag, and a man on the roof is telling it that it is doing very well."
ORIGIN = {
    "maker": "people who could not agree about a wood",
    "today": "a crane, sixty balconies and a bag for the roots",
    "needs": "a woodpecker on the ninth floor",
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


FL = 78.0
NF = 7
RT = 118.0                                                        # the middle of the tower


def tree(w, c, u, f, k, hue, kind):
    s = np.cross(u, f)
    w.part = "trunk"
    w.plate(c + u * 15 * k, f, u, (10 * k, 10 * k, 30 * k), C)
    w.part = "leaves"
    if kind == 0:
        for m in range(4):
            hoop(w, c + u * (36 + 18 * m) * k, u, f, (20, 28, 26, 14)[m] * k, (7, 8, 8, 6)[m], 17 * k, 8, (hue, hue, hue, W.BLUE), tilt=(-0.35, 0, 0.3, 0.8)[m], off=0.5 * (m % 2))
    elif kind == 1:
        for m in range(4):
            hoop(w, c + u * (30 + 18 * m) * k, u, f, (25, 20, 14, 7)[m] * k, (8, 7, 6, 5)[m], 19 * k, 7, (hue, hue, W.BLUE), tilt=0.6, off=0.5 * (m % 2))
    else:
        for m in range(3):
            hoop(w, c + u * (34 + 21 * m) * k, u, f, (13, 17, 10)[m] * k, 6, 20 * k, 8, (hue,), tilt=(-0.2, 0, 0.6)[m])


def flats(w):
    n = 0
    for h in range(NF):
        y = 8 + FL * h
        w.part = "wall"
        for side in range(8):
            a = math.tau * (side + 0.5) / 8
            v = F * math.cos(a) + S * math.sin(a)
            t = np.cross(UP, v)
            c = UP * (BASE + y) + v * RT * math.cos(math.pi / 8)
            L = 2 * RT * math.sin(math.pi / 8)
            w.part = "pane"
            w.plate(c + UP * 37, v, UP, (L * 0.42, 5, 58), A)
            w.part = "wall"
            for g in (-1, 1):
                w.plate(c + UP * 37 + t * L * 0.36 * g, v, UP, (L * 0.24, 9, 72), B)
            if (side + h) % 2 == 0:                               # every other one has a balcony, and then the next floor the others
                w.part = "balcony"
                w.plate(c + v * 48 + UP * 3, UP, t, (84, 9, 92), W.BLUE)
                w.plate(c + v * 90 + UP * 16, v, t, (24, 6, 92), W.BLUE if h % 2 else B)
                n += 1
                tree(w, c + v * 58 + UP * 8 + t * 10 * (-1) ** n, UP, v, 1.18, (A, A, C, A)[n % 4], n % 3)
                person(w, c + v * 34 + UP * 8 - t * 32 * (-1) ** n, UP, W.unit(v + t * 0.5), (B, W.BLUE, C)[n % 3], (C, B)[n % 2], ((0.4, 0.4), (0.4, 2.6), (1.3, 1.3))[n % 3], 0.6)
    w.part = "roofgarden"
    y = 8 + FL * NF
    for m in range(8):
        a = math.tau * (m + 0.5) / 8
        v = F * math.cos(a) + S * math.sin(a)
        w.plate(UP * (BASE + y) + v * 66, UP, v, (74, 9, 82), A if m % 2 else W.BLUE)
    for m in range(5):
        a = math.tau * m / 5 + 0.5
        tree(w, UP * (BASE + y + 6) + (F * math.cos(a) + S * math.sin(a)) * 74, UP, F, 0.72, A, m % 3)
    person(w, G(20, y + 6, 14), UP, F, C, W.BLUE, (2.6, 0.9), 0.8)          # telling it that it is doing very well
    w.part = "rope"
    for m, (side, h) in enumerate(((1, 5), (4, 3), (6, 4))):      # the gardeners, on ropes
        a = math.tau * (side + 0.0) / 8
        v = F * math.cos(a) + S * math.sin(a)
        p = UP * (BASE + 8 + FL * h) + v * (RT + 24)
        stick(w, p + UP * 80, UP * (BASE + y - 6) + v * (RT + 4), 4, 4, C)
        person(w, p, UP, -v, C, W.BLUE, (2.2, 1.0), 0.72)
        w.part = "rope"


def crane(w):
    c = G(-196, 0, 236)
    w.part = "crane"
    T = 640.0
    for gx in (-1, 1):
        for gz in (-1, 1):
            for m in range(7):
                w.plate(c + F * 15 * gx + S * 15 * gz + UP * T / 7 * (m + 0.5), F, UP, (7, 7, T / 7 * 0.96), C)
    for m in range(12):
        y = T / 12 * (m + 0.5)
        g = 1 if m % 2 else -1
        for v, t in ((F, S), (S, F)):
            for e in (-1, 1):
                stick(w, c + v * 15 * e + t * 12 * g + UP * (y - 19), c + v * 15 * e - t * 12 * g + UP * (y + 19), 4, 4, C)
    j = W.unit(-c + UP * (c @ UP) + F * 60)
    s = np.cross(UP, j)
    top = c + UP * (T - 30)
    for m in range(11):
        x = -90 + 40 * m
        for e in (-1, 1):
            w.plate(top + j * x + s * 11 * e, UP, j, (7, 7, 37), C)
        stick(w, top + j * (x - 14) + UP * 3, top + j * (x + 14) + UP * 22, 4, 4, W.BLUE)
        w.plate(top + j * x + UP * 25, UP, j, (7, 7, 37), C)
    w.plate(top - j * 100 - UP * 22, j, UP, (40, 30, 34), W.BLUE)
    w.part = "cab"
    w.plate(top + j * 26 - UP * 22, j, UP, (26, 26, 28), A)
    w.part = "load"                                               # with its roots in a bag
    o = top + j * 262 - UP * 172 + S * 40
    for g in (-1, 1):
        stick(w, top + j * 262 - UP * 6, o + UP * 26 + s * 26 * g, 3, 3, W.BLUE)
    for m in range(3):
        hoop(w, o + UP * (-26 + 17 * m), UP, F, (17, 24, 22)[m], 9, 16, 6, (C, W.BLUE), tilt=(-0.4, 0, 0.2)[m])
    tree(w, o + UP * 26, UP, F, 1.35, A, 0)


def street(w):
    n = 0
    for k in range(26):
        a = 2.39996 * k
        r = 235 + 7.5 * k
        x, z = r * math.cos(a), r * math.sin(a)
        if math.hypot(x + 196, z - 236) < 60:
            continue
        n += 1
        person(w, G(x, 3, z), UP, W.unit(G(0, 0, 0) - G(x, 0, z)), (B, C, W.BLUE)[n % 3], (C, W.BLUE, A)[n % 3], ((0.4, 0.4), (0.4, 2.6), (0.8, 0.8))[n % 3], 0.85)
    c = G(250, 0, 170)                                            # there are two more on the lorry
    w.part = "lorry"
    w.plate(c + UP * 28, UP, F, (62, 9, 150), W.BLUE)
    w.plate(c + F * 100 + UP * 46, F, UP, (56, 40, 56), C)
    for e in (-1, 0, 1):
        for g in (-1, 1):
            hoop(w, c + F * 62 * e + S * 30 * g + UP * 15, S, UP, 14, 9, 11, 6, (B,))
    for e in (-1, 1):
        w.part = "lorry"
        hoop(w, c + F * 38 * e + UP * 48, UP, F, 20, 9, 26, 6, (C, W.BLUE))
        tree(w, c + F * 38 * e + UP * 62, UP, F, 1.0, A, 1)
    k = 0
    for x, z in ((-330, -190), (330, -200), (60, -400), (380, 40), (120, 390)):
        k += 1
        block(w, G(x, 0, z), UP, F, 92, 92, 2 + k % 3, (C, W.BLUE, B)[k % 3], (B, C)[k % 2], A)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        if k % 5 == 2:
            tree(w, d * (rise(d) + 4), d, turned(d, UP), 1.6, A, k % 3)
        else:
            home(w, d, turned(d, UP), (W.BLUE, B, W.BLUE)[k % 3], (C, C, B)[k % 3], 1.25, 1 + k % 2, A)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("road", W.BLUE if (i + h) % 3 else C, False, 0)
        return ("land", (C if d @ F > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(5 * lat + q) > -0.3 else (A, 0))


def build(w):
    crane(w)
    flats(w)
    street(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    crane(w)
    flats(w)
    street(w)
    city(w)
    core(w)
    air.fill(w, "tree", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="pot")
    land.first(w, "hat", "arm", "man", "rope", "load", "cab", "crane", "trunk", "leaves", "lorry", "balcony", "pane", "roofgarden", "edge", "wall", "window", "house", "roof_", "roof", "road", "land", "core", "core")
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
    "whole": look(F * 740 + S * 460 + UP * 1130, UP * 720, 104, UP),
    "up": look(G(300, 60, -60), G(20, 400, 0), 108, UP),
    "along": look(G(150, 330, -330), G(110, 300, 60), 104, UP),
    "crane": look(G(-250, 660, 120), G(60, 470, 60), 104, UP),
    "roof": look(G(-190, 720, -180), G(30, 560, 20), 104, UP),
    "far": look(-F * 780 - S * 480 + UP * 980, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Mindbelow", "cytoplasm": ("Birdsong", "even"), "sky": "Nurserywindow"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Time", 4), ("Lacewing", "Charge", 5), ("Panorpa", "Mass", 4), ("LeafInsect", "Space", 4), ("MoleCricket", "Time", 4))]
HIVES = []

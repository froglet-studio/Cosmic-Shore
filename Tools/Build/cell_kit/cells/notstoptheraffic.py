"""Four people playing very loud music on the roof of an office in their lunch hour, and everybody in the street below looking up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notstoptheraffic"
SEED = 4443
NAME = "Somebody Has Rung the Police"
DESCRIPTION = "They were tired of rooms. So they carried it all up five floors, the drums and the wires and a piano, and it is January, and one of them has borrowed a coat. It is half past twelve. Down in the street the buses have stopped. There are people on all of the other roofs now, and somebody has climbed a chimney. Two policemen are coming up the stairs. They are not hurrying. They want to hear the end of this one."
ORIGIN = {
    "maker": "four people who were tired of rooms",
    "today": "a roof, some wires and somebody's coat",
    "needs": "a lunch hour",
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


TOPY = 292.0                                                      # five floors


def rise(d):
    return R + 4


def P(x, y, z):
    return UP * (R + 8 + y) + F * x + S * z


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


def band(w):
    y = TOPY + 6
    w.part = "stage"
    for i in range(7):
        w.plate(P(-90 + 30 * i, y, 0), UP, S, (28, 6, 196), C if i % 2 else W.BLUE)
    y += 5
    K = 1.25
    spots = ((52, -66, C, 0.10), (62, 0, B, 0.0), (52, 66, A, -0.10))
    for x, z, hue, q in spots:                                    # three at the front
        f = W.unit(F + S * q)
        s = np.cross(UP, f)
        c = P(x, y, z)
        person(w, c, UP, f, hue, W.BLUE if hue != C else B, (1.35, 1.15), K)
        w.part = "guitar"
        o = c + UP * 60 * K + f * 24 * K
        e = W.unit(-s * 0.9 + UP * 0.45)
        w.plate(o - e * 9, f, e, (31, 8, 27), C if hue != C else A)
        w.plate(o + e * 12, f, e, (25, 8, 19), C if hue != C else A)
        stick(w, o + e * 22, o + e * 76, 6, 5, W.BLUE)
        w.plate(o + e * 82, f, e, (11, 5, 14), B)
        w.part = "mike"
        m = c + f * 52
        stick(w, m, m + UP * 112, 4, 4, W.BLUE)
        w.plate(m + UP * 115 - f * 7, f, UP, (8, 14, 8), C)
    person(w, P(-44, y + 14, 0), UP, F, B, C, (2.0, 1.7), K)      # and one at the back, hitting things
    w.part = "drum"
    hoop(w, P(8, y + 34, 0), F, UP, 30, 12, 26, 6, (C, C, W.BLUE))
    w.plate(P(20, y + 34, 0), F, UP, (46, 3, 46), W.BLUE)
    for z, r, x, h in ((-44, 17, -8, 52), (44, 21, -16, 36), (-16, 14, 2, 80), (16, 14, 2, 80)):
        hoop(w, P(x, y + h, z), W.unit(UP - F * 0.2), F, r, 9, 20, 5, (C, W.BLUE))
        w.plate(P(x, y + h + 9, z), W.unit(UP - F * 0.2), F, (1.5 * r, 3, 1.5 * r), W.BLUE)
    for z, h in ((-72, 100), (70, 108)):
        stick(w, P(-6, y, z), P(-6, y + h, z), 4, 4, W.BLUE)
        w.plate(P(-6, y + h + 3, z), W.unit(UP - F * 0.3 + S * 0.004 * z), F, (44, 3, 44), C)
    w.part = "speaker"
    for z in (-112, 112):
        for h in range(2):
            w.plate(P(-28, y + 28 + 54 * h, z), F, UP, (46, 38, 50), B if h else A)
            hoop(w, P(-6, y + 28 + 54 * h, z), F, UP, 14, 8, 5, 4, (C,))
    w.part = "piano"                                              # and somebody at the piano, in a borrowed coat
    o = P(-52, y, -134)
    w.plate(o + UP * 42, UP, F, (32, 12, 88), A)
    w.plate(o + UP * 52 + S * 6, UP, F, (12, 5, 80), W.BLUE)
    for x in (-34, 34):
        for z in (-9, 9):
            stick(w, o + F * x + S * z, o + F * x + S * z + UP * 34, 6, 6, A)
    person(w, o + S * 42, UP, -S, C, W.BLUE, (1.4, 1.4), K)
    w.part = "wire"
    for k in range(14):
        a = 0.7 * k
        stick(w, P(-20 + 80 * math.sin(a), y + 2, 78 * math.cos(1.3 * a)), P(-20 + 80 * math.sin(a + 0.5), y + 2, 78 * math.cos(1.3 * a + 0.65)), 3, 3, B)
    for k in range(3):                                            # somebody is filming it
        person(w, P(98, y, -100 + 100 * k), UP, -F, (A, W.BLUE, B)[k], C, (1.7, 1.7), 0.95)


def office(w):
    block(w, UP * (R + 8), UP, F, 330, 262, 5, B, A)
    w.part = "hut"                                                # the stairs, and who is coming up them
    o = P(-66, TOPY + 5, 118)
    for v, t in ((-F, S), (S, F), (-S, F)):
        w.plate(o + v * 30 + UP * 50, v, UP, (56, 7, 98), W.BLUE)
    w.plate(o + UP * 104, W.unit(UP - F * 0.2), F, (74, 8, 74), C)
    person(w, o + F * 26, UP, F, A, A, (0.4, 0.4), 1.05)
    person(w, o - F * 6 + S * 6 - UP * 16, UP, F, A, A, (0.4, 0.4), 1.05)
    w.part = "stack"
    for g in (-1, 1):
        for h in range(3):
            w.plate(P(-100, TOPY + 28 + 40 * h, -60 * g - 20), F, UP, (46, 32, 38), B if h % 2 else W.BLUE)
        for m in range(2):
            hoop(w, P(-100, TOPY + 142, -60 * g - 32 + 24 * m), UP, F, 8, 6, 22, 5, (C,))


def city(w):
    n = 0
    for ring, (p, m, q0) in enumerate(((0.98, 8, 0.0), (1.62, 11, 0.28))):
        for k in range(m):
            q = q0 + math.tau * k / m
            d = spot(q, p)
            f = turned(d, UP)
            hue, trim = ((C, B), (W.BLUE, A), (A, C), (B, C))[(k + ring) % 4]
            fl = (4, 5, 3, 4, 5, 4, 3, 5)[k % 8] - ring
            y = block(w, d * (R + 8), d, f, 206 if ring == 0 else 190, 132, fl, hue, trim, C if hue != C else A)
            s = np.cross(d, f)
            for i in range(6 if ring == 0 else 2):                # people on all of the other roofs
                n += 1
                c = d * (R + 8 + y + 5) + f * (38 - 34 * (i % 2)) + s * 30 * (i - 2.5)
                person(w, c, d, W.unit(f + d * 0.01), (A, B, C)[n % 3], (C, W.BLUE, B)[n % 3], ((2.8, 0.5), (0.5, 0.5), (2.7, 2.7))[n % 3], 0.74)
            if ring == 0 and k == 3:                              # somebody has climbed a chimney
                w.part = "stack"
                c = d * (R + 8 + y) - f * 38 + s * 66
                for h in range(4):
                    hoop(w, c + d * (24 + 34 * h), d, f, 20, 8, 33, 7, (B,) if h % 2 else (W.BLUE,))
                w.plate(c + d * 146, d, f, (44, 8, 44), B)
                person(w, c + d * 151, d, f, C, B, (2.8, 2.8), 0.85)
    w.part = "crowd"
    for k in range(120):                                          # in the street, looking up
        q = math.tau * ((k * 0.61803) % 1)
        r = 228 + 116 * ((k * 0.7549) % 1)
        x, z = r * math.cos(q), r * math.sin(q)
        d = spot(q, r / R)
        n += 1
        f = turned(d, UP)
        lean = W.unit(d - f * 0.16)
        if any(d @ e > math.cos(0.16) for e, a in BUSES):
            continue
        person(w, d * (R + 10), lean, W.unit(f + d * 0.16), (W.BLUE, A, B, C)[n % 4], (B, C, W.BLUE, A)[n % 4], ((0.4, 0.4), (0.4, 2.6), (2.5, 2.5))[n % 3], 0.72)
    for k, (d, a) in enumerate(BUSES):                            # the buses have stopped
        f0 = turned(d, UP)
        s0 = np.cross(d, f0)
        f = W.unit(f0 * math.sin(a) + s0 * math.cos(a))
        s = np.cross(d, f)
        c = d * (R + 10)
        w.part = "bus"
        for h in range(2):
            for g in (-1, 1):
                for m in range(3):
                    w.plate(c + d * (30 + 48 * h) + s * 27 * g + f * 38 * (m - 1), s * g, f, (24, 6, 36), C)
                w.plate(c + d * (52 + 46 * h) + s * 26 * g, s * g, f, (18, 5, 108), W.BLUE)
            for g in (-1, 1):
                w.plate(c + d * (38 + 48 * h) + f * 58 * g, f * g, d, (46, 6, 44), C)
        w.plate(c + d * 110, d, f, (56, 7, 118), W.BLUE)
        for x in (-36, 36):
            for g in (-1, 1):
                hoop(w, c + d * 13 + f * x + s * 27 * g, s, d, 11, 8, 9, 6, (A,))


BUSES = [(spot(0.42 + math.pi / 2 * k, 0.62), 0.0) for k in range(4)]


def streets(w):
    def paint(d, i, h):
        p = math.acos(max(-1, min(1, d @ UP)))
        if p < 0.84:
            return ("street", A if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (B if d @ S > 0 else A) if p < 2.0 else C, (i + h) % 2 == 0 and p > 1.9, 0)
    ground(w, rise, 58, paint, UP)

    def clear(d, x, z):
        return d @ UP > -0.42

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, A, B)[k % 3], (B, C, C)[k % 3], 1.15, 2 + k % 3, C)
    spread(w, 128, clear, put)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    band(w)
    office(w)
    city(w)
    streets(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    band(w)
    office(w)
    city(w)
    streets(w)
    core(w)
    air.fill(w, "drum", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="trumpet")
    land.first(w, "mike", "guitar", "drum", "piano", "wire", "speaker", "hat", "arm", "man", "hut", "stack", "stage", "bus", "pane", "edge", "wall", "roof_", "window", "house", "roof", "street", "land", "core", "core")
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
    "whole": look(F * 660 - S * 460 + UP * 1080, UP * 620, 104, UP),
    "band": look(P(250, 440, 60), P(-20, 350, -10), 104, UP),
    "behind": look(P(-150, 510, 50), P(130, 300, -20), 104, UP),
    "street": look(spot(0.2, 0.78) * (R + 80), P(40, 300, 20), 104, spot(0.2, 0.7)),
    "roofs": look(spot(1.3, 1.0) * (R + 400), P(0, 320, 0), 104, UP),
    "far": look(-F * 760 + S * 760 + UP * 660, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Stillgoinground", "cytoplasm": ("Latenightjazz", "streams"), "sky": "Fromtheroof"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "JugVine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Mass", 4), ("Macaw", "Time", 3), ("ViolinBeetle", "Charge", 4), ("Zebra", "Space", 2), ("Spoonbill", "Space", 5))]
HIVES = []

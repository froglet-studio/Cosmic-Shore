"""A dome as wide as a field, sitting on forty windows so that it looks as if nothing is holding it up, with a thousand lamps hung down on chains.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fortywindows"
SEED = 4442
NAME = "It Is Hung from Up There by a Chain"
DESCRIPTION = "Two people who were good at sums were asked for the biggest room in the world, and they had five years. They put a dome on four arches, and then they put forty windows all round the bottom of it, just where it ought to be strongest. When the sun comes in you cannot see what is in between. An old writer said that it is not sitting on anything, and that it is hung from up there by a gold chain. It fell down once. There is a cat who lives here, and she has never looked up."
ORIGIN = {
    "maker": "an emperor in a hurry and two people who were good at sums",
    "today": "ten thousand builders and five years",
    "needs": "a cat",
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


DR = 226.0                                                        # the dome
SPRING = 352.0
ARCH = 176.0


def rise(d):
    return table(d, 466, 1.0)


def dome(w):
    c = G(0, SPRING, 0)
    n = 40
    w.part = "pier"                                               # just where it ought to be strongest
    for k in range(n):
        q = math.tau * k / n
        v = F * math.cos(q) + S * math.sin(q)
        w.plate(c + v * DR + UP * 26, v, UP, (13, 22, 50), C)
        q = math.tau * (k + 0.5) / n
        v = F * math.cos(q) + S * math.sin(q)
        w.plate(c + v * DR + UP * 56, v, UP, (math.tau * DR / n * 0.95, 12, 12), C)
    w.part = "dome"
    for i in range(8):
        p = 0.27 + (math.pi / 2 - 0.30) * (i + 0.5) / 8
        for k in range(n if i < 5 else n // 2):
            m = n if i < 5 else n // 2
            q = math.tau * (k + 0.5) / m
            v = (F * math.cos(q) + S * math.sin(q)) * math.cos(p) + UP * math.sin(p)
            hue = (B if k % 2 else W.BLUE) if i < 7 else C
            w.plate(c + v * DR, v, np.cross(v, np.cross(UP, v)), (math.tau * DR * math.cos(p) / m * 0.95, 9, DR * 1.27 / 8 * 0.96), hue)
    hoop(w, c + UP * (DR + 5), UP, F, 24, 10, 12, 8, (C,))
    w.part = "beam"                                               # when the sun comes in
    for k in range(9):
        q = 0.35 + 0.17 * k
        v = F * math.cos(q) + S * math.sin(q)
        a = c + v * (DR - 16) + UP * 26
        e = W.unit(-v * 0.62 - UP)
        for m in range(4):
            w.plate(a + e * (40 + 66 * m), np.cross(e, W.unit(np.cross(UP, v))), e, (15 + 2 * m, 3, 58), W.BLUE)


def arches(w):
    w.part = "arch"
    for v in (F, -F, S, -S):
        t = np.cross(UP, v)
        n = 15
        for k in range(n):
            q = math.pi * (k + 0.5) / n
            e = t * math.cos(q) + UP * math.sin(q)
            for j in range(2):
                w.plate(G(0, SPRING - ARCH - 12, 0) + v * (206 + 32 * j) + e * (ARCH + 8), e, v, (math.pi * (ARCH + 8) / n * 0.96, 17, 30), C if (k + j) % 2 else B)
    w.part = "corner"                                             # and what fills up the corners
    for a in range(4):
        q0 = math.pi / 4 + a * math.pi / 2
        for h in range(5):
            y = SPRING - 14 - 34 * h
            half = (0.46, 0.33, 0.22, 0.14, 0.08)[h]
            r = 246 + 9 * h
            m = (7, 5, 3, 2, 1)[h]
            for k in range(m):
                q = q0 + half * (2 * (k + 0.5) / m - 1)
                e = F * math.cos(q) + S * math.sin(q)
                w.plate(G(0, y, 0) + e * r, W.unit(e - UP * 0.35), np.cross(UP, e), (33, 9, 2 * half * r / m * 0.94), A if (h + k) % 3 else W.BLUE)
        e = F * math.cos(q0) + S * math.sin(q0)
        w.part = "pillar"
        for h in range(4):
            for m in range(4):
                b = math.tau * m / 4 + q0
                g = F * math.cos(b) + S * math.sin(b)
                w.plate(G(0, 24 + 46 * h, 0) + e * 296 + g * 27, g, UP, (52, 9, 44), (B if h % 2 else W.BLUE))
        w.part = "corner"
        o = G(0, 330, 0) + e * 262                                # a green board as big as a house
        w.part = "board"
        hoop(w, o - e * 26, -e, UP, 38, 14, 9, 8, (C,))
        w.plate(o - e * 26, -e, UP, (54, 5, 54), A)
        for m in range(3):
            w.plate(o - e * 32 + UP * 13 * (m - 1), -e, W.unit(np.cross(UP, e) + UP * 0.4 * (-1) ** m), (6, 4, 40), C)
        w.part = "corner"


def ends(w):
    w.part = "half"                                               # half a dome at each end
    for g in (-1, 1):
        c = G(236 * g, SPRING - ARCH - 6, 0)
        for i in range(5):
            p = (math.pi / 2) * (i + 0.5) / 5
            m = max(3, round(math.pi * ARCH * math.cos(p) / 46))
            for k in range(m):
                q = -math.pi / 2 + math.pi * (k + 0.5) / m
                v = (F * g * math.cos(q) + S * math.sin(q)) * math.cos(p) + UP * math.sin(p)
                if i == 0 and k % 2:
                    continue
                w.plate(c + v * ARCH, v, np.cross(v, np.cross(UP, v)), (math.pi * ARCH * math.cos(p) / m * 0.95, 9, math.pi / 2 * ARCH / 5 * 0.95), B if (i + k) % 3 else W.BLUE)
        for h in range(3):
            for k in range(9):
                q = -math.pi / 2 + math.pi * (k + 0.5) / 9
                v = F * g * math.cos(q) + S * math.sin(q)
                if h < 2 and k == 4 and g > 0:
                    continue                                      # the door
                w.plate(G(236 * g, 28 + 54 * h, 0) + v * ARCH, v, UP, (math.pi * ARCH / 9 * 0.95, 9, 51), C if h % 2 else W.BLUE)
    w.part = "column"                                             # two rows of columns at the sides, one on the other
    for g in (-1, 1):
        for f in range(2):
            m = 7
            for k in range(m):
                x = 46 * (k - 3)
                y = 6 + 98 * f
                stick(w, G(x, y + 6, 226 * g), G(x, y + 66, 226 * g), 14, 14, A)
                w.plate(G(x, y + 73, 226 * g), UP, F, (22, 11, 22), C)
                if k < m - 1:
                    for e in range(3):
                        q = math.pi * (e + 0.5) / 3
                        w.plate(G(x + 23 + 18 * math.cos(q), y + 78 + 12 * math.sin(q), 226 * g), W.unit(F * math.cos(q) + UP * math.sin(q)), S, (15, 7, 17), W.BLUE)
            w.plate(G(0, 100 + 98 * f, 236 * g), UP, F, (40, 6, 318), B)
        for k in range(6):                                        # and the wall over them is nearly all windows
            for h in range(2):
                if h and k in (0, 5):
                    continue
                x = 48 * (k - 2.5)
                hoop(w, G(x, 232 + 46 * h, 236 * g), S, UP, 15, 7, 9, 6, (C,))


def lamps(w):
    w.part = "lamp"
    for r, m in ((52, 10), (104, 18), (156, 26)):
        for k in range(m):
            q = math.tau * k / m
            v = F * math.cos(q) + S * math.sin(q)
            w.plate(G(0, 112, 0) + v * r, UP, v, (9, 15, 9), C)
            w.plate(G(0, 124, 0) + v * r, v, np.cross(UP, v), (4, 4, math.tau * r / m * 0.94), A)
    w.part = "chain"
    for r, m in ((52, 5), (104, 8), (156, 10)):
        for k in range(m):
            q = math.tau * (k + 0.5) / m
            v = F * math.cos(q) + S * math.sin(q)
            top = SPRING + math.sqrt(DR ** 2 - r ** 2) - 12
            for h in range(4):
                y0, y1 = 128 + (top - 128) * h / 4, 128 + (top - 128) * (h + 1) / 4
                stick(w, G(0, y0 + 2, 0) + v * r, G(0, y1 - 2, 0) + v * r, 3, 3, C)


def floor_(w):
    w.part = "floor"
    for i in range(17):
        for k in range(11):
            x, z = 48 * (i - 8), 46 * (k - 5)
            if abs(z) > 220 or (abs(x) > 230 and math.hypot(abs(x) - 236, z) > ARCH - 14):
                continue
            w.plate(G(x, -4, z), UP, F, (43, 8, 45), A if (i + k) % 2 else W.BLUE)
    for k in range(15):                                           # most of them are looking up
        q, r = 2.4 * k, 40 + 150 * ((k * 0.618) % 1)
        lean = W.unit(UP - F * 0.12 * math.cos(q))
        person(w, G(r * math.cos(q) * 1.4, 2, r * math.sin(q)), lean, turned(lean, F * math.sin(3 * k) + S * math.cos(3 * k)), (B, C, W.BLUE)[k % 3], (C, B, A)[k % 3], ((0.4, 2.7), (0.4, 0.4), (1.3, 1.3))[k % 3], 0.62)
    w.part = "cat"                                                # she has never looked up
    c = G(196, 3, -36)
    w.plate(c + UP * 6, UP, F, (44, 12, 44), C)
    for m in range(6):
        q = math.tau * m / 6
        v = F * math.cos(q) + S * math.sin(q)
        w.plate(c + v * 14 + UP * 21, W.unit(UP + v * 0.6), np.cross(UP, v), (15, 13, 17), B)
    w.plate(c - F * 17 + UP * 32, UP, F, (15, 12, 14), B)
    for g in (-1, 1):
        w.plate(c - F * 18 + S * 5 * g + UP * 41, F, W.unit(UP + S * 0.3 * g), (6, 4, 9), B)


def outside(w):
    w.part = "tower"
    for a in range(4):
        q = math.pi / 4 + a * math.pi / 2
        e = F * math.cos(q) + S * math.sin(q)
        for h in range(11):
            hoop(w, G(0, 22 + 44 * h, 0) + e * 398, UP, F, 24 if h < 7 else 17, 9, 42, 8, (W.BLUE,) if h % 3 else (C,), off=0.5 * (h % 2))
        for h in range(3):
            hoop(w, G(0, 508 + 32 * h, 0) + e * 398, UP, F, 17 - 6 * h, 7, 32, 7, (A,), tilt=0.2)
        hoop(w, G(0, 336, 0) + e * 398, UP, F, 31, 11, 13, 6, (C,))

    def clear(d, x, z):
        return d @ UP > 0.42

    def put(k, d, x, z):
        if k % 4 == 0:
            f = turned(d, UP)
            c = d * (rise(d) + 2)
            w.part = "tree"
            for h in range(4):
                hoop(w, c + d * (26 + 34 * h), d, f, (18, 22, 17, 8)[h], 7, 34, 7, (B,), tilt=(-0.2, 0, 0.2, 0.5)[h], off=0.5 * (h % 2))
            return
        home(w, d, turned(d, UP), (W.BLUE, C, W.BLUE)[k % 3], (C, B, A)[k % 3], 1.1, 1 + k % 3, A)
    spread(w, 118, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", B if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", C if d @ F < 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    lamps(w)
    arches(w)
    dome(w)
    ends(w)
    floor_(w)
    outside(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lamps(w)
    arches(w)
    dome(w)
    ends(w)
    floor_(w)
    outside(w)
    core(w)
    air.fill(w, "lamp", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="candle")
    land.first(w, "cat", "lamp", "chain", "board", "hat", "arm", "man", "beam", "corner", "pier", "arch", "column", "pillar", "half", "dome", "floor", "tower", "tree", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 860 + S * 560 + UP * 1010, UP * 760, 104, UP),
    "in": look(G(330, 120, 20), G(0, 260, 0), 108, UP),
    "up": look(G(30, 26, 20), G(-6, 560, -4), 112, F),
    "lamps": look(G(-190, 172, 90), G(120, 150, -40), 108, UP),
    "high": look(G(-150, 372, -110), G(120, 200, 90), 108, UP),
    "far": look(-F * 860 + S * 660 + UP * 760, UP * 660, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Youmissedthecorner", "cytoplasm": ("Spore", "layers"), "sky": "Whosnext"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Upupa", "Time", 4), ("AntLion", "Space", 4), ("Lycosa", "Charge", 4), ("Geococcyx", "Mass", 4), ("Warthog", "Space", 4))]
HIVES = []

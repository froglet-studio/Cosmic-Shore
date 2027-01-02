"""A street that has been rolled out as pastry, with the houses cut out of it
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pastrystreet"
SEED = 4887
NAME = "You Can Have the Bits Round the Edge"
DESCRIPTION = "The new street is being rolled out on a big floury table. They have cut the houses out with a cutter and stood them up to cool. The bits round the edge get squashed together and that is the park."
ORIGIN = {
    "maker": "flour, butter, and a bit of water",
    "today": "one street, with a church",
    "needs": "somebody with a rolling pin",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def rise(d):
    return R + 12


CUTS = [(-250 + 112 * i, 116 * (j - 1), (i + j) % 3) for i in range(5) for j in range(3)]


def inside(x, y, kind):
    """what the cutter took away"""
    if kind == 0:                                                 # a house
        return abs(y) < 38 and -40 < x < 14 or 0 <= x - 14 < 44 - abs(y)
    if kind == 1:                                                 # a tree
        return x > -14 and math.hypot(x - 16, y) < 32 or abs(y) < 9 and -44 < x <= -14
    return abs(y) < 26 and -40 < x < 6 or abs(y) < 11 and 0 < x < 50     # the church


def rest(w):
    q = 26
    for i in range(30):                                           # the dough, on the big floury table
        for j in range(19):
            x, y = q * (i - 14.5) - 26, q * (j - 9)
            edge = math.hypot(x / 395, y / 236) + 0.06 * math.sin(5 * math.atan2(y, x))
            if edge > 1:
                continue
            if any(inside(x - cx, y - cy, k) for cx, cy, k in CUTS):
                continue
            w.part = "dough"
            w.plate(P(x, y, 100 + (6 if edge > 0.92 else 0)), UP, F, (q * 0.97, 15, q * 0.97), C if (3 * i + 5 * j) % 11 else W.BLUE)
    for i in range(15):                                           # a table, with boards
        for j in range(9):
            x, y = 62 * (i - 7), 62 * (j - 4)
            if math.hypot(x / 470, y / 290) > 1.0:
                continue
            w.part = "table"
            w.plate(P(x, y, 74), UP, F, (60, 15, 61), B if j % 2 else (W.BLUE if (i + j) % 5 == 0 else B))
    for e in (-1, 1):                                             # and legs, that go a long way down
        for g in (-1, 1):
            for h in range(7):
                w.part = "table"
                p = P(350 * e, 180 * g, 50 - 45 * h)
                if np.linalg.norm(p) > R + 6:
                    w.plate(p, F * e, UP, (40, 40, 44), B)
    ax = W.unit(S + F * 0.12)                                     # somebody with a rolling pin
    c0 = P(300, 0, 172)
    for h in range(9):
        w.part = "pin"
        hoop(w, c0 + ax * 45 * (h - 4), ax, UP, 58, 9, 44, 15, (A, A, W.BLUE), tilt=0, off=h % 2)
    for e in (-1, 1):
        for h in range(3):
            w.part = "pin"
            hoop(w, c0 + ax * e * (222 + 34 * h), ax, UP, 20, 6, 33, 10, (B,), tilt=0, off=h % 2)
        k = c0 + ax * e * 256                                     # and that is who
        for m in range(4):
            w.part = "hand"
            w.plate(k + UP * 33 + ax * (m - 1.5) * 25 - F * 14, W.unit(UP - F * 0.5), F, (23, 19, 56), W.BLUE if m % 3 else C)
            w.plate(k + F * 36 + UP * 6 + ax * (m - 1.5) * 25, F, UP, (23, 19, 46), W.BLUE if m % 3 else C)
        v = W.unit(F * 0.8 + UP * 0.5 + S * 0.12 * e)
        for h in range(9):
            r = 38 + 5 * h
            w.part = "sleeve" if h > 2 else "hand"
            hoop(w, k + UP * 26 + v * (62 + 42 * h), v, UP, r + (13 if h > 2 else 0), round(math.tau * r / 38), 40, 14, ((A, W.BLUE) if h % 2 else (A,)) if h > 2 else (W.BLUE, W.BLUE, C), tilt=0, off=h % 2)
    for n, (cx, cy, kind) in enumerate(CUTS):                     # they stand the houses up as they go
        if n % 5 in (1, 3) or cx > 160:
            continue
        for i in range(4):
            for j in range(4):
                x, y = 24 * (i - 1.5) + 4, 24 * (j - 1.5)
                if inside(x, y, kind):
                    w.part = "biscuit"
                    w.plate(P(cx - 30, cy + y, 158 + x), F, UP, (23, 14, 23), (B, A)[n % 2] if (i + j) % 3 else W.BLUE)
        w.part = "icing"
        w.plate(P(cx - 40, cy, 152), F, UP, (13, 6, 21), C)
    d = at_(-1.18, 0, 0)[1]                                       # the cutter
    g = turned(d, UP)
    s = np.cross(d, g)
    out = [(-70, -84), (-70, 30), (0, 104), (70, 30), (70, -84)]
    for i in range(5):
        (y0, x0), (y1, x1) = out[i], out[(i + 1) % 5]
        l = math.hypot(y1 - y0, x1 - x0)
        t = (s * (y1 - y0) + g * (x1 - x0)) / l
        n = round(l / 38)
        for m in range(n):
            for h in range(2):
                w.part = "cutter"
                w.plate(d * (R + 34 + 40 * h) + s * (y0 + (y1 - y0) * (m + 0.5) / n) + g * (x0 + (x1 - x0) * (m + 0.5) / n), np.cross(d, t), t, (39, 8, l / n * 0.96), A if h else W.BLUE)
    for i in range(6):                                            # the bits round the edge, and that is the park
        for m in range(5):
            t = 1.42 + 0.44 * i + 0.09 * math.sin(m)
            c, d, f1, s1 = at_(t, 46 * (m - 2), 0)
            r = 38 + 14 * math.sin(3 * i + 2 * m)
            w.part = "scrap"
            hoop(w, d * (R + 26 + r * 0.3), d, f1, r, 7, 17, 12, ((C, W.BLUE), (C, C), (C, A))[m % 3], tilt=0.9 + 0.3 * math.sin(m), off=m % 2)
            if m % 2:
                orb(w, d * (R + 76), d, f1, 22, ((A,), (A, W.BLUE)), "bush", 3, 22)
                w.part = "bush"
                w.plate(d * (R + 44), f1, d, (9, 9, 28), B)
        c, d, f1, s1 = at_(1.42 + 0.44 * i + 0.2, 0, 0)
        w.part = "folk"
        person(w, d * (R + 12) + s1 * 60 * (-1) ** i, d, turned(d, f1), (B, A)[i % 2], C, ((0.4, 0.4), (2.5, 0.3))[i % 2], 1.3)
    for i in range(60):                                           # flour, on everything
        a = 2.4 * i
        r = 34 * math.sqrt(i + 2) + 190
        w.part = "flour"
        w.plate(P(r * math.cos(a) * 1.3, r * math.sin(a), 130 + 210 * abs(math.sin(1.9 * i))), UP, W.unit(F * math.cos(i) + S * math.sin(i)), (7, 5, 10), W.BLUE)
    d = at_(-1.95, 0, 0)[1]                                       # and a cat, that has been told
    g = turned(d, UP)
    s = np.cross(d, g)
    for h, (r, z) in enumerate(((66, 24), (72, 60), (62, 96), (46, 130))):
        w.part = "cat"
        hoop(w, d * (R + 10 + z), d, g, r, round(math.tau * r / 38), 36, 13, (B, B, W.BLUE), tilt=(-0.2, 0.1, 0.4, 0.5)[h], off=h % 2)
    orb(w, d * (R + 196) + g * 16, d, g, 46, ((B,), (B, W.BLUE)), "cat", 5, 27)
    for e in (-1, 1):
        w.part = "cat"
        w.plate(d * (R + 246) + g * 14 + s * 30 * e, g, W.unit(d + s * 0.4 * e), (25, 10, 35), B)
        w.part = "eyes"
        w.plate(d * (R + 204) + g * 66 + s * 18 * e, g, s, (8, 8, 19), C)
        w.plate(d * (R + 186) + g * 68 + s * 38 * e, g, W.unit(s * e + d * 0.15), (4, 4, 38), W.BLUE)
    tube(w, [d * (R + 24) - g * 66, d * (R + 24) - g * 120 + s * 70, d * (R + 60) - g * 110 + s * 150], 11, (B, W.BLUE), "cat", 18)

    def clear(d, x, z):
        return d @ UP > 0.44 or abs(d @ S) < 0.34

    def put(k, d, x, z):                                          # all of the last street, and they came out very well
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * (rise(d) + 2)
        if k % 3:
            hs(w, c, d, f, (B, A, W.BLUE)[k % 5 % 3], C, 1 + k % 3 // 2, 1.0, (A, B)[k % 5 % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 114, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((A if (h // 3) % 2 else C) if d @ UP < 0.55 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 3 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "pumpkin", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "icing", "biscuit", "dough", "hand", "pin", "sleeve", "cutter", "eyes", "cat", "scrap", "bush", "folk", "flour", "table", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(-640, 330, 470), P(0, 0, 120), 108, UP),
    "dough": look(P(-420, -60, 260), P(120, 20, 110), 112, UP),
    "pin": look(P(60, -170, 250), P(330, 40, 180), 110, UP),
    "above": look(P(-90, 0, 560), P(-30, 0, 100), 104, F),
    "park": look(at_(1.25, 150, 180)[0], at_(2.2, 0, 50)[0], 108, at_(1.7)[1]),
    "cat": look(at_(-1.48, 90, 210)[0], at_(-1.95, 0, 140)[0], 104, at_(-1.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lace", "cytoplasm": ("Kitchen", "clumps"), "sky": "Smoke"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corgi", "Time", 4), ("WeaverBird", "Charge", 4), ("Harvestman", "Space", 4), ("Musca", "Mass", 4), ("Gallus", "Space", 4))]
HIVES = []

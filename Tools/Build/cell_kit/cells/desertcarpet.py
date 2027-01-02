"""A desert being fitted like a carpet with a camel standing on it
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "desertcarpet"
SEED = 4925
NAME = "It Will Have to Go Round the Camel"
DESCRIPTION = "They have come to fit the desert. It is the right size and it goes nicely into the corners. But there is a camel standing there and it will not move. It will have to go round the camel."
ORIGIN = {
    "maker": "two people, with a van",
    "today": "a desert, the big size",
    "needs": "a camel, that was there first",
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


def sheet(w, xs, ys, z, col, part, tile, thick=11):
    """one cloth over whatever is underneath: z(x, y) is its height, col(i, j) its colour or None"""
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            h = col(i, j)
            if h is None:
                continue
            e = 12
            tx = F * 2 * e + UP * (z(x + e, y) - z(x - e, y))
            ty = S * 2 * e + UP * (z(x, y + e) - z(x, y - e))
            n = np.cross(tx, ty)
            n = W.unit(n if n @ UP > 0 else -n)
            t = W.unit(tx)
            w.part = part
            w.plate(P(x, y, z(x, y)), n, t, (tile * 0.95 * min(1.5, float(np.linalg.norm(ty)) / 24), thick, tile * 0.95 * min(1.5, float(np.linalg.norm(tx)) / 24)), h)


def rise(d):
    return R + 12


def camel(w, c, u, f, k, hue, look_=0.0):
    s = np.cross(u, f)
    w.part = "camel"
    for m in range(7):
        x = 24 * (m - 3)
        r = (26, 36, 42, 43, 42, 37, 27)[m]
        hoop(w, c + u * 130 * k + f * x * k, f, u, r * k, max(7, round(math.tau * r * k / 24)), 25 * k, 11 * k, (hue, hue, W.BLUE) if m == 3 else (hue,), tilt=(0.5, 0.2, 0, 0, 0, -0.2, -0.5)[m], off=m % 2)
    for e in (-1, 1):
        for h in range(3):
            r = (30, 23, 12)[h]
            hoop(w, c + u * (174 + 17 * h) * k + f * 34 * e * k, u, f, r * k, max(5, round(math.tau * r * k / 20)), 19 * k, 9 * k, (hue,), tilt=(0.2, 0.5, 1.0)[h], off=h % 2)
        for q in (-1, 1):
            p = c + f * 54 * e * k + s * 20 * q * k
            tube(w, [p + u * 112 * k, p + u * 60 * k + f * 5 * k, p + u * 12 * k], 9 * k, (hue,), "camel", 16 * k)
            w.part = "camel"
            w.plate(p + u * 7 * k + f * 6 * k, u, f, (26 * k, 11 * k, 32 * k), W.BLUE)
    g = W.unit(f + s * look_)
    a = c + u * 142 * k + f * 74 * k
    q = [a, a + f * 38 * k - u * 12 * k, a + f * 62 * k + u * 34 * k, a + f * 66 * k + u * 92 * k]
    tube(w, q, 14 * k, (hue, hue), "camel", 20 * k)
    hd = q[-1] + u * 14 * k + g * 12 * k
    for m in range(4):
        r = (17, 19, 15, 13)[m]
        hoop(w, hd + g * (18 * m - 10) * k - u * 3 * m * k, g, u, r * k, 6, 18 * k, 8 * k, (hue, W.BLUE) if m == 3 else (hue,), tilt=(0.4, 0, 0, -0.3)[m], off=m % 2)
    x = np.cross(u, g)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + x * 21 * e * k + u * 8 * k + g * 4 * k, x, g, (7 * k, 6 * k, 18 * k), B)
        w.plate(hd + x * 14 * e * k + u * 24 * k - g * 8 * k, x, u, (8 * k, 6 * k, 18 * k), hue)
    w.part = "camel"
    for m in range(3):
        w.plate(c + u * (128 - 22 * m) * k - f * (86 + 3 * m) * k, f, u, (7 * k, 6 * k, 21 * k), W.BLUE)


def rest(w):
    hole = lambda x, y: ((x - 30) / 118) ** 2 + (y / 74) ** 2 < 1
    def z(x, y):                                                  # it goes nicely into the corners
        g = 26 + 17 * math.sin(x / 34 + 0.9 * math.sin(y / 88)) + 7 * math.sin(y / 60)
        return max(low(min(420, abs(x)), min(420, abs(y))), -260) * 0.45 + g + 34
    xs = [42 * i - 330 for i in range(15)]
    ys = [42 * (j - 8) for j in range(17)]
    def col(i, j):
        x, y = xs[i], ys[j]
        if hole(x, y):
            return None                                           # they have cut round it, for now
        if j in (0, 16) or i == 0:
            return B
        if (i * 5 + j * 3) % 23 == 0:
            return W.BLUE
        return C
    sheet(w, xs, ys, z, col, "carpet", 42, 13)
    for j in range(17):                                           # this end has not been let go yet
        y = 42 * (j - 8)
        z0 = z(300, y) + 92
        for m in range(26):
            a = 0.42 * m
            r = 98 - 2.9 * m
            if m > 13 and j not in (0, 1, 15, 16):
                continue
            o = -UP * math.cos(a) + F * math.sin(a)
            w.part = "roll"
            w.plate(P(306, y, z0) + o * r, o, W.unit(F * math.cos(a) + UP * math.sin(a)), (40, 9, 0.42 * r * 0.95), C if j % 16 else B)
    for i in range(22):                                           # a wall, so there is something to fit it to
        x, y = (-372, 42 * (i - 8)) if i < 17 else (-372 + 42 * (i - 17), 358)
        n = -S if i >= 17 else F
        t = F if i >= 17 else S
        zb = z(-330, y) if i < 17 else z(x, 336)
        for h in range(5):
            if h in (2, 3) and i in (5, 6, 10, 11, 19, 20):
                continue
            w.part = "wall"
            w.plate(P(x, y, zb + 66 + 44 * h), n, t, (43, 14, 40), A if (i + h) % 5 else W.BLUE)
        w.part = "skirting"
        w.plate(P(x, y, zb + 24) + n * 8, n, t, (34, 20, 41), W.BLUE if i % 3 else B)
    camel(w, P(30, 0, z(30, 0) - 30), UP, W.unit(F + S * 0.25), 1.22, B, -0.7)   # it is not going to move
    for m in range(19):                                           # they have chalked round its feet
        a = math.tau * m / 19
        x, y = 30 + 126 * math.cos(a), 82 * math.sin(a)
        w.part = "chalk"
        w.plate(P(x, y, z(x, y) + 13), UP, F * -126 * math.sin(a) + S * 82 * math.cos(a), (8, 9, 22), W.BLUE)
    for i, (x, y, a) in enumerate(((30, 172, -1), (-150, -190, 1))):   # one to measure and one to breathe in
        w.part = "folk"
        person(w, P(x, y, z(x, y) + 8), UP, S * a, (A, A)[i], C, (1.2, 1.0) if i else (0.5, 0.5), 1.9)
    for m in range(9):                                            # the tape
        p0, p1 = P(30, 134, z(30, 134) + 96), P(-130, -150, z(-130, -150) + 110)
        t = (m + 0.5) / 9
        w.part = "tape"
        w.plate(p0 * (1 - t) + p1 * t - UP * 40 * math.sin(math.pi * t), UP, p1 - p0, (13, 7, 35), W.BLUE if m % 3 else A)
    for i in range(5):                                            # the bits that they cut off, there is an oasis on that one
        a = -1.0 - 0.36 * i
        d = W.unit(UP * 0.72 + (F * math.cos(a) + S * math.sin(a)) * 0.9)
        f = turned(d, UP + F * math.sin(3 * i))
        s = np.cross(d, f)
        for m in range(7):
            q = 32 * (m - 3)
            for e in range(1 + (m + i) % 2 + 1):
                w.part = "offcut"
                w.plate(d * (R + 28 + 9 * math.sin(1.6 * m)) + f * q + s * (34 * e - 30), W.unit(d + f * 0.3 * math.cos(1.6 * m)), f, (33, 10, 31), C if (m + e) % 5 else W.BLUE)
        if i % 2 == 0:
            for q in range(3):
                b0 = d * (R + 36) + f * (40 * q - 40) + s * 26
                for m in range(3):
                    w.part = "palm"
                    w.plate(b0 + d * (14 + 25 * m) + f * 4 * m, f, d, (9, 9, 25), B)
                for m in range(6):
                    o = f * math.cos(math.tau * m / 6 + q) + s * math.sin(math.tau * m / 6 + q)
                    w.part = "palm"
                    w.plate(b0 + d * 84 + f * 12 + o * 24, W.unit(d + o * 0.5), W.unit(o - d * 0.45), (13, 7, 38), A)
    vd = W.unit(UP * 0.28 + F * 0.25 - S * 1.0)                   # the van, it went in there somehow
    f = turned(vd, F)
    s = np.cross(vd, f)
    for m in range(6):
        for h in range(4):
            for e in (-1, 1):
                if h > 1 and m == 5:
                    continue
                w.part = "van"
                w.plate(vd * (R + 62 + 42 * h) + f * 44 * (m - 2.5) + s * 66 * e, s, f, (40, 12, 42), A if h != 2 else (B if m % 2 else W.BLUE))
        if m < 5:
            for j in range(3):
                w.part = "van"
                w.plate(vd * (R + 214) + f * 44 * (m - 2.5) + s * 42 * (j - 1), vd, f, (40, 12, 42), A)
    for h in range(4):
        for j in range(3):
            w.part = "van"
            w.plate(vd * (R + 62 + 42 * h) + f * (134 if h < 2 else 92) + s * 42 * (j - 1), f, vd, (40, 12, 40), (A, A, W.BLUE, A)[h])
    for x in (-84, 84):
        for e in (-1, 1):
            w.part = "van"
            hoop(w, vd * (R + 44) + f * x + s * 74 * e, s, vd, 27, 8, 17, 14, (B, W.BLUE), tilt=0)
    for i in range(3):                                            # they have got two seas and a moor to do after this
        c = vd * (R + 250) + s * 44 * (i - 1)
        for m in range(8):
            w.part = "roll"
            hoop(w, c + f * 44 * (m - 3.5), f, vd, 21, 6, 41, 9, ((A,), (B,), (A, W.BLUE))[i], tilt=0, off=m % 2)
    for i in range(7):                                            # and the rest of the caravan, waiting on the underlay
        a = 1.9 + 0.36 * i
        d = W.unit(UP * (0.16 - 0.06 * i) + (F * math.cos(a) + S * math.sin(a)))
        camel(w, d * (R + 22), d, turned(d, np.cross(d, UP) + UP * 0.15), 0.72, (B, A, B)[i % 3], 0.4 * (-1) ** i)

    def clear(d1, x, z):
        a = math.atan2(float(d1 @ S), float(d1 @ F))
        return d1 @ UP > 0.36 or d1 @ vd > 0.86 or abs(d1 @ UP) < 0.38 and (a > 1.6 or a < -2.0)

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, C)[k // 3 % 3], (A, C, A)[k // 3 % 3], 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if d1 @ UP < -0.30 else B if (h // 2) % 2 else A) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "camel", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "face", "camel", "tape", "chalk", "folk", "palm", "offcut", "roll", "carpet", "skirting", "wall", "van", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(560, -680, 420), P(0, 0, 60), 106, UP),
    "camel": look(P(300, -190, 330), P(30, 0, 200), 104, UP),
    "corner": look(P(250, -300, 330), P(-300, 280, 110), 108, UP),
    "roll": look(P(60, -330, 230), P(330, 20, 130), 108, UP),
    "van": look(P(330, -640, 130), P(100, -480, -150), 106, UP),
    "queue": look(W.unit(F * -0.45 + S * 0.9 + UP * 0.2) * 700, W.unit(F * -0.95 + S * 0.35) * 540, 108, W.unit(F * -0.7 + S * 0.7 + UP * 0.1)),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Workbench", "even"), "sky": "Onlyresting"}
FLORA = [
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Boojum", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bactrianus", "Space", 2), ("Heloderma", "Mass", 4), ("Watusi", "Charge", 2), ("Myrmeleon", "Time", 4), ("Myrmecocystus", "Time", 4))]
HIVES = []

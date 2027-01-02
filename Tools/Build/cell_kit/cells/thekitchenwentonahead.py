"""A city made of tents, with the king's palace in the middle of it, that gets taken down every morning and put up every night a bit further along.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thekitchenwentonahead"
SEED = 4475
NAME = "Whichever Way It Is Facing, That Is the Front"
DESCRIPTION = "There are two of everything. While the king is asleep in this one the other one has gone on ahead, on fifty elephants, so that when he gets there it will all be up already and the soup will be hot. It has got streets. It has got a bath house and a market and a wall round it made of red cloth, and two hundred thousand people live here, and tomorrow there will be some flat grass. Nobody is ever lost, because it is always the same city, and the barber is always next to the well. It is only the country that keeps on moving."
ORIGIN = {
    "maker": "two hundred thousand people and one barber",
    "today": "fifty elephants, rope and a very great deal of red cloth",
    "needs": "some flat grass, every day",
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


def rise(d):
    return R + 9 + 3 * math.sin(9 * (d @ F)) * math.sin(7 * (d @ S))


T2 = 1.42                                                         # tomorrow


def spotr(t, z, h=0.0):
    q = z / (R + 12)
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    f = W.unit(f - d * (f @ d))
    return d * (rise(d) + 3 + h), d, f, np.cross(d, f)


def marquee(w, c, d, f, r, high, floors, a, b, n=12, done=1.0):
    """a pole, a skirt, and a lot of cloth coming down from the one to the other"""
    s = np.cross(d, f)
    w.part = "mast"
    for m in range(4):
        w.plate(c + d * high * (m + 0.5) / 4, f, d, (10, 10, high / 4 * 0.95), W.BLUE)
    w.part = "pennant"
    w.plate(c + d * (high + 24), f, d, (5, 5, 42), W.BLUE)
    for m in range(3):
        w.plate(c + d * (high + 36) + s * (14 + 19 * m), f, s, (22 - 6 * m, 4, 18), b)
    N = int(n * done)
    w.part = "cloth"
    y0 = 44 + 34 * floors
    for j in range(N):
        q = 2 * math.pi * (j + 0.5) / n
        v = f * math.cos(q) + s * math.sin(q)
        t = np.cross(d, v)
        for m in range(5):
            g0, g1 = m / 5, (m + 1) / 5
            r0, r1 = r * g0 + 7, r * g1 + 7
            h0, h1 = y0 + (high - y0) * (1 - g0) ** 1.9, y0 + (high - y0) * (1 - g1) ** 1.9
            p, e = c + v * r0 + d * h0, c + v * r1 + d * h1
            u = W.unit(e - p)
            wide = 2 * math.pi * (r0 * 0.6 + r1 * 0.4) / n * 0.86
            w.plate((p + e) / 2, W.unit(np.cross(t, u)), u, (max(5, wide), 6, float(np.linalg.norm(e - p)) * 0.94), a if j % 2 else b)
        w.part = "valance"
        w.plate(c + v * (r + 9) + d * (y0 - 9), v, t, (17, 5, 2 * math.pi * r / n * 0.9), b if j % 2 else a)
        w.part = "side"
        if j % (n // 4) != 0:
            for h in range(1 + floors):
                w.plate(c + v * (r - 3) + d * (17 + 34 * h), v, t, (31, 6, 2 * math.pi * r / n * 0.9), a if (j + h) % 2 else W.BLUE)
        w.part = "guy"
        e = c + v * (r + 58) + d * 2
        p = c + v * (r + 9) + d * (y0 + 2)
        stick(w, p, e, 4, 4, W.BLUE)
        w.part = "cloth"


def small(w, c, d, f, hue, k=1.0):
    s = np.cross(d, f)
    w.part = "tent"
    for g in (-1, 1):
        w.plate(c + (d * 31 + s * 19 * g) * k, W.unit(s * g + d * 0.62), f, (66 * k, 6, 58 * k), hue)
    w.part = "flap"
    w.plate(c + (d * 22 - f * 27) * k, f, d, (30 * k, 5, 40 * k), W.BLUE)


def palace(w):
    c, d, f, s = spotr(0.0, 0.0)
    marquee(w, c, d, f, 98, 262, 2, C, B, 16)
    for g in (-1, 1):
        for e in (-1, 1):
            c, d, f, s = spotr(0.42 * g, 175 * e)
            marquee(w, c, d, f, 46, 132, 0, B if g > 0 else C, W.BLUE, 10)
    w.part = "screen"                                             # the wall is made of cloth as well
    for m in range(44):
        q = 2 * math.pi * (m + 0.5) / 44
        if min(abs(math.sin(q)), abs(math.cos(q))) < 0.13:
            continue
        x = 0.66 * math.cos(q) / max(abs(math.cos(q)), abs(math.sin(q))) ** 0.7
        z = 320 * math.sin(q) / max(abs(math.cos(q)), abs(math.sin(q))) ** 0.7
        c, d, f, s = spotr(x, z)
        v = turned(d, UP)
        t = np.cross(d, v)
        w.plate(c + d * 32, v, d, (46, 6, 60), C if m % 3 else B)
        w.plate(c + d * 68, v, t, (7, 9, 48), W.BLUE)
    for m in range(4):                                            # and has got gates
        x, z = ((0.70, 0), (-0.70, 0), (0, 340), (0, -340))[m]
        c, d, f, s = spotr(x, z)
        v = turned(d, UP)
        t = np.cross(d, v)
        w.part = "gate"
        for g in (-1, 1):
            for h in range(3):
                w.plate(c + t * 40 * g + d * (22 + 40 * h), v, d, (20, 20, 38), A if h % 2 else C)
        for h in range(3):
            w.plate(c + d * (132 + 15 * h), d, t, (24 - 5 * h, 12, 118 - 32 * h), C if h % 2 else A)


def tomorrow(w):
    """the other one. they have only got half of the roof on"""
    c, d, f, s = spotr(T2, 0.0)
    marquee(w, c, d, f, 98, 250, 2, A, W.BLUE, 16, 0.56)
    for k in range(20):
        q = 2.4 * k
        r = 128 + 12 * (k % 4)
        p, dd, ff, ss = spotr(T2 + r * math.cos(q) / (R + 12), r * math.sin(q))
        v = turned(dd, d)
        u = W.unit(dd - v * 0.35)
        person(w, p, u, W.unit(v - u * (v @ u)), (C, B, W.BLUE)[k % 3], A, (1.8, 2.0), 0.8)
        if k % 3 == 0:
            w.part = "line"
            a, b = p + dd * 60 + v * 20, c + d * (110 + 40 * (k % 2)) + W.unit(p - c) * 30
            stick(w, a, b, 5, 5, C)
    w.part = "pot"                                                # and the soup is on
    for k in range(5):
        p, dd, ff, ss = spotr(T2 + 0.44, -96 + 48 * k)
        hoop(w, p + dd * 21, dd, ff, 17, 8, 24, 6, (C,), tilt=-0.15)
        w.plate(p + dd * 30, dd, ff, (22, 4, 22), W.BLUE)
        for m in range(3):
            w.plate(p + dd * (50 + 20 * m) + ff * 6 * math.sin(m + k), W.unit(dd + ff * 0.5), ss, (13 + 4 * m, 4, 16), W.BLUE)


def elephants(w):
    for k in range(9):
        t = 0.80 + 0.052 * k if k < 4 else 1.86 + 0.24 * (k - 4)
        t, z = (0.84 + 0.10 * k, -62 + 124 * (k % 2)) if k < 4 else (0.90 + 0.12 * (k - 4), (218 + 40 * (k % 2)) * (-1) ** k)
        c, d, f, s = spotr(t, z)
        hue = B if k % 2 else W.BLUE
        w.part = "elephant"
        for m in range(4):
            hoop(w, c + d * 78 + f * (-44 + 27 * m), f, d, (26, 35, 36, 29)[m], 9, 26, 7, (hue,))
        for x in (-38, 30):
            for e in (-1, 1):
                for h in range(2):
                    w.plate(c + f * x + s * 17 * e + d * (13 + 25 * h), f, d, (18, 18, 24), hue)
        o = c + d * 98 + f * 66
        w.plate(o, W.unit(d + f * 0.2), f, (40, 42, 38), hue)
        for e in (-1, 1):
            for m in range(3):
                w.plate(o + s * (31 + 13 * m) * e - f * 6 * m + d * (4 - 6 * m), W.unit(f + s * e * 0.4), d, (13, 5, 48 - 8 * m), hue)
        w.part = "trunk"
        p, a = o + f * 24 - d * 6, -0.8
        for m in range(6):
            v = f * math.cos(a) + d * math.sin(a)
            w.plate(p + v * 9, np.cross(s, v), v, (15 - 1.3 * m, 15 - 1.3 * m, 17), hue)
            p = p + v * 17
            a += 0.18
        w.part = "roll"                                           # somebody's dining room
        for m in range(3):
            hoop(w, c + d * (128 + 26 * (m == 2)) + s * 17 * (0 if m == 2 else 2 * m - 1), f, d, 14, 7, 104, 6, ((C, A, B)[(m + k) % 3], C))


def streets(w):
    """it is always the same city"""
    n = 0
    for i in range(26):
        for j in range(-5, 6):
            t = -2.0 + 0.155 * i
            z = 92 * j
            if abs(z) > 470:
                continue
            c, d, f, s = spotr(t, z)
            if (abs(t) < 0.80 and abs(z) < 400) or (abs(t - T2) < 0.52 and abs(z) < 230) or (j == 0) or (0.76 < t < 1.6 and abs(z) < 320):
                continue
            n += 1
            small(w, c, d, f if j > 0 else -f, (B, A, C, A, B)[(abs(j) + (2 if t > 0.8 else 0)) % 5], 0.95)
            if n % 4 == 0:
                person(w, c + s * 45, d, f, (C, W.BLUE)[n % 2], B, (0.5, 0.5), 0.76)


def grass(w):
    def paint(d, i, h):
        if abs(d @ S) < 0.075:
            return ("road", W.BLUE if (i + h) % 3 else C, False, 0)
        if abs(math.asin(max(-1.0, min(1.0, d @ S))) * (R + 12)) < 324 and d @ UP > 0.72:
            return ("yard", W.BLUE if (i + h) % 2 else B, False, 0)
        return ("land", (A if d @ F > 0.45 else C if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0 and abs(d @ S) > 0.62, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * q) > -0.3 else (C, 0))


def build(w):
    elephants(w)
    palace(w)
    tomorrow(w)
    streets(w)
    grass(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    elephants(w)
    palace(w)
    tomorrow(w)
    streets(w)
    grass(w)
    core(w)
    air.fill(w, "tent", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="crown")
    land.first(w, "pennant", "line", "pot", "hat", "arm", "man", "trunk", "roll", "elephant", "mast", "guy", "valance", "side", "cloth", "gate", "screen", "flap", "tent", "road", "yard", "land", "core", "core")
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
    "whole": look(-S * 760 + F * 420 + UP * 980, UP * 240, 104, UP),
    "palace": look(spotr(0.62, 60, 130)[0], UP * (R + 120), 104, UP),
    "in": look(UP * (R + 60) + F * 60 + S * 20, UP * (R + 190) - F * 30, 112, F),
    "road": look(spotr(0.60, 0, 250)[0], spotr(1.3, 0, 60)[0], 104, spotr(1.0, 0)[1]),
    "next": look(spotr(1.98, 90, 170)[0], spotr(1.42, 0, 110)[0], 104, spotr(1.6, 0)[1]),
    "far": look(F * 1000 + S * 360 + UP * 420, F * 120 + UP * 120, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bazaar", "cytoplasm": ("Threewishes", "layers"), "sky": "Errantry"}
FLORA = [
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ailurus", "Time", 4), ("Podiceps", "Space", 4), ("Anhinga", "Charge", 4), ("Squirrel", "Mass", 3), ("Mudskipper", "Time", 4))]
HIVES = []

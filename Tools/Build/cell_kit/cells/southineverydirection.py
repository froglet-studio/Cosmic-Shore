"""A black submarine as long as two football pitches, coming up through the ice at the top of the world, and three polar bears watching it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "southineverydirection"
SEED = 4404
NAME = "South, in Every Direction"
DESCRIPTION = "They came up slowly, and pushed. First it was only a bump. Then it cracked, all the way across, and the big fin came out with blocks on it as thick as a room. Somebody has climbed out of the top with a football. There is nowhere to go, because every way you walk is south. The bears have walked round it twice. One of them is standing up and has got her chin on the rudder."
ORIGIN = {
    "maker": "somebody who wanted to see if you could",
    "today": "one very long submarine, and a push",
    "needs": "the thin bit",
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


def crack(x, z):
    """how far it is from the hole, along the ground"""
    e = 82 + 13 * math.sin(x / 31) + 9 * math.sin(x / 13 + z)
    return abs(z) - e * max(0.0, 1 - (abs(x) / 400) ** 3)


def rise(d):
    x, z = flat(d)
    if d @ UP < 0.2:
        return R + 26 + 8 * math.sin(4 * x / 100) * math.sin(z / 61)
    k = crack(x, z)
    if abs(x) < 400 and k < 0:
        return R + 2
    return R + 30 + 26 * math.exp(-max(0.0, k) / 46) * (0.6 + 0.4 * math.sin(x / 23 + z / 17)) + 9 * math.sin(x / 71) * math.sin(z / 53)


def boat(w):
    # the front has got its nose up
    v = W.unit(F + UP * 0.12)
    u = W.unit(UP - v * (UP @ v))
    c = UP * (R + 38)
    P = lambda a, y, b=0.0: c + v * a + u * y + S * b
    w.part = "hull"
    n = 20
    for i in range(n):
        a = -330 + 660 * (i + 0.5) / n
        r = 66 * math.sqrt(max(0.05, 1 - (abs(a) / 345) ** (3.4 if a > 0 else 2.2)))
        slope = 0.0 if abs(a) < 180 else 0.55 * ((abs(a) - 180) / 150) * (1 if a > 0 else -1)
        for m in range(15):
            q = math.tau * (m + 0.5 * (i % 2)) / 15
            o = S * math.cos(q) + u * math.sin(q)
            p = P(a, 0) + o * r
            if np.linalg.norm(p) < R - 14:                        # nobody can see that bit
                continue
            w.plate(p, W.unit(o + v * slope), np.cross(v, o), (31.5, 9, math.tau * r / 15 * 0.95), B if (i + m) % 6 else W.BLUE)
    w.part = "fin"                                                # with blocks on it as thick as a room
    for h in range(5):
        for g in (-1, 1):
            w.plate(P(76, 78 + 27 * h, 14 * g), S * g, v, (26, 6, 92 - 4 * h), B if h != 3 else C)
        for e in (-1, 1):
            w.plate(P(76 + (47 - 2 * h) * e, 78 + 27 * h), v, S, (26, 6, 28), B)
    w.plate(P(76, 206), u, v, (30, 6, 78), B)
    for g in (-1, 1):
        for m in range(3):
            w.plate(P(80, 150, 36 + 30 * m) if g > 0 else P(80, 150, -36 - 30 * m), u, S, (44 - 5 * m, 7, 28), B if m < 2 else C)
    w.part = "mast"
    for m, (a, tall) in enumerate(((96, 74), (72, 52), (54, 96))):
        stick(w, P(a, 208), P(a, 208 + tall), 7, 7, W.BLUE)
        w.plate(P(a + 5, 212 + tall), v, u, (12, 14, 16), A if m == 1 else C)
    w.part = "rudder"
    for h in range(3):
        w.plate(P(-292 - 5 * h, 62 + 27 * h), S, v, (26, 9, 56 - 6 * h), B if h < 2 else C)
    w.part = "number"
    for g in (-1, 1):
        for y, a, long, up in ((158, 88, 22, False), (146, 98, 20, True), (146, 78, 20, True), (134, 88, 22, False), (146, 60, 40, True)):
            w.plate(P(a - 16, y, 19 * g), S * g, u if up else v, (5, 4, long), C)
    w.part = "deck"
    for i in range(9):
        a = -200 + 38 * i
        if 20 < a < 132:
            continue
        w.plate(P(a, 71), u, v, (26, 5, 34), W.BLUE if i % 2 else C)
    w.part = "hatch"
    hoop(w, P(-86, 84), u, v, 17, 8, 14, 5, (C,))
    person(w, P(-86, 62), u, -v, C, A, (2.7, 2.7), 0.8)
    for a in (-24, -152):
        person(w, P(a, 74), u, S, C, A, (0.4, 2.0), 0.72)
    person(w, P(82, 208), u, v, C, A, (1.8, 1.8), 0.6)
    w.part = "block"                                              # it came up through this
    for k in range(9):
        a, y, b = 40 + 9 * k, 219 + 5 * (k % 3), 17 * math.sin(2.2 * k)
        w.plate(P(a, y, b), W.unit(u + v * math.sin(k) * 0.5 + S * math.cos(2 * k) * 0.4), W.unit(v + S * math.sin(3 * k)), (25, 13, 29), W.BLUE if k % 3 else A)
    for k in range(24):
        a = -250 + 21 * k
        if 20 < a < 140 or abs(a + 86) < 40:
            continue
        b = 38 * math.sin(2.7 * k)
        y = math.sqrt(max(0, 66 ** 2 - b * b)) + 15
        w.plate(P(a, y, b), W.unit(u + S * b / 66 + v * 0.3 * math.sin(k)), W.unit(v + S * math.sin(3 * k)), (31, 14, 26), A if k % 3 else W.BLUE)


def slabs(w):
    w.part = "slab"
    for k in range(64):                                           # it cracked, all the way across
        g = 1 if k % 2 else -1
        x = -385 + 12.2 * k
        z = g * (92 + 15 * math.sin(2.3 * k) + 9 * math.sin(k))
        d, f, s = axes(x, z)
        e = W.unit(d + s * g * (0.7 + 0.5 * math.sin(1.9 * k)) + f * 0.4 * math.cos(2.4 * k))
        w.plate(d * (R + 56 + 13 * math.sin(3.1 * k)), e, W.unit(f + s * 0.5 * math.sin(k)), (56 + 17 * math.sin(k), 15, 47 + 14 * math.cos(3 * k)), (A, W.BLUE, A)[k % 3])


def bear(w, x, z, f, k, K, up=False):
    d, f0, s0 = axes(x, z)
    f = W.unit(f - d * (f @ d))
    c = d * (rise(d) + 6)
    s = np.cross(d, f)
    if up:                                                        # she has got her chin on it
        b, h = d, f
    else:
        b, h = f, d
    P = lambda a, y, z_=0.0: c + (b * a + h * y + s * z_) * K
    base = 62 if up else 0
    w.part = "bear"
    for m, (a, y, r) in enumerate(((-34, 44, 21), (-14, 49, 26), (8, 48, 25), (29, 47, 21))):
        hoop(w, P(a + base, y if not up else 0), b, h, r * K, 10, 21 * K, 8 * K, (W.BLUE, W.BLUE, C) if m == 1 else (W.BLUE,), off=0.5 * (m % 2), tilt=(-0.4, -0.1, 0.1, 0.3)[m])
    for a in (-28, 27):
        for g in (-1, 1):
            if up and a > 0:
                w.plate(P(a + base + 5, 30, 14 * g), s, h, (12 * K, 13 * K, 42 * K), W.BLUE)
            elif up:
                w.plate(P(18, 5, 13 * g), s, b, (15 * K, 15 * K, 36 * K), W.BLUE)
            else:
                w.plate(P(a + 6 * g * (1 if a > 0 else -1), 15, 13 * g), f, d, (13 * K, 14 * K, 30 * K), W.BLUE)
    w.part = "head"
    o = P(base + 58, 58 if not up else 12)
    w.plate(o, f, d, (26 * K, 27 * K, 22 * K), W.BLUE)
    w.plate(o + (f * 22 - d * 3) * K, d, f, (14 * K, 13 * K, 21 * K), W.BLUE)
    w.plate(o + (f * 35 - d * 1) * K, f, s, (8 * K, 5 * K, 9 * K), B)
    for g in (-1, 1):
        w.plate(o + (s * 10 * g + d * 14 - f * 3) * K, f, d, (8 * K, 6 * K, 8 * K), W.BLUE)
        w.plate(o + (s * 7 * g + d * 5 + f * 14) * K, f, d, (4 * K, 4 * K, 5 * K), B)


def bears(w):
    bear(w, -344, 0, F, 0, 1.25, True)
    bear(w, 118, 232, -S - F * 0.3, 1, 1.25)
    bear(w, -96, -238, S + F * 0.3, 2, 1.0)
    w.part = "print"                                              # they have walked round it twice
    for k in range(96):
        q = math.tau * 2 * k / 96
        r = 1 + 0.10 * math.sin(k) + 0.12 * (k > 48)
        d, f, s = axes(440 * r * math.cos(q), 236 * r * math.sin(q))
        if abs(k % 48 - 5) < 2 or abs(k % 48 - 30) < 2:
            continue
        w.plate(d * (rise(d) + 9), d, W.unit(f * -math.sin(q) + s * math.cos(q)), (13, 4, 17), B)


def people(w):
    # there is just time for a match
    w.part = "pitch"
    for k in range(14):
        a = -84 + 168 * (k % 7) / 6
        for z in ((286,) if k < 7 else (402,)):
            d, f, s = axes(-60 + a, z)
            w.plate(d * (rise(d) + 9), d, f, (6, 4, 25), C)
    for g in (-1, 1):
        d, f, s = axes(-60 + 96 * g, 344)
        c = d * (rise(d) + 4)
        for e in (-1, 1):
            stick(w, c + s * 31 * e, c + s * 31 * e + d * 62, 6, 6, C)
        w.plate(c + d * 66, f, s, (6, 6, 70), C)
    for k in range(11):
        d, f, s = axes(-60 + 70 * math.sin(2.2 * k), 344 + 42 * math.cos(3.1 * k))
        person(w, d * (rise(d) + 5), d, f * math.cos(k) + s * math.sin(k), C if k % 2 else B, A, ((0.4, 2.0), (1.6, 1.6), (2.7, 2.7))[k % 3], 0.6)
    d, f, s = axes(-52, 340)
    w.part = "football"
    hoop(w, d * (rise(d) + 62), d, f, 6, 6, 9, 5, (C, W.BLUE))


def pack(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, UP * math.sin(k) + F)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        w.part = "ridge"
        for m in range(4):
            e = W.unit(d * 0.8 + s * math.sin(2 * m + k) + f * 0.3 * math.cos(k))
            w.plate(c + f * 34 * (m - 1.5) + d * (14 + 9 * (m % 2)), W.unit(np.cross(e, f)), e, (33, 12, 50 + 13 * (k % 3)), (A, W.BLUE, A, C)[(m + k) % 4] if d @ F > 0 else (B, W.BLUE)[(m + k) % 2])
    spread(w, 150, clear, put)


def ice(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > 0.2 and abs(x) < 400 and crack(x, z) < 0:
            return ("land", B, False, 0)
        if d @ UP > 0.45:
            return ("land", A if (i + h) % 3 else W.BLUE, (i + h) % 5 == 0 and d @ UP < 0.7, 0)
        if d @ F > 0:
            return ("land", C, (i + h) % 2 == 0, 0)               # it does not go down, it only goes round
        return ("land", (B if d @ S > -0.35 else A), (i + h) % 2 == 0, 0)
    ground(w, rise, 62, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    bears(w)
    boat(w)
    slabs(w)
    people(w)
    pack(w)
    ice(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bears(w)
    boat(w)
    slabs(w)
    people(w)
    pack(w)
    ice(w)
    core(w)
    air.fill(w, "flake", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "head", "bear", "hat", "arm", "man", "number", "mast", "fin", "rudder", "hatch", "deck", "football", "hull", "block", "slab", "print", "pitch", "ridge", "land", "core", "core")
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
    "whole": look(F * 420 + S * 960 + UP * 960, UP * 520, 104, UP),
    "side": look(at(230, 250, 230), at(20, 0, 110), 104, UP),
    "nose": look(at(500, -150, 190), at(120, 0, 110), 104, UP),
    "bear": look(at(-400, 130, 170), at(-300, 0, 90), 104, UP),
    "over": look(UP * (R + 420) - F * 330 - S * 90, UP * (R + 80) + F * 40, 104, UP),
    "far": look(-F * 760 - S * 760 + UP * 760, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Breach", "cytoplasm": ("Hauledout", "streams"), "sky": "Aurora"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Siskin", "Charge", 4), ("Stag", "Time", 2), ("Ram", "Mass", 3), ("Moose", "Mass", 2), ("Bison", "Space", 2))]
HIVES = []

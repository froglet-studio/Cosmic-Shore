"""A road made for one ship, going over a hill between two seas, with the ship on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "acrossinabout"
SEED = 4423
NAME = "It Is Four Miles, or Seven Hundred"
DESCRIPTION = "You can sail the whole way round, which is seven hundred miles and has rocks in it. Or you can take the ship out of the water and pull it over the hill. There is a road with two grooves, and a cart with sixteen wheels, and a hundred and eighty men who are paid at the other end. The captain is still at the steering oar. He has not touched it, but he feels that somebody ought to."
ORIGIN = {
    "maker": "a king with two seas and one ship",
    "today": "a hill, some paving and a hundred and eighty men",
    "needs": "somebody shouting heave",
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


ROAD = 74.0


def along(t, z=0.0, h=0.0):
    """t is how far over the hill, from the top of it"""
    u = UP * math.cos(t) + F * math.sin(t)
    return u * (top(t) + h) + S * z, u, F * math.cos(t) - UP * math.sin(t)


def top(t):
    return R + 26 + 62 * math.exp(-(t / 0.75) ** 2)


def rise(d):
    t = math.atan2(d @ F, d @ UP)
    a = abs(d @ S) * R
    if sea(d):
        return R - 2 + 6 * math.sin(11 * (d @ S) + 5 * t)
    near = 1 - smooth(ROAD + 6, 190, a)
    return R + 10 + (top(t) - R - 18) * near + (1 - near) * (46 * max(0.0, d @ UP) + 40 * max(0, math.sin(5 * (d @ S) + 2.2 * math.sin(3 * t))) * max(0.0, min(1.0, 1.5 * (d @ UP))))


def sea(d):
    t = abs(math.atan2(d @ F, d @ UP) + 0.10 * math.sin(6 * (d @ S)))
    return 1.28 < t < 2.35


def road(w):
    w.part = "paving"
    n = 34
    for k in range(n):
        t = -1.24 + 2.48 * (k + 0.5) / n
        for j, wide in ((-1.5, 0), (-0.5, 0), (0.5, 0), (1.5, 0)):
            c, u, f = along(t, 37 * j)
            w.plate(c, u, f, (35, 11, 2.48 * (top(t)) / n * 0.95), C if (k + int(j + 2)) % 5 else W.BLUE)
    w.part = "groove"                                             # the wheels go in these
    for k in range(n * 2):
        t = -1.24 + 2.48 * (k + 0.5) / (n * 2)
        for g in (-1, 1):
            c, u, f = along(t, 37 * g, 8)
            w.plate(c, u, f, (9, 4, 2.48 * top(t) / n / 2 * 0.9), A)


SHIP_T = 0.10
K = 1.24


def P(a, y, z=0.0):
    c, u, f = along(SHIP_T, 0, 44)
    return c + (f * a + u * y + S * z) * K


def hull(a, t):
    x = a / 176.0
    wide = 46 * max(0.0, 1 - abs(x) ** 2.7) ** 0.62
    y = 78 * t + 40 * max(0.0, abs(x) - 0.45) ** 1.6 * (1.7 if x < 0 else 1.1) * (0.4 + 0.6 * t) * 1.6
    return wide * math.sin(0.5 * math.pi * min(1, 0.14 + 1.05 * t)) ** 0.85, y


def ship(w):
    c0, u, f = along(SHIP_T)
    w.part = "eye"
    for g in (-1, 1):
        z, y = hull(138, 0.62)
        e = W.unit(S * g + f * 0.75)
        hoop(w, P(138, y, (z + 7) * g), e, u, 11, 9, 6, 4, (W.BLUE,))
        w.plate(P(138, y, (z + 7) * g), e, u, (9, 6, 9), C)
    w.part = "hull"
    n, m = 18, 6
    for i in range(n):
        a = 176 * (2 * (i + 0.5) / n - 1)
        for j in range(m):
            t = (j + 0.5) / m
            z0, y0 = hull(a, t - 0.5 / m)
            z1, y1 = hull(a, t + 0.5 / m)
            z, y = hull(a, t)
            za, zb = hull(max(-175, a - 6), t)[0], hull(min(175, a + 6), t)[0]
            sl = max(-1.6, min(1.6, (zb - za) / 12))
            for g in (-1, 1):
                up = W.unit(u * (y1 - y0) + S * g * (z1 - z0) + u * 0.01)
                al = W.unit(f + S * g * sl)
                w.plate(P(a, y, g * z), W.unit(np.cross(al, up)) * g, al, (math.hypot(z1 - z0, y1 - y0) * K * 0.95, 8, 352 / n * K * 0.95 * math.hypot(1, sl)), B if j != 4 else W.BLUE)
    w.part = "tail"                                               # it curls over at the back, like a fish
    p = P(-172, 112)
    for k in range(8):
        q = 0.55 + 0.36 * k
        r = p + (u * math.sin(q) - f * math.cos(q)) * 25
        stick(w, p, r, 15 - k, 13 - k, B if k % 2 else C)
        p = r
    w.part = "ram"
    for h in range(3):
        hoop(w, P(184 + 19 * h, 26), f, u, 15 - 4 * h, 7, 22, 6, (C,), tilt=0.2)
    w.part = "deck"
    for i in range(12):
        a = -140 + 25 * i
        z, y = hull(a, 0.86)
        w.plate(P(a, y), u, f, (2 * z * K * 0.86, 5, 27), C if i % 2 else W.BLUE)
    w.part = "mast"
    for h in range(4):
        stick(w, P(6, 70 + 50 * h), P(6, 117 + 50 * h), 12 - h, 12 - h, B)
    stick(w, P(14, 246, -92), P(14, 246, 92), 8, 8, B)
    w.part = "sail"
    for i in range(8):
        for h in range(4):
            z = 92 * (2 * (i + 0.5) / 8 - 1)
            w.plate(P(20 + 21 * math.sin(math.pi * (h + 0.4) / 4), 228 - 29 * h, z), W.unit(f + u * 0.4 * (h - 1.5) / 1.5), u, (22 * K, 4, 27 * K), A if (i + 0) % 2 else W.BLUE)
    # he feels that somebody ought to
    z, y = hull(-128, 0.86)
    person(w, P(-128, y + 3, -8), u, f, A, C, (1.7, 1.2), 0.86)
    w.part = "oar"
    stick(w, P(-118, y + 40, 16), P(-196, 6, 62), 7, 7, W.BLUE)
    w.plate(P(-206, -4, 68), S, W.unit(f * 0.8 + u * 0.4), (24, 5, 40), W.BLUE)


def cart(w):
    c, u, f = along(SHIP_T)
    w.part = "wheel"
    for k in range(6):
        t = SHIP_T - 0.29 + 0.116 * k
        for g in (-1, 1):
            o, uu, ff = along(t, 37 * g, 30)
            hoop(w, o, S, uu, 21, 10, 11, 9, (C, W.BLUE))
            w.plate(o, S, uu, (10, 14, 10), B)
    w.part = "beam"
    for k in range(6):
        t = SHIP_T - 0.29 + 0.116 * k
        for g in (-1, 1):
            o, uu, ff = along(t, 60 * g, 40)
            stick(w, o, P(-110 + 44 * k, 34, 44 * g), 10, 9, A)
        o, uu, ff = along(t, 0, 36)
        w.plate(o, uu, S, (11, 9, 58), A)


def heave(w):
    n = 0
    for g in (-1, 1):
        w.part = "rope"
        prev = None
        for k in range(15):
            t = 0.47 + 0.052 * k
            c, u, f = along(t, 21 * g + 1.6 * k * g, 50)
            if prev is not None:
                stick(w, prev, c, 6, 6, W.BLUE)
            prev = c
        a = P(150, 40, 20 * g)
        c, u, f = along(0.47, 21 * g, 50)
        stick(w, a, c, 6, 6, W.BLUE)
        for k in range(26):                                       # paid at the other end
            n += 1
            t = 0.50 + 0.027 * k
            e = -1 if k % 2 else 1
            c, u, f = along(t, (21 + 0.83 * k) * g + 17 * e, 6)
            lean = W.unit(u + f * 0.42)
            fl = W.unit(f - lean * (f @ lean))
            person(w, c, lean, fl, (A, B, W.BLUE)[n % 3], C if n % 3 != 2 else B, (1.5, 1.5), 0.62)
    for k in range(9):                                            # and some of them are pushing
        c, u, f = along(-0.34 - 0.03 * (k % 2), 15 * (k - 4), 6)
        person(w, c, W.unit(u + f * 0.3), W.unit(f - u * 0.3), (A, B)[k % 2], C, (1.7, 1.7), 0.66)
    c, u, f = along(0.36, -58, 6)
    person(w, c, u, -f, B, C, (2.8, 2.2), 0.95)


def shores(w):
    for g, q0 in ((1, 1.50), (-1, -1.46)):
        for k in range(4):                                        # one that is waiting, one that has been
            t = q0 + g * 0.17 * k
            z = -230 + 150 * k
            d = W.unit(UP * math.cos(t) + F * math.sin(t) + S * z / R)
            f = turned(d, S)
            s = np.cross(d, f)
            c = d * (R + 8)
            w.part = "boat"
            for i in range(7):
                a = 21 * (i - 3)
                y = 24 - 2.2 * (i - 3) ** 2
                for e in (-1, 1):
                    w.plate(c + f * a + s * e * y + d * 11, W.unit(s * e - d * 0.35 + f * 0.17 * (i - 3)), f, (25, 5, 20), B if g > 0 else C)
                w.plate(c + f * a, d, f, (2 * y, 5, 20), W.BLUE)
            stick(w, c, c + d * 98, 7, 7, W.BLUE)
            w.part = "sail"
            for h in range(3):
                w.plate(c + d * (84 - 23 * h) + f * 7, f, s, (21, 4, 58), C if g > 0 else B)

    def clear(d, x, z):
        return sea(d) or abs(d @ S) * R < 112 and d @ UP > 0.1

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if k % 5 == 0:
            home(w, d, f, W.BLUE, (C, B)[k // 5 % 2], 1.0, 1 + k % 2, A)
            return
        w.part = "tree"                                           # tall thin ones
        for h in range(4):
            hoop(w, c + d * (30 + 29 * h), d, f, (15, 19, 15, 8)[h], 7, 29, 6, (A,) if d @ S > 0 else (B,), tilt=(-0.2, 0, 0.2, 0.5)[h], off=0.5 * (h % 2))
        stick(w, c, c + d * 16, 8, 8, C)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        if sea(d):
            return ("sea", A if (i + h) % 6 else W.BLUE, (i + h) % 5 == 0, 0)
        if d @ UP > 0:
            if abs(d @ S) * R < ROAD + 4:
                return None
            return ("land", B if d @ S < 0 else C, (i + h) % 3 == 0 and abs(d @ S) > 0.5, 0)
        return ("land", C if d @ S > 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    cart(w)
    ship(w)
    heave(w)
    road(w)
    shores(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cart(w)
    ship(w)
    heave(w)
    road(w)
    shores(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "eye", "hat", "arm", "man", "rope", "oar", "wheel", "groove", "tail", "ram", "hull", "beam", "mast", "sail", "deck", "boat", "paving", "tree", "window", "house", "roof", "sea", "land", "core", "core")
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
    "whole": look(S * 1010 + F * 260 + UP * 660, UP * 330, 104, UP),
    "ship": look(along(0.62, 260, 170)[0], along(0.08, 0, 130)[0], 104, along(0.4)[1]),
    "pull": look(along(1.12, 0, 110)[0], along(0.3, 0, 110)[0], 104, along(0.9)[1]),
    "under": look(along(-0.52, 80, 60)[0], along(0.2, 0, 70)[0], 104, along(-0.3)[1]),
    "oar": look(P(-240, 190, -80), P(40, 80, 0), 104, along(0.0)[1]),
    "far": look(-S * 1060 - F * 300 + UP * 360, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Oceanliner", "cytoplasm": ("Hedgerow", "streams"), "sky": "Afterglow"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Remora", "Space", 4), ("Shark", "Charge", 2), ("Delphinapterus", "Mass", 2), ("Cowfish", "Time", 4), ("Hymenocera", "Time", 4))]
HIVES = []

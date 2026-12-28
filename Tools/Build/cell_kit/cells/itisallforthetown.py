"""A pie as big as a house, on a cart with twenty wheels, going through a village with a band in front of it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisallforthetown"
SEED = 4429
NAME = "The Last One Went Through the Floor"
DESCRIPTION = "There is a pie. It has a hundred ducks in it and four thousand potatoes, and it took three days and an oven that they built round it. It is going up to the top field on a cart so that everybody can have some. Four men are sitting on the crust with spades. The last time they did this, somebody stood on a chair to make a speech, and it was a good speech, and the pie went through the floor. This year there are no speeches."
ORIGIN = {
    "maker": "a village that had something to celebrate and no sense of proportion",
    "today": "a hundred ducks, some flour and an oven",
    "needs": "a road with no bumps",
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


BEND = 26.0


def lane(t, z=0.0, h=0.0):
    u = UP * math.cos(t) + F * math.sin(t)
    b = BEND * math.sin(2 * t)
    f = W.unit(F * math.cos(t) - UP * math.sin(t) + S * 2 * BEND * math.cos(2 * t) / (R + 16))
    s = np.cross(u, f)
    return u * (R + 16 + h) + S * b + s * z, u, f, s


PR = 176.0                                                        # how much pie there is
DEEP = 118.0
C0 = UP * (R + 104)
GAP = (0.55, 1.25)                                                # somebody has already had some


def rise(d):
    return R + 6 + 30 * smooth(0.42, 0.8, abs(d @ S)) * (0.6 + 0.4 * math.sin(5 * (d @ F) + 4 * (d @ UP)))


def ring_(q):
    return F * math.cos(q) + S * math.sin(q)


def gone(q):
    return GAP[0] < q % math.tau < GAP[1]


def pie(w):
    w.part = "pastry"                                             # a duck, so that nobody asks what is in it
    c = C0 + UP * (DEEP + 58)
    hoop(w, c + UP * 14, F, UP, 24, 10, 34, 9, (C, C, W.BLUE), tilt=0.1)
    hoop(w, c + UP * 14 - F * 32, F, UP, 17, 8, 26, 8, (C,), tilt=-0.4)
    w.plate(c + UP * 26 - F * 55, W.unit(UP + F * 0.6), S, (24, 8, 26), C)
    hoop(w, c + UP * 46 + F * 24, UP, F, 11, 7, 30, 7, (C,))
    hoop(w, c + UP * 72 + F * 28, UP, F, 15, 8, 22, 8, (C,))
    w.plate(c + UP * 71 + F * 54, UP, F, (15, 7, 25), B)
    w.part = "edge"
    n = 44
    for k in range(n):                                            # done with a thumb
        q = math.tau * (k + 0.5) / n
        if gone(q):
            continue
        v = ring_(q)
        w.plate(C0 + v * (PR + 9) + UP * (DEEP + 4 + 6 * (k % 2)), W.unit(UP + v * (0.5 if k % 2 else -0.1)), v, (math.tau * PR / n * 0.98, 13, 32), C if k % 2 else W.BLUE)
    w.part = "crust"
    for j in range(4):
        r = PR - 24 - 40 * j
        m = max(7, round(math.tau * r / 40))
        for k in range(m):
            q = math.tau * (k + 0.5 * (j % 2)) / m
            if gone(q) and j < 3 or (j == 2 and k % 4 == 0):      # holes, for the steam
                continue
            v = ring_(q)
            w.plate(C0 + v * r + UP * (DEEP + 14 + 13 * j), W.unit(UP + v * 0.32), v, (math.tau * (r + 6) / m * 0.93, 10, 39), C)
    w.part = "dish"
    n = 30
    for h in range(3):
        for k in range(n):
            q = math.tau * (k + 0.5 * (h % 2)) / n
            if gone(q) and h > 0:
                continue
            r = PR - 26 + 11 * h + 4 * (k % 2)
            w.plate(C0 + ring_(q) * r + UP * (18 + 38 * h), W.unit(ring_(q) - UP * 0.28), UP, (math.tau * r / n * 0.97, 9, 37), A if h != 1 else ((W.BLUE, A)[k % 2]))
    for j in range(4):
        r = 22 + 38 * j
        m = max(5, round(math.tau * r / 40))
        for k in range(m):
            q = math.tau * k / m
            w.plate(C0 + ring_(q) * r + UP * 3, UP, ring_(q), (math.tau * r / m * 0.93, 8, 36), A)
    w.part = "duck"                                               # what is in it
    for k in range(13):
        q = 1.9 + 0.36 * k
        r = 58 + 42 * (k % 3) * 0.9
        o = C0 + ring_(q) * r + UP * (24 + 8 * (k % 2))
        v = ring_(q + 1.7)
        hoop(w, o, v, UP, 15, 7, 26, 6, (B,))
        stick(w, o + v * 13 + UP * 6, o + v * 24 + UP * 25, 7, 7, B)
        w.plate(o + v * 32 + UP * 27, UP, v, (10, 9, 18), W.BLUE)
    w.part = "potato"
    for k in range(34):
        q = 2.4 * k
        r = 24 + 118 * ((k * 0.618) % 1) ** 0.5
        if gone(q) and r > 90:
            continue
        o = C0 + ring_(q) * r + UP * (15 + 46 * ((k * 0.37) % 1))
        w.plate(o, W.unit(UP + ring_(q * 3)), ring_(q * 2), (17, 14, 22), (C, W.BLUE)[k % 2])
    w.part = "steam"
    for k in range(5):
        q = 0.3 + math.tau * k / 5
        for h in range(5):
            o = C0 + ring_(q + 0.12 * h) * (70 + 8 * h) + UP * (DEEP + 66 + 34 * h)
            w.plate(o, W.unit(ring_(q + 1.2 * h) + UP * 0.2), UP, (20 + 3 * h, 5, 28), W.BLUE)
    for k in range(4):                                            # four men with spades
        q = (2.0, 3.0, 4.4, 5.5)[k]
        v = ring_(q)
        c = C0 + v * 128 + UP * (DEEP + 28)
        person(w, c, UP, v, (A, B)[k % 2], B if k % 2 == 0 else A, (1.9, 0.5), 0.82)
        w.part = "spade"
        s = np.cross(UP, v)
        a = c + v * 24 - s * 22
        stick(w, a, a + UP * 92, 5, 5, W.BLUE)
        w.plate(a + UP * 9, v, UP, (20, 5, 24), A)


def cart(w):
    w.part = "bed"
    for k in range(9):
        w.plate(UP * (R + 92) + F * (-164 + 41 * k), UP, S, (38, 11, 330), B if k % 2 else W.BLUE)
    for g in (-1, 0, 1):
        w.plate(UP * (R + 78) + S * 118 * g, S, F, (15, 13, 370), A)
    w.part = "wheel"
    for g in (-1, 1):
        for k in range(5):
            x = -156 + 78 * k
            c = W.unit(UP + F * x / R) * (R + 57) + S * 150 * g
            hoop(w, c, S, UP, 32, 13, 17, 10, (C, C, W.BLUE))
            for m in range(4):
                v = UP * math.cos(m * math.pi / 4) + F * math.sin(m * math.pi / 4)
                w.plate(c, S, v, (7, 7, 56), B)


def pull(w):
    """everybody who is not in the band"""
    n = 0
    for z in (-54, 0, 54):
        w.part = "rope"
        prev = UP * (R + 78) + F * 186 + S * z
        for k in range(14):
            c, u, f, s = lane(0.46 + 0.07 * k, z, 52)
            stick(w, prev, c, 6, 6, W.BLUE)
            prev = c
        for k in range(15):
            n += 1
            c, u, f, s = lane(0.49 + 0.062 * k, z + (15 if k % 2 else -15), 2)
            lean = W.unit(u + f * 0.34)
            person(w, c, lean, W.unit(f - u * 0.34), (A, B, W.BLUE)[n % 3], (C, A, B)[n % 3], (1.5, 1.5), 0.72)
    for k in range(6):                                            # with a band in front of it
        for j in range(4):
            n += 1
            c, u, f, s = lane(1.56 + 0.13 * k, 46 * (j - 1.5), 2)
            person(w, c, u, f, C, B, (1.5, 1.2), 0.86)
            w.part = "brass"
            o = c + u * 66 + f * 26
            if k == 2 and j in (1, 2):
                hoop(w, o - u * 8 + f * 8, s, u, 29, 11, 22, 6, (A, W.BLUE))
            elif (k + j) % 3 == 0:                                # a tuba
                hoop(w, o + u * 30 - f * 6, W.unit(u + f * 0.4), f, 19, 9, 18, 5, (C,), tilt=-0.6)
                stick(w, o - u * 22, o + u * 22, 13, 9, C)
            else:
                stick(w, o + u * 12, o + u * 6 + f * 26, 5, 6, C)
                hoop(w, o + u * 5 + f * 33, f, u, 9, 7, 11, 4, (C,), tilt=-0.6)


def village(w):
    n = 26
    for k in range(n):
        for g in (-1, 1):
            t = math.tau * (k + 0.5 * (g > 0)) / n
            wide = 214 + (72 if math.cos(t) > 0.72 else 0) + 14 * math.sin(3 * k)
            c, u, f, s = lane(t, wide * g, -12)
            j = 2 * k + (g > 0)
            home(w, W.unit(c), W.unit(-s * g + f * 0.12 * math.sin(k * 5)), (W.BLUE, B, A)[j % 3], (C, A, B)[j % 3], 1.25, 1 + j % 2, C)
            for m in range(2):                                    # outside, to see it go past
                if (j + m) % 5 == 0:
                    continue
                c, u, f, s = lane(t + 0.07 * (m - 0.5), (wide - 62) * g, 2)
                person(w, c, u, -s * g, (B, A, W.BLUE)[(j + m) % 3], (A, C, B)[(j + m) % 3], ((2.6, 0.4), (0.4, 0.4), (2.5, 2.5))[(j + m) % 3], 0.66)
    w.part = "road"
    m = 60
    for k in range(m):
        t = math.tau * k / m
        for j in range(5):
            c, u, f, s = lane(t, 46 * (j - 2), -7)
            w.plate(c, u, f, (43, 8, 49), B if (k + j) % 5 else W.BLUE)

    def clear(d, x, z):
        return abs(d @ S) < 0.78

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (52 + 25 * h), d, f, (26, 34, 21)[h], 8, 26, 7, (A,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
        stick(w, c, c + d * 44, 11, 10, C)
    spread(w, 112, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.24:
            return None
        return ("land", A if d @ S > 0 else C, (i + h) % 2 == 0 and abs(d @ S) > 0.62, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    pie(w)
    cart(w)
    pull(w)
    village(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pie(w)
    cart(w)
    pull(w)
    village(w)
    core(w)
    air.fill(w, "pumpkin", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "pastry", "spade", "brass", "hat", "arm", "man", "duck", "potato", "rope", "wheel", "edge", "crust", "dish", "steam", "bed", "tree", "window", "house", "roof", "road", "land", "core", "core")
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
    "whole": look(F * 640 - S * 520 + UP * 1010, UP * 560, 104, UP),
    "pie": look(ring_(0.9) * 470 + UP * (R + 330), C0 + UP * 80, 104, UP),
    "in": look(C0 + ring_(0.9) * 205 + UP * 62, C0 - ring_(0.9) * 80 + UP * 58, 108, UP),
    "pull": look(lane(1.36, 0, 175)[0], lane(0.4, 0, 90)[0], 104, lane(1.1)[1]),
    "band": look(lane(2.62, 10, 130)[0], lane(1.7, 0, 90)[0], 104, lane(2.3)[1]),
    "far": look(-F * 760 + S * 760 + UP * 560, UP * 280, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Mindthecarpet", "cytoplasm": ("Kitchen", "streams"), "sky": "Whichnumber"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Helix", "Charge", 4), ("Goose", "Time", 4), ("Gallus", "Mass", 4), ("Micromys", "Space", 4), ("Meleagris", "Space", 4))]
HIVES = []

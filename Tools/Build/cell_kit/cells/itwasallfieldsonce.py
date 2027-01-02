"""A field where houses are grown, from very small sheds at one end to a cathedral that has gone to seed.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itwasallfieldsonce"
SEED = 4619
NAME = "Pick Them Before They Get a Second Floor"
DESCRIPTION = "You put in a brick, about four inches down, with the pointed end up. They come through in April. They are all sheds at first and you cannot tell. You have to thin them out, or you get a terrace. In June they want a lot of water and somebody to open the windows. The big one at the end was forgotten, and it has bolted, and there are little spires all over the lane. Fly along a row from the seeds to the cathedral, and up the inside of it."
ORIGIN = {
    "maker": "a man with a very small trowel",
    "today": "one brick, four inches down",
    "needs": "thinning out",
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


def rise(d):
    x, z = flat3(d)
    furrow = 7 * math.cos(math.tau * z / 92) if abs(z) < 330 else 0
    return R + 12 + furrow


def flat3(d):
    return math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R


T0, T1 = -1.85, 1.28                                              # from the seeds to the ones that want picking
C0 = 1.78                                                         # and this is the one they forgot


def ready(t):
    return (t - T0) / (T1 - T0)


def sprout(w, c, d, f, k):
    """two leaves, the way they all start"""
    s = np.cross(d, f)
    w.part = "leaf"
    for e in (-1, 1):
        v = W.unit(s * e + d * 0.55)
        w.plate(c + s * 46 * e * k + d * 13 * k, W.unit(d - s * e * 0.55), v, (30 * k, 6, 46 * k), A)
        w.plate(c + s * 76 * e * k + d * 22 * k, W.unit(d - s * e * 0.1), W.unit(s * e + d * 0.1), (19 * k, 6, 26 * k), W.BLUE if k > 0.7 else A)


def rows(w):
    n = 0
    for r in range(-3, 4):
        z = 92 * r
        t = T0 + 0.05 * (r % 2)
        while t < T1 and not (abs(r) < 2 and t > C0 - 0.62):
            g = ready(t)
            k = 0.2 + 0.72 * g
            p, d, f, s = at_(t, z, 0)
            c = d * (rise(d) - 2)
            n += 1
            face = f if n % 2 else -f
            if g < 0.14:                                          # that is all you can see of them
                w.part = "brick"
                w.plate(c + d * 9, W.unit(d + f * 0.7), s, (16, 13, 25), C)
                w.part = "leaf"
                w.plate(c + d * 24, s, W.unit(d + s * 0.3 * (-1) ** n), (8, 5, 16), A)
            elif (n * 7 + r) % 11 == 0:                           # you have to thin them out
                w.part = "brick"
                for j in range(3):
                    w.plate(c + d * 7 + f * (15 * j - 15), W.unit(d + f * math.sin(3 * j)), s, (13, 9, 21), C if j % 2 else B)
            else:
                fl = 1 if g < 0.5 else (1 + n % 2 if g < 0.8 else 2 + n % 2)
                sprout(w, c, d, f, k)
                hs(w, c + d * 3, W.unit(d + s * 0.07 * math.sin(n)), W.unit(face - d * 0 + s * 0.0), (W.BLUE, C, B)[(n + r) % 3], (B, B, C)[(n + r) % 3], fl, k)
            t += (62 + 78 * k) / R
    w.part = "packet"                                             # so you know which is which
    for r in range(-3, 4):
        p, d, f, s = at_(T0 - 0.12, 92 * r, 0)
        c = d * rise(d)
        w.plate(c + d * 22, f, d, (6, 6, 40), C)
        w.plate(c + d * 68, W.unit(f - d * 0.2), d, (36, 6, 48), W.BLUE if r % 2 else A)
        for e in (-1, 1):
            w.plate(c + d * 72 - f * 8 + s * 6 * e, W.unit(f - d * 0.2), W.unit(d * 0.8 - s * e), (6, 5, 20), C)


def cathedral(w):
    p0, d, f, s = at_(C0, 0, 0)
    L = lambda x, y, z: d * (R + 6 + y) + f * x + s * z
    f = -f                                                        # it looks at the other ones
    m = 10
    H = 13
    for h in range(H):
        y = 22 + 40 * h
        r = 92 - 1.6 * h + (13 if h in (4, 8) else 0)
        for j in range(m):
            q = math.tau * (j + 0.5) / m
            o = f * math.cos(q) + s * math.sin(q)
            if h in (0, 1, 2) and math.cos(q) > 0.9:
                continue                                          # that is the way in
            if h in (2, 3, 6, 7, 10, 11) and j % 2:
                w.part = "light"
                w.plate(L(0, y, 0) + o * r, o, d, (13, 6, 37), (C, A)[h % 2])
                continue
            w.part = "stone"
            w.plate(L(0, y, 0) + o * r, W.unit(o), d, (math.tau * r / m * 0.94, 13, 38), (W.BLUE, B, W.BLUE, C)[(h + j) % 4])
    w.part = "spire"
    for h in range(5):
        hoop(w, L(0, 556 + 26 * h, 0), d, f, 66 - 13 * h, 8 if h < 3 else 5, 28, 9, (C, C, B), tilt=0.5)
    n = 0
    for ring, (y, k, cnt) in enumerate(((120, 0.9, 7), (270, 1.0, 7), (410, 0.8, 6), (520, 0.6, 5))):
        for j in range(cnt):                                      # it has bolted
            q = math.tau * (j + 0.5 * ring) / cnt + 0.35
            o = f * math.cos(q) + s * math.sin(q)
            if ring == 0 and math.cos(q) > 0.8:
                continue
            v = W.unit(o + d * (0.55 + 0.2 * ring))
            c = L(0, y, 0) + o * 102
            w.part = "stalk"
            for h in range(2):
                w.plate(c + v * (14 + 32 * h) * k, np.cross(v, d) / np.linalg.norm(np.cross(v, d)), v, (13 * k, 13 * k, 30 * k), A)
            g = W.unit(np.cross(v, np.cross(d, v)))
            w.part = "stone"
            hoop(w, c + v * 92 * k, v, g, 21 * k, 6, 37 * k, 8, (W.BLUE, B))
            w.part = "spire"
            for h in range(3):
                hoop(w, c + v * (124 + 23 * h) * k, v, g, (22 - 8 * h) * k, (6, 5, 4)[h], 24 * k, 7, (C,), tilt=0.4)
    w.part = "seed"                                               # there are little ones all over the lane
    for i in range(34):
        q = 2.4 * i
        r = 190 + 170 * ((i * 0.618) % 1)
        o = f * math.cos(q) + s * math.sin(q)
        if math.cos(q) > 0.75:
            continue
        up = i % 3 == 0
        dd = W.unit(L(0, 0, 0) + o * r)
        c = dd * (rise(dd) + (150 + 260 * ((i * 0.37) % 1) if up else 4))
        g = turned(dd, o)
        hoop(w, c + dd * 13, dd, g, 10, 5, 23, 6, (W.BLUE, B))
        for h in range(2):
            hoop(w, c + dd * (32 + 15 * h), dd, g, 9 - 5 * h, 4, 16, 6, (C,), tilt=0.35)


def hands(w):
    n = 0
    for i in range(24):
        r = -3 + (i * 5) % 7
        t = T0 + 0.2 + (T1 - T0 - 0.3) * ((i * 0.618) % 1)
        if abs(r) < 2 and t > C0 - 0.6:
            continue
        p, d, f, s = at_(t, 92 * r + 46, 0)
        c = d * (rise(d) + 3)
        n += 1
        w.part = "gardener"
        g = -s if i % 2 else f
        person(w, c, W.unit(d + g * (0.5 if i % 3 == 0 else 0.0)), g, (A, C, B)[n % 3], C, (1.0, 1.4), 0.78)
        w.part = "can"
        e = c + g * 34 + f * 12
        if i % 3 == 1:
            hoop(w, e + d * 34, d, f, 12, 7, 21, 6, (A, W.BLUE))
            w.plate(e + d * 38 + g * 23, np.cross(d, g), W.unit(g + d * 0.6), (6, 6, 27), A)
            for j in range(4):
                w.plate(e + d * (44 - 9 * j) + g * (42 + 5 * j), g, d, (4, 4, 11), W.BLUE)
    w.part = "crow"                                               # nobody is afraid of it
    p, d, f, s = at_(-0.25, 138, 0)
    c = d * rise(d)
    for h in range(4):
        w.plate(c + d * (20 + 38 * h), f, d, (11, 11, 36), C)
    w.plate(c + d * 122, d, s, (11, 11, 112), C)
    for h in range(3):
        w.plate(c + d * (72 + 24 * h) + f * 9, f, s, (23, 6, 44 - 5 * h), B)
    hoop(w, c + d * 166, d, f, 14, 7, 26, 7, (W.BLUE,))
    w.plate(c + d * 184, d, f, (42, 7, 42), C)
    w.part = "bird"
    for i in range(9):
        a = c + d * (132 + 9 * (i % 2)) + s * (12 * i - 48) if i < 6 else c + d * (212 + 13 * i) + f * (30 * i - 200)
        w.plate(a, d, f, (9, 9, 19), W.BLUE)
        for e in (-1, 1):
            w.plate(a + s * 9 * e + d * 4, W.unit(d - s * e * 0.6), f, (10, 4, 15), B)


def rest(w):
    def clear(d, x, z):
        t, z = flat3(d)
        return abs(z) < 340 and -2.1 < t < 2.4

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h in range(3):
            hoop(w, c + d * (36 + 23 * h), d, f, (25, 17, 8)[h], (7, 6, 4)[h], 25, 7, (A, A, W.BLUE) if k % 2 else (B, B, W.BLUE), tilt=0.75)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, z = flat3(d)
        if abs(z) < 325 and T0 - 0.2 < t < C0 + 0.5:
            return ("soil", (C, B, C, W.BLUE)[(i + 2 * h) % 4], False, 0)
        return ("land", (A, W.BLUE, A, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if (int((lat + 2) * 5) * 3 + int(q * 4)) % 3 else W.BLUE, 0) if lat > -0.4 else (A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hands(w)
    cathedral(w)
    rows(w)
    rest(w)
    core(w)
    air.fill(w, "house", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pumpkin")
    land.first(w, "gardener", "can", "bird", "crow", "packet", "leaf", "brick", "seed", "window", "door", "roof", "house", "light", "spire", "stalk", "stone", "tree", "soil", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 700 + F * 260, UP * 220 + F * 120, 104, UP),
    "seeds": look(at_(-1.5, 46, 60)[0], at_(-0.7, 40, 60)[0], 108, at_(-1.1)[1]),
    "rows": look(at_(0.1, 46, 100)[0], at_(1.2, 20, 150)[0], 104, at_(0.6)[1]),
    "up": look(at_(C0, 10, 60)[0], at_(C0, 0, 620)[0], 106, at_(C0)[2]),
    "cathedral": look(at_(1.05, 210, 360)[0], at_(C0, 0, 280)[0], 104, at_(1.4)[1]),
    "far": look(-S * 900 + UP * 360 + F * 560, F * 320 + UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tussock", "cytoplasm": ("Hedgerow", "clumps"), "sky": "Tissue"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Charge", 4), ("Hedgehog", "Mass", 2), ("Tapirus", "Space", 2), ("Squirrel", "Mass", 3), ("SwordBill", "Time", 4))]
HIVES = []

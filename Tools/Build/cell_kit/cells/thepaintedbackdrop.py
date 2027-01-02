"""Behind the hill it is only wood, with props holding it up, and somebody has left a ladder.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thepaintedbackdrop"
SEED = 4646
NAME = "You Are Not Supposed to Be Round Here"
DESCRIPTION = "From the front it is a very nice view, with a castle. From round the back it is planks and it says THIS WAY UP. The castle has nobody in it but it has one window that lights. The cows are flat too, all but one, and she is embarrassed. Forty people have their lunch sitting on the back of the mountain. The sun runs on a rail and a boy pulls it. A tourist has walked too far and has seen everything. Fly over the front where it is lovely, and then turn round at the edge and look."
ORIGIN = {
    "maker": "a carpenter, and somebody good at castles",
    "today": "one very nice view",
    "needs": "somebody to hold it up from behind",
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


def rise(d):
    return R + 8 + (9 * math.sin(6 * (d @ X)) * math.cos(6 * (d @ Z)) * smooth(0.05, 0.3, d @ F))


def spot(q, r, x=0.0):
    """q round from the top, r out, and x towards the people looking"""
    return (UP * math.cos(q) + S * math.sin(q)) * r + F * x


WIDE = 1.32


def far_(q):
    return 662 + 46 * math.sin(3.2 * q + 0.7) + 26 * math.sin(8 * q) - 90 * abs(q / WIDE) ** 3


def near_(q):
    return 566 + 24 * math.sin(4.1 * q + 2) + 12 * math.sin(11 * q)


def castle(q):
    """there is nobody in it, but one window lights"""
    x = q * 720
    for c, half, top in ((-150, 34, 868), (-86, 26, 800), (0, 46, 968), (84, 27, 824), (152, 33, 900)):
        if abs(x - c) < half:
            return top
    return 752 if abs(x) < 185 else 0


def flat(w):
    n = 84
    for i in range(n):
        q = -WIDE + 2 * WIDE * (i + 0.5) / n
        d = spot(q, 1)
        top = max(far_(q), castle(q))
        m = int((top - 478) / 27)
        for j in range(m):
            r = 478 + 27 * (j + 0.5)
            wide = 2 * WIDE * r / n
            if r < near_(q):
                hue = A if (i // 3 + j) % 4 else W.BLUE
            elif r < far_(q) - 27:
                hue = B if (i // 4 + j // 2) % 3 else W.BLUE
            elif castle(q):
                hue = C if (i + j) % 6 != 0 else W.BLUE
                if abs(q * 720) < 20 and 838 < r < 880:
                    hue = A
            else:
                hue = W.BLUE
            w.part = "view"
            w.plate(d * r + F * 9, F, d, (wide * 0.96, 8, 25.5), hue)
        w.part = "plank"                                          # and this is what it is
        for j in range(int((top - 478) / 54)):
            r = 478 + 54 * (j + 0.5)
            if i % 2 == 0:
                w.plate(spot(q + WIDE / n, r, -9), F, d, (4 * WIDE * r / n * 0.95, 8, 51), C if (i // 2 + j) % 3 else W.BLUE)
    w.part = "batten"
    for i in range(0, n, 7):
        q = -WIDE + 2 * WIDE * (i + 0.5) / n
        d = spot(q, 1)
        top = max(far_(q), castle(q)) - 20
        for j in range(int((top - 480) / 46)):
            w.plate(spot(q, 503 + 46 * j, -20), F, d, (17, 12, 45), B)
        for k in range(2):                                        # props
            t = 0.22 + 0.2 * k
            a = spot(q, top - 60 - 90 * k, -28)
            e = W.unit(d * math.cos(t) - F * math.sin(t))
            b = e * (R + 12)
            m = max(2, int(np.linalg.norm(b - a) / 46))
            for j in range(m):
                w.plate(a + (b - a) * (j + 0.5) / m, np.cross(d, F), b - a, (13, 13, float(np.linalg.norm(b - a)) / m * 0.9), B if j % 2 else W.BLUE)
    w.part = "sign"                                               # it says so
    for q in (-0.62, 0.66):
        c = spot(q, 566, -22)
        d = spot(q, 1)
        for e in (-1, 1):
            w.plate(c + S * 17 * e + d * 30, F, W.unit(d - S * e), (13, 7, 52), A)
        w.plate(c - d * 12, F, d, (13, 7, 74), A)


def sun(w):
    """it runs on a rail, and a boy pulls it"""
    w.part = "rail"
    n = 40
    for i in range(n):
        q = -WIDE + 2 * WIDE * (i + 0.5) / n
        w.plate(spot(q, 1024, -26), F, np.cross(F, spot(q, 1)), (12, 12, 2 * WIDE * 1024 / n * 0.94), W.BLUE if i % 2 else B)
        if i % 8 == 3:
            for j in range(3):
                w.plate(spot(q, 1000 - 44 * j, -26), F, spot(q, 1), (9, 9, 42), W.BLUE)
    c = spot(0.55, 1012, 22)
    w.part = "sun"
    for k, r in ((0, 24), (1, 60)):
        m = 6 if k == 0 else 13
        for i in range(m):
            a = math.tau * i / m
            o = UP * math.cos(a) + S * math.sin(a)
            w.plate(c + o * r, F, o, (math.tau * r / m * 0.93, 9, 34), C)
    for i in range(13):
        a = math.tau * i / 13
        o = UP * math.cos(a) + S * math.sin(a)
        w.plate(c + o * (108 if i % 2 else 100), F, o, (18, 7, 44 if i % 2 else 28), C if i % 2 else W.BLUE)
    w.part = "rope"
    a, b = spot(0.55, 1000, -34), W.unit(spot(0.85, 1) - F * 0.35) * (R + 70)
    for j in range(9):
        w.plate(a + (b - a) * (j + 0.5) / 9, F, b - a, (7, 7, float(np.linalg.norm(b - a)) / 9 * 0.9), W.BLUE)
    d = W.unit(b)
    w.part = "crew"
    person(w, d * (R + 12) + turned(d, S) * 32, d, W.unit(a - b), C, B, (1.9, 2.4), 0.8)


def cow(w, d, f, k):
    """all but one, and she is embarrassed"""
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    real = k == 5
    deep = 27 if real else 6
    hue = B if real else W.BLUE
    w.part = "cow"
    for h in range(3):
        w.plate(c + d * 47 + f * (25 * h - 25), s, f, (34, deep, 24), W.BLUE if h % 2 == real else (B if real or h == 1 else W.BLUE))
    w.plate(c + d * 61 + f * 50, s, f, (20, deep * 0.8, 24), hue)
    for x in (-30, 26):
        w.plate(c + d * 15 + f * x, s, d, (10, deep, 28), hue)
    if not real:
        w.part = "batten"
        for e in (-1, 1):
            w.plate(c + d * 22 - s * 17 + f * 12 * e, W.unit(s + d * 0.6), W.unit(d + s * 0.6), (7, 6, 44), C)


def lovely(w):
    n = 0
    for i in range(24):
        q = -1.2 + 2.4 * ((i * 0.618) % 1)
        x = 0.4 + 0.75 * ((i * 0.37) % 1)
        d = W.unit(spot(q, 1) * math.cos(x) + F * math.sin(x))
        if abs(q) < 0.12:
            continue
        n += 1
        cow(w, d, turned(d, S * (1 if i % 2 else -1) + UP * 0.2), n)
    w.part = "looker"                                             # they have come a long way for it
    for i in range(15):
        d = W.unit(F * 0.93 + UP * (0.46 + 0.05 * (i % 2)) + S * (0.075 * i - 0.52))
        person(w, d * (rise(d) + 5), d, turned(d, UP - F), (A, C, B)[i % 3], (B, A, C)[i % 3], (0.5, 2.6) if i % 3 == 0 else (0.8, 0.8), 0.95)
    d = W.unit(spot(1.38, 1) - F * 0.05)                          # and has seen everything
    person(w, d * (rise(d) + 5), d, turned(d, -F + UP), C, A, (2.7, 2.7), 1.1)


def behind(w):
    w.part = "crew"                                               # they have their lunch here
    for i in range(20):
        q = -1.1 + 2.2 * i / 19
        x = -0.5 - 0.14 * (i % 3)
        d = W.unit(spot(q, 1) * math.cos(x) + F * math.sin(x))
        g = turned(d, S * (-1) ** i + F * 0.5)
        person(w, d * (rise(d) + (22 if i % 2 else 4)), d, g, (W.BLUE, B, A)[i % 3], C, (1.3, 1.9) if i % 2 else (0.5, 0.5), 0.95)
        if i % 2:
            w.part = "crate"
            w.plate(d * (rise(d) + 11) - g * 4, d, g, (36, 19, 36), C)
            w.part = "crew"
    w.part = "ladder"                                             # somebody has left it
    a, b = W.unit(spot(-0.3, 1) - F * 0.2) * (R + 14), spot(-0.3, 700, -34)
    v = W.unit(b - a)
    t = W.unit(np.cross(v, spot(-0.3, 1)))
    L = float(np.linalg.norm(b - a))
    for e in (-1, 1):
        for j in range(6):
            w.plate(a + v * L * (j + 0.5) / 6 + t * 17 * e, t, v, (9, 9, L / 6 * 0.93), W.BLUE)
    for j in range(11):
        w.plate(a + v * L * (j + 0.6) / 11.4, v, t, (8, 8, 25), W.BLUE)
    w.part = "scene"                                              # Tuesday's is a harbour
    for i in range(9):
        d = W.unit(-F * 0.86 + S * (0.17 * i - 0.68) + UP * 0.12 * (-1) ** i)
        g = turned(d, UP)
        c = d * rise(d)
        for h in range(4):
            for z in range(4):
                if h == 3 and (z + i) % 2:
                    continue
                w.plate(c + d * (26 + 42 * h) + np.cross(d, g) * (42 * z - 63) - g * 0.3 * 42 * h, W.unit(g + d * 0.3), np.cross(d, g), (41, 7, 40), ((A, W.BLUE), (B, C), (C, W.BLUE))[i % 3][(h + z) % 2])

    def clear(d, x, z):
        return abs(d @ F) < 0.3 or d @ F < 0 or d @ UP > 0.25

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, B)[k % 2], C, 1.0, 1, C)
            return
        c = d * rise(d)
        w.part = "tree"                                           # these are flat as well
        w.plate(c + d * 14, f, d, (12, 6, 26), C)
        for h, r in ((0, 44), (1, 62), (2, 40)):
            w.plate(c + d * (40 + 25 * h), f, np.cross(d, f), (24, 6, r), A if h != 1 else W.BLUE)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ F > 0.03:
            return ("grass", (A, A, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
        return ("board", (C, W.BLUE, B)[h % 3], (i + h) % 4 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 2) * 4) % 2 else W.BLUE), 0) if (UP * math.sin(lat) + (F * math.cos(q) + S * math.sin(q)) * math.cos(lat)) @ F > 0 else ((C if int(q * 6) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    flat(w)
    sun(w)
    lovely(w)
    behind(w)
    core(w)
    air.fill(w, "cloud", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="post")
    land.first(w, "crew", "looker", "crate", "cow", "sign", "rope", "sun", "rail", "ladder", "batten", "view", "plank", "scene", "window", "door", "house", "roof", "tree", "grass", "board", "core", "core")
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
    "whole": look(F * 960 + UP * 640 + S * 200, UP * 520, 104, UP),
    "lovely": look(F * 560 + UP * 470 - S * 60, UP * 640, 106, UP),
    "round": look(-F * 520 + UP * 620 + S * 160, UP * 660 - S * 40, 106, UP),
    "props": look(W.unit(UP * 0.93 - F * 0.36 + S * 0.62) * 640, W.unit(UP - F * 0.22 - S * 0.4) * 640, 106, UP),
    "edge": look(S * 860 + UP * 520 + F * 20, UP * 560, 104, UP),
    "back": look(-F * 980 - S * 380 + UP * 420, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Secondcoat", "cytoplasm": ("Confetti", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gazelle", "Time", 4), ("Badger", "Charge", 4), ("Myrmecocystus", "Space", 4), ("Upupa", "Mass", 4), ("Diplodocus", "Mass", 2))]
HIVES = []

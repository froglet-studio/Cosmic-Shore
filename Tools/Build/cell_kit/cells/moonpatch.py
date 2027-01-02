"""the moon has a hole in it and is having a patch sewn on
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonpatch"
SEED = 4746
NAME = "It Will Not Match but It Will Be Warm"
DESCRIPTION = "The moon has got a hole in the elbow, where it leans. It is having a patch sewn on, and the only stuff they had was a bit of somebody's curtains. The needle is as long as a street. It has been told to keep still and it is trying to look at it."
ORIGIN = {
    "maker": "the moon, that will lean on things",
    "today": "a hole in the elbow, and a bit of curtain",
    "needs": "it to keep still for five minutes",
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


CRATERS = [(W.unit(np.array(v)), r) for v, r in (((0.7, -0.2, 0.6), 0.26), ((-0.75, 0.2, 0.55), 0.3), ((0.2, -0.8, 0.5), 0.34), ((-0.4, -0.5, -0.75), 0.3), ((0.8, 0.1, -0.6), 0.24), ((-0.8, 0.1, -0.5), 0.28), ((0.05, -0.3, -0.95), 0.2), ((-0.95, -0.35, 0.0), 0.2))]
HOLE = 128


def pit(d):
    y = 0.0
    for v, r in CRATERS:
        a = math.acos(max(-1.0, min(1.0, float(d @ v))))
        if a < r * 1.35:
            y += -26 * smooth(r, r * 0.7, a) + 20 * smooth(r * 1.35, r, a) * smooth(r * 0.75, r, a)
    return y


def rise(d):
    return R + 34 + pit(d)


def flat_(x, z, y=0.0):
    """so far along and so far across, from the top"""
    p, d, f, s = at_(x / (R + 22), z, 22 + y)
    return p, d, f, s


def lift(x, z):
    """the corner that is not sewn yet"""
    q = max(0.0, x + z - 120)
    return 9 + 0.0042 * q * q


def patch(w):
    P = 34
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, z = P * i, P * j
            y = lift(x, z)
            c, d, f, s = flat_(x, z, y)
            a = W.unit(flat_(x + 9, z, lift(x + 9, z))[0] - flat_(x - 9, z, lift(x - 9, z))[0])
            b = W.unit(flat_(x, z + 9, lift(x, z + 9))[0] - flat_(x, z - 9, lift(x, z - 9))[0])
            n = np.cross(a, b)
            n = n if n @ d > 0 else -n
            flower = (i % 4, j % 4) in ((1, 1), (3, 3))
            near_ = (abs(i % 4 - 1) + abs(j % 4 - 1) == 1) or (abs(i % 4 - 3) + abs(j % 4 - 3) == 1)
            w.part = "patch"
            w.plate(c, n, a, (33, 11 + 5 * flower, 33 + 0.02 * y), C if flower else (B if near_ or (i + j) % 2 else W.BLUE))
    for k in range(13):                                           # big plain stitches
        u = -204 + 34 * k
        for x, z, g in ((-221, u, 0), (u, -221, 1), (221, u, 0), (u, 221, 1)):
            if x + z > 95:
                continue
            c, d, f, s = flat_(x, z, 19)
            w.part = "stitch"
            v = f if not g else s
            w.plate(c + v * 0, d, W.unit(v + (s if not g else f) * 0.35), (11, 12, 44), A)
    for k in range(20):                                           # frayed
        a = math.tau * k / 20
        c, d, f, s = flat_(HOLE * 1.02 * math.cos(a) + 44, HOLE * 1.02 * math.sin(a) + 44, -6)
        w.part = "fray"
        w.plate(c, d, W.unit(f * math.cos(a + 0.4) + s * math.sin(a + 0.4)), (11, 9, 34), W.BLUE)


NEEDLE = None


def needle(w):
    """as long as a street"""
    p, d, f, s = flat_(236, 20, 34)
    v = W.unit(d * 0.78 + f * 0.5 + s * 0.34)
    for i in range(12):
        r = min(17, 4 + 3.4 * i)
        for e in (-1, 1):
            w.part = "needle"
            n = np.cross(v, s)
            w.plate(p + v * (18 + 38 * i) + n * r * 0.5 * e, n * e, v, (r * 1.5, max(7, r * 0.9), 37), A if i % 4 else W.BLUE)
    n = W.unit(np.cross(v, s))
    m = np.cross(v, n)
    top = p + v * 505
    for e in (-1, 1):
        for i in range(2):
            w.part = "needle"
            w.plate(top + m * 15 * e + v * (39 * i - 20), n, v, (10, 17, 38), A)
    w.part = "needle"
    w.plate(top + v * 47, n, m, (17, 17, 36), A)
    a, b, c_ = top, top - d * 60 - f * 330 - s * 120, flat_(-150, -236, 30)[0]
    m1 = top + d * 60 - f * 170 + s * 60
    N = 38
    pts = []
    for i in range(N + 1):                                        # and the thread comes back down
        q = i / N
        x = (1 - q) ** 3 * a + 3 * (1 - q) ** 2 * q * m1 + 3 * (1 - q) * q * q * (b + d * 120) + q ** 3 * c_
        pts.append(x)
    for i in range(N):
        g = pts[i + 1] - pts[i]
        L = float(np.linalg.norm(g))
        w.part = "thread"
        w.plate((pts[i] + pts[i + 1]) / 2, W.unit(np.cross(g, s)), W.unit(g), (9, 9, L * 0.86), C)


def basket(w):
    """what they brought"""
    c, d, f, s = at_(-0.86, -90, 26)                              # the reel
    for h in range(6):
        w.part = "reel"
        hoop(w, c + d * (34 + 27 * h), d, f, 62, 13, 25, 13, (C, C, W.BLUE), tilt=0)
    for h in (6, 196):
        for r, n in ((82, 13), (45, 7)):
            hoop(w, c + d * h, d, f, r, n, 13, 35, (B, W.BLUE), tilt=0)
    c, d, f, s = at_(-0.72, 210, 24)                              # the scissors
    for e in (-1, 1):
        v = W.unit(d + s * 0.24 * e)
        for i in range(6):
            w.part = "scissors"
            w.plate(c + v * (30 + 41 * i) + f * 9 * e, f, v, (12 + 5 * i if i < 4 else 28, 14, 40), A if i % 3 else W.BLUE)
        q = c + v * 316 + s * 14 * e
        hoop(w, q, f, d, 44, 10, 15, 15, (B,), tilt=0)
    c, d, f, s = at_(0.06, -330, 24)                              # the thimble
    for h in range(5):
        w.part = "thimble"
        hoop(w, c + d * (15 + 27 * h), d, f, 50 - 5 * h, 11 - h, 26, 11, (C, W.BLUE) if h % 2 else (C, C, W.BLUE), tilt=0.1)
    for k in range(7):                                            # and the pins
        a = 0.9 * k
        c, d, f, s = flat_((-150, -60, 40, 130, -205, -205, 60)[k], (-262, -262, -268, -258, 120, 30, -300)[k], 12)
        v = W.unit(d + (f * math.cos(a) + s * math.sin(a)) * 0.45)
        w.part = "pin"
        w.plate(c + v * 40, W.unit(np.cross(v, f)), v, (6, 6, 76), W.BLUE)
        w.plate(c + v * 86, v, f, (20, 20, 20), (A, C, B)[k % 3])


def folk(w):
    for k, (x, z, y) in enumerate(((-236, -70, 26), (-255, 40, 26), (-120, -262, 26), (290, -120, 26), (150, 60, 24), (255, 150, 26))):
        c, d, f, s = flat_(x, z, y if k != 4 else lift(x, z) + 30)
        g = W.unit(turned(d, UP * (R + 20) - c + f * 0.001))
        w.part = "folk"
        person(w, c, d, g, (A, C, W.BLUE)[k % 3], (C, A, B)[k % 3], ((0.6, 2.2), (2.4, 2.4), (0.5, 0.5))[k % 3], 0.85)
    p, d, f, s = flat_(236, 20, 34)                               # and four to pull it through
    v = W.unit(d * 0.78 + f * 0.5 + s * 0.34)
    for k in range(3):
        q = p + v * (120 + 100 * k) - s * 40
        w.part = "folk"
        person(w, q, W.unit(d * 0.85 + f * 0.3), W.unit(s), (C, W.BLUE, A)[k], B, (1.5, 1.7), 0.8)
    for i in range(11):
        for e in (-1, 1):
            w.part = "ladder"
            w.plate(flat_(300 + 6 * i, -60 + 18 * e, 20 + 32 * i)[0], s, d, (8, 8, 30), W.BLUE)
        w.plate(flat_(300 + 6 * i, -60, 20 + 32 * i)[0], d, s, (8, 8, 26), W.BLUE)


def face(w):
    """it is trying to look at it"""
    c, d, f, s = at_(1.46, 0, 0)
    c = d * (R + 34)
    for e in (-1, 1):
        q = W.unit(d + s * 0.30 * e - f * 0.20)
        g = turned(q, -f)
        p = q * (R + 40)
        w.part = "eye"
        for r, n in ((66, 11), (33, 6)):
            hoop(w, p + q * 14, q, g, r, n, 22, 34, (W.BLUE, B) if r > 40 else (W.BLUE,), tilt=0)
        hoop(w, p + q * 22 + g * 34, q, g, 20, 6, 14, 24, (B,), tilt=0)
        for i in range(-2, 3):
            w.part = "brow"
            x = np.cross(q, g)
            w.plate(p + g * (104 - 5 * i * i + 9 * i * e) + x * 25 * i + q * 12, q, W.unit(x - g * 0.3 * i), (22, 20, 26), C)
    for i in range(-2, 3):
        q = W.unit(d + s * 0.055 * i + f * (0.24 - 0.012 * i * i))
        w.part = "mouth"
        w.plate(q * (R + 50), q, turned(q, s), (26, 24, 27), C)
    for h in range(3):
        q = W.unit(d + f * (0.0 + 0.05 * h))
        w.part = "nose"
        hoop(w, q * (R + 44), q, f, 14 + 8 * h, 6 + h, 34, 14, (C,), tilt=0.4)
    for e in (-1, 1):                                             # with one hand holding on
        q = W.unit(d + s * 0.95 * e + f * 0.1)
        w.part = "cheek"
        q = W.unit(d + s * 0.42 * e + f * 0.13)
        hoop(w, q * (R + 42), q, turned(q, f), 26, 7, 14, 28, (C,), tilt=0)


def rest(w):
    for v, r in CRATERS[:7]:                                      # what else has worn thin
        g = turned(v, UP + F * 0.1)
        s = np.cross(v, g)
        w.part = "stitch"
        for e in (-1, 0, 1):
            w.plate(v * (rise(v) + 9) + s * 34 * e, v, g, (11, 11, 74), C)
        w.plate(v * (rise(v) + 9) + g * 52, v, s, (11, 11, 96), C)
        w.plate(v * (rise(v) + 9) - g * 52, v, s, (11, 11, 96), C)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP) * (R + 22), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if math.hypot(t - 44, z - 44) < HOLE:
            return None
        if abs(math.asin(max(-1.0, min(1.0, float(d @ S))))) < 0.62 and 0.86 < math.atan2(d @ F, d @ UP) < 2.05:
            return ("moon", A if (i + h) % 6 else W.BLUE, False, 0)
        return ("moon", C if pit(d) < -9 or d @ (S * 0.8 - F * 0.6) > 0.62 else (W.BLUE if (i * 5 + 3 * h) % 7 == 0 else (B if d @ (S * 0.8 - F * 0.6) < -0.1 else A)), (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if lat > 0.5 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    patch(w)
    needle(w)
    basket(w)
    folk(w)
    face(w)
    rest(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "eye", "pin", "stitch", "thread", "fray", "brow", "mouth", "nose", "cheek", "ladder", "folk", "scissors", "thimble", "reel", "needle", "patch", "moon", "core", "core")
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
    "whole": look(F * 860 + UP * 860 + S * 260, UP * 380 + F * 120, 104, UP),
    "patch": look(at_(-0.46, 60, 380)[0], at_(0.08, 20, 20)[0], 106, at_(0.3)[1]),
    "corner": look(flat_(330, 290, 130)[0], flat_(120, 110, 60)[0], 104, UP),
    "needle": look(at_(0.9, -170, 170)[0], at_(0.42, 60, 270)[0], 106, at_(0.6)[1]),
    "face": look(at_(1.52, 30, 330)[0], at_(1.44, 0, 20)[0], 104, -at_(1.5)[2]),
    "reel": look(at_(-1.42, 40, 260)[0], at_(-0.7, 20, 130)[0], 106, at_(-1.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Secondcoat", "cytoplasm": ("Midnight", "clumps"), "sky": "Vigil"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("VampireSquid", "Charge", 4), ("Vipera", "Mass", 4), ("Whale", "Space", 2), ("Orthocone", "Time", 4), ("StarMole", "Time", 4))]
HIVES = []

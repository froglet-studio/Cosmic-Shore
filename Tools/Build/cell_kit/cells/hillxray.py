"""a cloud's x-ray; the doctor looks at a hill's insides
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillxray"
SEED = 4768
NAME = "It Is Mostly Badgers"
DESCRIPTION = "A hill has gone to the doctor because it rumbles. It has been told to stand behind a big sheet of glass and keep still. You can see right into it. There is a train that nobody knew about, and a ring, and a piano. The doctor says it is mostly badgers."
ORIGIN = {
    "maker": "a hill, that had been told to breathe in",
    "today": "a big sheet of glass, and a doctor",
    "needs": "it to be nothing, probably",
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
    return R + 12


def P(x, y, z):
    """x to the front, y along the glass, z up"""
    return UP * (R + 14 + z) + F * x + S * y


def tall(y, x=0.0):
    """how high the hill is there"""
    q = math.hypot(y / 330, x / 250)
    return 420 * max(0.0, 1 - q ** 2.2) ** 0.8 + 16 * math.sin(y / 47) * (q < 0.85)


def hill(w):
    """the back half of it, and it is hollow"""
    P_ = 47
    for i in range(0, 6):
        for j in range(-7, 8):
            x, y = -P_ * (i + 0.5), P_ * j
            h = tall(y, x)
            if h < 14:
                continue
            a = P(x - 10, y, tall(y, x - 10)) - P(x + 10, y, tall(y, x + 10))
            b = P(x, y + 10, tall(y + 10, x)) - P(x, y - 10, tall(y - 10, x))
            n = np.cross(a, b)
            n = W.unit(n if n @ UP > 0 else -n)
            w.part = "hill"
            w.plate(P(x, y, h), n, W.unit(a), (min(96, P_ * 0.97 * float(np.linalg.norm(b)) / 20), 15, min(130, P_ * 0.97 * float(np.linalg.norm(a)) / 20)), A if (i * 2 + j) % 5 else W.BLUE)
    for j in range(-5, 6):                                        # trees on it
        y = 57 * j
        h = tall(y, -70)
        for k, r in ((0, 19), (1, 12)):
            w.part = "tree"
            hoop(w, P(-70 - 26 * (j % 2), y, tall(y, -70 - 26 * (j % 2)) + 26 + 21 * k), UP, F, r, 6 - k, 23, 8, (B, B, W.BLUE), tilt=0.5)


def inside(w):
    """you can see right into it"""
    TUN = [((-262, 38), (-170, 70), (-70, 58), (40, 84), (150, 62), (258, 34)),
           ((-190, 150), (-96, 178), (4, 158), (104, 184), (196, 132)),
           ((-120, 266), (-30, 286), (62, 262), (128, 236)),
           ((-170, 70), (-196, 110), (-190, 150)), ((104, 184), (132, 210), (128, 236)), ((-96, 178), (-126, 220), (-120, 266)), ((40, 84), (20, 120), (4, 158)), ((-30, 286), (-10, 330), (6, 392))]
    for t, pts in enumerate(TUN):
        for a, b in zip(pts[:-1], pts[1:]):
            p, q = P(-40, a[0], a[1]), P(-40, b[0], b[1])
            v = W.unit(q - p)
            L = float(np.linalg.norm(q - p))
            n = max(2, round(L / 30))
            u = W.unit(np.cross(v, F))
            for i in range(n):
                for e in (-1, 1):
                    w.part = "tunnel"
                    w.plate(p + v * L * (i + 0.5) / n + u * 29 * e, u, v, (44, 7, L / n * 0.93), W.BLUE if (i + t) % 3 else C)
    k = 0
    for y, z in ((-232, 48), (-118, 64), (-22, 66), (96, 72), (206, 46), (-150, 160), (-46, 168), (54, 170), (150, 158), (-78, 276), (16, 274), (98, 250)):
        if k in (2, 7):
            k += 1
            continue
        c = P(-34, y, z - 18)                                     # mostly
        e = 1 if k % 2 else -1
        g = S * e
        for i in range(3):
            w.part = "badger"
            w.plate(c + g * (15 * i - 15) + UP * (12 + 3 * (i == 1)), UP, g, (22, 19, 14), W.BLUE if i % 2 else B)
        w.plate(c + g * 27 + UP * 14, UP, g, (14, 13, 15), W.BLUE)
        w.plate(c + g * 28 + UP * 14 + F * 8, F, g, (5, 5, 15), B)
        for i in (-1, 1):
            w.plate(c + g * 13 * i + UP * 1, F, UP, (7, 7, 9), B)
        k += 1
    c = P(-34, -22, 40)                                           # a train that nobody knew about
    for i in range(4):
        w.part = "train"
        w.plate(c + S * (31 * i - 48) + UP * 22, F, S, (24, 22, 28), C if i else B)
        w.plate(c + S * (31 * i - 48) + UP * 25 + F * 14, F, S, (11, 6, 17), W.BLUE)
        for e in (-1, 1):
            w.plate(c + S * (31 * i - 48 + 8 * e) + UP * 6 + F * 9, F, UP, (9, 6, 9), B)
    c = P(-34, 54, 146)                                           # and a piano
    w.part = "train"
    for i in range(3):
        w.plate(c + S * (20 * i - 20) + UP * 26, F, UP, (19, 24, 42), C)
    for i in range(9):
        w.plate(c + S * (6.4 * i - 26) + UP * 19 + F * 20, UP, F, (5, 5, 15), W.BLUE if i % 2 else B)
    hoop(w, P(-30, 34, 340), F, UP, 16, 9, 9, 8, (C,), tilt=0)    # and a ring
    w.plate(P(-30, 34, 364), F, UP, (13, 13, 13), W.BLUE)
    for i in range(5):                                            # where it rumbles
        a = 0.5 * i
        w.part = "train"
        hoop(w, P(-52, -210 + 12 * i, 250), F, UP, 13 + 9 * i, 6 + 2 * i, 8, 7, (B,), tilt=0) if i < 3 else None


def glass(w):
    for j in range(-8, 9):
        for z in (12, 500):
            w.part = "frame"
            w.plate(P(30, 47 * j, z), F, S, (24, 27, 46), C if j % 3 else W.BLUE)
    for h in range(11):
        for y in (-400, -134, 134, 400):
            w.part = "frame"
            w.plate(P(30, y, 36 + 44 * h), F, UP, (22 if abs(y) == 400 else 8, 27 if abs(y) == 400 else 9, 43), C if h % 3 else W.BLUE)
    for z in (178, 340):
        for j in range(-8, 9):
            w.part = "frame"
            w.plate(P(30, 47 * j, z), F, S, (7, 8, 45), W.BLUE)
    for e in (-1, 1):                                             # and it is looking the other way
        w.part = "face"
        c = P(-20, 56 * e, 452)
    c = P(-60, 0, 470)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + S * 34 * e + F * 26 + UP * 18, F, UP, (31, 13, 38), W.BLUE)
        w.plate(c + S * 34 * e + F * 36 + UP * 28, F, UP, (13, 9, 14), B)
        w.plate(c + S * 38 * e + F * 24 + UP * 50, F, W.unit(S * e - UP * 0.5), (10, 13, 38), B)
        for i in range(4):                                        # hands on top of it
            w.plate(P(48, (212 + 17 * i) * e, 506), F, UP, (14, 14, 46), A)
    for i in range(-2, 3):
        w.plate(c + S * 13 * i + F * 26 - UP * (14 + 2.4 * i * i), F, W.unit(S), (9, 13, 13), B)


def doctor(w):
    c, d, f, s = at_(0.60, 96, 0)
    w.part = "coat"
    person(w, c, d, W.unit(-f), W.BLUE, B, (1.0, 2.0), 2.5)
    for i in range(10):                                           # round his neck
        a = math.pi * i / 9
        w.part = "tube"
        w.plate(c + d * (196 - 48 * math.sin(a)) - f * 44 + s * 40 * math.cos(a), f, W.unit(-s * math.sin(a) - d * math.cos(a)), (8, 8, 17), C)
    w.part = "tube"
    hoop(w, c + d * 136 - f * 46, f, d, 13, 7, 9, 8, (C,), tilt=0)
    c, d, f, s = at_(0.66, -150, 0)                               # the chart, with letters on
    for j in range(-2, 3):
        for h in range(6):
            w.part = "chart"
            w.plate(c + s * 33 * j + d * (62 + 38 * h), f, d, (32, 10, 37), W.BLUE)
    for h, m in ((5, 1), (4, 2), (3, 3), (2, 4), (1, 5)):
        for i in range(m):
            z = (i - (m - 1) / 2) * 138 / max(2, m)
            u = 26 - 3.4 * (5 - h)
            q = c + s * z + d * (62 + 38 * h) - f * 10
            w.part = "letter"
            w.plate(q - s * u * 0.4, f, d, (u * 0.24, 7, u), B)
            for x in (-1, 0, 1):
                w.plate(q + d * u * 0.40 * x + s * u * 0.12, f, s, (u * 0.2, 7, u * 0.74), B)
    for e in (-1, 1):
        w.part = "frame"
        w.plate(c + s * 60 * e + d * 22, f, d, (10, 10, 44), C)
    for k in range(6):                                            # next, please
        c, d, f, s = at_(1.05 + 0.26 * k, 60 * (-1) ** k, 0)
        c = d * (R + 12)
        r0 = 66 - 5 * k
        for h in range(4):
            q = (h + 0.5) / 4
            r = r0 * (1 - q * q) + 6
            w.part = "patient"
            hoop(w, c + d * (10 + 1.2 * r0 * q), d, f, r, max(5, round(math.tau * r / 38)), r0 * 0.46, 13, ((C, B, A)[k % 3], (C, B, A)[k % 3], W.BLUE), tilt=0.45 + 0.6 * q)
        for e in (-1, 1):
            w.part = "eye"
            w.plate(c + d * r0 * 0.72 - f * (r0 * 0.82) + s * 15 * e, f, d, (14, 11, 18), B if k % 3 != 1 else W.BLUE)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -0.75 < t < 0.85 and abs(y) < 420 or 0.8 < t < 2.6 and abs(y) < 160

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 2 % 3], (B, C, C)[k // 2 % 3], 1 + k % 2, 0.95, A)
        else:
            for h, r in ((0, 28), (1, 21), (2, 13)):
                w.part = "tree"
                hoop(w, c + d * (34 + 26 * h), d, f, r, 7 - h, 28, 9, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 0.0 < t < 2.7 and abs(y) < 420:
            return ("lino", B if (i // 2 + h) % 2 else W.BLUE, False, 0)
        return ("land", ((C if d @ UP > -0.4 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(5 * lat + math.sin(3 * q))) < 0.35 else ((B if lat > 0 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    inside(w)
    glass(w)
    hill(w)
    doctor(w)
    rest(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="cloud")
    land.first(w, "eye", "letter", "tube", "badger", "train", "chart", "tunnel", "frame", "coat", "patient", "window", "door", "house", "roof", "tree", "hill", "lino", "land", "core", "core")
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
    "whole": look(F * 960 + UP * 820 + S * 300, UP * 620, 106, UP),
    "glass": look(P(470, -60, 270), P(0, 0, 250), 104, UP),
    "close": look(P(150, 130, 190), P(-40, 10, 150), 108, UP),
    "inside": look(P(120, -330, 330), P(-30, 60, 170), 108, UP),
    "doctor": look(at_(1.12, -40, 270)[0], at_(0.55, 40, 170)[0], 106, at_(0.9)[1]),
    "next": look(at_(2.55, 40, 190)[0], at_(1.5, 0, 60)[0], 106, at_(2.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Tendrils", "cytoplasm": ("Pockets", "layers"), "sky": "Onetoplease"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Space", 2), ("Carnotaurus", "Mass", 2), ("Ankylosaur", "Time", 2), ("Parasaurolophus", "Charge", 2), ("Bison", "Space", 2))]
HIVES = []

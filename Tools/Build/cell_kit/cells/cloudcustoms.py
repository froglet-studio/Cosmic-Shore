"""Clouds coming through a customs shed with their bags open
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cloudcustoms"
SEED = 4879
NAME = "It Is Only Drizzle, for Personal Use"
DESCRIPTION = "Clouds come through the customs shed one at a time with their bags open. Anything to declare. This one says that it is only a bit of drizzle for personal use."
ORIGIN = {
    "maker": "a customs shed, for weather",
    "today": "one long low table",
    "needs": "everybody to open their bags",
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


def cloud(w, c, u, f, k, hue, sad=0):
    s = np.cross(u, f)
    for m, (x, z, r) in enumerate(((0, 0, 66), (74, -14, 46), (-74, -12, 48), (30, 46, 50), (-36, 44, 44))):
        n = max(3, round(math.pi * r * k / 40))
        orb(w, c + (s * x + u * z - f * (7 * (m > 0))) * k, u, f, r * k, ((hue, hue, W.BLUE), (hue,)), "cloud", n, 40 * k)
    for e in (-1, 1):
        w.part = "face"
        w.plate(c + (W.unit(f + s * 0.34 * e + u * 0.16) * 76) * k, f, u, (13 * k, 10, 22 * k), W.BLUE if hue != A else B)
        w.plate(c + (W.unit(f + s * 0.17 * e - u * 0.24) * 76) * k, f, W.unit(s * e + u * (-0.5 if sad else 0.5)), (8 * k, 10, 21 * k), W.BLUE if hue != A else B)


def case(w, c, u, f, k, hue, lid, inside):
    """open, so that somebody can have a look"""
    s = np.cross(u, f)
    for e in (-1, 1):
        w.part = "bag"
        w.plate(c + f * 34 * k * e + u * 21 * k, f, s, (40 * k, 9, 104 * k), hue)
        w.plate(c + s * 57 * k * e + u * 21 * k, s, f, (40 * k, 9, 58 * k), hue)
    v = W.unit(u - f * 0.3)
    for e in (-1, 1):
        w.plate(c - f * 45 * k + u * 46 * k + v * 40 * k + s * 29 * k * e, W.unit(np.cross(s, v)), v, (56 * k, 10, 78 * k), hue if lid else W.BLUE)
    if inside == 0:                                               # it is only a bit of drizzle
        for m in range(13):
            w.part = "wet"
            w.plate(c + u * (52 + 17 * (m % 4)) * k + s * 8 * (m - 6) * k + f * (18 * math.sin(2.1 * m)) * k, f, W.unit(u + s * 0.2), (6 * k, 6, 15 * k), A)
    elif inside == 1:                                             # it does not know how that got in there
        for m in range(4):
            w.part = "wet"
            w.plate(c + u * (54 + 34 * m) * k + s * (13 * (-1) ** m) * k, f, W.unit(u + s * 0.9 * (-1) ** m), (15 * k, 9, 40 * k), C)
    elif inside == 2:                                             # hail, and they are counting it
        for m in range(12):
            w.part = "wet"
            w.plate(c + u * (46 + 15 * (m // 6)) * k + s * 16 * (m % 6 - 2.5) * k + f * (11 * (-1) ** m) * k, u, f, (13 * k, 13 * k, 13 * k), W.BLUE)
    else:                                                         # and somebody else's hat
        for h, r in enumerate((30, 17)):
            w.part = "wet"
            hoop(w, c + u * (54 + 18 * h) * k, u, f, r * k, 9, 18 * k, 9, (B if hue != B else C,), tilt=(1.45, 0.1)[h], off=h)


def rest(w):
    n = 26
    for i in range(n):                                            # one long low table
        x = 40 * (i - (n - 1) / 2)
        d = W.unit(P(x, 0, low(x, 0)))
        f = turned(d, F)
        s = np.cross(d, f)
        for m in range(3):
            w.part = "table"
            w.plate(d * (R + 74) + s * 40 * (m - 1), d, f, (39, 13, 39), (B if m != 1 else W.BLUE) if i % 5 else B)
        if i % 3 == 0:
            for e in (-1, 1):
                w.part = "table"
                w.plate(d * (R + 42) + s * 46 * e, f, d, (15, 15, 50), B)
    for i in range(7):
        x = 128 * (i - 3)
        d = W.unit(P(x, 0, low(x, 0)))
        f = turned(d, F)
        s = np.cross(d, f)
        case(w, d * (R + 84), d, -s, 1.0, (C, A, B)[i % 3], 1, (0, 2, 1, 0, 3, 1, 2)[i])
        w.part = "folk"                                           # a very serious man at each one
        dd = W.unit(d * R + s * 118)
        person(w, dd * (R + 12), dd, turned(dd, -s), B, A, ((1.2, 1.2), (0.4, 2.0), (1.5, 0.3))[i % 3], 1.75)
        d2 = W.unit(d * R - s * 178)                              # anything to declare
        cloud(w, d2 * (R + 108), d2, turned(d2, s), 0.92, (C, A)[i % 2], i % 3 == 2)
    for i in range(15):                                           # and they go back out of the door, round the world
        a = 1.12 + 0.235 * i
        d = W.unit(UP * math.cos(a) - S * math.sin(a) + F * 0.18 * math.sin(2.2 * i))
        g = turned(d, UP)
        if d @ UP < 0 and d @ S > 0:
            g = turned(d, -S)
        q = np.cross(d, g)
        k = 0.82 + 0.13 * (i % 3)
        cloud(w, d * (R + 100), d, g, k, (A, C, B)[i % 3], i % 4 == 1)
        c = d * (R + 26) + q * 112
        for e in (-1, 1):
            w.part = "bag"
            w.plate(c + g * 13 * e + d * 20, g, q, (44, 9, 58), (C, B, A)[i % 3])
            w.plate(c + q * 32 * e + d * 20, q, g, (44, 8, 18), (C, B, A)[i % 3])
        w.plate(c + d * 50, g, q, (9, 8, 26), W.BLUE)
    for i in range(9):                                            # the shed, with a good high roof
        x = 118 * (i - 4)
        d = W.unit(P(x, 0, low(x, 0)))
        f = turned(d, F)
        s = np.cross(d, f)
        for e in (-1, 1):
            v = W.unit(d * R + s * 272 * e)
            for h in range(7):
                w.part = "shed"
                w.plate(v * (R + 8) + d * (26 + 45 * h), f, d, (27, 27, 43), C if h % 3 else W.BLUE)
            t0 = v * (R + 8) + d * 338
            t1 = d * float(t0 @ d) + d * 128
            for m in range(7):
                w.part = "shed"
                w.plate(t0 + (t1 - t0) * (m + 0.55) / 7, f, W.unit(t1 - t0), (25, 25, float(np.linalg.norm(t1 - t0)) / 7 * 0.95), C if m % 3 else W.BLUE)
            for m in range(2):
                if i < 8 and (i + m) % 2:
                    w.part = "roofing"
                    q = t0 + (t1 - t0) * (0.27 + 0.42 * m) + f * 58
                    w.plate(q + d * 16, W.unit(np.cross(f, t1 - t0)) * (1 if e < 0 else -1), f, (112, 9, 86), W.BLUE)
        for h in range(3):                                        # lamps
            w.part = "lamp"
            w.plate(d * (R + 398 - 30 * h), f, d, (6, 6, 28), W.BLUE)
        hoop(w, d * (R + 306), d, f, 30, 9, 23, 9, (B,), tilt=0.7)
    for e in (-1, 1):                                             # the red way out, and the green way out
        d = W.unit(F * math.sin(1.22) * e + UP * math.cos(1.22))
        f = turned(d, UP)
        s = np.cross(d, f)
        for h in range(8):
            for a in (-1, 1):
                w.part = "gate"
                w.plate(d * (R + 34 + 44 * h) + s * 128 * a, f, d, (37, 37, 42), (B, A)[e > 0])
        for m in range(9):
            w.part = "gate"
            w.plate(d * (R + 390) + s * 40 * (m - 4), d, s, (37, 37, 39), (B, A)[e > 0] if m % 2 else W.BLUE)
        for m in range(5):
            w.part = "gate"
            w.plate(d * (R + 442) + s * (31 * (m - 2)), f, W.unit(s + d * (0.8 if m < 2 else (0 if m == 2 else -0.8))), (15, 13, 44), C)

    def clear(d, x, z):
        return d @ UP > 0.5 or abs(d @ F) < 0.40 or abs(d @ F) > 0.86

    def put(k, d, x, z):                                          # everything that they have had to keep
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * (rise(d) + 4)
        s = np.cross(d, f)
        if k % 3 == 2:
            hs(w, c, d, f, (B, W.BLUE)[k % 2], C, 1, 1.0, A)
            return
        for h in range(3):
            for e in (-1, 1):
                w.part = "kept"
                w.plate(c + f * (21 - 3 * h) * e + d * (20 + 41 * h) + s * 9 * math.sin(k + 2 * h), f, s, (37, 10, 76 - 9 * h), (A, C, B)[(k + h) % 3])
                w.plate(c + s * ((38 - 5 * h) * e + 9 * math.sin(k + 2 * h)) + d * (20 + 41 * h), s, f, (37, 9, 30 - 6 * h), (A, C, B)[(k + h) % 3])
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((W.BLUE if (i + h) % 2 else A) if d @ UP > 0.72 else ((A if (h // 3) % 2 else B))) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "barrel", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "face", "wet", "folk", "bag", "cloud", "table", "lamp", "gate", "shed", "kept", "window", "door", "house", "roof", "roofing", "tree", "land", "core", "core")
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
    "whole": look(P(520, -620, 520), P(0, 0, 150), 108, UP),
    "table": look(P(-430, -60, 200), P(330, -20, 80), 110, UP),
    "declare": look(P(-137, 10, 243), P(-197, -190, 90), 110, UP),
    "queue": look(W.unit(-S * 0.62 + UP * 0.72) * (R + 250) + F * 60, W.unit(-S * 1.0 - UP * 0.5) * (R + 60), 110, -S),
    "gate": look(P(330, 0, 170), W.unit(F * math.sin(1.22) + UP * math.cos(1.22)) * (R + 240), 108, UP),
    "back": look(W.unit(-UP * 0.75 - S * 0.62) * (R + 250), W.unit(-UP + S * 0.45) * (R + 60), 110, -UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Blowintothisend", "cytoplasm": ("Puddle", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tipula", "Mass", 4), ("Quetzalcoatlus", "Space", 2), ("Drongo", "Charge", 4), ("Merops", "Time", 4), ("Archaeopteryx", "Time", 4))]
HIVES = []

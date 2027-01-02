"""The night arriving early at a town that is still in the bath
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nightearly"
SEED = 4915
NAME = "You Said Eight"
DESCRIPTION = "The night has come and it is only ten to. The town is not dressed. The street lamps have still got a towel on. You said eight, says the night, on the step, with a bottle and some stars."
ORIGIN = {
    "maker": "a night, with a bottle in a bag",
    "today": "a town, in the bath",
    "needs": "ten minutes, that nobody had",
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


def rest(w):
    n = 30                                                        # the bath
    for h in range(4):
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            k = 1 + 0.085 * h
            x, y = 236 * math.cos(a) * k, 156 * math.sin(a) * k
            o = W.unit(F * math.cos(a) / 236 + S * math.sin(a) / 156)
            t = W.unit(-F * 236 * math.sin(a) + S * 156 * math.cos(a))
            w.part = "bath"
            w.plate(P(x - 60, y, 70 + 40 * h), W.unit(o - UP * 0.2), t, (39, 14, 52 * (0.72 + 0.28 * abs(math.sin(a)) + 0.1 * abs(math.cos(a)))), W.BLUE if (i + h) % 6 else C)
    for i in range(34):
        a = math.tau * i / 34
        x, y = 236 * math.cos(a) * 1.36, 156 * math.sin(a) * 1.42
        w.part = "rim"
        w.plate(P(x - 60, y, 214), W.unit(UP + (F * math.cos(a) + S * math.sin(a)) * 0.3), W.unit(-F * 236 * math.sin(a) + S * 156 * math.cos(a)), (30, 17, 50), C)
    for ex in (-1, 1):
        for e in (-1, 1):
            x, y = -60 + 160 * ex, 104 * e
            for m in range(3):
                w.part = "foot"
                w.plate(P(x + 10 * ex * m, y + 8 * e * m, 40 - 26 * m), S, UP, (30 - 4 * m, 30, 27), C)
    for i in range(10):                                           # it is very warm, and it is up to the windowsills
        for j in range(7):
            x, y = 46 * (i - 4.5), 46 * (j - 3)
            if (x / 236) ** 2 + (y / 156) ** 2 < 1.12:
                w.part = "water"
                w.plate(P(x - 60, y, 168 + 5 * math.sin(i + 2 * j)), W.unit(UP + F * 0.12 * math.sin(i) + S * 0.1 * math.cos(j)), F, (44, 11, 44), A if (i * 3 + j) % 5 else W.BLUE)
    hx = ((-190, -40), (-150, 62), (-84, -78), (-60, 20), (10, 84), (34, -40), (104, 24))
    for i, (x, y) in enumerate(hx):                               # the town is not dressed
        hs(w, P(x - 40, y, 172), UP, W.unit(F * math.cos(i) + S * math.sin(i)), (B, C, B, C, B, C, B)[i], (C, B)[i % 2], 1 + (i % 3 == 0), 0.92, A)
    c = P(-60, -10, 176)
    for h in range(8):                                            # and the church has got shampoo in its eyes
        w.part = "tower"
        hoop(w, c + UP * (16 + 30 * h), UP, F, 27, 6, 28, 12, (B, B, W.BLUE), tilt=0, off=h % 2)
    puff(w, c + UP * 272, UP, F, 46, W.BLUE, "foam", 4, 0.9, 34, W.BLUE)
    for i, (x, y, r) in enumerate(((-250, 10, 34), (-120, -116, 38), (60, 116, 36), (120, -84, 34), (-20, 96, 26), (150, 30, 28), (-160, 104, 28))):
        puff(w, P(x - 40, y, 192), UP, F, r, W.BLUE, "foam", 11 + i, 0.8, 22, A)
    for m in range(9):                                            # the taps
        a = math.pi * m / 8
        w.part = "tap"
        w.plate(P(-430 + 60 * (1 - math.cos(a)), 0, 270 + 44 * math.sin(a)), W.unit(-F * math.cos(a) + UP * math.sin(a)), W.unit(F * math.sin(a) + UP * math.cos(a)), (24, 24, 24), C)
    for m in range(6):
        w.part = "tap"
        w.plate(P(-430, 0, 250 - 34 * m), F, UP, (24, 24, 33), C if m % 2 else W.BLUE)
    for e in (-1, 1):
        for m in range(4):
            a = math.pi * m / 4
            w.part = "tap"
            w.plate(P(-420, 62 * e, 262), UP, F * math.cos(a) + S * math.sin(a), (12, 12, 62), C if e > 0 else A)
        w.plate(P(-420, 62 * e, 236), F, UP, (14, 14, 40), W.BLUE)
    dx = 296                                                      # the door, and it is open about this much
    for e in (-1, 1):
        for h in range(11):
            w.part = "frame"
            w.plate(P(dx, 128 * e, 14 + 42 * h), F, UP, (34, 24, 41), C if h % 4 else W.BLUE)
    for j in range(7):
        w.part = "frame"
        w.plate(P(dx, 44 * (j - 3), 480), F, S, (34, 24, 43), C)
    dv = W.unit(-F * 0.9 + S * 0.45)
    for i in range(5):
        for h in range(10):
            w.part = "door"
            w.plate(P(dx - 6, 114, 30 + 43 * h) + dv * 46 * (i + 0.5), np.cross(UP, dv), UP, (45, 12, 42), A if (i in (0, 4) or h in (0, 5, 9)) else W.BLUE)
    w.part = "tap"
    w.plate(P(dx - 6, 114, 220) + dv * 200 + np.cross(UP, dv) * 16, UP, dv, (15, 15, 15), C)
    nb = P(424, -6, low(424, 0) + 20)                             # and here is the night, on the step
    for h in range(13):
        r = (120, 112, 106, 100, 95, 92, 90, 89, 90, 92, 92, 84, 56)[h]
        w.part = "night"
        hoop(w, nb + UP * (18 + 37 * h), UP, F, r, max(6, round(math.tau * r / 38)), 39, 15, (B,), tilt=0.08 if h < 11 else 0.7, off=h % 2)
    nh = nb + UP * 538
    g = W.unit(-F - UP * 0.12)
    orb(w, nh, UP, g, 62, ((B,), (B, B, W.BLUE)), "night", 6, 30)
    for e in (-1, 1):
        w.part = "face"
        w.plate(nh + W.unit(g + S * 0.38 * e + UP * 0.14) * 75, g, UP, (19, 10, 26), W.BLUE)
        w.plate(nh + W.unit(g + S * 0.36 * e + UP * 0.08) * 84, g, UP, (9, 9, 12), C)
        w.plate(nh + W.unit(g + S * 0.4 * e + UP * 0.5) * 75, g, W.unit(S * e + UP * 0.35), (8, 11, 28), C)
    w.part = "face"
    w.plate(nh + W.unit(g - UP * 0.42) * 75, g, W.unit(S + UP * 0.14), (9, 11, 30), C)
    for m in range(15):                                           # with its best moon on, as a hat
        a = -2.2 + 4.4 * m / 14
        o = UP * math.cos(a + 0.5) + S * math.sin(a + 0.5)
        q = 1 - (a / 2.5) ** 2
        w.part = "moon"
        w.plate(nh + UP * 88 + o * 36, F, np.cross(F, o), (22 * q + 6, 16, 14), C)
    for e in (-1, 1):
        tube(w, [nb + UP * 420 + S * 86 * e, nb + UP * 330 + S * 122 * e - F * 40, nb + UP * 300 + S * 62 * e - F * 112], 19, (B, W.BLUE), "nightarm", 28)
    for h in range(5):                                            # a bottle
        r = (21, 21, 20, 11, 10)[h]
        w.part = "bottle"
        hoop(w, nb + UP * (290 + 24 * h) + S * 60 - F * 132, UP, F, r, 6, 23, 8, (A,) if h < 4 else (C,), tilt=(0, 0, 0.4, 0, 0)[h], off=h % 2)
    for i in range(7):                                            # and some stars, in paper
        a = -0.6 + 0.2 * i
        v = W.unit(UP + S * math.sin(a) * 0.8 - F * 0.25 * (i % 2))
        k = nb + UP * 300 - S * 62 - F * 132
        w.part = "stem"
        w.plate(k + v * 44, F, v, (5, 5, 82), W.BLUE)
        for m in range(5):
            t = math.tau * m / 5
            o = v * math.cos(t) + np.cross(F, v) * math.sin(t)
            w.part = "star"
            w.plate(k + v * (102 + 22 * (i % 3)) + o * 13, F, o, (9, 8, 19), C if i % 2 else W.BLUE)
    for i in range(120):                                          # it has brought all of this with it
        a = 2.399 * i
        z = 1 - 1.35 * (i + 0.5) / 120
        ax = W.unit(F - UP * 0.25)
        o = turned(ax, S)
        q = np.cross(ax, o)
        d = W.unit(ax * z + (o * math.cos(a) + q * math.sin(a)) * math.sqrt(max(0, 1 - z * z)))
        if d @ UP > 0.80:
            continue
        f = turned(d, UP + S * math.sin(i))
        for m in range(3):
            t = math.pi * m / 3
            w.part = "star"
            w.plate(d * (R + 44 + 3 * m), d, f * math.cos(t) + np.cross(d, f) * math.sin(t), (6, 6, 20 + 12 * (i % 3)), C if i % 4 else W.BLUE)
    for i in range(9):                                            # the street lamps have still got a towel on
        a = 1.05 + 0.52 * i
        r = 0.86
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        f = turned(d, UP)
        for h in range(5):
            w.part = "lamp"
            w.plate(d * (R + 34 + 32 * h), f, d, (12, 12, 31), W.BLUE)
        w.part = "lamp"
        hoop(w, d * (R + 212), d, f, 19, 6, 28, 9, (W.BLUE, A), tilt=0.2)
        for h in range(2):
            w.part = "towel"
            hoop(w, d * (R + 88 + 32 * h), d, f, 26 - 3 * h, 6, 31, 9, (C, W.BLUE) if i % 2 else (A, W.BLUE), tilt=0.2, off=h)

    def clear(d1, x, z):
        return d1 @ UP > 0.60 or d1 @ F > 0.10

    def put(k, d1, x, z):                                         # it is still the afternoon round here
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 != 2:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k % 4 % 3], C, 1 + k % 3 // 2, 1.0, (A, C)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)

    def paint(d1, i, h):
        if d1 @ W.unit(F - UP * 0.25) > -0.34 and d1 @ UP < 0.86:
            return ("land", B if (i * 3 + h) % 9 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (A if (h // 3) % 2 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "star", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="duck")
    land.first(w, "face", "star", "stem", "bottle", "moon", "foam", "towel", "lamp", "tap", "tower", "window", "door", "roof", "house", "foot", "frame", "nightarm", "night", "rim", "bath", "water", "tree", "land", "core", "core")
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
    "whole": look(P(-120, -760, 430), P(120, 0, 200), 110, UP),
    "bath": look(P(-330, 330, 430), P(-40, 0, 190), 106, UP),
    "step": look(P(60, -70, 330), P(420, 0, 330), 108, UP),
    "night": look(P(660, 330, 420), P(330, 0, 280), 110, UP),
    "edge": look(P(230, 40, 480), P(-140, 0, 210), 108, UP),
    "brought": look(at_(1.3, 160, 330)[0], at_(1.9, -60, 20)[0], 112, at_(1.3)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Neverputmuchin", "cytoplasm": ("Puddle", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SeaAngel", "Mass", 4), ("Opabinia", "Space", 4), ("MoonMoth", "Charge", 4), ("StarMole", "Time", 4), ("Tomopteris", "Time", 4))]
HIVES = []

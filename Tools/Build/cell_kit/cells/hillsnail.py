"""A hill that carries its village on its back like a snail and has set off
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillsnail"
SEED = 4931
NAME = "We Have Got a Different View Again"
DESCRIPTION = "The hill sets off a little after ten with the village on its back. It has done forty yards since the harvest. We have got a different view again, says the woman at the end house."
ORIGIN = {
    "maker": "a hill, in no hurry",
    "today": "a village, that was asleep at the time",
    "needs": "a lettuce, a long way off",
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
    a, z = 0.0, 96.0
    for i in range(140):                                          # round and round and then you are at the church
        q = (z - 96) / 318
        r = 252 * max(0.001, 1 - q) ** 0.72
        if r < 44:
            break
        a += 52 / r
        z += 68 * 52 / (math.tau * r)
        o = F * math.cos(a) + S * math.sin(a)
        v = np.cross(UP, o)
        c = P(-20, 0, z)
        w.part = "shell"
        L = 50
        w.plate(c + o * r, W.unit(o + UP * 0.35), v, (62, 16, L), B if i % 7 else W.BLUE)
        w.part = "street"
        w.plate(c + o * (r - 20) + UP * 32, UP, v, (46, 12, L), C if i % 5 else W.BLUE)
        if i % 5 == 2 and q < 0.90:
            hs(w, c + o * (r - 34) + UP * 34, UP, o, (W.BLUE, C, W.BLUE)[i // 5 % 3], (C, A, A)[i // 5 % 3], 1, 0.66, A)
        elif i % 5 == 0 and q < 0.92:
            for h in range(2):
                w.part = "tree"
                hoop(w, c + o * (r - 12) + UP * (52 + 18 * h), UP, F, 15 - 5 * h, 5, 20, 7, (A,), tilt=0.5, off=h)
        if i % 9 == 4:
            w.part = "lamp"
            w.plate(c + o * (r + 6) + UP * 62, o, UP, (6, 6, 46), W.BLUE)
            w.plate(c + o * (r + 6) + UP * 92, o, UP, (15, 15, 15), C)
    for h in range(4):
        w.part = "church"
        hoop(w, P(-20, 0, 424 + 30 * h), UP, F, 25 - 6 * max(0, h - 1), 6 if h < 3 else 4, 29, 9, (W.BLUE, C) if h < 2 else (C,), tilt=0.35 * (h > 1), off=h % 2)
    for i in range(33):                                           # and this is the part that does the walking
        t = -0.84 + 0.049 * i
        half = 96 * math.sin(math.pi * min(1, max(0.12, (t + 1.0) / 1.9))) ** 0.7
        for j in range(9):
            b_ = math.pi * (j + 0.5) / 9
            p, d, f, s = at_(t, half * math.cos(b_), 20 + (72 + 9 * math.sin(3 * i)) * math.sin(b_))
            w.part = "body"
            w.plate(p, W.unit(d * math.sin(b_) + s * math.cos(b_)), f, (math.pi * half / 9 * 0.95, 14, 28), A if (i + j) % 6 else W.BLUE)
    p, d, f, s = at_(0.80, 0, 60)
    q = [p, p + d * 70 + f * 20, p + d * 136 + f * 58]
    tube(w, q, 56, (A, A, W.BLUE), "body", 34)
    hd = q[-1] + d * 30 + f * 30
    orb(w, hd, d, f, 66, ((A,), (A, A, W.BLUE)), "body", 6, 32)
    for e in (-1, 1):
        b0 = hd + d * 56 + s * 30 * e
        tube(w, [b0, b0 + d * 70 + s * 24 * e, b0 + d * 126 + s * 60 * e + f * 26], 11, (A, W.BLUE), "body", 17)
        c = b0 + d * 148 + s * 64 * e + f * 34
        orb(w, c, d, f, 31, ((W.BLUE,), (W.BLUE,)), "eye", 5, 21)
        w.part = "eye"
        w.plate(c + W.unit(f + d * 0.1) * 40, f, d, (20, 11, 24), C)
        w.plate(hd + d * 6 + s * 44 * e + f * 62, W.unit(f + s * e * 0.6), W.unit(s * e - f * 0.4 + d * 0.3), (9, 12, 24), C)
        tube(w, [hd - d * 26 + s * 26 * e + f * 50, hd - d * 42 + s * 40 * e + f * 92], 8, (A,), "body", 13)
    w.part = "eye"
    w.plate(hd - d * 6 + f * 79, f, s, (9, 12, 52), C)
    for i in range(52):                                           # this is all since the harvest
        t = -0.92 - 0.062 * i
        for j in range(3):
            p, d, f, s = at_(t, 46 * (j - 1) + 62 * math.sin(2.2 * (t + 0.92)), 23)
            if d @ UP < -0.97:
                continue
            w.part = "trail"
            w.plate(p, W.unit(d + f * 0.12 * (-1) ** (i + j)), f, (44, 7, 30), W.BLUE if (i + j) % 3 else C)
    for i in range(7):                                            # somebody puts a stick in every Monday
        t = -1.05 - 0.23 * i
        p, d, f, s = at_(t, 128 + 62 * math.sin(2.2 * (t + 0.92)), 0)
        for m in range(3):
            w.part = "stick"
            w.plate(p + d * (34 + 34 * m), f, d, (9, 9, 33), B if m % 2 else W.BLUE)
        w.plate(p + d * 128 + s * 22, f, s, (30, 8, 50), C if i % 2 else B)
        if i < 3:                                                 # the milk, trying to catch up
            w.part = "folk"
            person(w, p - s * 74 + d * 24, d, f, (B, C, A)[i], (C, W.BLUE, B)[i], (2.2, 0.6), 1.15)
    ld = at_(2.05, 0, 0)                                          # that is what it can smell
    for h in range(3):
        for i in range(9):
            a = math.tau * (i + 0.5 * (h % 2)) / 9
            o = ld[2] * math.cos(a) + ld[3] * math.sin(a)
            g = 0.30 + 0.38 * h
            w.part = "lettuce"
            w.plate(ld[1] * (R + 54 + 30 * h) + o * (118 - 40 * h), W.unit(ld[1] * math.cos(g) * 0.7 + o * -0.6 * math.sin(g) + ld[1] * 0.2), W.unit(o + ld[1] * (0.5 + 0.7 * h)), (62 - 14 * h, 11, 74 - 10 * h), C if (i + h) % 3 else W.BLUE)
    orb(w, ld[1] * (R + 92), ld[1], ld[2], 44, ((C,), (C, W.BLUE)), "lettuce", 5, 30)

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        y = float(d1 @ S) * R
        return d1 @ UP > 0.80 or 0 < t < 1.35 and abs(y) < 150 or t < -0.7 and abs(y - 62 * math.sin(2.2 * (t + 0.92))) < 172 or d1 @ ld[1] > 0.92

    def put(k, d1, x, z):                                         # these ones stay where you put them
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 4 == 0:
            for h in range(5):
                r = 66 * math.cos(0.29 * h)
                w.part = "hill"
                hoop(w, c1 + d1 * (16 + 25 * h), d1, f1, r, max(5, round(math.tau * r / 38)), 29, 13, (B, B, W.BLUE) if h % 2 else (B, C), tilt=0.2 + 0.24 * h, off=h % 2)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 112, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (B if (h // 3) % 2 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "house", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="post")
    land.first(w, "eye", "lamp", "folk", "stick", "church", "window", "door", "house", "roof", "tree", "street", "shell", "body", "lettuce", "trail", "hill", "land", "core", "core")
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
    "whole": look(P(330, -860, 330), P(40, 0, 130), 106, UP),
    "face": look(at_(1.35, -190, 230)[0], at_(0.80, 0, 230)[0], 108, at_(0.9)[1]),
    "street": look(P(190, -330, 330), P(-20, 0, 230), 106, UP),
    "top": look(P(-60, -250, 620), P(-10, 0, 330), 108, UP),
    "trail": look(at_(-1.5, 60, 250)[0], at_(-0.6, 0, 130)[0], 110, at_(-1.1)[1]),
    "lettuce": look(at_(1.45, 160, 330)[0], at_(2.05, 0, 60)[0], 106, at_(1.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Hedgerow", "clumps"), "sky": "Vigil"}
FLORA = [
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Protoceratops", "Charge", 2), ("Styracosaurus", "Space", 2), ("Manis", "Time", 4), ("Tyrannosaurus", "Mass", 2), ("Rupicola", "Time", 4))]
HIVES = []

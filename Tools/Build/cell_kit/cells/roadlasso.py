"""A cowboy lassoing a runaway road that does not want to go to town.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "roadlasso"
SEED = 4865
NAME = "Whoa, He Says, to a Road"
DESCRIPTION = "It got out last night, and it has been all over the hills with its lines flying. Whoa, he says, to a road. He has got a rope round the end with the roundabout. There is a bus on it that was only going to the shops."
ORIGIN = {
    "maker": "a road that has got out",
    "today": "a very long rope",
    "needs": "somebody to stand at the gate",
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
    return R + 16 + 12 * math.sin(5 * float(d @ F) + 4 * float(d @ S))


def lane(t):
    """where the road has got to: it starts on the ground and it does not stay there"""
    a = -2.3 + 5.4 * t
    y = 0.42 * math.sin(2.7 * a + 0.6) + 0.10 * math.sin(6 * a)
    d = W.unit(UP * math.cos(a) + F * math.sin(a) + S * y)
    up = smooth(0.18, 0.44, t)
    r = R + 34 + up * (150 + 118 * math.sin(17 * t + 0.4)) + 130 * smooth(0.80, 1.0, t)
    return d * r


def horse(w, c, u, f, k):
    s = np.cross(u, f)
    b = c + u * 122 * k
    for m in range(5):
        w.part = "horse"
        hoop(w, b + f * (-66 + 33 * m) * k + u * (4 if m in (0, 4) else 0) * k, f, u, (34, 40, 38, 40, 34)[m] * k, 9, 32 * k, 12, (B, B, W.BLUE), tilt=0, off=m % 2)
    for e in (-1, 1):
        for q in (-1, 1):                                         # it has dug its heels in
            tube(w, [b + f * 58 * q * k + s * 23 * e * k - u * 20 * k, b + f * (58 * q + 24) * k + s * 25 * e * k - u * 68 * k, c + f * (58 * q + 44) * k + s * 25 * e * k + u * 8 * k], 12 * k, (B, W.BLUE), "horse", 13 * k)
    tube(w, [b + f * 74 * k + u * 16 * k, b + f * 104 * k + u * 78 * k], 23 * k, (B, B, W.BLUE), "horse", 20 * k)
    tube(w, [b + f * 96 * k + u * 90 * k, b + f * 158 * k + u * 66 * k], 18 * k, (B, W.BLUE), "horse", 17 * k)
    for e in (-1, 1):
        w.part = "horse"
        w.plate(b + f * 96 * k + u * 116 * k + s * 12 * e * k, f, u, (11 * k, 8, 25 * k), B)
    for m in range(5):
        w.part = "mane"
        w.plate(b + f * (66 + 9 * m) * k + u * (40 + 18 * m) * k, s, W.unit(u - f * 0.8), (15 * k, 8, 30 * k), C)
        w.plate(b - f * (92 + 11 * m) * k + u * (12 - 19 * m) * k, s, W.unit(u + f * 0.5), (17 * k, 9, 22 * k), C)


def rest(w):
    n = 150
    p = [lane(i / n) for i in range(n + 1)]
    ends = []
    for i in range(n):
        v = p[i + 1] - p[i]
        c = (p[i] + p[i + 1]) / 2
        d = W.unit(c)
        t = W.unit(v)
        s = np.cross(d, t)
        s = W.unit(s - d * 0.0)
        bank = 0.55 * math.sin(i / 7) * smooth(0.2, 0.4, i / n)
        u = W.unit(np.cross(t, s) + s * bank)
        s = np.cross(u, t)
        long = float(np.linalg.norm(v)) * 0.97
        for j in range(-2, 3):
            w.part = "road"
            w.plate(c + s * 33 * j, u, t, (31, 12, long), A if (i + j) % 7 else W.BLUE)
        for e in (-1, 1):
            w.part = "verge"
            w.plate(c + s * 87 * e + u * 7, u, t, (10, 17, long), C if i % 2 else W.BLUE)
        if i % 3 == 0:                                            # with its lines flying
            w.part = "line"
            fly = smooth(0.55, 0.95, i / n)
            w.plate(c + u * (14 + 46 * fly) + s * 21 * fly * math.sin(i), W.unit(u + s * fly * math.sin(i)), W.unit(t + u * fly * math.cos(i)), (11, 6, long * 1.5), C)
        if i % 11 == 5:
            for h in range(2):
                w.part = "sign"
                w.plate(c + s * 106 * (1 if i % 2 else -1) + u * (22 + 38 * h), t, u, (8, 8, 36), W.BLUE)
            w.plate(c + s * 106 * (1 if i % 2 else -1) + u * 94, t, u, (44, 9, 40), (C, B)[i % 2])
        ends.append((c, u, t, s))
    c, u, t, s = ends[-1]                                         # the end with the roundabout
    o = c + t * 118
    for q, r in enumerate((52, 84, 116)):
        k = round(math.tau * r / 40)
        for i in range(k):
            a = math.tau * (i + 0.5 * (q % 2)) / k
            v = t * math.cos(a) + s * math.sin(a)
            w.part = "road"
            w.plate(o + v * r, u, v, (math.tau * r / k * 0.96, 12, 30), A if (i + q) % 5 else W.BLUE)
    for h, r in enumerate((30, 20)):
        w.part = "sign"
        hoop(w, o + u * (14 + 27 * h), u, t, r, 7, 26, 10, (B, W.BLUE), tilt=0.4, off=h)
    for i, spd in ((70, 0), (98, 1)):                             # it was only going to the shops
        c, u, t, s = ends[i]
        c = c + s * 38 * (1 if spd else -1)
        for m in range(4):
            for e in (-1, 1):
                for h in range(2):
                    w.part = "bus"
                    w.plate(c + t * 34 * (m - 1.5) + s * 25 * e + u * (24 + 32 * h), s * e, u, (32, 8, 30), (B if spd else C) if h == 0 else W.BLUE)
            w.part = "bus"
            w.plate(c + t * 34 * (m - 1.5) + u * 76, u, t, (56, 9, 33), B if spd else C)
        for e in (-1, 1):
            w.plate(c + t * 71 * e + u * 40, t, u, (48, 8, 62), W.BLUE)
    c0, d, f, s0 = at_(1.72, 0.0, 0)                              # whoa, he says, to a road
    tail = ends[-1][0]
    b = d * (R + 24) + s0 * 170
    d = W.unit(b)
    f = turned(d, tail - b)
    s0 = np.cross(d, f)
    horse(w, b, d, f, 1.35)
    seat = b + d * 196 - f * 14
    w.part = "man"
    for e in (-1, 1):
        w.plate(seat + s0 * 38 * e - d * 8, s0 * e, W.unit(d + f * 0.6), (25, 21, 66), C)
        w.plate(seat + s0 * 44 * e - d * 52 - f * 6, s0 * e, d, (22, 19, 50), C)
        w.plate(seat + s0 * 46 * e - d * 82 + f * 12, d, f, (20, 13, 42), B)
    for h in range(3):
        w.part = "man"
        hoop(w, seat + d * (22 + 27 * h), d, f, 25 - 2 * h, 7, 26, 10, (A, W.BLUE), tilt=0, off=h % 2)
    orb(w, seat + d * 118, d, f, 20, ((W.BLUE,), (W.BLUE, C)), "man", 4, 16)
    for q, r in ((0, 44), (1, 22)):                               # his hat
        w.part = "man"
        hoop(w, seat + d * (134 + 14 * q), d, f, r, 10 - 3 * q, (9, 28)[q], (22, 10)[q], (C, C, W.BLUE), tilt=0)
    far = ends[-7][0]
    near = seat + d * 74 + f * 62
    for e in (-1, 1):
        tube(w, [seat + d * 82 + s0 * 25 * e, near + s0 * 6 * e], 9, (A, W.BLUE), "man", 11)
    k = max(8, round(float(np.linalg.norm(far - near)) / 30))
    for i in range(k):
        q0 = near + (far - near) * i / k + UP * 34 * math.sin(math.pi * i / k)
        q1 = near + (far - near) * (i + 1) / k + UP * 34 * math.sin(math.pi * (i + 1) / k)
        w.part = "rope"
        w.plate((q0 + q1) / 2, W.unit(np.cross(q1 - q0, S)), W.unit(q1 - q0), (10, 10, float(np.linalg.norm(q1 - q0)) * 0.96), C if i % 2 else W.BLUE)
    c, u, t, s = ends[-7]                                         # he has got it round the end
    for m in range(26):
        a = math.tau * m / 26
        o = s * math.cos(a) * 118 + u * math.sin(a) * 58
        g = W.unit(-s * math.sin(a) * 118 + u * math.cos(a) * 58)
        w.part = "rope"
        w.plate(c + o, W.unit(np.cross(t, g)), g, (13, 13, math.tau * math.hypot(118 * math.sin(a), 58 * math.cos(a)) / 26 * 0.93), C if m % 2 else W.BLUE)
    e0 = W.unit(p[0])                                             # and this is the gate that somebody left open
    v = W.unit(p[1] - p[0])
    s = np.cross(e0, v)
    for e in (-1, 1):
        for h in range(3):
            w.part = "gate"
            w.plate(e0 * (R + 40 + 50 * h) + s * 128 * e, v, e0, (24, 24, 48), B)
        for m in range(4):
            for h in range(3):
                w.part = "gate"
                q = W.unit(v * 0.9 + s * 0.4 * e)
                w.plate(e0 * (R + 44 + 42 * h) + s * 128 * e - q * (28 + 34 * m) , np.cross(q, e0), q, (11, 9, 33), B if h != 1 else W.BLUE)
    path = np.array([W.unit(x) for x in p])

    def clear(d, x, z):
        m = path @ d
        i = int(np.argmax(m))
        gap = math.acos(min(1.0, float(m[i]))) * R
        return gap < (190 if i < 62 else 70) or math.acos(min(1, float(d @ W.unit(b)))) * R < 230

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 4 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 8 == 0], C, 1 + k % 3 // 2, 1.0, A)
        elif k % 4 == 2:                                          # the sort of cactus there is out here
            s = np.cross(d, f)
            tube(w, [c, c + d * 104], 15, (A, A, W.BLUE), "cactus", 17)
            for e in (-1, 1):
                tube(w, [c + d * (46 + 9 * e), c + d * (50 + 9 * e) + s * 37 * e, c + d * (92 + 9 * e) + s * 39 * e], 10, (A, W.BLUE), "cactus", 12)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((C if math.sin(5 * float(d @ F) + 4 * float(d @ S)) > 0.1 else B) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 5) % 2 else B) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "cactus", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "man", "rope", "mane", "line", "sign", "bus", "horse", "gate", "road", "verge", "cactus", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(-60, 1010, 420), P(60, 0, 60), 106, UP),
    "ride": look(lane(0.56) + W.unit(lane(0.56)) * 74, lane(0.68), 112, W.unit(lane(0.6))),
    "whoa": look(at_(2.25, 420, 330)[0], at_(1.75, 130, 180)[0], 108, at_(2.0)[1]),
    "back": look(at_(1.95, 330, 240)[0], lane(0.93), 108, at_(1.7)[1]),
    "under": look(P(150, -240, 90), lane(0.52), 112, UP),
    "gate": look(lane(0.10) + W.unit(lane(0.10)) * 150, lane(0.0) + W.unit(lane(0)) * 60, 106, W.unit(lane(0.05))),
}
PARTS = {"nucleus": "Peel", "membrane": "Tendrils", "cytoplasm": ("Dig", "streams"), "sky": "Noneofyourbusiness"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Space", 4), ("Greyhound", "Mass", 4), ("WeaverBird", "Time", 4), ("Silverfish", "Space", 5), ("Fox", "Time", 2))]
HIVES = []

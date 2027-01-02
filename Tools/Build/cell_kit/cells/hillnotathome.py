"""A hill that has pulled its path up like a ladder and will not come to the door.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillnotathome"
SEED = 4856
NAME = "The Hill Is Not at Home to Visitors"
DESCRIPTION = "The hill has hung a notice on itself. It has pulled the path up like a ladder. There is somebody at the bottom with a cake, and he can hear that the wireless is on. It is a very good cake."
ORIGIN = {
    "maker": "a hill that would like some peace",
    "today": "one path, wound in",
    "needs": "somebody with a very good cake",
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
    return R + 14


BASE, TALL = 310, 400


def skin(z):
    """how wide the hill is at this height"""
    return BASE * math.sqrt(max(0.0, 1 - (z / TALL) ** 2)) * (1 + 0.05 * math.sin(z / 60))


def rest(w):
    rows = 12
    for h in range(rows):                                         # it is hollow, and it is in
        z0, z1 = TALL * math.sin(math.pi / 2 * h / rows) - 34 * (h == 0), TALL * math.sin(math.pi / 2 * (h + 1) / rows)
        z = (z0 + z1) / 2
        r0, r1 = skin(max(0, z0)), skin(z1)
        r = (r0 + r1) / 2
        n = max(7, round(math.tau * r / 47))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            q = (a + math.pi) % math.tau - math.pi
            back = abs(abs(q) - math.pi) * r
            side = abs(abs(q) - 1.4) * r
            if z < 196 and back < 92 or z < 150 and abs(q) * r < 62:          # the back door is open
                continue
            if 205 < z < 305 and 0.20 < abs(q) < 0.62:            # windows, for looking out of
                continue
            o = F * math.cos(a) + S * math.sin(a)
            t = W.unit(o * (r1 - r0) + UP * (z1 - z0))
            w.part = "hill"
            w.plate(P(0, 0, z) + o * r, np.cross(t, -F * math.sin(a) + S * math.cos(a)), t, (math.tau * r / n * 0.96, 17, math.hypot(r1 - r0, z1 - z0) * 0.96), W.BLUE if (3 * i + 5 * h) % 13 == 0 else A)
    for e in (-1, 1):                                             # it is looking round the edge of the curtains
        a = 0.41 * e
        o = F * math.cos(a) + S * math.sin(a)
        s = -F * math.sin(a) + S * math.cos(a)
        r = skin(255) + 4
        for m in range(3):
            w.part = "curtain"
            w.plate(P(0, 0, 252) + o * (r - 6 + 5 * (m % 2)) + s * (-44 + 27 * m * (1 if e > 0 else 0.8)) , o, UP, (25, 9, 96), C if m % 2 else B)
        orb(w, P(0, 0, 244) + o * (r - 14) + s * 36, UP, o, 21, ((W.BLUE,), (W.BLUE,)), "eye", 4, 17)
        w.part = "eye"
        w.plate(P(0, 0, 241) + o * (r + 12) + s * 36, o, UP, (17, 9, 19), B)
        w.part = "brow"
        for m in range(3):
            w.plate(P(0, 0, 326 + 7 * m * e) + o * (skin(326) + 12) + s * (-30 + 30 * m), o, s, (15, 11, 29), C)
    for m in range(6):                                            # a door, shut
        for h in range(3):
            w.part = "door"
            w.plate(P(BASE + 7, -50 + 20 * m, 27 + 46 * h), F, UP, (19, 11, 45), B if h != 1 or m % 5 else W.BLUE)
    w.part = "door"
    orb(w, P(BASE + 26, 34, 70), UP, F, 11, ((C,), (C,)), "door", 3, 11)
    for m in range(5):                                            # it has hung a notice on itself
        for h in range(2):
            w.part = "notice"
            w.plate(P(BASE + 36, -72 + 36 * m, 174 + 31 * h), F, S, (30, 9, 35), C if h == 0 or m not in (1, 3) else W.BLUE)
    for e in (-1, 1):
        for m in range(3):
            w.part = "notice"
            p0, p1 = P(BASE + 34, 76 * e, 222), P(280, 8 * e, 300)
            w.plate(p0 + (p1 - p0) * (m + 0.5) / 3, F, W.unit(p1 - p0), (5, 5, 34), W.BLUE)
    for i in range(38):                                           # the path, pulled up, and wound round the top of it
        a = 0.62 * i / (1 + i / 60) + 0.4
        z = 396 + 2.4 * i
        r = 92 - 1.1 * i
        o = F * math.cos(a) + S * math.sin(a)
        t = -F * math.sin(a) + S * math.cos(a)
        w.part = "path"
        w.plate(P(0, 0, z) + o * r, o, t, (38, 11, 0.62 * r * 0.72), (C, C, W.BLUE)[i % 3])
    for i in range(9):                                            # and the end of it, which does not reach
        w.part = "path"
        z = 402 - 13 * i - 1.4 * i * i
        w.plate(P(98 + 25 * i, 74 + 6 * i, z), W.unit(UP * 1.0 + F * (0.5 + 0.08 * i)), W.unit(F - UP * (0.5 + 0.09 * i)), (56, 10, 25), C if i % 2 else W.BLUE)
    for m in range(7):                                            # its chair, by the fire
        a = 2.2 * math.pi / 6 * (m - 3)
        o = -F * math.cos(a) + S * math.sin(a)
        for h in range(3 if abs(m - 3) < 2 else 1):
            w.part = "chair"
            w.plate(P(60, 0, 34 + 46 * h) + o * 62, o, UP, (42, 21, 45), B if h != 1 else C)
    w.part = "chair"
    for j in range(2):
        w.plate(P(56, -24 + 48 * j, 38), UP, F, (46, 25, 74), C)
    for e in (-1, 1):
        for h in range(3):
            w.part = "wireless"                                   # he can hear that it is on
            w.plate(P(-20, 168 + 25 * e, 22 + 40 * h), S * e, F, (39, 15, 64), C if h == 1 else B)
    for h in range(3):
        w.part = "wireless"
        hoop(w, P(8, 168, 96), F, UP, 12 + 13 * h, 6 + 3 * h, 10, 9, (C, B, W.BLUE)[h:h + 1], tilt=0)
    w.plate(P(-16, 168, 140), UP, F, (66, 13, 66), B)
    for k in range(17):
        t = k / 16
        p = P(20 + 60 * math.sin(4 * t), 150 - 210 * t, 120 + 190 * t + 20 * math.sin(9 * t))
        w.part = "note"
        w.plate(p, F, W.unit(S + UP * 0.3), (13, 8, 17), C if k % 2 else W.BLUE)
        w.plate(p + UP * 21 + S * 9, F, UP, (5, 6, 33), C if k % 2 else W.BLUE)
    for h in range(4):                                            # a lamp
        w.part = "lamp"
        w.plate(P(20, -150, 24 + 42 * h), F, UP, (12, 12, 40), W.BLUE)
    for h in range(2):
        hoop(w, P(20, -150, 196 + 26 * h), UP, F, 54 - 17 * h, 9, 29, 11, (C, C, W.BLUE), tilt=0.55, off=h % 2)
    w.part = "table"
    w.plate(P(150, 60, 62), UP, F, (62, 12, 62), C)
    w.plate(P(150, 60, 32), F, UP, (13, 13, 44), W.BLUE)
    d = W.unit(P(505, 0, low(505, 0)))                            # somebody at the bottom, and it is a very good cake
    g = turned(d, -F)
    w.part = "guest"
    person(w, d * (R + 18), d, g, C, B, (1.9, 1.9), 1.7)
    b = d * (R + 18) + d * 150 + g * 84
    for h, r in enumerate((64, 47, 30)):
        for q in range(2):
            w.part = "cake"
            hoop(w, b + d * (14 + 34 * h), d, g, r - 21 * q, max(5, round(math.tau * (r - 21 * q) / 27)), 31, 13, ((C, W.BLUE), (B,), (C, W.BLUE))[h], tilt=0, off=h % 2)
    orb(w, b + d * 122, d, g, 14, ((B,), (B, C)), "cake", 3, 13)
    for k in range(5):
        a = -0.9 + 0.45 * k
        for m in range(3):                                        # smoke: it is certainly in
            if k == 2:
                puff(w, P(-130 - 26 * m, 96 + 14 * m, 372 + 62 * m), UP, F, 21 + 9 * m, W.BLUE, "smoke", m, 0.8, 11, B)
    for h in range(3):
        w.part = "chimney"
        hoop(w, P(-124, 90, 270 + 36 * h), UP, F, 25, 7, 35, 11, (C, W.BLUE), tilt=0, off=h % 2)

    def clear(d, x, z):
        return d @ UP > 0.66 or d @ UP > 0.30 and abs(d @ S) < 0.22

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3 == 0:                                            # the neighbours say it is always like this
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 110, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((C if d @ UP > 0.86 and (i + h) % 2 else (B if (h // 3) % 2 else C)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 5) % 2 else B) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "ladder", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="letter")
    land.first(w, "eye", "brow", "note", "door", "notice", "cake", "guest", "curtain", "wireless", "chair", "table", "lamp", "smoke", "chimney", "path", "hill", "window", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(790, 330, 330), P(60, 0, 190), 104, UP),
    "cake": look(P(690, -60, 100), P(280, 10, 190), 100, UP),
    "in": look(P(-255, 10, 120), P(90, -10, 130), 116, UP),
    "chair": look(P(119, -121, 176), P(-60, 70, 60), 114, UP),
    "path": look(P(200, 210, 520), P(20, 0, 380), 104, UP),
    "back": look(P(-620, 90, 150), P(-200, 0, 170), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Meadow", "even"), "sky": "Thelastoneup"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kentrosaurus", "Mass", 2), ("Tyrannosaurus", "Space", 2), ("Musca", "Charge", 4), ("Badger", "Time", 4), ("Pachycephalosaurus", "Time", 2))]
HIVES = []

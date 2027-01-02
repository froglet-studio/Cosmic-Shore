"""Two rivers in court about a field that has gone, with a dam for a judge
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rivercourt"
SEED = 4895
NAME = "It Was Like That When I Got There"
DESCRIPTION = "There was a field between them and now there is not. The judge is a dam. One of the rivers has got the field in its pocket, and you can see a cow sticking out."
ORIGIN = {
    "maker": "two rivers, who used to be friends",
    "today": "a judge, who is a dam",
    "needs": "one field",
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


def river(w, c, u, f, hue, look_, k):
    """a river standing up: it has a wave for a head and the rest of it is still coming in through the door"""
    s = np.cross(u, f)
    for h in range(9):
        r = (92 - 5.5 * h) * k
        for i in range(max(6, round(math.tau * r / 38))):
            n = max(6, round(math.tau * r / 38))
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = f * math.cos(a) + s * math.sin(a)
            v = W.unit(u + np.cross(u, o) * 0.35)
            w.part = "river"
            w.plate(c + u * (20 + 36 * h) * k + o * (r + 6 * math.sin(3 * a + 0.8 * h)) + s * 13 * math.sin(0.7 * h) * k, o, v, (math.tau * r / n * 0.94, 13, 36 * k), hue if (i + h) % 4 else W.BLUE)
    m0 = c + u * 372 * k
    g = W.unit(f + s * look_)
    q = np.cross(u, g)
    orb(w, m0, u, g, 58 * k, ((hue, hue, W.BLUE), (hue,)), "river", 6, 28 * k)
    for i in range(7):                                            # the top of it is breaking
        for j in range(3):
            b = 0.5 * j
            w.part = "foam"
            w.plate(m0 + q * 19 * (i - 3) * k + (u * math.cos(b) + g * math.sin(b)) * (68 + 13 * j) * k, W.unit(u * math.cos(b) + g * math.sin(b)), W.unit(g * math.cos(b) - u * math.sin(b)), (18 * k, 12, 32 * k), W.BLUE if (i + j) % 3 else hue)
    for e in (-1, 1):
        w.part = "face"
        w.plate(m0 + W.unit(g + q * 0.38 * e) * 66 * k, g, u, (11, 11, 19), B)
        w.plate(m0 + W.unit(g + q * 0.4 * e + u * 0.32) * 66 * k, g, W.unit(q * e + u * 0.6), (8, 12, 28), B)
    w.part = "face"
    w.plate(m0 + W.unit(g - u * 0.42) * 66 * k, g, q, (9, 11, 30), B)
    return m0, s


def rest(w):
    for i in range(13):                                           # a courtroom, and F is where you come in
        for j in range(13):
            w.part = "boards"
            w.plate(P(50 * (i - 6), 50 * (j - 6), 30), UP, F, (49, 13, 48), B if (i + j) % 2 else (W.BLUE if i % 3 == 0 else B))
    for j in range(13):                                           # the judge is a dam
        y = 50 * (j - 6)
        for h in range(9):
            z = 60 + 48 * h
            x = -290 + 0.0011 * y * y + 0.10 * z
            if h > 6 and abs(y) > 160:
                continue
            w.part = "dam"
            nn = W.unit(F - S * 0.0022 * y + UP * 0.12)
            w.plate(P(x, y, z), nn, W.unit(UP - F * 0.12), (49, 25, 46), W.BLUE if (3 * j + 2 * h) % 7 == 0 else C)
    for e in (-1, 1):
        for q, (y, z) in enumerate(((66, 340), (50, 340), (82, 340), (66, 324), (66, 356))):
            w.part = "face"
            w.plate(P(-234, y * e, z), F, UP, (15, 17, 15), B)
        for m in range(3):
            w.plate(P(-226, (36 + 27 * m) * e, 392 - 5 * m), F, W.unit(S * e - UP * 0.25), (15, 21, 29), B)
        for m in range(4):                                        # two sluices, for a moustache, and they are both a bit open
            w.plate(P(-216, (18 + 31 * m) * e, 262 - 13 * m), F, UP, (28, 17, 38), B)
        for m in range(12):                                       # it has got the wig on
            w.part = "wig"
            hoop(w, P(-250 + 9 * (m % 2), e * (176 + 10 * (m % 3)), 478 - 34 * m), S, F, 24, 7, 38, 11, (W.BLUE,), tilt=0, off=m % 2)
    for i in range(9):
        for m in range(4):
            w.part = "wig"
            hoop(w, P(-300 + 38 * m, 38 * (i - 4), 498 + 17 * math.sin(math.pi * m / 3)), S, F, 21, 6, 36, 10, (W.BLUE,), tilt=0, off=(i + m) % 2)
    for j in range(7):                                            # its desk
        for h in range(3):
            w.part = "desk"
            w.plate(P(-132, 48 * (j - 3), 58 + 44 * h), F, UP, (46, 15, 42), B if (j + h) % 4 else W.BLUE)
        w.plate(P(-152, 48 * (j - 3), 186), UP, F, (47, 13, 78), B)
    for h in range(3):                                            # order
        w.part = "gavel"
        hoop(w, P(-150, 80 + 28 * (h - 1), 262), S, UP, 26, 8, 27, 11, (A, W.BLUE) if h == 1 else (A,), tilt=0, off=h % 2)
    for h in range(4):
        w.part = "gavel"
        w.plate(P(-150, 80, 262) + W.unit(-F * 0.7 + UP * 0.35) * (40 + 31 * h), S, W.unit(-F * 0.7 + UP * 0.35), (11, 11, 30), C)
    m1, s1 = river(w, P(60, -236, 34), UP, W.unit(-F * 0.6 + S * 0.8), A, 0.0, 0.92)      # it was like that when I got there
    m2, s2 = river(w, P(60, 236, 34), UP, W.unit(-F * 0.6 - S * 0.8), A, 0.15, 0.92)
    tube(w, [P(60, -170, 280), P(80, -110, 250), P(20, -20, 296)], 15, (A, W.BLUE), "arm", 22)                    # that one
    tube(w, [P(60, 170, 280), P(40, 130, 250), P(-10, 120, 322)], 15, (A, W.BLUE), "arm", 22)                     # who, me
    p = P(84, -146, 134)                                          # one of them has got the field in its pocket
    n0 = W.unit(S * 0.8 + F * 0.7)
    t0 = np.cross(UP, n0)
    for i in range(3):
        for h in range(3):
            w.part = "pocket"
            w.plate(p + t0 * 36 * (i - 1) + UP * 34 * (h - 1) + n0 * 6, n0, UP, (35, 11, 33), C if (i + h) % 2 else B)
        for h in range(2):
            w.part = "field"
            w.plate(p + t0 * 34 * (i - 1) + UP * (68 + 30 * h + 7 * math.sin(2 * i)) + n0 * (4 + 9 * h), W.unit(n0 - UP * 0.3 * h), W.unit(UP + n0 * 0.3 * h), (33, 11, 29), B if (i + h) % 2 else C)
        w.plate(p + t0 * 34 * (i - 1) + UP * 128 + n0 * 22, n0, UP, (8, 8, 26), W.BLUE)
    cw = p + t0 * 30 + UP * 132 + n0 * 44                         # and you can see a cow sticking out
    for q, sz, hue in ((cw, (34, 32, 52), W.BLUE), (cw + n0 * 42 + UP * 14, (24, 24, 30), W.BLUE), (cw + n0 * 60 + UP * 6, (20, 18, 13), C), (cw + UP * 17 - n0 * 8, (22, 8, 24), B)):
        w.part = "cow"
        w.plate(q, UP, n0, sz, hue)
    for e in (-1, 1):
        w.part = "cow"
        w.plate(cw + n0 * 34 + UP * 34 + t0 * 14 * e, n0, W.unit(UP + t0 * e * 0.6), (6, 6, 19), C)
        w.plate(cw + n0 * 34 + UP * 20 + t0 * 21 * e, n0, W.unit(t0 * e - UP * 0.2), (9, 6, 19), B)
    for sd in (-1, 1):                                            # the rest of them is still coming in
        for i in range(46):
            t = i / 46
            th = 0.20 + 2.5 * t
            y = sd * (236 - 120 * smooth(0.45, 1, t) + 44 * math.sin(7 * t))
            c, d, f1, s3 = at_(th, y, 0)
            c2 = at_(th + 0.03, sd * (236 - 120 * smooth(0.45, 1, t + 0.012) + 44 * math.sin(7 * (t + 0.012))), 0)[1]
            g = W.unit(turned(d, c2 - d))
            q = np.cross(d, g)
            for m in range(4):
                w.part = "bed"
                w.plate(d * (R + 26 + 5 * math.sin(1.7 * i + m)) + q * 37 * (m - 1.5), W.unit(d + g * 0.14 * math.cos(1.7 * i + m)), g, (36, 10, 32), A if (i + 2 * m) % 5 else W.BLUE)
    for i in range(12):                                           # twelve good stones, and true
        x, y = -40 + 50 * (i % 6) - 40, 330 + 52 * (i // 6)
        d = W.unit(P(x, y, low(x, y)))
        g = turned(d, -S)
        r = 25 + 4 * math.sin(2 * i)
        orb(w, d * (R + 62 + 52 * (i // 6)), d, g, r, ((B, C, W.BLUE)[i % 3:i % 3 + 1], ((B, C, W.BLUE)[i % 3], W.BLUE)), "stone", 4, 23)
        for e in (-1, 1):
            w.part = "face"
            w.plate(d * (R + 68 + 52 * (i // 6)) + g * (r + 8) + np.cross(d, g) * 9 * e, g, d, (6, 6, 11), C if i % 3 != 1 else B)
        w.part = "bench"
        w.plate(d * (R + 22 + 52 * (i // 6)), d, np.cross(d, g), (44, 13, 48), B)
    k0, d, f1, s3 = at_(1.02, 0, 0)                               # there was a field here
    for i in range(5):
        for j in range(4):
            if i in (0, 4) or j in (0, 3):
                w.part = "hole"
                w.plate(d * (R + 24) + f1 * 43 * (i - 2) + s3 * 40 * (j - 1.5), d, f1, (38, 9, 41), B)
    for i in range(7):                                            # the gate is still here
        w.part = "fence"
        w.plate(d * (R + 52) + s3 * 24 * (i - 3) - f1 * 106, f1, d, (8, 8, 54), C)
        if i % 3 == 0:
            for h in range(2):
                w.plate(d * (R + 40 + 26 * h) + s3 * 24 * (i - 3) - f1 * 98, f1, s3, (9, 7, 70), W.BLUE)

    def clear(d1, x, z):
        return d1 @ UP > 0.55 or abs(d1 @ S) < 0.66 and d1 @ F > -0.1 or abs(d1 @ S) < 0.5 and d1 @ UP < 0 and d1 @ F > -0.9

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 4 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k // 4 % 2], C, 1 + k % 3 // 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 114, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (B if (h // 3) % 2 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(q * 3 + lat * 3) > 0 else B) if (int(q * 5) + int(lat * 5)) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "chair", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="book")
    land.first(w, "face", "cow", "gavel", "foam", "field", "pocket", "arm", "river", "stone", "wig", "desk", "dam", "bench", "fence", "hole", "bed", "boards", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(820, 330, 440), P(0, 0, 200), 108, UP),
    "court": look(P(330, 0, 200), P(-240, 0, 290), 112, UP),
    "judge": look(P(30, 60, 330), P(-230, 0, 350), 106, UP),
    "pocket": look(P(250, 10, 260), P(70, -170, 230), 104, UP),
    "jury": look(P(-40, 130, 230), P(50, 380, 90), 108, UP),
    "coming": look(at_(1.6, 60, 190)[0], at_(0.8, 100, 60)[0], 110, at_(1.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lilypads", "cytoplasm": ("Pond", "streams"), "sky": "Fifteenlove"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Space", 4), ("Gharial", "Time", 2), ("Symphysodon", "Charge", 4), ("Tadpole", "Mass", 4), ("Beaver", "Mass", 2))]
HIVES = []

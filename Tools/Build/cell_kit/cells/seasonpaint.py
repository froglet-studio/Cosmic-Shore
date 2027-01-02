"""A coast that is being coloured in, and somebody has gone over the lines.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seasonpaint"
SEED = 4846
NAME = "He Has Gone Over the Lines"
DESCRIPTION = "They are doing the coast today. The sea is one crayon and the grass is another one. He has gone over the lines at the harbour, and so there are cows in it. The top corner has not been done yet, and nobody can go there."
ORIGIN = {
    "maker": "somebody who is five",
    "today": "three crayons",
    "needs": "nobody to help",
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



def shore(d):
    """on one side it is sea"""
    return float(d @ S) + 0.20 * math.sin(4 * math.atan2(d @ F, d @ UP)) + 0.07 * math.sin(11 * math.atan2(d @ F, d @ UP))


def done(d):
    """how much of it he has got to"""
    return float(d @ F) + 0.10 * math.sin(9 * float(d @ S)) > -0.18


def rise(d):
    return R + 16 + 22 * smooth(-0.02, 0.10, -shore(d))


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def crayon(w, p, v, r, n, hue):
    """p is where the point is; v goes up the crayon"""
    a = turned(v, UP + F * 0.3)
    for h, (z, q) in enumerate(((14, 0.22), (44, 0.52), (76, 0.82))):
        w.part = "crayon"
        hoop(w, p + v * z, v, a, r * q, max(5, round(math.tau * r * q / 30)), 32, 12, (hue,), tilt=-0.5, off=h % 2)
    for h in range(n):
        w.part = "crayon"
        hoop(w, p + v * (114 + 43 * h), v, a, r, max(8, round(math.tau * r / 34)), 42, 13, (W.BLUE,) if h in (0, n - 2) else (hue, hue, hue, W.BLUE) if h % 3 == 1 else (hue,), tilt=0, off=h % 2)
    w.part = "crayon"
    w.plate(p + v * (114 + 43 * n - 20), v, a, (r * 1.3, 12, r * 1.3), W.BLUE)


def scribble(w, t, y, wide, n, hue, lift, step=0.052):
    """back and over, back and over"""
    for i in range(n):
        for e in (-1, 1):
            m = 4
            for j in range(m):
                a = wide * (2 * (j + 0.5) / m - 1)
                q = t + step * i + step * 0.25 * e * (1 + a / wide)
                c, d, f, s = at_(q, y + a, 0)
                w.part = "scribble"
                w.plate(d * (rise(d) + lift + 7 * (e > 0)), d, W.unit(s + f * 0.24 * e), (15, 8, 2 * wide / m * 1.02), hue)


def cow(w, c, u, f, k, hue):
    s = np.cross(u, f)
    for m in range(3):
        w.part = "cow"
        hoop(w, c + u * 50 * k + f * 27 * (m - 1) * k, f, u, 21 * k, 7, 27 * k, 10, (hue, W.BLUE), tilt=0, off=m % 2)
    for a in (-1, 1):
        for e in (-1, 1):
            w.part = "cow"
            w.plate(c + u * 16 * k + f * 27 * a * k + s * 11 * e * k, f, u, (9 * k, 9 * k, 31 * k), hue)
    w.plate(c + u * 64 * k + f * 58 * k, f, u, (22 * k, 28 * k, 22 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(c + u * 82 * k + f * 54 * k + s * 13 * e * k, f, W.unit(u + s * 0.6 * e), (6 * k, 6 * k, 17 * k), hue)


def rest(w):
    hd = P(-268, 0, 330)                                          # he is lying on his front to do it
    u, f = W.unit(UP - F * 0.32), W.unit(F + UP * -0.36)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    orb(w, hd, u, f, 118, ((C,), (C, C, W.BLUE)), "head", 0, 40)
    for m in range(13):                                           # it wants cutting
        a = math.tau * m / 13
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "hair"
        for h in range(2):
            v = W.unit(u * (0.5 - 0.6 * h) + o)
            w.plate(hd + u * (98 - 28 * h) + o * (54 + 46 * h), np.cross(v, np.cross(u, o)), v, (40, 14, 52), B if m % 3 else W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        o = W.unit(f + s * 0.34 * e)
        w.plate(hd + o * 124 + u * 8, o, u, (32, 12, 34), W.BLUE)
        w.plate(hd + o * 133 - u * 2, o, u, (15, 10, 17), A)
        w.plate(hd + W.unit(s * e + f * 0.1) * 124, s * e, u, (30, 18, 42), C)
    w.part = "face"
    w.plate(hd + W.unit(f - u * 0.42) * 126, W.unit(f - u * 0.42), s, (13, 12, 58), A)
    w.plate(hd + W.unit(f - u * 0.52 + s * 0.13) * 130, W.unit(f - u * 0.5), W.unit(u + s * 0.3), (22, 10, 27), B)
    for m in range(6):                                            # a jumper with stripes
        t = -0.98 - 0.13 * m
        c, d, ff, ss = at_(t, 0, 0)
        for j in range(9):
            a = math.pi * j / 8
            o = ss * math.cos(a) + d * math.sin(a)
            r = 112 + 6 * m
            w.part = "jumper"
            w.plate(d * (R + 12) + o * r, W.unit(o), ff, (43, 15, 62), (A, A, W.BLUE, B)[(m + (j == 4)) % 4])
    for e in (-1, 1):                                             # and his feet in the air
        c, d, ff, ss = at_(-1.92, 62 * e, 0)
        for m in range(4):
            w.part = "leg"
            hoop(w, d * (R + 30 + 46 * m) + ff * 10 * m * e, d, ff, 36 - 3 * m, 8, 45, 13, (B, B, W.BLUE), tilt=0, off=m % 2)
        w.plate(d * (R + 226) + ff * 26, d, ff, (56, 28, 96), C)
    tip = P(196, -196, -34)
    v = W.unit(-F * 0.46 + UP - S * 0.05)
    crayon(w, tip, v, 42, 6, C)
    for m in range(6):                                            # an arm, a fist
        q = m / 5
        p = P(-300, -128, 60) * (1 - q) + (tip + v * 196 + S * 30) * q + UP * 44 * math.sin(math.pi * q)
        g = W.unit((tip + v * 196 + S * 30) - P(-300, -128, 60))
        w.part = "arm"
        hoop(w, p, g, UP, 38 - 3 * m, 8, 74, 13, (A, A, W.BLUE) if m % 2 else (A,), tilt=0, off=m % 2)
    for m in range(4):
        w.part = "hand"
        w.plate(tip + v * (166 + 22 * m) + F * 56, F, S, (19, 22, 78), C if m % 2 else W.BLUE)
    scribble(w, 0.30, -150, 100, 6, C, 15)
    scribble(w, 0.62, 96, 118, 9, A, 15)                          # over the lines, at the harbour
    scribble(w, 1.30, -150, 112, 8, B, 15)
    scribble(w, 1.42, 210, 92, 6, C, 15)

    c, d, f, s = at_(1.02, 150, 0)                                # the other two
    crayon(w, d * (R + 62) + f * 170, W.unit(-f + s * 0.4 + d * 0.06), 38, 5, B)
    c, d, f, s = at_(2.02, -80, 0)
    crayon(w, d * (R + 70), W.unit(s * 0.8 + d * 0.55 - f * 0.2), 38, 4, A)
    for k in range(9):                                            # and so there are cows in it
        c, d, f, s = at_(0.66 + 0.075 * (k % 5), 70 + 52 * (k % 4), 0)
        cow(w, d * (rise(d) + 24), d, W.unit(f * (-1) ** k + s * 0.6), 0.84, (B, C)[k % 2])
    for i in range(80):                                           # the line you are meant to stop at
        t = math.tau * (i + 0.5) / 80
        z = -0.20 * math.sin(4 * t) - 0.07 * math.sin(11 * t)
        d = W.unit(UP * math.cos(t) * math.sqrt(1 - z * z) + F * math.sin(t) * math.sqrt(1 - z * z) + S * z)
        t2 = t + 0.02
        z2 = -0.20 * math.sin(4 * t2) - 0.07 * math.sin(11 * t2)
        d2 = W.unit(UP * math.cos(t2) * math.sqrt(1 - z2 * z2) + F * math.sin(t2) * math.sqrt(1 - z2 * z2) + S * z2)
        w.part = "line"
        w.plate(d * (R + 40), d, W.unit(d2 - d), (13, 16, 37), W.BLUE)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.70 and abs(y) < 250 or d @ F < -0.3 and abs(y) < 190 or abs(shore(d)) < 0.10 or 0.55 < t < 1.9 and abs(y) < 260

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        ok = done(d)
        if shore(d) > 0:                                          # boats, on the sea
            hue = (C, B)[k % 2] if ok else W.BLUE
            for i in range(4):
                for e in (-1, 1):
                    w.part = "boat"
                    w.plate(c + f * 34 * (i - 1.5) + s * (26 - 8 * abs(i - 1.5)) * e + d * 16, W.unit(s * e - d * 0.35), f, (30, 10, 33), hue)
            for m in range(3):
                w.part = "boat"
                w.plate(c + d * (52 + 34 * m) + f * (10 - 6 * m), s, d, (62 - 20 * m, 8, 32), (A if hue != A else C) if ok else W.BLUE)
        elif k % 2:
            hs(w, c + d * 2, d, f, (C, W.BLUE)[k % 4 == 1] if ok else W.BLUE, (B, A)[k % 4 == 1] if ok else W.BLUE, 1 + (k // 2) % 2, 1.0, A if ok else W.BLUE)
        else:
            hue = (C, B)[k % 4 == 0] if ok else W.BLUE
            for h, r in enumerate((34, 40, 26)):                  # a tree is a circle on a stick
                w.part = "tree"
                hoop(w, c + d * (62 + 30 * h), d, f, r, 8, 29, 11, (hue,), tilt=(-0.4, 0.1, 0.7)[h], off=h % 2)
            w.part = "tree"
            w.plate(c + d * 24, f, d, (16, 16, 46), W.BLUE)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if not done(d):                                           # the top corner has not been done yet
            return None if (i % 3 and h % 3) else ("blank", W.BLUE, (i + h) % 2 == 0, 0)
        if shore(d) > 0:
            return ("sea", A if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("grass", (C if float(d @ UP) > -0.1 or (h // 4) % 2 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 5) % 2 else C) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "ladder", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "face", "hand", "cow", "crayon", "arm", "hair", "head", "jumper", "leg", "scribble", "line", "boat", "window", "door", "house", "roof", "tree", "sea", "grass", "blank", "core", "core")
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
    "whole": look(P(700, 330, 440), P(-40, -40, 150), 104, UP),
    "boy": look(P(300, 110, 300), P(-230, -40, 290), 106, UP),
    "crayon": look(P(430, -60, 230), P(150, -170, 110), 102, UP),
    "cows": look(at_(1.18, 330, 210)[0], at_(0.74, 130, 20)[0], 106, at_(0.9)[1]),
    "back": look(at_(-2.4, 240, 330)[0], P(-430, 0, 60), 104, UP),
    "edge": look(at_(2.6, 330, 330)[0], at_(3.3, 0, 0)[0], 108, at_(3.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Pinwheels", "cytoplasm": ("Workbench", "streams"), "sky": "Pencil"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpinyLobster", "Mass", 4), ("Wobbegong", "Time", 4), ("Cowfish", "Space", 4), ("Flounder", "Charge", 4), ("Eunice", "Charge", 4))]
HIVES = []

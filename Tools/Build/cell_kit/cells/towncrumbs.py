"""A town that has been left on the carpet between a sofa and a table.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "towncrumbs"
SEED = 4833
NAME = "Under the Sofa, Mostly"
DESCRIPTION = "It is a very good town and it is under the sofa, mostly. There is a button for the square. The big light goes out at eleven. Once a week there is the noise, and everybody holds on to the leg of the table."
ORIGIN = {
    "maker": "a town, by not moving when the sofa came",
    "today": "one button",
    "needs": "nobody to move the furniture",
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



def rise(d):
    return R + 14 + 9 * math.sin(14 * float(d @ S))


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def slab(w, x0, x1, y0, y1, z, n, m, face, hue, part="sofa", flip=1):
    for i in range(n):
        for j in range(m):
            w.part = part
            w.plate(P(x0 + (x1 - x0) * (i + 0.5) / n, y0 + (y1 - y0) * (j + 0.5) / m, z), UP * flip, F, ((y1 - y0) / m * 0.95, 13, (x1 - x0) / n * 0.95), hue(i, j))


def sofa(w):
    U = 286
    slab(w, -250, 210, -400, 400, U, 9, 15, 0, lambda i, j: W.BLUE if (i + 2 * j) % 7 == 0 else B if i in (0, 8) else A, "sofa", -1)
    for j in range(14):                                           # the fringe
        for h in range(2):
            w.part = "fringe"
            w.plate(P(218, -371 + 57 * j, U - 14 - 38 * h), F, UP, (48 - 20 * h, 8, 37), C if (j + h) % 2 else W.BLUE)
    for k in range(3):                                            # three cushions
        y = 236 * (k - 1)
        for i in range(8):
            for j in range(5):
                x, q = -160 + 48 * i, y + 45 * (j - 2)
                z = U + 98 - 0.0007 * ((x - 10) ** 2) - 0.0016 * ((q - y) ** 2)
                w.part = "cushion"
                w.plate(P(x, q, z), W.unit(UP + F * 0.0014 * (x - 10) + S * 0.0032 * (q - y)), F, (42, 14, 45), (A, C, A)[k] if (i + j) % 6 else W.BLUE)
        for j in range(5):
            for h in range(2):
                w.part = "cushion"
                w.plate(P(210, y + 45 * (j - 2), U + 24 + 40 * h), F, UP, (42, 14, 38), (A, C, A)[k])
    for j in range(16):                                           # the back
        for h in range(5):
            y = 48 * (j - 7.5)
            if h == 4 and j % 5 == 0:
                continue
            w.part = "sofa"
            w.plate(P(-212 - 9 * h, y, U + 24 + 46 * h), W.unit(F + UP * 0.2), W.unit(UP - F * 0.2), (45, 24, 44), A if (j + h) % 7 else W.BLUE)
    for e in (-1, 1):                                             # and the arms
        for i in range(8):
            for m in range(6):
                a = math.pi * m / 5
                w.part = "sofa"
                w.plate(P(-190 + 48 * i, e * 412 + 46 * math.cos(a), U + 96 + 46 * math.sin(a)), W.unit(S * math.cos(a) + UP * math.sin(a)), F, (29, 14, 46), A if m not in (2, 3) else C)
            for h in range(2):
                w.plate(P(-190 + 48 * i, e * 458, U + 14 + 42 * h), S, F, (40, 13, 46), A if (i + h) % 5 else W.BLUE)
    for x in (-206, 166):
        for y in (-352, 352):
            base = -(R + 12 - math.sqrt(max(1, R * R - x * x - y * y)))
            n = int((U - base) / 44) + 1
            for h in range(n):
                q = (h + 0.5) / n
                w.part = "leg"
                hoop(w, P(x, y, base + (U - base) * q), UP, F, 24 + 20 * q, 8, (U - base) / n * 0.96, 14, (C, C, W.BLUE) if h % 4 else (B,), tilt=0.1, off=h % 2)


def button(w):
    """it does for the square"""
    c = P(40, 0, 16)
    for m, r in enumerate((26, 66, 106, 142)):
        n = max(5, round(math.tau * r / 42))
        for j in range(n):
            a = math.tau * (j + 0.5 * (m % 2)) / n
            if m == 1 and any(abs((a - g + math.pi) % math.tau - math.pi) < 0.34 for g in (0.785, 2.356, 3.927, 5.498)):
                continue
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "button"
            w.plate(c + o * r + UP * (13 if m == 3 else 0), UP, o, (math.tau * r / n * 0.95, 16, 38), C if m != 3 else B)
    for g in (0.785, 2.356, 3.927, 5.498):
        w.part = "button"
        hoop(w, c + (F * math.cos(g) + S * math.sin(g)) * 60 + UP * 9, UP, F, 21, 8, 9, 13, (W.BLUE,), tilt=0)


def rest(w):
    sofa(w)
    button(w)
    for i in range(18):                                           # the houses round it
        a = math.tau * i / 18
        x, y = 40 + 196 * math.cos(a), 206 * math.sin(a)
        if abs(math.sin(a)) < 0.18:
            continue
        c = P(x, y, 0)
        d = W.unit(c)
        c = d * (rise(d) + 2)
        hs(w, c, d, turned(d, P(40, 0, 0) - c), (B, W.BLUE, A)[i % 3], (C, B)[i % 3 == 1], 1 + i % 2, 0.84, C if i % 3 != 1 else A)
    for k in range(11):
        a, r = 2.4 * k, 30 + 11 * k
        w.part = "folk"
        person(w, P(40 + r * math.cos(a), r * math.sin(a), 24 if r < 112 else 38), UP, F * math.cos(3 * k) + S * math.sin(3 * k), (A, B, W.BLUE)[k % 3], (B, C, A)[k % 3], (2.6, 0.6) if k % 5 == 0 else (0.6, 0.6), 0.72)
    c, d, f, s = at_(1.05, 0, 0)                                  # the leg of the table
    for h in range(9):
        r = (62, 50, 40, 46, 54, 46, 38, 44, 56)[h]
        w.part = "leg"
        hoop(w, c + d * (34 + 52 * h), d, f, r, max(8, round(math.tau * r / 36)), 50, 15, (B, B, W.BLUE) if h % 4 else (C,), tilt=0, off=h % 2)
    for h in range(3):                                            # everybody holds on to it
        n = 9 - 2 * h
        for k in range(n):
            a = math.tau * (k + 0.5 * h) / n
            o = f * math.cos(a) + s * math.sin(a)
            r = (112, 84, 78)[h]
            w.part = "folk"
            person(w, c + o * r + d * (8 + 104 * h), W.unit(d + o * 0.25 * h), -o, (A, C, W.BLUE)[(k + h) % 3], (C, B, A)[(k + h) % 3], (1.6, 1.6), 0.86)
    c, d, f, s = at_(1.78, 60, 0)                                 # there is the noise
    for i in range(9):
        for m in range(5):
            a = math.pi * m / 4
            w.part = "hoover"
            w.plate(c + s * 44 * (i - 4) + d * (14 + 74 * math.sin(a)) + f * 66 * math.cos(a), W.unit(d * math.sin(a) + f * math.cos(a)), s, (56, 15, 42), B if i % 3 else W.BLUE)
        w.part = "hoover"
        w.plate(c + s * 44 * (i - 4) - f * 82 + d * 12, d, f, (14, 10, 34), C)
    v = W.unit(d + f * 0.75)
    for h in range(7):
        w.part = "hoover"
        hoop(w, c + d * 84 + v * (24 + 40 * h), v, s, 31, 8, 38, 13, (C,) if h % 2 else (W.BLUE, B), tilt=0, off=h % 2)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.62 and abs(d @ F) * R < 300 or abs(t - 1.05) < 0.32 and abs(y) < 160 or abs(t - 1.78) < 0.30 and abs(y - 60) < 260

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.8 * math.sin(5 * k))
        s = np.cross(d, f)
        c = d * rise(d)
        q = k % 7
        if q == 0:                                                # a coin, on its edge
            for m, r in enumerate((58, 26)):
                n = round(math.tau * r / 36)
                for j in range(n):
                    a = math.tau * j / n
                    o = d * math.cos(a) + f * math.sin(a)
                    w.part = "coin"
                    w.plate(c + d * 76 + o * r, s, o, (math.tau * r / n * 0.93, 15, 34), C if m == 0 else W.BLUE)
        elif q == 2:                                              # a pencil
            for m in range(7):
                w.part = "pencil"
                hoop(w, c + d * 24 + f * 40 * (m - 3), f, d, 21 if m < 6 else 10, 6, 39, 11, (A,) if m not in (0, 5) else (W.BLUE,), tilt=0 if m < 6 else -0.4)
        elif q == 4:                                              # and a peanut, which is the town hall
            for m in range(6):
                r = (24, 38, 28, 28, 38, 24)[m]
                w.part = "nut"
                hoop(w, c + d * 40 + f * 31 * (m - 2.5), f, d, r, max(6, round(math.tau * r / 30)), 30, 11, (C, C, W.BLUE), tilt=(0.6, 0.1, -0.4, 0.4, -0.1, -0.6)[m], off=m % 2)
        elif q in (1, 5):
            hs(w, c + d * 2, d, f, (A, W.BLUE)[k % 2], (B, C)[k % 2], 1 + k % 2, 0.9, C if k % 2 == 0 else A)
        else:                                                     # the carpet needs doing
            for m in range(6):
                a = math.tau * m / 6
                o = f * math.cos(a) + s * math.sin(a)
                for h in range(2):
                    w.part = "tuft"
                    w.plate(c + o * (13 + 15 * h) + d * (24 + 32 * h), W.unit(o - d * 0.35), W.unit(d + o * (0.25 + 0.4 * h)), (17, 9, 35), B if h else W.BLUE)
    spread(w, 156, clear, put)
    ground(w, rise, 54, lambda d, i, h: ("rug", ((B if math.sin(8 * float(d @ F)) * math.sin(8 * float(d @ S)) > -0.12 else C) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 5) % 2 else C) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "chair", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="spoon")
    land.first(w, "folk", "button", "window", "door", "house", "roof", "fringe", "leg", "hoover", "coin", "pencil", "nut", "tuft", "cushion", "sofa", "rug", "core", "core")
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
    "whole": look(P(800, 480, 420), P(0, 0, 190), 104, UP),
    "under": look(P(330, -40, 120), P(-60, 20, 130), 110, UP),
    "town": look(P(-120, 130, 214), P(130, -40, 40), 112, UP),
    "leg": look(at_(0.92, -400, 260)[0], at_(1.05, 0, 170)[0], 104, at_(1.05)[1]),
    "noise": look(at_(1.22, 210, 220)[0], at_(1.8, 50, 90)[0], 106, at_(1.5)[1]),
    "top": look(P(560, -420, 640), P(-40, 0, 330), 102, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Thatoneplease", "cytoplasm": ("Pockets", "layers"), "sky": "Shallows"}
FLORA = [
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aphrodita", "Space", 4), ("Poodle", "Time", 4), ("Casuarius", "Charge", 2), ("Buceros", "Mass", 4), ("LaceBug", "Mass", 4))]
HIVES = []

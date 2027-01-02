"""A lake that has been put on as a hat by a mountain that is late for a wedding.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lakehat"
SEED = 4842
NAME = "Is It Straight at the Back"
DESCRIPTION = "The mountain has got a wedding and has put the lake on. Is it straight at the back, it says. There are two swans on it, and they are pinned. Do not look down, everybody tells it, and it looks down."
ORIGIN = {
    "maker": "a mountain, for a wedding",
    "today": "one lake, and two pins",
    "needs": "everybody to say it looks lovely",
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
    return R + 18 + 12 * math.sin(6 * float(d @ F) + 4 * float(d @ S)) * (1 - smooth(0.8, 0.92, float(d @ UP)))


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def swan(w, c, u, f, k, hue=W.BLUE):
    s = np.cross(u, f)
    for m in range(4):
        w.part = "swan"
        hoop(w, c + f * 24 * (m - 1.5) * k + u * 17 * k, f, u, (13, 24, 23, 12)[m] * k, 7, 24 * k, 10, (hue, hue, W.BLUE), tilt=0, off=m % 2)
    for m in range(5):
        a = 0.2 + 0.52 * m
        w.part = "swan"
        w.plate(c + f * (46 + 21 * math.sin(a)) * k + u * (26 + 19 * m) * k, s, W.unit(u + f * 0.9 * math.cos(a)), (14 * k, 14 * k, 21 * k), hue)
    w.plate(c + f * 66 * k + u * 116 * k, u, f, (17 * k, 15 * k, 28 * k), hue)
    w.part = "beak"
    w.plate(c + f * 90 * k + u * 112 * k, u, f, (9 * k, 8 * k, 21 * k), C)


def hat(w, c, u, f, r, brim, k, hue, band):
    """a lake, worn level"""
    m = int(r / (44 * k))
    for j in range(m):
        q = r * (j + 0.5) / m
        n = max(5, round(math.tau * q / (45 * k)))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            s = np.cross(u, f)
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "lake"
            w.plate(c + o * q + u * 5 * math.sin(3 * a + j), u, o, (math.tau * q / n * 0.95, 11, r / m * 0.96), hue if (i + j) % 5 else W.BLUE)
    for h in range(brim):
        w.part = "shore"
        rr = r + 14 - 24 * h * k
        hoop(w, c - u * (4 + 30 * h) * k, u, f, rr, max(8, round(math.tau * rr / (46 * k))), 42 * k, 15, (band, band, band, W.BLUE), tilt=-0.72, off=h % 2)


def rest(w):
    for h in range(9):                                            # the mountain
        r = 206 - 15.5 * h
        w.part = "peak"
        hoop(w, P(0, 0, -34 + 43 * h), UP, F, r, round(math.tau * r / 44), 44, 15, (B, B, B, W.BLUE), tilt=0.34, off=h % 2)
    top = P(0, 0, 356)
    hat(w, top + UP * 34, UP, F, 296, 3, 1.0, A, C)
    z = P(0, 0, 214)
    for e in (-1, 1):
        o = W.unit(F + S * 0.38 * e + UP * 0.16)
        w.part = "face"
        w.plate(z + o * 142, o, UP, (45, 14, 40), W.BLUE)
        w.plate(z + o * 152 + UP * 7, o, UP, (21, 11, 23), C)     # it looks up, and then it looks down
        w.plate(z + o * 148 + UP * 36, o, W.unit(S * e + UP * 0.45), (13, 14, 48), C)
        o = W.unit(F + S * 0.62 * e)
        w.plate(z + o * 158 - UP * 46, o, UP, (34, 11, 21), C)
    for m in range(5):
        o = W.unit(F + S * 0.15 * (m - 2))
        w.part = "face"
        w.plate(z + o * 164 - UP * (74 - 5 * (m - 2) ** 2), o, W.unit(S + UP * 0.25 * (m - 2)), (17, 13, 27), C)
    for e in (-1, 1):                                             # a bow
        for m in range(3):
            w.part = "bow"
            w.plate(P(214, (26 + 33 * m) * e, 34), W.unit(F + S * 0.2 * e), S, (34 + 26 * m, 15, 32), A if m % 2 == 0 else W.BLUE)
    w.part = "bow"
    w.plate(P(222, 0, 34), F, UP, (34, 24, 34), C)
    for e in (-1, 1):                                             # they are pinned
        swan(w, top + UP * 46 + F * (120 * e) + S * (84 - 40 * e), UP, W.unit(F * e + S * 0.6), 1.2, C if e > 0 else W.BLUE)
        for h in range(3):
            w.part = "pin"
            w.plate(top + UP * (8 + 34 * h) + F * (120 * e - 40) + S * (84 - 40 * e), F, UP, (7, 7, 32), B)
        orb(w, top + UP * 116 + F * (120 * e - 40) + S * (84 - 40 * e), UP, F, 13, ((B,), (B,)), "pin", 3, 14)
    for k in range(3):                                            # and there is somebody rowing on it
        a = 2.4 + 2.1 * k
        c = top + UP * 42 + (F * math.cos(a) + S * math.sin(a)) * 206
        g = W.unit(-F * math.sin(a) + S * math.cos(a))
        q = np.cross(UP, g)
        for i in range(3):
            for e in (-1, 1):
                w.part = "boat"
                w.plate(c + g * 32 * (i - 1) + q * (22 - 7 * abs(i - 1)) * e + UP * 11, W.unit(q * e - UP * 0.3), g, (24, 9, 31), (B, C)[k % 2])
        w.part = "folk"
        person(w, c + UP * 8, UP, g, C, B, (1.3, 1.3), 0.72)
    for m in range(6):                                            # there is a bit running down its neck
        a = 2.7
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "drip"
        w.plate(P(0, 0, 330 - 47 * m) + o * (300 - 88 * min(1, m * 0.9) - 0 * m if m == 0 else 128 + 16 * m), W.unit(o + UP * 0.3), W.unit(UP - o * 0.3), (46, 12, 46), A)

    c, d, f, s = at_(0.98, 0, 0)                                  # a glass to look in
    b = d * (R + 24)
    for i in range(18):
        a = math.tau * i / 18
        o = s * math.cos(a) * 118 + d * math.sin(a) * 152
        t = W.unit(-s * math.sin(a) * 118 + d * math.cos(a) * 152)
        w.part = "glass"
        w.plate(b + d * 182 + o, -f, t, (26, 24, 48), C if i % 3 else W.BLUE)
    for m in range(4):
        w.part = "glass"
        w.plate(b + d * (110 + 48 * m) + s * (40 - 26 * m), -f, W.unit(d + s * 0.8), (6, 5, 84), W.BLUE)
    for e in (-1, 1):
        for h in range(5):
            w.part = "glass"
            w.plate(b + s * 142 * e + d * (14 + 42 * h), f, d, (18, 18, 41), B)
        w.part = "folk"
        person(w, b + s * 196 * e, d, -f, (A, C)[e > 0], (C, B)[e > 0], (2.6, 0.6), 1.2)

    for i in range(9):                                            # everybody has got one
        t = 1.62 + 0.42 * i
        c, d, f, s = at_(t, 135 * (-1) ** i, 0)
        g = turned(d, -s * (-1) ** i + UP * 0.2)
        q = np.cross(d, g)
        b = d * (rise(d) + 4)
        hue, lk = ((A, C), (B, A), (C, B))[i % 3]
        for h in range(4):
            r = 88 - 14 * h
            w.part = "peak"
            hoop(w, b + d * (16 + 39 * h), d, g, r, round(math.tau * r / 40), 40, 13, (hue, hue, W.BLUE), tilt=0.35, off=h % 2)
        hat(w, b + d * 182, d, g, 86, 2, 0.86, lk if lk != hue else A, W.BLUE)
        for e in (-1, 1):
            o = W.unit(g + q * 0.4 * e)
            w.part = "face"
            w.plate(b + d * 116 + o * 74, o, d, (14, 11, 19), lk)
            w.plate(b + d * 84 + W.unit(g + q * 0.17 * e) * 84, g, W.unit(q * e + d * 0.35), (9, 11, 24), lk)
        if i % 3 == 0:
            swan(w, b + d * 190, d, g, 0.66, C)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return d @ UP > 0.80 or abs(t - 0.98) < 0.24 and abs(y) < 270 or any(abs(t - (1.62 + 0.42 * i)) < 0.24 and abs(y - 135 * (-1) ** i) < 130 for i in range(9))

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 9 == 4:                                            # the church is ready
            for h in range(3):
                for e in (-1, 1):
                    w.part = "house"
                    w.plate(c + d * (22 + 42 * h) + s * 25 * e, s, d, (46, 11, 40), W.BLUE if h % 2 else B)
                    w.plate(c + d * (22 + 42 * h) + f * 25 * e, f, d, (46, 11, 40), B)
            for h in range(3):
                w.part = "roof"
                hoop(w, c + d * (146 + 36 * h), d, f, (28, 18, 8)[h], 6, 38, 10, (C,), tilt=0.3)
        elif k % 3 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 2, 0.92, A)
        elif k % 3 == 1:                                          # and there is confetti
            for m in range(7):
                a = 2.4 * m + k
                w.part = "confetti"
                w.plate(c + (f * math.cos(a) + s * math.sin(a)) * (16 + 8 * m) + d * (24 + 27 * m), W.unit(d + f * math.sin(3 * a)), W.unit(turned(d, f + s * math.cos(a))), (17, 6, 21), (A, C, B, W.BLUE)[m % 4])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, (C, C, W.BLUE), tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 120, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((C if (h // 3) % 3 else (A if (h // 3) % 2 else B)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 5) % 2 else A) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "hat", "flags", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="flower")
    land.first(w, "face", "beak", "pin", "folk", "boat", "swan", "bow", "drip", "lake", "shore", "glass", "confetti", "window", "door", "house", "roof", "tree", "peak", "land", "core", "core")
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
    "whole": look(P(760, 330, 330), P(0, 0, 210), 104, UP),
    "face": look(P(470, -90, 250), P(0, 0, 230), 100, UP),
    "lake": look(P(-250, 170, 560), P(90, -30, 400), 110, UP),
    "glass": look(at_(1.62, 60, 330)[0], P(60, 0, 230), 104, at_(1.1)[1]),
    "under": look(P(60, 420, 190), P(20, 120, 330), 110, UP),
    "guests": look(at_(2.42, -20, 330)[0], at_(1.8, 30, 90)[0], 108, at_(2.1)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Blossom", "cytoplasm": ("Pond", "streams"), "sky": "Currents"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Charge", 4), ("Platypus", "Mass", 1), ("Paddlefish", "Space", 4), ("Clawfish", "Time", 4), ("Echidna", "Mass", 3))]
HIVES = []

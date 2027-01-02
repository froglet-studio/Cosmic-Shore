"""An iceberg being a waiter with ships on its tray
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "icebergwaiter"
SEED = 4916
NAME = "Who Was the Trawler"
DESCRIPTION = "The iceberg has got five of them up one arm and it is coming out through the swing doors. Who was the trawler, it says. Nobody has moved. It is leaving a puddle at every table."
ORIGIN = {
    "maker": "an iceberg, in a clean apron",
    "today": "five ships, all hot",
    "needs": "swing doors, that swing",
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


def ship(w, c, u, f, k, hue, kind):
    s = np.cross(u, f)
    for e in (-1, 1):
        for i in range(4):
            q = (0.55, 1, 0.95, 0.6)[i]
            w.part = "ship"
            w.plate(c + f * 27 * k * (i - 1.5) + s * e * 19 * k * q + u * 14 * k, W.unit(s * e - u * 0.4 + f * 0.4 * ((i > 2) - (i < 1))), W.unit(f - s * e * 0.4 * ((i > 2) - (i < 1))), (27 * k, 7 * k, 27 * k), hue)
    w.part = "ship"
    w.plate(c + u * 27 * k, u, f, (32 * k, 6 * k, 90 * k), W.BLUE)
    if kind == 0:                                                 # with funnels
        for i in range(3):
            w.part = "ship"
            w.plate(c + f * 22 * k * (i - 1) + u * 54 * k, s, u, (14 * k, 14 * k, 32 * k), C if hue != C else B)
        w.plate(c + u * 36 * k, u, f, (24 * k, 9 * k, 66 * k), hue)
    else:                                                         # with sails
        for i in range(2):
            for m in range(2):
                w.part = "ship"
                w.plate(c + f * (34 * i - 14) * k + u * (48 + 26 * m) * k, f, s, (23 * k, 6 * k, (46 - 13 * m) * k), W.BLUE if m == 0 else hue)
            w.plate(c + f * (34 * i - 20) * k + u * 58 * k, s, u, (6 * k, 6 * k, 68 * k), B)


def table(w, d, f, k, hue):
    """a round one, with a cloth on it down to the ground"""
    s = np.cross(d, f)
    c = d * (R + 22)
    for h in range(2):
        w.part = "cloth"
        hoop(w, c + d * (17 + 33 * h) * k, d, f, (76 - 7 * h) * k, 13, 33 * k, 9, (W.BLUE, hue) if h else (hue,), tilt=0.12, off=h)
    for r in (56, 22):
        w.part = "cloth"
        hoop(w, c + d * 73 * k, d, f, r * k, max(5, round(math.tau * r / 34)), 34 * k, 9, (hue,) if r > 30 else (W.BLUE,), tilt=1.55)
    w.part = "candle"
    w.plate(c + d * 94 * k, s, d, (10 * k, 10 * k, 32 * k), W.BLUE)
    w.plate(c + d * 120 * k, s, d, (9 * k, 9 * k, 15 * k), C)
    for i in range(3):                                            # islands, who have been waiting since the soup
        a = math.tau * i / 3 + 0.5
        o = f * math.cos(a) + s * math.sin(a)
        q = c + o * 118 * k
        for h in range(4):
            r = (38, 36, 27, 13)[h] * k
            w.part = "diner"
            hoop(w, q + d * (18 + 26 * h) * k, d, f, r, max(5, round(math.tau * r / (26 * k))), 27 * k, 10, ((B, A, C)[i], W.BLUE) if h % 2 else ((B, A, C)[i],), tilt=0.15 * h, off=h % 2)
        for e in (-1, 1):
            w.part = "face"
            w.plate(q + d * 72 * k - o * 30 * k + np.cross(d, o) * 9 * k * e, -o, d, (9 * k, 8, 15 * k), W.BLUE if i else C)
        w.part = "cloth"
        w.plate(q + d * 46 * k - o * 38 * k, W.unit(-o + d * 0.2), d, (22 * k, 6, 26 * k), W.BLUE)


def rest(w):
    b0 = P(-20, 0, 26)                                            # it has got five of them
    n = 13
    for h in range(n):
        r = (150, 156, 152, 146, 138, 130, 124, 120, 118, 116, 108, 88, 52)[h] * 0.86
        z = 18 + 37 * h
        m1 = max(6, round(math.tau * r / 40))
        for i in range(m1):
            a = math.tau * (i + 0.5 * (h % 2)) / m1
            o = F * math.cos(a) + S * math.sin(a)
            k = 1 + 0.10 * math.sin(5 * a + 1.3 * h)
            front = math.cos(a) > 0.35
            if front and h < 6:
                w.part = "apron"                                  # in a clean apron
                w.plate(b0 + UP * z + o * (r * k + 10), o, UP, (math.tau * r * k / m1 * 0.95, 10, 36), C if h < 5 else W.BLUE)
            else:
                w.part = "ice"
                w.plate(b0 + UP * z + o * r * k, W.unit(o + UP * (0.05 if h < 10 else 0.6)), W.unit(UP - o * (0.05 if h < 10 else 0.6)), (math.tau * r * k / m1 * 0.95, 18, 38), (A, W.BLUE, A)[(i + h) % 3])
    for i in range(5):                                            # peaks, combed
        w.part = "ice"
        w.plate(b0 + UP * (510 + 8 * (i % 2)) + S * 24 * (i - 2) - F * 8 * (i % 2), S, W.unit(UP + S * 0.16 * (i - 2)), (30, 22, 44 - 6 * abs(i - 2)), W.BLUE if i % 2 else A)
    fc = b0 + UP * 404 + F * 104
    for e in (-1, 1):
        w.part = "face"
        w.plate(fc + S * 36 * e, F, UP, (24, 13, 33), W.BLUE)
        w.plate(fc + S * 30 * e + F * 9 - UP * 5, F, UP, (12, 10, 16), B)
        w.plate(fc + S * 38 * e + UP * 32, F, W.unit(S * e + UP * (0.5 if e > 0 else 0.0)), (9, 14, 38), B)
        for m in range(2):                                        # and a bow tie
            w.part = "tie"
            w.plate(b0 + UP * 316 + F * 118 + S * e * (20 + 21 * m), F, UP, (22, 13, 24 + 20 * m), B)
    w.part = "face"
    w.plate(fc - UP * 38 + F * 3, F, S, (10, 13, 32), B)
    ar = [b0 + UP * 280 - S * 104, b0 + UP * 270 - S * 214 + F * 30, b0 + UP * 390 - S * 250 + F * 80]
    tube(w, ar, 23, (A, W.BLUE), "arm", 31)
    t0 = ar[-1] + UP * 34                                         # three on the tray
    for r in (92, 56, 20):
        w.part = "tray"
        hoop(w, t0, UP, F, r, max(5, round(math.tau * r / 40)), 38, 10, (C,) if r > 80 else (B, W.BLUE), tilt=1.55)
    w.part = "tray"
    hoop(w, t0 + UP * 14, UP, F, 114, 19, 20, 9, (C,), tilt=-0.3)
    for i in range(3):
        a = math.tau * i / 3 + 0.4
        ship(w, t0 + UP * 16 + (F * math.cos(a) + S * math.sin(a)) * 50, UP, W.unit(-F * math.sin(a) + S * math.cos(a)), 0.86, (A, B, A)[i], i % 2)
    al = [b0 + UP * 280 + S * 104, b0 + UP * 210 + S * 170 + F * 56, b0 + UP * 236 + S * 150 + F * 220]
    tube(w, al, 23, (A, W.BLUE), "arm", 31)
    for i in range(2):                                            # and two up the arm
        q = al[1] + (al[2] - al[1]) * (0.30 + 0.66 * i) + UP * 34
        w.part = "tray"
        hoop(w, q, UP, F, 40, 8, 40, 9, (C, W.BLUE), tilt=1.5)
        ship(w, q + UP * 14, UP, S, 0.86, (B, C)[i], 1 - i)
    X = -250                                                      # the swing doors, still swinging
    for e in (-1, 1):
        for h in range(11):
            for m in range(2):
                w.part = "wall"
                w.plate(P(X, e * (222 + 44 * m), low(X, 230 * e) + 20 + 44 * h), F, UP, (43, 20, 43), B if (h + m) % 4 else W.BLUE)
        v = W.unit(-S * e + F * (0.75 if e > 0 else -0.55))
        for i in range(4):
            for h in range(8):
                rr = i == 1 and h == 5 or i == 2 and h == 5
                if rr:
                    continue
                w.part = "swing"
                w.plate(P(X, 196 * e, 14 + 43 * h) + v * 44 * (i + 0.5), np.cross(UP, v), UP, (43, 12, 42), C if h in (0, 7) or i in (0, 3) else W.BLUE)
    for i in range(12):
        w.part = "wall"
        w.plate(P(X, 44 * (i - 5.5), 432), F, S, (43, 20, 43), B if i % 3 else C)
    for i, (r, a) in enumerate(((0.86, 0.45), (0.92, -0.5), (1.22, 0.02), (1.02, 1.35), (1.02, -1.35), (1.42, 0.75), (1.42, -0.75), (1.75, 0.2), (1.75, -0.6))):
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        table(w, d, turned(d, UP), 1.0, (C, B, C, B, C, C, B, B, C)[i])
        dp = W.unit(d + turned(d, S) * 0.20)                      # it is leaving a puddle at every one
        for m in range(4):
            q = 2.0 * m
            f = turned(dp, F)
            w.part = "puddle"
            w.plate(dp * (R + 21) + (f * math.cos(q) + np.cross(dp, f) * math.sin(q)) * 13 * m, dp, f, (40 - 5 * m, 7, 46 - 6 * m), A)

    def clear(d1, x, z):
        return d1 @ UP > 0.48 or (d1 @ F > 0.0 and d1 @ UP > -0.42)

    def put(k, d1, x, z):                                         # and all of this is washing up
        f1 = turned(d1, UP + S * 0.5 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if k % 2:
            for i in range(6):
                w.part = "dish"
                r = 48 - 2 * ((k + i) % 3)
                w.plate(c1 + d1 * (12 + 15 * i) + s1 * 4 * math.sin(2 * i + k), d1, W.unit(f1 + s1 * 0.4 * i), (r * 1.3, 10, r * 1.3), W.BLUE if i % 2 else (B, C)[k // 2 % 2])
        else:
            for h in range(3):
                w.part = "cup"
                hoop(w, c1 + d1 * (18 + 27 * h), d1, f1, 32 + 5 * h, 8, 26, 9, ((A, C, B)[k // 2 % 3], W.BLUE) if h == 1 else ((A, C, B)[k // 2 % 3],), tilt=-0.2, off=h % 2)
            for m in range(4):
                a = -1.2 + 0.8 * m
                w.part = "cup"
                w.plate(c1 + d1 * (46 + 24 * math.sin(a)) + s1 * (48 + 20 * math.cos(a)), W.unit(s1 * math.cos(a) + d1 * math.sin(a)), W.unit(d1 * math.cos(a) - s1 * math.sin(a)), (12, 9, 21), W.BLUE)
    spread(w, 96, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (B if (i + h) % 2 else W.BLUE) if d1 @ UP > -0.2 and (i * 3 + h) % 7 else (C if (h // 2) % 2 else A), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "cup", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "face", "tie", "ship", "candle", "tray", "apron", "ice", "arm", "diner", "cloth", "swing", "wall", "puddle", "cup", "dish", "land", "core", "core")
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
    "whole": look(P(620, -470, 400), P(-20, 0, 240), 108, UP),
    "waiter": look(P(330, 40, 330), P(-20, -10, 330), 112, UP),
    "tray": look(P(250, -330, 540), P(40, -210, 420), 100, UP),
    "tables": look(P(200, 60, 330), P(440, 0, -110), 112, UP),
    "doors": look(P(-560, 60, 330), P(-60, 0, 230), 104, UP),
    "sitting": look(at_(1.5, 60, 210)[0], at_(0.6, 0, 230)[0], 110, at_(1.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Netting", "cytoplasm": ("Kitchen", "layers"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "ReindeerLichen", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Walrus", "Mass", 1), ("Mammuthus", "Time", 2), ("MuskOx", "Charge", 2), ("Bear", "Mass", 2))]
HIVES = []

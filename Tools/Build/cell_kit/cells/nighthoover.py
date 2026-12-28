"""The night being hoovered out of the corners of a city in the morning
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nighthoover"
SEED = 4897
NAME = "There Is Always Some Behind the Station"
DESCRIPTION = "In the morning somebody has to get the night out of the corners. There is a very long hose. There is always some behind the station, and it does not want to come."
ORIGIN = {
    "maker": "last night, what is left of it",
    "today": "a very long hose",
    "needs": "somebody who starts at six",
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


def dark(d):
    """how much of the night is still here"""
    return smooth(0.10, -0.25, float(d @ F) * 0.75 + float(d @ UP) * 0.66 + 0.10 * math.sin(7 * float(d @ S)))


def rest(w):
    b = W.unit(P(300, 60, low(300, 60)))                          # the machine
    f = turned(b, F)
    s = np.cross(b, f)
    c = b * (R + 92)
    for h in range(7):
        x = 40 * (h - 3)
        r = 78 * math.sqrt(max(0.12, 1 - (x / 158) ** 2))
        w.part = "hoover"
        hoop(w, c + f * x, f, b, r, round(math.tau * r / 38), 38, 15, (C, C, W.BLUE) if h != 3 else (B,), tilt=x / 158 * 0.7, off=h % 2)
    for e in (-1, 1):
        for g in (-1, 1):
            w.part = "wheel"
            hoop(w, b * (R + 40) + f * 78 * g + s * 82 * e, s, b, 27, 8, 16, 12, (B, W.BLUE), tilt=0)
        w.part = "face"
        w.plate(c - f * 128 + s * 30 * e + b * 26, -f, b, (15, 11, 21), W.BLUE)
        w.plate(c - f * 128 + s * 13 * e - b * 14, -f, W.unit(s * e + b * 0.4), (8, 11, 22), B)
    for h in range(7):                                            # the bag, and it is nearly full
        z = 78 + 44 * h
        r = (52, 84, 104, 112, 106, 84, 46)[h]
        w.part = "bag"
        hoop(w, b * (R + 92 + z) + f * 18, b, f, r, round(math.tau * r / 42), 43, 13, (B, B, W.BLUE) if h % 3 else (B,), tilt=(-0.6, -0.4, -0.15, 0, 0.2, 0.6, 1.0)[h], off=h % 2)
    for i in range(9):                                            # and there are a few stars showing through
        a = 2.4 * i
        z = 150 + 32 * (i % 6)
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "spark"
        w.plate(b * (R + 92 + z) + f * 18 + o * 124, o, W.unit(b + np.cross(b, o)), (15, 8, 15), C)
    pts = [c - f * 118 + b * 4, P(130, 130, 118), P(20, 60, 168), P(-70, -90, 190), P(-150, -140, 230)]
    tube(w, pts, 25, (W.BLUE, C, W.BLUE), "hose", 17)             # there is a very long hose
    p = W.unit(P(-176, -196, low(-176, -196)))                    # somebody has to
    g = turned(p, -F + S * 0.5)
    s1 = np.cross(p, g)
    for e in (-1, 1):
        for h in range(3):
            w.part = "legs"
            w.plate(p * (R + 32 + 38 * h) + s1 * 24 * e + g * 13 * e * (1 - h / 3), g, p, (29, 27, 36), A)
        w.part = "legs"
        w.plate(p * (R + 18) + s1 * 24 * e + g * (13 * e + 14), p, g, (31, 13, 58), W.BLUE)
    for h in range(5):                                            # in a pinny
        w.part = "body"
        r = 50 - 3 * abs(h - 1)
        hoop(w, p * (R + 146 + 35 * h), p, g, r, 9, 34, 12, (C, A, A, A, A, A, A, A, C) if h < 4 else (A,), tilt=0.06, off=0)
    h0 = p * (R + 352)
    orb(w, h0, p, g, 43, ((W.BLUE,), (W.BLUE, C)), "body", 5, 26)
    for m in range(8):                                            # and a scarf over the curlers
        a = math.pi * (m + 0.5) / 8
        for q in range(2):
            w.part = "curl"
            hoop(w, h0 + p * math.sin(a) * 52 + s1 * math.cos(a) * 52 - g * (4 + 27 * q), g, p, 12, 6, 23, 8, (B, C)[m % 2:m % 2 + 1], tilt=0)
    for e in (-1, 1):
        w.part = "face"
        w.plate(h0 + W.unit(g + s1 * 0.34 * e + p * 0.1) * 51, g, p, (8, 9, 12), B)
    wand0, wand1 = P(-150, -140, 230), W.unit(P(-392, -170, low(-392, -170))) * (R + 44)
    v = W.unit(wand1 - wand0)
    L = float(np.linalg.norm(wand1 - wand0))
    for i in range(8):
        w.part = "wand"
        w.plate(wand0 + v * L * (i + 0.5) / 8, np.cross(v, s1), v, (19, 19, L / 8 * 0.96), W.BLUE if i % 3 else C)
    tube(w, [p * (R + 300) + s1 * 52, p * (R + 250) + s1 * 76 + g * 40, wand0 + v * 40], 14, (A, W.BLUE), "body", 18)
    tube(w, [p * (R + 300) - s1 * 52, p * (R + 256) - s1 * 70 + g * 50, wand0 + v * 92], 14, (A, W.BLUE), "body", 18)
    e0 = W.unit(wand1)
    hx = W.unit(np.cross(e0, v))
    for i in range(6):
        w.part = "wand"
        w.plate(e0 * (R + 34) + hx * 38 * (i - 2.5) + turned(e0, v) * 22, e0, hx, (52, 27, 37), C)
    for i in range(64):                                           # and it does not want to come
        t = (i % 16) / 16
        k = i // 16
        a = 0.5 * (k - 1.5) + 0.35 * math.sin(4 * t + k)
        base = turned(e0, v)
        way = W.unit(base * math.cos(a) + np.cross(e0, base) * math.sin(a))
        th = 0.10 + 0.95 * t
        d = W.unit(e0 * math.cos(th) + way * math.sin(th))
        th2 = th + 0.05
        d2 = W.unit(e0 * math.cos(th2) + way * math.sin(th2))
        w.part = "night"
        w.plate(d * (R + 48 + 70 * math.sin(math.pi * t) + 20 * math.sin(3 * i)), W.unit(d + np.cross(d, way) * 0.4 * math.sin(i)), W.unit(d2 - d), (17 + 30 * t, 10, 44), B if i % 4 else A)
        if i % 5 == 2:
            w.part = "spark"
            w.plate(d * (R + 92 + 70 * math.sin(math.pi * t)), d, W.unit(way + np.cross(d, way)), (15, 9, 15), C)
    st = at_(-2.35, 0, 0)                                         # there is always some behind the station
    d, f2, s2 = st[1], -st[2], st[3]
    for i in range(7):
        for h in range(3):
            w.part = "station"
            if not (h == 0 and i in (2, 3, 4)) and not (h == 1 and i in (1, 5)):
                w.plate(d * (R + 34 + 46 * h) + s2 * 48 * (i - 3) + f2 * 60, f2, d, (47, 13, 45), C if (i + h) % 4 else W.BLUE)
            w.plate(d * (R + 34 + 46 * h) + s2 * 48 * (i - 3) - f2 * 60, -f2, d, (47, 13, 45), C if (i + h) % 4 else W.BLUE)
        for m in range(5):
            a = math.pi * (m + 0.5) / 5
            w.part = "station"
            o = f2 * math.cos(a) + d * math.sin(a)
            w.plate(d * (R + 160) + s2 * 48 * (i - 3) + o * 66, o, W.unit(np.cross(s2, o)), (46, 11, 40), W.BLUE if i % 2 else A)
    for m in range(3):
        w.part = "station"
        w.plate(d * (R + 190 + 40 * m) + f2 * 86, f2, d, (46, 26, 39), C)
    hoop(w, d * (R + 270) + f2 * 104, f2, d, 20, 8, 15, 8, (W.BLUE,), tilt=0)
    for i in range(26):                                           # quite a lot of it
        a = 2.4 * i
        r = 13 * math.sqrt(i)
        puff(w, d * (R + 62 + 34 * (i % 5)) - f2 * (112 + 20 * (i % 3)) + s2 * r * math.cos(a) * 2.4, d, f2, 30, B, "night", i, 0.8, 5, A)

    def clear(d1, x, z):
        return d1 @ b > 0.90 or d1 @ p > 0.93 or d1 @ e0 > 0.93 or d1 @ d > 0.88

    def put(k, d1, x, z):                                         # it is morning on this side
        g1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        q = np.cross(d1, g1)
        c1 = d1 * (rise(d1) + 2)
        dk = dark(d1)
        n = 1 + (k * 7) % 4
        for h in range(n):
            for o, wide in ((g1, 72), (-g1, 72), (q, 62), (-q, 62)):
                w.part = "flat"
                w.plate(c1 + o * (34 if abs(o @ g1) > 0.5 else 37) + d1 * (24 + 46 * h), o, d1, (wide, 9, 44), B if dk > 0.5 else (A, C, W.BLUE)[k % 3])
            for e in (-1, 1):
                w.part = "pane"
                if dk <= 0.5 or (k + h + e) % 3 == 0:
                    w.plate(c1 + g1 * 41 + q * 17 * e + d1 * (28 + 46 * h), g1, d1, (13, 5, 20), C if (A, C, W.BLUE)[k % 3] != C or dk > 0.5 else B)
        w.part = "flatroof"
        for e in (-1, 1):
            w.plate(c1 + d1 * (46 * n + 19) + q * 19 * e, W.unit(d1 + q * 0.8 * e), g1, (50, 9, 78), B if dk > 0.5 else (C, A, A)[k % 3])
    spread(w, 104, clear, put)

    def paint(d1, i, h):
        k = dark(d1)
        if k > 0.5:
            return ("land", B if (i * 3 + h * 5) % 9 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", ((C if (h // 3) % 2 else A) if (i + 2 * h) % 6 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if math.cos(q) > 0 else B) if int((lat + 1.6) * 6) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "broom", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "face", "spark", "curl", "hose", "wand", "body", "legs", "wheel", "hoover", "bag", "station", "night", "pane", "flat", "flatroof", "land", "core", "core")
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
    "whole": look(P(260, -820, 440), P(-40, 0, 130), 108, UP),
    "machine": look(P(540, -190, 230), P(270, 60, 170), 106, UP),
    "her": look(P(-10, -430, 330), P(-190, -160, 220), 108, UP),
    "hose": look(P(200, -60, 260), P(-150, -120, 200), 110, UP),
    "night": look(at_(-0.6, 0, 200)[0], at_(-1.5, -110, 80)[0], 110, at_(-1.0)[1]),
    "station": look(at_(-1.75, 30, 190)[0], at_(-2.35, 0, 120)[0], 108, at_(-2.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Cinders", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wisp", "Space", 4), ("Acherontia", "Time", 4), ("Raccoon", "Charge", 2), ("Tomopteris", "Mass", 4), ("SeaAngel", "Space", 4))]
HIVES = []

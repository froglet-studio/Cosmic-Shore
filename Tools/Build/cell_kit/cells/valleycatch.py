"""Two mountains throwing the sun to each other across a valley
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "valleycatch"
SEED = 4918
NAME = "Yours"
DESCRIPTION = "They have been throwing it back and forwards since breakfast. Yours, says the one in the east. The one in the west has got the light in its eyes. It is always the west that drops it."
ORIGIN = {
    "maker": "two mountains, with nothing on until tea",
    "today": "a sun, that is still quite warm",
    "needs": "a valley, to throw it over",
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


def player(w, e, hue):
    """a mountain: e is which side of the valley it is on"""
    c = P(410 * e, 0, low(410, 0) + 22)
    f = W.unit(-F * e)
    u = W.unit(UP + F * 0.12 * e)
    for h in range(11):
        r = 158 - 12.4 * h
        w.part = "rock"
        hoop(w, c + u * (18 + 38 * h), u, f, r, max(5, round(math.tau * r / 40)), 41, 17, (hue, hue, hue, W.BLUE) if h < 9 else (W.BLUE,), tilt=0.3, off=h % 2)
    hd = c + u * 330
    s = np.cross(u, f)
    return c, u, f, s, hd


def sun(w, c, r, v, squash=1.0, up=None, part="sun"):
    up = UP if up is None else up
    n = max(4, round(math.pi * r / 34))
    for h in range(n):
        la = -math.pi / 2 + math.pi * (h + 0.5) / n
        w.part = part
        rr = r * math.cos(la)
        m1 = max(4, round(math.tau * rr / 36))
        for i in range(m1):
            a = math.tau * (i + 0.5 * (h % 2)) / m1
            o = v * math.cos(a) + np.cross(up, v) * math.sin(a)
            nn = W.unit(o * math.cos(la) + up * math.sin(la) / squash)
            w.plate(c + o * rr + up * r * math.sin(la) * squash, nn, np.cross(up, o), (math.pi * r / n * 0.92 * (squash * 0.5 + 0.5), 13, math.tau * rr / m1 * 0.93), C if (i + 2 * h) % 6 else W.BLUE)


def rest(w):
    c, u, f, s, hd = player(w, 1, A)                              # yours, says the one in the east
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + f * 66 + s * 24 * e, f, u, (22, 11, 30), W.BLUE)
        w.plate(hd + f * 76 + s * 22 * e, f, u, (10, 9, 14), B)
    for m in range(5):
        a = math.pi * (m + 0.5) / 5
        w.part = "face"
        w.plate(hd + f * 84 - u * (30 + 20 * math.sin(a)) + s * 36 * math.cos(a), f, W.unit(s * math.sin(a) - u * math.cos(a)), (9, 12, 22), B)
    tube(w, [c + u * 230 + s * 82, c + u * 300 + s * 136 + f * 30, c + u * 420 + s * 110 + f * 100], 21, (A, W.BLUE), "arm", 29)
    tube(w, [c + u * 230 - s * 82, c + u * 310 - s * 130 + f * 40, c + u * 400 - s * 76 + f * 120], 21, (A, W.BLUE), "arm", 29)
    c, u, f, s, hd = player(w, -1, B)                             # and the one in the west has got the light in its eyes
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + f * 68 + s * 24 * e, f, W.unit(s + u * 0.3 * e), (9, 12, 34), C)
        w.plate(hd + f * 62 + s * 25 * e + u * 22, f, W.unit(s * e - u * 0.5), (8, 12, 30), C)
    hoop(w, hd + f * 82 - u * 38, f, u, 15, 6, 15, 10, (C,), tilt=0)
    tube(w, [c + u * 230 + s * 82, c + u * 330 + s * 140 + f * 40, hd + u * 40 + s * 24 + f * 120], 21, (B, W.BLUE), "arm", 29)
    tube(w, [c + u * 230 - s * 82, c + u * 200 - s * 158 + f * 70, c + u * 300 - s * 170 + f * 150], 21, (B, W.BLUE), "arm", 29)
    top = P(-30, 0, 470)                                          # it is up there now
    sun(w, top, 96, F)
    for i in range(12):
        a = math.tau * i / 12
        o = F * math.cos(a) + UP * math.sin(a)
        for m in range(2):
            w.part = "ray"
            w.plate(top + o * (134 + 36 * m), S, o, (24 - 8 * m, 12, 34), C if m == 0 else W.BLUE)
    for i in range(13):                                           # that is how it got there
        t = i / 12
        q = P(330 - 250 * t, 0, 330 + 190 * t - 62 * t * t)
        v = W.unit(-F * 250 + UP * (190 - 124 * t))
        w.part = "trail"
        hoop(w, q, v, S, 26 + 40 * t, 6 + round(5 * t), 30, 7, (W.BLUE, C) if i % 2 else (W.BLUE,), tilt=0, off=i % 2)
    for i in range(9):                                            # the valley, looking up
        for j in range(9):
            x, y = 48 * (i - 4), 56 * (j - 4)
            d = W.unit(P(x, y, low(x, y)))
            hot = math.hypot(x + 30, y) < 140
            w.part = "floor"
            w.plate(d * (R + 24), d, turned(d, F), (47, 11, 54), (C if hot else (A if (i + j) % 2 else W.BLUE)))
    for i, (x, y) in enumerate(((-150, -170), (-60, -210), (50, -190), (140, -150), (-140, 160), (-40, 210), (60, 180), (150, 170), (-170, 20), (120, 10))):
        d = W.unit(P(x, y, low(x, y)))
        hs(w, d * (R + 30), d, turned(d, F * math.cos(i) + S * math.sin(i)), (B, W.BLUE, A)[i % 3], C if i % 2 else B, 1 + i % 2, 0.78, C)
    for i in range(12):
        a = 2.399 * i
        r = 24 * math.sqrt(i + 1)
        x, y = -20 + r * math.cos(a), r * math.sin(a)
        d = W.unit(P(x, y, low(x, y)))
        w.part = "folk"
        person(w, d * (R + 30), d, turned(d, F * math.cos(a) + S * math.sin(a)), (A, B, W.BLUE)[i % 3], (B, C, A)[i % 3], (2.5, 0.4) if i % 3 else (2.8, 2.8), 0.86)
    for i in range(15):                                           # it is always the west that drops it
        t = -1.18 - 0.17 * i
        y = 150 * math.sin(2.4 * i)
        d, f, s = at_(t, y, 0)[1:]
        r = 40 + 9 * (i * 5 % 3)
        q = (0.62, 0.45, 0.8)[i % 3]
        sun(w, d * (R + 22 + r * q), r, f, q, d, "old")
        for m in range(7):
            b1 = math.tau * m / 7
            o = f * math.cos(b1) + s * math.sin(b1)
            w.part = "splat"
            w.plate(d * (R + 27) + o * (r + 25), d, o, (16, 8, 26), C if (m + i) % 3 else W.BLUE)

    def clear(d1, x, z):
        return d1 @ UP > 0.42 and abs(float(d1 @ S)) < 0.62 or (d1 @ F < 0.1 and abs(float(d1 @ S)) * R < 236)

    def put(k, d1, x, z):                                         # and some that would like a go
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            for h in range(5):
                r = 72 - 13 * h
                w.part = "far"
                hoop(w, c1 + d1 * (14 + 33 * h), d1, f1, r, max(5, round(math.tau * r / 36)), 36, 13, ((A, B)[k // 3 % 2],) * 2 + (W.BLUE,) if h < 4 else (W.BLUE,), tilt=0.35, off=h % 2)
            for e in (-1, 1):
                w.part = "face"
                w.plate(c1 + d1 * 92 + f1 * 48 + np.cross(d1, f1) * 13 * e, f1, d1, (13, 9, 20), W.BLUE)
        elif k % 3 == 1:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)

    def paint(d1, i, h):
        return ("land", ((A if d1 @ F > 0 else B) if (h // 2) % 3 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "windmill", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="sheep")
    land.first(w, "face", "ray", "sun", "trail", "folk", "window", "door", "house", "roof", "arm", "rock", "old", "splat", "floor", "far", "tree", "land", "core", "core")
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
    "whole": look(P(60, -860, 330), P(0, 0, 230), 108, UP),
    "catch": look(P(190, -190, 430), P(-330, 20, 320), 108, UP),
    "valley": look(P(20, 330, 90), P(-20, 0, 330), 112, UP),
    "east": look(P(-200, -120, 330), P(400, 0, 300), 104, UP),
    "dropped": look(at_(-1.2, 230, 330)[0], at_(-1.9, 0, 40)[0], 110, at_(-1.3)[1]),
    "above": look(P(-60, 0, 690), P(10, 0, 0), 114, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Hedgerow", "layers"), "sky": "Onthree"}
FLORA = [
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("AntLion", "Mass", 4), ("Vinegaroon", "Charge", 4), ("Rupicola", "Space", 4), ("Upupa", "Time", 4), ("Monitor", "Mass", 4))]
HIVES = []

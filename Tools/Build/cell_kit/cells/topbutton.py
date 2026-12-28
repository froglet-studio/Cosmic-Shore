"""A mountain trying to do up its own top button
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "topbutton"
SEED = 4950
NAME = "It Must Have Shrunk"
DESCRIPTION = "The mountain has got a wedding to go to and the snow will not meet round the neck. It must have shrunk, says the mountain. Two men are pulling."
ORIGIN = {
    "maker": "a mountain, in its good coat",
    "today": "two people, and a rope each",
    "needs": "a wedding, at three",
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
    c = P(0, 0, 12)
    H = 34
    def rad(h):
        return (236, 230, 221, 209, 194, 176, 157, 138, 122, 111)[h]
    for h in range(10):                                           # the coat, it is all snow
        r = rad(h)
        gap = 0.0 if h < 8 else (0.20, 0.42)[h - 8]
        m1 = round(math.tau * r / 45)
        for m in range(m1):
            a = math.tau * (m + 0.5 * (h % 2)) / m1
            a1 = math.atan2(math.sin(a), math.cos(a))
            if abs(a1) < gap:
                continue
            o = F * math.cos(a) + S * math.sin(a)
            edge = abs(a1) < 0.16 + gap
            w.part = "coat"
            w.plate(c + UP * (20 + H * h) + o * r, W.unit(o + UP * 0.34), UP, (math.tau * r / m1 * 0.93, 15, H), A if edge else W.BLUE if (m + h) % 3 else A)
    for h in range(7):                                            # those ones were all right
        w.part = "button"
        p = c + UP * (32 + H * h) + F * (rad(h) + 15)
        hoop(w, p, W.unit(F + UP * 0.34), UP, 11, 5, 15, 13, (C,), tilt=0)
    for q in (-1, 1):                                             # the lapels
        for m in range(5):
            w.part = "lapel"
            w.plate(c + UP * (348 - 31 * m) + F * (118 + 12 * m) + S * q * (74 - 12 * m), W.unit(F + S * 0.5 * q + UP * 0.3), W.unit(UP + S * 0.4 * q), (43 - 5 * m, 13, 32), B)
    n0 = c + UP * 344
    for h in range(3):                                            # its neck, it is a lot of neck
        w.part = "neck"
        hoop(w, n0 + UP * (6 + 28 * h), UP, F, 98 + 7 * h, 16, 29, 17, (C, C, B), tilt=0.1, off=h % 2)
    hd = n0 + UP * 78
    for h in range(7):                                            # it has gone rather red
        r = (112, 124, 126, 114, 92, 62, 26)[h]
        w.part = "head"
        hoop(w, hd + UP * (16 + 36 * h), UP, F, r, max(6, round(math.tau * r / 40)), 38, 15, ((C, C, C, B) if h < 4 else (W.BLUE, W.BLUE, A)), tilt=(-0.2, 0, 0.15, 0.45, 0.65, 0.8, 1.0)[h], off=h % 2)
    for q in (-1, 1):                                             # not breathing
        g = W.unit(F + S * 0.36 * q)
        w.part = "face"
        w.plate(hd + UP * 104 + g * 132, g, UP, (41, 14, 43), W.BLUE)
        w.plate(hd + UP * 90 + g * 143, g, UP, (17, 10, 17), B)
        w.plate(hd + UP * 143 + g * 128, g, W.unit(S * q + UP * 0.5), (14, 16, 58), A)
        orb(w, hd + UP * 46 + W.unit(F + S * 0.62 * q) * 124, UP, F, 32, ((C,), (C, C, B)), "face", 4, 23)    # it is holding it
    w.part = "face"
    w.plate(hd + UP * 72 + F * 146, F, UP, (24, 32, 34), B)
    hoop(w, hd + UP * 34 + F * 136, F, UP, 11, 6, 13, 12, (B,), tilt=0)
    for q in (-1, 1):                                             # and pull
        k0 = n0 + UP * 4 + F * 70 + S * 92 * q
        d1 = W.unit(UP * 0.80 + F * 0.30 + S * 0.72 * q)
        e = d1 * (R + 86)
        L = [k0 + (e - k0) * t - UP * 26 * math.sin(math.pi * t) for t in np.linspace(0, 1, 13)]
        for p0, p1 in zip(L, L[1:]):
            w.part = "rope"
            w.plate((p0 + p1) * 0.5, W.unit(np.cross(p1 - p0, F)), p1 - p0, (13, 13, float(np.linalg.norm(p1 - p0)) * 0.96), C)
        for m in range(4):
            v = W.unit(d1 + (S * 0.22 * q) * m)
            w.part = "folk"
            person(w, v * (R + 16), W.unit(v + S * 0.35 * q), turned(v, -S * q), (B, A, W.BLUE, C)[m], (C, B, C, A)[m], (1.5, 1.5), 1.12)
    w.part = "button"                                             # that is the one
    hoop(w, n0 + F * 134 - S * 46 + UP * 10, W.unit(F + S * -0.3), UP, 17, 6, 19, 14, (C,), tilt=0)
    for q in (-1, 1):                                             # sleeves
        tube(w, [c + UP * 292 + S * 150 * q, c + UP * 208 + S * 232 * q + F * 40, c + UP * 250 + S * 176 * q + F * 160], 31, (W.BLUE, A, W.BLUE), "coat", 36)
        orb(w, c + UP * 262 + S * 160 * q + F * 182, UP, F, 31, ((C,), (C,)), "hand", 4, 20)
    w.part = "flower"
    for m in range(7):                                            # a flower, it is a whole meadow
        a = math.tau * m / 7
        o = UP * math.cos(a) + S * math.sin(a)
        w.plate(c + UP * 264 + F * 190 + S * 92 + o * 21, F, o, (17, 10, 22), B)
    w.plate(c + UP * 264 + F * 194 + S * 92, F, UP, (17, 13, 17), C)
    th = 0.98                                                     # the church, they have started the organ
    p, d, f, s = at_(th, 0, 14)
    for h in range(4):
        for m in range(7):
            for q in (-1, 1):
                w.part = "church"
                w.plate(p + d * (18 + 34 * h) + f * 36 * (m - 3) + s * 66 * q, s * q, d, (34, 12, 32), W.BLUE if (m + h) % 4 else A)
    for m in range(7):
        for q in (-1, 1):
            for j in range(2):
                w.part = "church"
                w.plate(p + d * (158 + 25 * j) + f * 36 * (m - 3) + s * (54 - 34 * j) * q, W.unit(d + s * 0.75 * q), f, (43, 12, 34), B)
    for h in range(6):
        for q, g in ((1, f), (-1, f), (1, s), (-1, s)):
            w.part = "church"
            w.plate(p + d * (20 + 35 * h) - f * 160 + g * 33 * q, g * q, d, (62, 12, 33), W.BLUE if h % 3 else A)
    for h in range(4):
        hoop(w, p + d * (232 + 28 * h) - f * 160, d, f, 38 - 10 * h, 6, 29, 11, (C,), tilt=0.35, off=h % 2)
    for i in range(18):                                           # everybody is here
        a = 0.70 + 0.075 * (i // 2)
        e = 1 if i % 2 else -1
        p, d, f, s = at_(a, 150 * e + 26 * e * (i // 2 % 2), 14)
        w.part = "folk"
        person(w, p, d, turned(d, UP), (A, C, B, W.BLUE)[i % 4], (C, B, W.BLUE, A)[i % 4], ((0.4, 0.4), (2.6, 0.4), (0.4, 1.5))[i % 3], 1.05)
    br = W.unit(F * 0.86 - S * 0.50)                 # and she has been here since two
    f1 = turned(br, UP)
    s1 = np.cross(br, f1)
    for h in range(8):
        r = (118, 106, 92, 77, 62, 48, 35, 19)[h]
        w.part = "bride"
        hoop(w, br * (R + 26 + 32 * h), br, f1, r, max(6, round(math.tau * r / 36)), 34, 12, (W.BLUE, W.BLUE, W.BLUE, C), tilt=0.38, off=h % 2)
    for q in (-1, 1):
        w.part = "face"
        w.plate(br * (R + 178) + f1 * 66 + s1 * 21 * q, W.unit(f1 + br * 0.4), br, (17, 14, 21), B)
        w.plate(br * (R + 206) + f1 * 56 + s1 * 21 * q, W.unit(f1 + br * 0.4), W.unit(s1 * q - br * 0.3), (8, 12, 27), C)

    def clear(d1, x, z):
        return d1 @ UP > 0.44 or d1 @ W.unit(UP * math.cos(th) + F * math.sin(th)) > 0.80 or d1 @ br > 0.93

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 5 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, C)[k // 5 % 3], (C, B, B)[k // 5 % 3], 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if (h // 2) % 3 == 0 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "face", "button", "flower", "hand", "rope", "lapel", "neck", "head", "coat", "folk", "bride", "church", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(820, -300, 520), P(40, 0, 200), 104, UP),
    "face": look(P(420, 60, 470), P(40, 0, 430), 104, UP),
    "pull": look(P(300, -430, 330), P(20, -60, 330), 108, UP),
    "church": look(at_(1.45, 60, 330)[0], P(180, 0, 160), 106, UP),
    "up": look(P(330, 20, 130), P(110, 0, 330), 108, UP),
    "bride": look(P(560, -520, 200), P(300, -140, 60), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Ithasmymoney", "cytoplasm": ("Parade", "even"), "sky": "Pleats"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Rosette", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Space", 2), ("Ankylosaur", "Charge", 2), ("Dimetrodon", "Time", 2), ("Diplodocus", "Mass", 2), ("Pachycephalosaurus", "Space", 2))]
HIVES = []

"""A river doing up a gorge like a shoelace
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "gorgelace"
SEED = 4908
NAME = "Round the Tree and Down the Hole"
DESCRIPTION = "The gorge has come undone again. The river is doing it up, over and under, all the way to the top. It says the words to itself. It has gone round the tree. It can not find the hole."
ORIGIN = {
    "maker": "a gorge, that has come undone",
    "today": "one river, long enough",
    "needs": "eight holes, or it may be nine",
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


NL = 7


def rim(i, e):
    """hole i on side e, along the top of the gorge"""
    t = -0.98 + 0.235 * i
    return at_(t, e * (96 + 5 * i), 206)


def ribbon(w, p, q, d, wide, hue, part, sag=0.0, seg=36):
    v = q - p
    L = float(np.linalg.norm(v))
    n = max(2, round(L / seg))
    for m in range(n):
        g = (m + 0.5) / n
        s0 = 4 * sag * g * (1 - g)
        t = W.unit(v + d * 4 * sag * (1 - 2 * g))
        w.part = part
        w.plate(p + v * g + d * s0, W.unit(np.cross(np.cross(t, d), t)), t, (wide, 12, L / n * 0.95), hue if m % 4 else W.BLUE)


def rest(w):
    for i in range(22):                                           # the two sides of it, in their layers
        t = -1.12 + 0.081 * i
        for e in (-1, 1):
            for h in range(5):
                p, d, f, s = at_(t, e * (100 + 3 * i - 6 * (h - 2)), 26 + 41 * h)
                w.part = "wall"
                w.plate(p, s, f, (39, 26, 40), (C, C, B, C, B)[h] if (i + h) % 5 else W.BLUE)
            for m in range(3):
                p, d, f, s = at_(t, e * (112 + 3 * i + 40 * m), 214 - 6 * m)
                w.part = "top"
                w.plate(p, W.unit(d + s * e * 0.15 * m), f, (38, 13, 40), B if (i + m) % 4 else W.BLUE)
            for h in range(4):
                p, d, f, s = at_(t, e * (212 + 3 * i + 7 * (3 - h)), 26 + 45 * h)
                w.part = "wall"
                w.plate(p, s, f, (43, 14, 40), C if (h + i // 2) % 3 else B)
    for i in range(NL):                                           # the holes
        for e in (-1, 1):
            p, d, f, s = rim(i, e)
            w.part = "hole"
            hoop(w, p + d * 17 + s * e * 34, d, f, 21, 8, 17, 9, (W.BLUE,), tilt=1.4)
    for i in range(NL - 1):                                       # over and under, all the way to the top
        for e in (-1, 1):
            p, d, f, s = rim(i, e)
            q = rim(i + 1, -e)[0]
            n = W.unit(d + rim(i + 1, -e)[1])
            ribbon(w, p + d * 26 + s * e * 24, q + d * 26 - s * e * 24, n, 34, A, "river", 46 if e > 0 else 14)
    kn, dk, fk, sk = at_(-0.98 + 0.235 * NL, 0, 300)              # it has gone round the tree
    for e in (-1, 1):
        p = rim(NL - 1, e)[0] + rim(NL - 1, e)[1] * 26
        ribbon(w, p, kn - sk * 20 * e, dk, 34, A, "river", 20)
    for h in range(4):
        w.part = "river"
        hoop(w, kn + dk * (-26 + 20 * h), dk, fk, 40 + 3 * (h % 2), 9, 20, 17, (A, A, W.BLUE), tilt=0, off=h % 2)
    lp = []                                                       # that is one loop
    for m in range(20):
        a = math.tau * m / 20
        lp.append(kn + sk * (30 + 128 * (1 - math.cos(a))) + (dk * 0.8 + fk * 0.6) * 104 * math.sin(a) * (0.6 + 0.4 * (1 - math.cos(a)) / 2) + dk * 60 * (1 - math.cos(a)) / 2)
    for m in range(20):
        a0, a1 = lp[m], lp[(m + 1) % 20]
        v = W.unit(a1 - a0)
        ax = W.unit(fk * 0.8 - dk * 0.6)
        w.part = "river"
        w.plate((a0 + a1) / 2, W.unit(np.cross(v, ax)), v, (36, 12, float(np.linalg.norm(a1 - a0)) * 0.96), A if m % 4 else W.BLUE)
    pts = [kn - sk * 34, kn - sk * 130 + dk * 74, kn - sk * 230 + dk * 60 + fk * 40, kn - sk * 262 + dk * 120 + fk * 120]
    for a0, a1 in zip(pts, pts[1:]):                              # and it can not find the hole
        ribbon(w, a0, a1, dk, 34, A, "river", 8)
    v = W.unit(pts[3] - pts[2])
    hd = pts[3] + v * 34
    for h in range(3):
        w.part = "tip"
        hoop(w, hd + v * 24 * h, v, dk, (30, 30, 21)[h], 7, 23, 10, (C, W.BLUE) if h == 1 else (C,), tilt=(0, 0, 0.6)[h], off=h % 2)
    g = W.unit(np.cross(v, W.unit(np.cross(dk, v))) * 0.6 + v * 0.7)
    q = W.unit(np.cross(g, dk))
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + v * 40 + dk * 34 + q * 17 * e, W.unit(dk + v), v, (17, 11, 19), W.BLUE)
        w.plate(hd + v * 46 + dk * 41 + q * 16 * e, W.unit(dk + v), v, (8, 9, 9), B)
    tr = at_(-0.98 + 0.235 * NL, 0, 0)                            # this is the tree
    for h in range(11):
        w.part = "trunk"
        hoop(w, tr[1] * (R + 24 + 40 * h), tr[1], tr[2], 25 - h, 6, 38, 13, (B, B, W.BLUE), tilt=0, off=h % 2)
    orb(w, tr[1] * (R + 545), tr[1], tr[2], 88, ((C, C, B), (C, W.BLUE, C)), "leaf", 7, 36)
    for i in range(15):                                           # down at the bottom there is only the washing up
        for j in range(3):
            p, d, f, s = at_(-1.1 + 0.115 * i, 46 * (j - 1), 14)
            w.part = "bed"
            w.plate(p, W.unit(d + s * 0.12 * (j - 1)), f, (45, 11, 52), (B if j != 1 else W.BLUE) if (i + j) % 3 else A)
        if i % 2:
            w.part = "stone"
            p, d, f, s = at_(-1.1 + 0.115 * i, 28 * math.sin(3 * i), 36)
            w.plate(p, W.unit(d + f * 0.3), s, (30, 26, 34), C if i % 4 == 1 else W.BLUE)
    for i in range(5):                                            # there are boats on it, holding on
        e = 1 if i % 2 else -1
        p, d, f, s = rim(i, e)
        q = rim(i + 1, -e)[0]
        g0 = 0.5
        sag = 46 if e > 0 else 14
        c = p + d * 26 + (q - p) * g0 + d * (sag + 14)
        v = W.unit(q - p)
        x = np.cross(d, v)
        if e < 0 and i % 4 == 0:
            continue
        for o in (-1, 1):
            w.part = "boat"
            w.plate(c + d * 12 + x * 12 * o, W.unit(x * o - d * 0.4), v, (19, 6, 50), C)
        w.part = "boat"
        w.plate(c + d * 46, x, d, (30, 6, 46), W.BLUE)
    for i in range(12):                                           # the other end just goes into the sea
        t = -1.02 - 0.075 * i
        p, d, f, s = at_(t, 60 * math.sin(0.7 * i), 24)
        w.part = "river"
        w.plate(p, d, W.unit(f + s * 0.4 * math.cos(0.7 * i)), (40, 12, 38), A if i % 4 else W.BLUE)

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        y = abs(float(d1 @ S)) * R
        return y < 330 and -1.25 < t < 1.02 or y < 110 and -2.0 < t < 0

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 7 == 0:                                            # this one does it with velcro
            for e in (-1, 1):
                for i in range(4):
                    for h in range(2):
                        w.part = "wall"
                        w.plate(c1 + s1 * 34 * e + f1 * 37 * (i - 1.5) + d1 * (22 + 37 * h), s1, f1, (36, 12, 36), C if h else B)
            for i in (-1, 1):
                w.part = "top"
                w.plate(c1 + f1 * 38 * i + d1 * 86, d1, s1, (32, 10, 104), A if i > 0 else W.BLUE)
        elif k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if (h // 3) % 2 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "boot", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "face", "tip", "hole", "boat", "river", "stone", "trunk", "leaf", "bed", "top", "wall", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(330, -760, 430), P(20, 0, 160), 110, UP),
    "above": look(P(-60, 0, 690), P(0, 0, 60), 116, F),
    "inside": look(at_(-0.86, 0, 90)[0], at_(0.0, 0, 130)[0], 112, at_(-0.6)[1]),
    "bow": look(P(330, 330, 640), P(270, 20, 230), 104, UP),
    "hole": look(P(560, -480, 400), P(310, -190, 260), 104, UP),
    "up": look(at_(-1.05, 60, 470)[0], at_(-0.1, 0, 190)[0], 108, at_(-0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Pond", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Salamander", "Mass", 4), ("Sunbittern", "Charge", 4), ("Triturus", "Space", 4), ("Calopteryx", "Time", 4), ("Catfish", "Mass", 4))]
HIVES = []

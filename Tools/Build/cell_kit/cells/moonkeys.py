"""The moon locked out of the night with its pockets turned out on the step
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonkeys"
SEED = 4939
NAME = "It Was in the Other Crescent"
DESCRIPTION = "The moon has come home and it cannot get in. It has turned everything out on the step. It was in the other crescent, it says."
ORIGIN = {
    "maker": "a moon, home rather late",
    "today": "a front door",
    "needs": "another crescent, round the back",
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


def crescent(w, c, n, up_, k, thick, part, hue, bite=0.62):
    """the thin sort: a round one with a round piece gone, opening to the side"""
    v = up_
    x = np.cross(v, n)
    m1 = 21
    for i in range(m1):
        a = -1.92 + 3.84 * (i + 0.5) / m1
        o = x * math.cos(a) + v * math.sin(a)
        d_ = bite * k
        q = -d_ * math.cos(a)
        r1 = 0.84 * k                                             # where the piece that is gone begins
        inn = q + math.sqrt(max(0.0, r1 * r1 - (d_ * math.sin(a)) ** 2)) if abs(d_ * math.sin(a)) < r1 else 0.0
        wide = k - inn
        if wide < 8:
            continue
        for e in (-1, 1):
            w.part = part
            w.plate(c + o * (inn + wide / 2) + n * e * thick * 0.5, n, o, (3.84 * (inn + wide * 0.6) / m1 * 0.96, thick * 0.5, wide), hue if i % 4 else W.BLUE)
        w.part = part
        w.plate(c + o * (k + 6), o, np.cross(n, o), (thick * 1.3, 11, 3.84 * k / m1 * 0.96), hue)


def rest(w):
    for i in range(15):                                           # this is the night, it is all in there
        for h in range(11):
            y = 44 * (i - 7)
            zb = max(-250, low(-90, y))
            z = zb + 22 + (452 - zb) * h / 10.5
            if abs(y) < 90 and z < 330:
                continue
            if abs(abs(i - 7) - 5) < 1 and h in (6, 7):
                continue
            w.part = "wall"
            w.plate(P(-90, y, z), F, UP, (43, 18, (452 - zb) / 10.5 * 0.95), B if (3 * i + 5 * h) % 11 else W.BLUE)
            if (3 * i + 7 * h) % 10 == 4:                         # you can see some of it from here
                for m in range(2):
                    w.part = "star"
                    q = 0.4 + 1.571 * m
                    w.plate(P(-74 + 5 * m, y, z), F, S * math.cos(q) + UP * math.sin(q), (7, 7, 30), C)
    for e in (-1, 1):                                             # a light on upstairs would have been nice
        for m in range(3):
            w.part = "frame"
            w.plate(P(-82, 220 * e + 32 * (m - 1), 262), F, UP, (9, 12, 96), W.BLUE)
            w.plate(P(-82, 220 * e, 220 + 42 * m), F, S, (9, 12, 74), W.BLUE)
        for h in range(8):
            w.part = "frame"
            w.plate(P(-78, 100 * e, 36 + 41 * h), F, UP, (26, 34, 40), W.BLUE if h % 3 else C)
    for m in range(6):
        w.part = "frame"
        w.plate(P(-78, 37 * (m - 2.5), 346), F, S, (26, 34, 36), W.BLUE if m % 2 else C)
    for i in range(4):                                            # it is shut
        for h in range(7):
            w.part = "front"
            w.plate(P(-88, 43 * (i - 1.5), 40 + 43 * h), F, UP, (42, 14, 42), A if (h not in (0, 3, 6)) else W.BLUE)
    w.part = "knob"
    w.plate(P(-72, 0, 168), F, S, (17, 12, 52), C)
    hoop(w, P(-68, 0, 250), F, UP, 20, 8, 15, 11, (C,), tilt=0)
    orb(w, P(-66, -66, 168), F, UP, 13, ((C,), (C,)), "knob", 3, 13)
    w.plate(P(-74, -66, 134), F, UP, (9, 10, 17), W.BLUE)
    for k in range(5):                                            # the step
        for j in range(9 + k):
            w.part = "step"
            x = -30 + 52 * k
            y = 44 * (j - (8 + k) / 2)
            w.plate(P(x, y, 18 - 25 * k), UP, S, (50, 26, 42), C if (j + k) % 4 else W.BLUE)
    mc = P(60, 52, 236)                                           # the moon
    n = W.unit(F * 0.72 - S * 0.69)
    crescent(w, mc, n, UP, 172, 54, "moon", C, 0.62)
    x = np.cross(UP, n)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(mc + x * 112 + UP * 34 + n * 32 * e, n, UP, (15, 13, 26), A)
        w.plate(mc + x * 104 + UP * 64 + n * 32 * e, n, W.unit(x - UP * 0.4), (9, 13, 32), A)
        w.plate(mc + x * 92 - UP * 34 + n * 32 * e, n, W.unit(x + UP * 0.25), (9, 13, 34), A)
        lg = mc + n * 24 * e + x * 96 - UP * 146
        tube(w, [lg, P(float(lg @ F) + 6, float(lg @ S), 26)], 17, (W.BLUE, C), "leg", 25)
        w.part = "leg"
        w.plate(P(float(lg @ F) + 22, float(lg @ S), 34), UP, F, (32, 24, 60), A)
        am = mc + n * 40 * e + x * 120
        tube(w, [am, am + n * 52 * e - UP * 58, am + n * 34 * e - UP * 112 - x * 34], 14, (C, W.BLUE), "leg", 22)
        pk = mc + n * 46 * e + x * 116 - UP * 96                  # both of its pockets
        for m in range(3):
            w.part = "pocket"
            w.plate(pk + n * (8 + 18 * m) * e - UP * 5.4 * m * m, W.unit(UP + n * e * 0.3 * m), W.unit(n * e - UP * 0.3 * m), (34 - 6 * m, 9, 20), W.BLUE)
    for i in range(26):                                           # everything that was in them
        a = 2.399 * i
        r = 44 + 11.5 * i
        x0, y0 = 150 + 0.55 * r * math.cos(a), 0.95 * r * math.sin(a)
        x0 = max(-20, x0)
        zz = max(12 - 25 * ((x0 + 56) // 52) + 22, low(x0, y0) + 18)
        c = P(x0, y0, zz)
        k = i % 7
        v = F * math.cos(3 * a) + S * math.sin(3 * a)
        w.part = "thing"
        if k == 0:                                                # a tide table
            w.plate(c + UP * 7, UP, v, (30, 12, 40), A)
            w.plate(c + UP * 15, UP, v, (24, 5, 34), W.BLUE)
        elif k == 1:                                              # a very old flag
            for m in range(2):
                w.plate(c + UP * (16 + 28 * m), v, UP, (5, 5, 27), W.BLUE)
            w.plate(c + UP * 48 + np.cross(UP, v) * 21, v, UP, (38, 5, 25), B)
        elif k == 2:                                              # a golf ball
            orb(w, c + UP * 14, UP, F, 11, ((W.BLUE,), (W.BLUE,)), "thing", 3, 11)
        elif k == 3:                                              # some of the cheese
            for m in range(2):
                w.plate(c + UP * (10 + 17 * m), UP, v, (44 - 14 * m, 16, 38 - 10 * m), C)
        elif k == 4:                                              # a spoon, a dish did not say where
            w.plate(c + UP * 5, UP, v, (8, 7, 54), W.BLUE)
            w.plate(c + UP * 6 + v * 36, UP, v, (20, 8, 24), W.BLUE)
        elif k == 5:                                              # string
            hoop(w, c + UP * 12, UP, F, 15, 6, 17, 12, (B, W.BLUE), tilt=0.2)
        else:                                                     # a key, but that is for the shed
            hoop(w, c + UP * 6, UP, v, 13, 6, 12, 7, (A,), tilt=1.3)
            w.plate(c + UP * 6 + v * 34, UP, v, (8, 7, 36), A)
    for h in range(9):                                            # and that is the other crescent
        w.part = "stand"
        zz = low(-330, 0) + 24 + 42 * h
        w.plate(P(-330, 0, zz), F, UP, (17, 17, 41), B if h % 3 else W.BLUE)
    for m in range(4):
        a = math.tau * m / 4 + 0.6
        o = F * math.cos(a) + S * math.sin(a)
        w.plate(P(-330, 0, low(-330, 0) + 392) + o * 24, UP, W.unit(o + UP * 0.6), (10, 12, 52), W.BLUE)
        w.plate(P(-330, 0, low(-330, 0) + 34) + o * 30, UP, W.unit(o - UP * 0.4), (13, 14, 62), W.BLUE)
    crescent(w, P(-336, 74, 86), W.unit(-F + S * 0.1), UP, 118, 34, "spare", C, 0.66)
    kc = P(-372, 150, 64)                                         # there
    w.part = "knob"
    hoop(w, kc + UP * 30, -F, UP, 25, 8, 18, 11, (A,), tilt=0)
    for m in range(3):
        w.plate(kc - UP * (8 + 24 * m), -F, UP, (11, 12, 23), A)
    for m in range(2):
        w.plate(kc - UP * (40 + 18 * m) + S * 13, -F, S, (10, 12, 20), A)
    for i in range(7):                                            # the milk has been already
        p = P(6, 100 + 17 * i, 24) if i < 4 else P(26, 100 + 17 * (i - 4), 24)
        w.part = "milk"
        w.plate(p + UP * 16, F, UP, (13, 13, 28), W.BLUE)
        w.plate(p + UP * 35, F, UP, (8, 8, 10), C)

    def clear(d1, x, z):
        return d1 @ UP > 0.66 or d1 @ W.unit(P(-330, 0, low(330, 0))) > 0.93 or d1 @ F > 0 and d1 @ UP > 0.3 and abs(d1 @ S) < 0.5

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 != 1:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, B)[k // 3 % 3], (A, B, A)[k // 3 % 3], 1 + k % 2, 1.0, W.BLUE if k % 4 else C)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 112, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if (h // 3) % 2 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "key", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "eye", "pocket", "thing", "knob", "milk", "star", "leg", "moon", "spare", "stand", "frame", "front", "wall", "step", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(700, -420, 330), P(-20, 0, 170), 108, UP),
    "step": look(P(330, -230, 250), P(20, 30, 180), 108, UP),
    "out": look(P(150, 60, 170), P(190, -60, -20), 110, UP),
    "moon": look(P(290, 200, 330), P(20, 20, 220), 106, UP),
    "there": look(P(-660, -170, 230), P(-330, 70, 90), 106, UP),
    "up": look(P(120, -190, 60), P(-60, 20, 290), 112, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Secondcoat", "cytoplasm": ("Pockets", "clumps"), "sky": "River"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StarMole", "Space", 4), ("Wisp", "Time", 4), ("Chauliodus", "Charge", 4), ("SeaAngel", "Mass", 4), ("Deinopis", "Mass", 4))]
HIVES = []

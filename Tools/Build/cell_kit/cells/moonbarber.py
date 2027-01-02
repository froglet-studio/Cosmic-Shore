"""The moon in a barbershop mirror room getting its dark side combed forward.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonbarber"
SEED = 4870
NAME = "It Is Thinner Than It Was"
DESCRIPTION = "It says that it has always been like that at the back. He has got the mirror up behind to show it. It is thinner than it was. He has combed some of the dark over from the other side and he is going to say nothing."
ORIGIN = {
    "maker": "the moon, round at the back",
    "today": "one comb, and some of the dark",
    "needs": "nobody to say anything",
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
    return R + 14


MOON = P(0, 0, 330)
RAD = 205


def rest(w):
    rows = 13
    for h in range(rows):                                         # the moon, in the chair
        lat = math.pi * ((h + 0.5) / rows - 0.5)
        r = RAD * math.cos(lat)
        n = max(5, round(math.tau * r / 50))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = (F * math.cos(a) + S * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)
            if o @ UP < -0.62:
                continue
            w.part = "moon"
            w.plate(MOON + o * RAD, o, np.cross(o, -F * math.sin(a) + S * math.cos(a)), (math.tau * r / n * 0.97, 15, math.pi * RAD / rows * 0.97), A if (2 * i + 3 * h) % 9 == 0 else W.BLUE)
    for k in range(15):                                           # what there is left of the dark, combed over
        y = -0.92 + 1.84 * k / 14
        for m in range(13):
            t = -0.55 + 2.35 * m / 12                             # from the back, over the top, and it does not quite get there
            if t > 1.35 + 0.42 * math.sin(2.7 * k):
                continue
            q = math.sqrt(max(0.0, 1 - (0.80 * y) ** 2))
            o = W.unit((-F * math.cos(t) + UP * math.sin(t)) * q + S * 0.80 * y)
            if o @ UP < -0.4:
                continue
            g = W.unit(F * math.sin(t) + UP * math.cos(t))
            w.part = "hair"
            w.plate(MOON + o * (RAD + 15 + 3 * (k % 2)), o, g, (22, 9, 44), B if (k + m) % 6 else W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        o = W.unit(F + S * 0.33 * e + UP * 0.10)
        w.plate(MOON + o * (RAD + 13), o, UP, (31, 11, 45), B)
        w.plate(MOON + W.unit(F + S * 0.35 * e + UP * 0.40) * (RAD + 13), F, W.unit(S * e - UP * 0.45), (14, 11, 62), B)
        for m in range(2):
            w.plate(MOON + W.unit(F + S * 0.13 * (m + 0.5) * e - UP * 0.36) * (RAD + 13), F, S, (14, 11, 25), B)
        orb(w, MOON + W.unit(S * e - F * 0.05) * (RAD + 8), UP, S * e, 32, ((A,), (A, W.BLUE)), "face", 4, 21)
    for h in range(7):                                            # with a sheet round it
        w.part = "sheet"
        r = (150, 178, 208, 236, 256, 268, 272)[h]
        hoop(w, P(0, 0, 172 - 37 * h), UP, F, r, round(math.tau * r / 47), 41, 12, (C, C, C, W.BLUE) if h % 2 else (C, C), tilt=(1.1, 0.8, 0.7, 0.5, 0.3, 0.1, 0)[h], off=h % 2)
    d = W.unit(P(-330, 120, low(330, 120)))                       # him, and he is going to say nothing
    b = d * (R + 18)
    f = turned(d, MOON - b)
    s = np.cross(d, f)
    for e in (-1, 1):
        for h in range(5):
            w.part = "barber"
            w.plate(b + s * 34 * e + d * (22 + 44 * h), f, d, (40, 40, 42), B if h % 3 else W.BLUE)
    for h in range(6):
        w.part = "barber"
        r = (76, 80, 78, 74, 68, 52)[h]
        hoop(w, b + d * (244 + 42 * h), d, f, r, 11, 41, 13, (A, A, W.BLUE), tilt=(0, 0, 0, 0.1, 0.2, 0.7)[h], off=h % 2)
    h0 = b + d * 530
    orb(w, h0, d, f, 50, ((C,), (C, W.BLUE)), "barber", 6, 27)
    for e in (-1, 1):
        w.part = "barber"
        w.plate(h0 + W.unit(f + s * 0.4 * e + d * 0.12) * 56, f, d, (11, 10, 16), B)
        for m in range(3):
            w.plate(h0 + f * (56 - 4 * m) + s * (10 + 17 * m) * e + d * (-14 + 6 * m * m), f, W.unit(s * e + d * 0.4 * m), (12, 11, 21), B)
    tip = MOON + UP * (RAD + 62) + F * 30 + S * 40                # some of the dark, over from the other side
    a0 = b + d * 460
    e1 = 1 if (tip - a0) @ s > 0 else -1
    tube(w, [a0 + s * 70 * e1, (a0 + tip) / 2 + d * 66, tip - F * 66], 24, (A, A, W.BLUE), "barber", 27)
    for m in range(9):
        w.part = "comb"
        w.plate(tip + S * 25 * (m - 4), F, S, (32, 11, 24), C)
        for q in range(2):
            w.plate(tip + S * (25 * (m - 4) - 6 + 12 * q) - UP * 32, F, UP, (6, 7, 34), C)
    glass = P(-236, -300, 330)                                    # he has got the mirror up behind to show it
    n0 = W.unit(MOON - glass)
    u0 = W.unit(UP - n0 * float(UP @ n0))
    s1 = np.cross(u0, n0)
    w.part = "mirror"
    hoop(w, glass, n0, u0, 118, 20, 23, 19, (C, C, W.BLUE), tilt=0)
    for q, r in enumerate((22, 62, 98)):
        k = max(5, round(math.tau * r / 40))
        for i in range(k):
            a = math.tau * (i + 0.5 * (q % 2)) / k
            o = u0 * math.cos(a) + s1 * math.sin(a)
            hue = B if q == 2 and (o @ u0 < 0.2) else W.BLUE      # it is thinner than it was
            w.plate(glass - n0 * 4 + o * r, n0, o, (math.tau * r / k * 0.96, 7, 38), hue)
    tube(w, [a0 - s * 70 * e1, (a0 + glass) / 2 - S * 40, glass - u0 * 120], 24, (A, A, W.BLUE), "barber", 27)
    # wall                                      # the big one in front, with the lights round it
    for i in range(11):
        for j in range(7):
            y, z = 54 * (i - 5), 118 + 54 * j
            edge = i in (0, 10) or j in (0, 6)
            w.part = "glass"
            if edge:
                w.plate(P(520, y, z), F, UP, (52, 19, 52), C if (i + j) % 3 else W.BLUE)
                if (i + j) % 2 == 0:
                    orb(w, P(494, y, z), UP, F, 17, ((A,), (A, W.BLUE)), "bulb", 3, 16)
            else:
                yy, zz = y / 175, (z - 270) / 130
                rr = yy * yy + zz * zz
                hue = W.BLUE if rr < 1 else A
                if rr < 1 and zz > 0.52:
                    hue = B
                w.plate(P(526, y, z), F, UP, (52, 7, 52), hue)
    for m in range(9):                                            # the shelf, and what is on it
        w.part = "shelf"
        w.plate(P(490, 62 * (m - 4), 78), UP, S, (74, 13, 60), B if m % 3 else W.BLUE)
        for h in range(2 + m % 2):
            w.part = "bottle"
            hoop(w, P(490, 62 * (m - 4), 100 + 25 * h), UP, F, (19, 17, 8)[h], 7 - h, 24, 8, ((A, C, B)[m % 3], W.BLUE) if h == 1 else ((A, C, B)[m % 3],), tilt=0, off=h % 2)
        for h in range(5):
            if m % 4 == 0:
                w.part = "shelf"
                z = 50 - 52 * h
                w.plate(P(500, 62 * (m - 4), z), F, UP, (31, 31, 50), B)
    for t, y in ((1.75, 0), (3.5, 60), (4.75, -40)):              # a pole outside
        c0, d0, f1, s0 = at_(t, y, 0)
        for h in range(9):
            for i in range(8):
                a = math.tau * i / 8
                o = f1 * math.cos(a) + s0 * math.sin(a)
                w.part = "pole"
                w.plate(d0 * (R + 38 + 31 * h) + o * 32, o, d0, (25, 9, 30), (C, W.BLUE, B, W.BLUE)[(i // 2 + h) % 4])
        for h in (0, 1):
            orb(w, d0 * (R + 20 + 316 * h), d0, f1, 38, ((A,), (A, W.BLUE)), "pole", 5, 26)
    for i in range(8):                                            # they are all behind their papers
        a = 0.62 + 0.27 * i
        o = F * math.cos(a + 0.45) - S * math.sin(a + 0.45)
        d0 = UP * math.cos(1.02) + o * math.sin(1.02)
        w.part = "folk"
        g = turned(d0, UP)
        person(w, d0 * (R + 18), d0, g, (A, C, B)[i % 3], (B, A, C)[i % 3], (1.4, 1.4), 1.1)
        w.part = "paper"
        for e in (-1, 1):
            w.plate(d0 * (R + 104) + g * 46 + np.cross(d0, g) * 21 * e, W.unit(g + np.cross(d0, g) * 0.3 * e), d0, (39, 5, 56), W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.36 or min(math.acos(min(1, max(-1, float(d @ at_(q, y, 0)[1])))) for q, y in ((1.75, 0), (3.5, 60), (4.75, -40))) < 0.24

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3:
            hs(w, c + d * 2, d, f, (B, W.BLUE, A)[k % 3], C, 1 + k % 2, 1.0, A if k % 3 != 2 else C)
        else:
            k = k // 3
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("floor", ((A if (i + h) % 2 else W.BLUE) if d @ UP > 0.36 else (B if (h // 3) % 2 else (C if h % 2 else A))) if (i + 2 * h) % 7 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if math.sin(5 * lat + 2 * math.sin(q)) > 0 else C) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "scissors", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="comb")
    land.first(w, "face", "comb", "hair", "mirror", "barber", "bottle", "bulb", "folk", "paper", "moon", "sheet", "shelf", "glass", "pole", "window", "door", "house", "roof", "tree", "floor", "core", "core")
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
    "whole": look(P(330, 760, 430), P(40, 0, 230), 108, UP),
    "glass": look(P(-150, -330, 480), P(520, 40, 230), 106, UP),
    "face": look(P(470, 60, 330), P(0, 0, 340), 106, UP),
    "comb": look(P(200, 200, 620), P(-60, 0, 500), 104, UP),
    "back": look(P(-560, -160, 470), P(0, 0, 370), 106, UP),
    "pole": look(at_(2.30, -160, 230)[0], at_(1.72, 0, 170)[0], 106, at_(2.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Closeshave", "cytoplasm": ("Pockets", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pseudobiceros", "Time", 4), ("Argusianus", "Mass", 4), ("Aphrodita", "Space", 4), ("Quetzal", "Charge", 4), ("Casuarius", "Time", 2))]
HIVES = []

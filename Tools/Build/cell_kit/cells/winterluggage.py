"""The winter's luggage being weighed at a check-in desk by a mountain
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "winterluggage"
SEED = 4905
NAME = "You Will Have to Put Something On"
DESCRIPTION = "The winter is going away and its bag is too heavy. It has got everything out on the floor. You will have to put something on, says the desk. It is wearing four blizzards already."
ORIGIN = {
    "maker": "a winter, that is going home",
    "today": "one bag, and it does not shut",
    "needs": "a mountain in a neckerchief",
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


def flake(w, c, n, v, r, hue):
    q = np.cross(n, v)
    for i in range(6):
        a = math.tau * i / 6
        o = v * math.cos(a) + q * math.sin(a)
        w.part = "flake"
        w.plate(c + o * r * 0.55, n, o, (r * 0.16, 7, r * 0.88), hue)
        for e in (-1, 1):
            p = v * math.cos(a + 0.75 * e) + q * math.sin(a + 0.75 * e)
            w.plate(c + o * r * 0.68 + p * r * 0.2, n, p, (r * 0.12, 6, r * 0.32), W.BLUE)


def case(w, c, u, f, a, b, h, hue):
    """a trunk with a strap round it"""
    s = np.cross(u, f)
    for e in (-1, 1):
        w.part = "case"
        w.plate(c + u * h * 0.5 + s * e * a * 0.5, s, u, (b * 0.8, 9, h * 0.94), hue)
        w.plate(c + u * h * 0.5 + f * e * b * 0.5, f, u, (a * 0.94, 9, h * 0.94), hue)
        w.part = "strap"
        w.plate(c + u * h * 0.5 + s * a * 0.24 * e + f * (b * 0.5 + 9), f, u, (a * 0.12, 6, h), W.BLUE)
    w.part = "case"
    w.plate(c + u * h, u, f, (a, 9, b), hue)
    w.part = "strap"
    w.plate(c + u * (h + 16), u, s, (9, 11, a * 0.3), W.BLUE)


def rest(w):
    for i in range(17):                                           # the floor of the hall
        for j in range(13):
            w.part = "floor"
            w.plate(P(50 * (i - 8), 50 * (j - 6), 34), UP, F, (49, 12, 48), (W.BLUE if (i + j) % 2 else A) if 2 < j < 10 else (B if (i + j) % 2 else W.BLUE))
    for j in range(11):                                           # the desk
        for h in range(3):
            w.part = "desk"
            y = 44 * (j - 5)
            if j in (6, 7, 8) and h > 0:
                continue
            w.plate(P(150, y, 58 + 34 * h), F, UP, (43, 13, 33), C if h < 2 else W.BLUE)
        if j not in (6, 7, 8):
            w.part = "desk"
            w.plate(P(180, 44 * (j - 5), 150), UP, F, (43, 11, 64), C)
    mt = P(262, -60, 44)                                          # you will have to put something on, says the mountain
    for h in range(9):
        r = 128 - 13 * h
        w.part = "mountain"
        hoop(w, mt + UP * (18 + 38 * h), UP, F, r, max(5, round(math.tau * r / 40)), 42, 17, (B, B, B, W.BLUE) if h < 7 else (W.BLUE,), tilt=0.36, off=h % 2)
    for e in (-1, 1):
        w.part = "face"
        w.plate(mt + UP * 226 - F * 78 + S * 24 * e, F, UP, (13, 12, 26), W.BLUE)
        w.plate(mt + UP * 250 - F * 72 + S * 26 * e, F, W.unit(S * e + UP * 0.1), (8, 13, 34), C)
        tube(w, [mt + UP * 150 + S * 104 * e, mt + UP * 104 + S * 140 * e - F * 50, mt + UP * 122 + S * 70 * e - F * 110], 14, (B, W.BLUE), "arm", 21)
    w.part = "face"
    w.plate(mt + UP * 190 - F * 88, F, S, (9, 12, 44), C)
    for m in range(9):                                            # in its neckerchief
        a = math.tau * m / 9
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "scarf"
        w.plate(mt + UP * 158 + o * 104, W.unit(o + UP * 0.3), np.cross(UP, o), (22, 13, 66), C if m % 2 else A)
    for h, r in enumerate((46, 44)):
        w.part = "scarf"
        hoop(w, mt + UP * (340 + 24 * h), UP, F, r, 8, 23, 9, (A,), tilt=0, off=h)
    w.part = "scarf"
    w.plate(mt + UP * 380, UP, F, (72, 9, 72), A)
    for i in range(9):                                            # the scale, that has gone right round
        for j in range(3):
            w.part = "belt"
            w.plate(P(190 - 42 * i, 88 + 41 * (j - 1), 62), UP, F, (40, 13, 40), B if (i + j) % 2 else W.BLUE)
    dl = P(150, 214, 260)
    for h, r in enumerate((74, 46, 18)):
        w.part = "dial"
        hoop(w, dl + F * (4 * h), F, UP, r, max(5, round(math.tau * r / 30)), 26, 9, (W.BLUE,), tilt=1.55, off=0)
    for m in range(12):
        a = math.tau * m / 12
        o = UP * math.cos(a) + S * math.sin(a)
        w.part = "dial"
        w.plate(dl - F * 14 + o * 72, F, o, (8, 7, 21), C)
    w.part = "dial"
    w.plate(dl - F * 20 + W.unit(UP * 0.5 + S * 0.8) * 27, F, W.unit(UP * 0.5 + S * 0.8), (10, 7, 62), B)
    for h in range(3):
        w.part = "desk"
        w.plate(P(158, 214, 66 + 44 * h), F, UP, (24, 20, 43), B)
    bg = P(-30, 88, 76)                                           # the bag is on it, and it does not shut
    for e in (-1, 1):
        for i in range(4):
            w.part = "trunk"
            w.plate(bg + F * 42 * (i - 1.5) + S * 66 * e + UP * 36, S, F, (62, 13, 41), C if i % 3 else W.BLUE)
        for j in range(3):
            w.part = "trunk"
            w.plate(bg + F * 86 * e + S * 43 * (j - 1) + UP * 36, F, S, (62, 13, 42), C)
    for i in range(4):
        for h in range(3):
            w.part = "trunk"
            w.plate(bg + F * 42 * (i - 1.5) + S * (78 + 13 * h) + UP * (88 + 42 * h), W.unit(S - UP * 0.3), F, (41, 12, 41), C if (i + h) % 3 else W.BLUE)
    puff(w, bg + UP * 88, UP, F, 62, W.BLUE, "snow", 5, 0.75, 40, A)  # there is all of this in it
    for i in range(7):
        a = 0.9 * i
        flake(w, bg + UP * (170 + 26 * i) + F * (52 + 8 * i) * math.cos(a) + S * (52 + 8 * i) * math.sin(a), W.unit(F * math.cos(a) + S * math.sin(a) + UP * 0.2), UP, 33 + 3 * (i % 3), (A, B, C)[i % 3])
    wc = P(-196, -40, 40)                                         # the winter is wearing four blizzards already
    for h in range(9):
        r = (88, 108, 118, 122, 120, 112, 98, 76, 44)[h]
        w.part = "winter"
        hoop(w, wc + UP * (18 + 36 * h), UP, F, r, max(6, round(math.tau * r / 38)), 38, 18, ((A, A, W.BLUE), (W.BLUE,), (B, W.BLUE), (W.BLUE, A))[h % 4], tilt=(h - 3) * 0.09, off=h % 2)
    hd = wc + UP * 362 + F * 14
    orb(w, hd, UP, F, 58, ((W.BLUE,), (W.BLUE, W.BLUE, A)), "winter", 6, 29)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + W.unit(F + S * 0.36 * e + UP * 0.14) * 70, F, UP, (12, 10, 21), B)
        w.plate(hd + W.unit(F + S * 0.4 * e + UP * 0.46) * 70, F, W.unit(S * e - UP * 0.4), (8, 11, 27), B)
    w.part = "face"
    w.plate(hd + W.unit(F - UP * 0.4) * 70, F, S, (13, 10, 20), B)
    for m in range(4):
        w.part = "face"
        w.plate(hd + F * (72 + 17 * m) - UP * 4 * m, UP, F, (17 - 4 * m, 17 - 4 * m, 17), C)
    for h, r in enumerate((62, 54, 42, 24)):                      # and all of its hats
        w.part = "hat"
        hoop(w, hd + UP * (44 + 22 * h), UP, F, r, max(5, round(math.tau * r / 30)), 23, 14, ((C,), (B, W.BLUE), (A,), (C,))[h], tilt=0.35, off=h % 2)
    for e in (-1, 1):
        tube(w, [wc + UP * 250 + S * 116 * e, wc + UP * 196 + S * 176 * e + F * 34, wc + UP * (232 if e < 0 else 170) + S * 150 * e + F * 110], 24, (A, W.BLUE), "arm", 31)
        for m in range(4):
            w.part = "scarf"
            w.plate(wc + UP * (300 - 34 * m) + F * (98 + 6 * m) + S * 20 * e, F, UP, (30, 11, 33), C if m % 2 else B)
    for k, (x, y, hue, hue2) in enumerate(((-330, 150, A, C), (-330, 30, C, C), (-340, -90, C, B), (-340, -220, A, B))):  # and everybody behind has got a train
        w.part = "folk"
        person(w, P(x, y, 42), UP, F, hue, hue2, ((0.4, 2.2), (0.3, 0.3), (1.5, 0.3), (0.4, 0.4))[k], 1.5)
        case(w, P(x + 10, y + 64, 40), UP, F, 50, 34, 50, (B, A, B, C)[k])
    for i in range(9):                                            # the board over it all
        for m in range(4):
            w.part = "board"
            w.plate(P(330, 50 * (i - 4), 460 + 32 * m), W.unit(F + UP * 0.12), UP, (48, 11, 30), B)
            if m < 3:
                w.part = "line"
                w.plate(P(314, 50 * (i - 4), 462 + 32 * m), F, S, (9, 7, 14 + 9 * ((i * 5 + m * 3) % 4)), (C, W.BLUE, W.BLUE)[(m + i // 3) % 3])
    for e in (-1, 1):
        for h in range(9):
            z = 60 + 46 * h
            w.part = "board"
            w.plate(P(336, 226 * e, z), F, UP, (22, 22, 45), C if h % 3 else W.BLUE)
    for i in range(66):                                           # the belt goes all the way round, and so has most of it
        t = 0.80 + (math.tau - 1.6) * i / 65
        p, d, f, s = at_(t, 88, 0)
        for j in range(3):
            w.part = "belt"
            w.plate(d * (R + 30) + s * 40 * (j - 1) , d, f, (39, 12, 39), B if (i + j) % 2 else W.BLUE)
        if i % 4 == 1:
            case(w, d * (R + 38), d, turned(f, s) if i % 8 == 1 else f, 72 + 14 * (i % 3), 50, 44 + 13 * (i % 5 % 3), (C, A, B)[i // 4 % 3])
        elif i % 12 == 3:
            flake(w, d * (R + 96), f, d, 46, (A, C)[i // 12 % 2])

    def clear(d1, x, z):
        return d1 @ UP > 0.60 or abs(float(d1 @ S) * R - 88) < 118

    def put(k, d1, x, z):                                         # it is spring out here, nearly
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 124, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if (h // 3) % 2 else C) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "case", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="snowman")
    land.first(w, "face", "line", "dial", "strap", "scarf", "flake", "folk", "hat", "case", "trunk", "snow", "arm", "winter", "mountain", "desk", "belt", "board", "floor", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(-620, 560, 470), P(0, 20, 170), 110, UP),
    "desk": look(P(-60, -180, 330), P(220, 0, 190), 108, UP),
    "winter": look(P(110, 60, 270), P(-190, -20, 250), 106, UP),
    "bag": look(P(-150, 330, 330), P(-20, 100, 190), 106, UP),
    "belt": look(at_(2.3, 88, 210)[0], at_(2.95, 88, 50)[0], 110, at_(2.3)[1]),
    "queue": look(P(-520, -190, 210), P(-60, 20, 210), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Onlyforaminute", "cytoplasm": ("Parade", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Smilodon", "Mass", 2), ("YetiCrab", "Space", 4), ("MuskOx", "Time", 2), ("Megaloceros", "Charge", 2), ("Bison", "Mass", 2))]
HIVES = []

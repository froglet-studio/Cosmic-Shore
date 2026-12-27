"""A plain that has gone up on its toes to be taller for a doctor's chart
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "heelsdown"
SEED = 4957
NAME = "Heels Down"
DESCRIPTION = "The plain would like to be a hill. It has been measured on Mondays since the ice went. Heels down, says the nurse."
ORIGIN = {
    "maker": "a plain, that would like to be a hill",
    "today": "a nurse, with a pencil",
    "needs": "a chart, on the wall",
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



def giant(w, c, u, f, k, hue, hue2, arms, eyes=(0.0, 0.0), part="giant", rows=8):
    """somebody very big: arms are two lists of (across, up, out) from the middle of the feet"""
    s = np.cross(u, f)
    for h in range(rows):
        t = h / (rows - 1)
        r = (104 - 46 * t ** 1.4) * k
        w.part = part
        hoop(w, c + u * (24 + 34 * h) * k, u, f, r, max(8, round(math.tau * r / 38)), 38 * k, 14, (hue, hue, W.BLUE) if h % 2 else (hue, hue, hue), tilt=0.1, off=h % 2)
    top = c + u * (24 + 34 * rows + 26) * k
    for h in range(4):
        r = (42, 58, 56, 36)[h] * k
        w.part = part
        hoop(w, top + u * 29 * h * k, u, f, r, 9, 30 * k, 13, (hue, hue, hue) if h % 2 else (hue, W.BLUE, hue), tilt=(-0.3, 0, 0.1, 0.6)[h], off=h % 2)
    for q in (-1, 1):
        g = W.unit(f + s * 0.42 * q)
        w.part = "face"
        w.plate(top + u * 48 * k + g * 64 * k, g, u, (23 * k, 11, 27 * k), W.BLUE)
        w.plate(top + u * (48 + 6 * eyes[1]) * k + g * 74 * k + s * 6 * eyes[0] * k, g, u, (11 * k, 9, 13 * k), hue2)
        w.plate(top + u * 71 * k + g * 62 * k, g, W.unit(s * q + u * 0.35), (8 * k, 12, 30 * k), hue2)
    w.part = "face"
    w.plate(top + u * 26 * k + f * 66 * k, f, u, (13 * k, 20 * k, 20 * k), hue2)
    w.plate(top + u * 6 * k + f * 55 * k, f, s, (9 * k, 12, 34 * k), hue2)
    for a in arms:
        tube(w, [c + (s * x + u * z + f * o) * k for x, z, o in a], 21 * k, (hue, W.BLUE, hue), part, 27)
        x, z, o = a[-1]
        orb(w, c + (s * x + u * z + f * o) * k, u, f, 25 * k, ((hue2,), (hue2,)), "hand", 4, 17)
    return top


def rise(d):
    return R + 12


def rest(w):
    Z = 236
    def top(x, y):
        return Z + 9 * math.sin(x / 80 + 1) + 8 * math.sin(y / 70) + 16 * math.exp(-((x * x + y * y) / 160 ** 2))
    for i in range(-6, 7):                                        # the plain, as flat as you like
        for j in range(-7, 8):
            x, y = 48 * i, 48 * j
            if (x / 312) ** 2 + (y / 360) ** 2 > 1:
                continue
            n = W.unit(UP - F * (top(x + 6, y) - top(x - 6, y)) / 12 - S * (top(x, y + 6) - top(x, y - 6)) / 12)
            w.part = "plain"
            w.plate(P(x, y, top(x, y)), n, F, (46, 17, 46), (B if (j // 2) % 2 else C) if (i + 2 * j) % 6 else W.BLUE)
    for m in range(36):                                           # it is quite thick at the edge
        a = math.tau * m / 36
        x, y = 312 * math.cos(a), 360 * math.sin(a)
        o = W.unit(F * math.cos(a) + S * math.sin(a))
        for h in range(2):
            w.part = "edge"
            w.plate(P(x, y, top(x, y) - 14 - 30 * h) - o * 13 * h, o, UP, (57, 15, 31), C if (m + h) % 4 else W.BLUE)
    for i, (x, y) in enumerate(((150, -190), (150, 190), (-160, -190), (-160, 190))):      # only just touching
        z0 = low(abs(x), abs(y)) + 12
        for h in range(6):
            z = z0 + 58 + 33 * h
            if z > Z - 34:
                break
            w.part = "leg"
            hoop(w, P(x, y, z), UP, F, 40 + 5 * h, 9, 34, 14, (B, B, W.BLUE) if h % 2 else (B,), tilt=0, off=h % 2)
        for m in range(5):
            w.part = "toe"
            w.plate(P(x + 34 + 7 * (m == 0), y + 19 * (m - 2), z0 + 14), UP, F, (17, 24, 44 - 4 * abs(m - 1)), B)
        for m in range(3):                                        # that is its heel, it is not down
            w.plate(P(x - 4 - 17 * m, y, z0 + 26 + 17 * m), W.unit(UP + F * 0.9), S, (30, 21, 62), B if m % 2 else W.BLUE)
    for q in (-1, 1):                                             # a face, at that end
        e = P(318, 78 * q, Z + 18)
        orb(w, e, UP, F, 37, ((W.BLUE,), (W.BLUE, W.BLUE, B)), "face", 5, 23)
        w.part = "face"
        w.plate(e + W.unit(F * 0.7 + UP * 0.72) * 39, W.unit(F * 0.7 + UP * 0.72), UP, (23, 12, 26), A)
        w.plate(e + UP * 58, F, W.unit(S * q - UP * 0.4), (14, 15, 58), A)
    for m in range(4):
        w.part = "face"
        w.plate(P(330, 24 * (m - 1.5), Z - 44 + 6 * abs(m - 1.5)), F, S, (13, 15, 24), A)
    for i in range(27):                                           # everything that lives on it is holding on
        a = 2.399 * i
        r = 50 * math.sqrt(i + 0.6)
        x, y = r * math.cos(a), r * 1.16 * math.sin(a)
        if (x / 270) ** 2 + (y / 315) ** 2 > 1:
            continue
        p = P(x, y, top(x, y) + 10)
        if i % 4 == 0:
            hs(w, p, UP, W.unit(F * math.cos(i) + S * math.sin(i)), (A, W.BLUE)[i // 4 % 2], C, 1, 0.8, B)
        elif i % 4 == 2:                                          # a cow
            g = W.unit(F * math.cos(2 * i) + S * math.sin(2 * i))
            sg = np.cross(UP, g)
            w.part = "cow"
            for m in range(2):
                w.plate(p + UP * 32 + g * 17 * (m - 0.5), UP, g, (22, 21, 17), W.BLUE if m else A)
                for q in (-1, 1):
                    w.plate(p + UP * 11 + g * 26 * (m - 0.5) + sg * 8 * q, g, UP, (6, 6, 21), A)
            w.plate(p + UP * 38 + g * 28, g, UP, (13, 13, 15), A)
        else:
            for m in range(3):
                w.part = "tree"
                hoop(w, p + UP * (16 + 22 * m), UP, F, 24 - 7 * m, 6 - m, 25, 9, (A,) if m % 2 else (A, W.BLUE), tilt=0.5, off=m % 2)
    cx = -368                                                     # the chart, it goes up to alp
    for h in range(19):
        z = -30 + 37 * h
        if z < low(368, 60) + 14:
            continue
        for j in range(4):
            w.part = "chart"
            w.plate(P(cx, 40 * (j - 1.5), z), F, UP, (39, 14, 35), W.BLUE if (h // 3) % 2 else A)
        w.part = "mark"
        ln = 84 if h % 3 == 0 else 45
        w.plate(P(cx + 15, -76 + ln / 2, z), F, S, (8, 10, ln), C)
        if h % 3 == 0:                                            # with a picture, so you know
            k = 0.4 + 0.045 * h
            for m in range(3):
                w.plate(P(cx + 15, 42, z - 6 + 17 * k * m), F, S, (15 * k, 10, (58 - 19 * m) * k), B)
    w.part = "bar"                                                # and that comes down on top
    for m in range(5):
        w.plate(P(cx + 30 + 47 * m, 0, 306), UP, F, (62, 17, 45), C if m % 2 else W.BLUE)
    nc = P(-196, -392, low(196, 392) + 4)                         # and the nurse is not having it
    nu = W.unit(UP - S * 0.36)
    nf = W.unit(F * 0.5 + S * 0.86)
    nf = W.unit(nf - nu * float(nf @ nu))
    ntp = giant(w, nc, nu, nf, 1.22, W.BLUE, C, ([(-62, 236, 10), (-112, 176, 50), (-52, 186, 126)], [(62, 236, 10), (128, 250, 50), (152, 316, 96)]), (0.4, -0.7))
    for m in range(9):                                            # a cap
        a = math.pi * (m / 8 - 0.5)
        o = np.cross(nu, nf) * math.sin(a) + nu * math.cos(a)
        w.part = "cap"
        w.plate(ntp + nu * 74 + o * 74, W.unit(o), W.unit(np.cross(o, nf)), (44, 12, 30), A)
    for m in range(3):
        w.part = "cap"
        w.plate(ntp + nu * 164 + nf * 8 + np.cross(nu, nf) * 13 * (m - 1), nf, nu, (13, 13, 38 if m == 1 else 13), C)
    for i in range(5):                                            # an apron
        for j in range(3):
            w.part = "apron"
            w.plate(nc + nu * (54 + 40 * i) + nf * (139 - 9 * i) + np.cross(nu, nf) * 38 * (j - 1), W.unit(nf + nu * 0.15), nu, (36, 11, 38), B if (i + j) % 4 else A)
    pc = nc + (np.cross(nu, nf) * 152 + nu * 316 + nf * 96) * 1.22
    for m in range(6):                                            # the pencil
        w.part = "pencil"
        v = W.unit(-F * 0.62 + UP * 0.3 + S * 0.72)
        w.plate(pc + v * (30 * (m - 2)), UP, v, (17 if m < 5 else 9, 17 if m < 5 else 9, 29), C if m < 5 else B)
    for i in range(9):                                            # next: they have brought a cushion to stand on
        t = 1.02 + 0.17 * i
        p, d, f, s = at_(t, 0, 16)
        r = 50 - 2 * i
        for h in range(3):
            w.part = "hill"
            hoop(w, p + d * (32 + 25 * h), d, f, r - 14 * h, max(5, round(math.tau * (r - 14 * h) / 29)), 27, 13, ((C, C, W.BLUE), (A, A, W.BLUE), (B, B, W.BLUE))[i % 3], tilt=0.3 + 0.25 * h, off=h % 2)
        for q in (-1, 1):
            w.part = "face"
            w.plate(p + d * 62 - f * (r - 10) + s * 15 * q, W.unit(-f + d * 0.4), d, (15, 13, 18), W.BLUE)
            w.plate(p + d * 66 - f * (r - 2) + s * 15 * q, W.unit(-f + d * 0.4), d, (8, 9, 9), (A, B, C)[i % 3])

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        return d1 @ UP > 0.30 or 0 < t < 2.6 and abs(float(d1 @ S)) * R < 100

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if k % 3 == 0:                                            # chairs, small ones
            for m in range(2):
                w.part = "chair"
                w.plate(c1 + d1 * (30 + 26 * m) - f1 * 20 * m, d1 if m == 0 else f1, f1 if m == 0 else d1, (44, 11, 42), (A, C)[k // 3 % 2])
            for q in (-1, 1):
                for e in (-1, 1):
                    w.plate(c1 + d1 * 13 + s1 * 17 * q + f1 * 16 * e, f1, d1, (7, 7, 24), W.BLUE)
        else:
            d, f, c = d1, f1, c1
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 100, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if (i // 2 + h // 2) % 2 else C if d1 @ UP < 0 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "spoon", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="clock")
    land.first(w, "face", "mark", "toe", "pencil", "hand", "cap", "apron", "cow", "window", "door", "house", "roof", "tree", "giant", "leg", "edge", "plain", "bar", "chart", "hill", "chair", "land", "core", "core")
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
    "whole": look(P(720, -330, 560), P(-60, -80, 170), 104, UP),
    "nurse": look(P(150, -40, 430), P(-170, -390, 270), 106, UP),
    "under": look(P(300, 60, 40), P(-160, -40, 150), 110, UP),
    "plain": look(P(230, 230, 340), P(-250, -60, 260), 106, UP),
    "chart": look(P(0, 150, 420), P(-368, 0, 330), 104, UP),
    "next": look(at_(1.9, 130, 230)[0], at_(1.1, 0, 90)[0], 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Meadow", "even"), "sky": "Colony"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []

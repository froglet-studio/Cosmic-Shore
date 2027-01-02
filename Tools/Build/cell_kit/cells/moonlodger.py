"""A rainbow being delivered folded up in a flat box with one screw missing
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonlodger"
SEED = 4880
NAME = "There Is Always One Left Over"
DESCRIPTION = "The rainbow came flat, in a box, with a drawing. They have got it as far as the green. There is a man lying underneath it with a spanner, and there is always one left over."
ORIGIN = {
    "maker": "a rainbow, in a flat box",
    "today": "a drawing, and it is upside down",
    "needs": "the last screw",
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


def arch(a, r):
    """a rainbow stood up over the green, seen flat on from F"""
    return UP * (R - 40) + S * math.cos(a) * r + UP * math.sin(a) * r


def rest(w):
    hues = (C, B, W.BLUE, A)
    for q in range(4):                                            # it is up as far as the last bit
        r = 470 - 66 * q
        n = round(math.pi * r / 54)
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            if 0.80 < a < 1.42 and q != 3 and not (q == 0 and a > 1.2):
                continue                                          # this is where that bit goes
            if a > math.pi - 0.62 + 0.14 * q and q < 2:
                continue
            o = S * math.cos(a) + UP * math.sin(a)
            for e in (-1, 1):
                w.part = "bow"
                w.plate(arch(a, r) + F * 28 * e, o, W.unit(np.cross(o, F)), (54, 56, math.pi * r / n * 0.965), hues[q] if (i + q) % 6 else W.BLUE)
    m = 1.12                                                      # and it is on the crane
    o = S * math.cos(m) + UP * math.sin(m)
    for q in range(3):
        for i in range(5):
            a = m + 0.105 * (i - 2) * 470 / (470 - 66 * q)
            v = S * math.cos(a) + UP * math.sin(a)
            for e in (-1, 1):
                w.part = "bit"
                w.plate(arch(a, 470 - 66 * q) + o * 118 + F * (40 + 28 * e), v, W.unit(np.cross(v, F)), (54, 56, 47), hues[q])
    top = arch(m, 470) + o * 118 + F * 40
    d = W.unit(P(150, 420, low(150, 420)))                        # the crane
    g = turned(d, -S)
    s1 = np.cross(d, g)
    base = d * (R + 12)
    H = 760
    for h in range(16):
        for e in (-1, 1):
            for k in (-1, 1):
                w.part = "crane"
                w.plate(base + d * (24 + 47 * h) + s1 * 31 * e + g * 31 * k, g, d, (12, 12, 45), C)
            w.plate(base + d * (24 + 47 * h) + s1 * 31 * e, s1, W.unit(d * 47 + g * 62 * (1 if h % 2 else -1)), (9, 8, 66), W.BLUE)
    tip = base + d * H
    t2 = top + UP * 150
    n = 12
    for i in range(n):
        p = tip + (t2 - tip) * (i + 0.5) / n
        v = W.unit(t2 - tip)
        x = W.unit(np.cross(v, UP))
        for e in (-1, 1):
            w.part = "crane"
            w.plate(p + x * 20 * e, UP, v, (13, 13, float(np.linalg.norm(t2 - tip)) / n * 0.96), C)
        w.plate(p + UP * 30, UP, v, (11, 11, float(np.linalg.norm(t2 - tip)) / n * 0.9), C if i % 2 else W.BLUE)
    for i in range(3):
        w.part = "crane"
        w.plate(t2 - UP * (24 + 42 * i), F, UP, (7, 7, 38), W.BLUE)
    c = P(320, -60, low(320, -60))                            # the box that it came in
    d = W.unit(c)
    g = turned(d, F)
    s1 = np.cross(d, g)
    for i in range(6):
        for j in range(4):
            w.part = "box"
            w.plate(d * (R + 22) + g * 47 * (j - 1.5) + s1 * 47 * (i - 2.5), d, g, (46, 9, 46), W.BLUE if (i + j) % 5 == 0 else C)
    for i in range(6):
        for e in (-1, 1):
            w.part = "box"
            w.plate(d * (R + 46) + g * 100 * e + s1 * 47 * (i - 2.5), W.unit(g * e + d * 0.35), s1, (52, 9, 46), C)
    for q in range(3):                                            # some more of it is still in there
        for i in range(4):
            w.part = "bit"
            w.plate(d * (R + 45 + 11 * math.sin(0.8 * i)) + g * 47 * (q - 1) + s1 * 49 * (i - 1.5), d, s1, (40, 27, 47), (A, B, C)[q])
    d = W.unit(P(96, 210, low(96, 210)))                          # a man lying underneath it, with a spanner
    g = turned(d, S)
    s1 = np.cross(d, g)
    for z, wd, hue, t in ((0, 74, B, 58), (62, 78, B, 58), (118, 40, W.BLUE, 40), (-62, 66, A, 58)):
        w.part = "man"
        w.plate(d * (R + 40) - g * z, d, g, (wd, 38, t), hue)
    for e in (-1, 1):
        for h in range(2):
            w.plate(d * (R + 36) + g * (112 + 47 * h) + s1 * 22 * e, d, g, (30, 28, 45), A)
        w.plate(d * (R + 48) + g * 196 + s1 * 22 * e, g, d, (30, 14, 46), C)
        tube(w, [d * (R + 48) - g * 50 + s1 * 50 * e, d * (R + 112) - g * 60 + s1 * 62 * e, d * (R + 168) - g * 28 + s1 * 14 * e], 13, (B,), "man", 14)
    for h in range(4):
        w.part = "spanner"
        w.plate(d * (R + 190 + 38 * h) - g * 24, g, d, (21, 13, 36), W.BLUE)
    for e in (-1, 1):
        w.plate(d * (R + 352) - g * 24 + s1 * 25 * e, g, W.unit(d + s1 * 0.35 * -e), (20, 14, 44), W.BLUE)
        w.plate(d * (R + 324) - g * 24 + s1 * 20 * e, g, s1, (19, 13, 27), W.BLUE)
    c = P(520, 230, 0)                                            # there is always one left over
    d = W.unit(c)
    g = turned(d, UP)
    v = W.unit(d + g * 0.5 + np.cross(d, g) * 0.3)
    c = d * (R + 24)
    for h in range(9):
        r = 11 + 2.6 * h
        w.part = "screw"
        hoop(w, c + v * (14 + 21 * h), v, g, r + (9 if h % 2 else 0), max(6, round(math.tau * r / 19)), 19, 12, (A, W.BLUE) if h % 2 else (A,), tilt=0, off=h % 2)
    for i in range(12):
        a = math.tau * i / 12
        x = W.unit(np.cross(v, g))
        y = np.cross(v, x)
        o = x * math.cos(a) + y * math.sin(a)
        for r in (24, 54):
            if r == 24 and i % 2:
                continue
            w.part = "screw"
            w.plate(c + v * 212 + o * r, v, np.cross(v, o), (29, 17, r * math.tau / (6 if r == 24 else 12) * 0.9), A)
    for m in range(3):
        w.part = "slot"
        w.plate(c + v * 226 + x * 32 * (m - 1), v, x, (15, 9, 31), B)
    d = W.unit(P(420, -330, low(420, -330)))                      # the drawing, and somebody turning it round
    g = turned(d, UP - F * 0.1)
    s1 = np.cross(d, g)
    v = W.unit(d - g * 0.35)
    nn = W.unit(np.cross(s1, v))
    nn = nn if nn @ g > 0 else -nn
    for i in range(7):
        for h in range(5):
            w.part = "sheet"
            w.plate(d * (R + 40) + s1 * 40 * (i - 3) + v * (20 + 40 * h) , nn, v, (39, 8, 39), W.BLUE)
    for q in range(3):
        for i in range(9):
            a = math.pi * (i + 0.5) / 9
            w.part = "inked"
            r = 106 - 27 * q
            w.plate(d * (R + 40) + v * (178 - math.sin(a) * r * 1.1) + s1 * math.cos(a) * r + nn * 9, nn, W.unit(s1 * -math.sin(a) - v * math.cos(a) * 1.1), (14, 7, math.pi * r / 9 * 0.9), (C, B, A)[q])
    for e in (-1, 1):
        w.part = "folk"
        dd = W.unit(d * R + s1 * 178 * e + g * 30)
        person(w, dd * (R + 12), dd, turned(dd, -s1 * e + g * 0.4), (A, B)[e > 0], C, (1.5, 1.9), 1.7)
    for i in range(16):                                           # people with an opinion
        dd = W.unit(P(-250 + 26 * (i % 2), 58 * (i - 7.5), low(-250, 58 * (i - 7.5))))
        w.part = "folk"
        person(w, dd * (R + 12), dd, turned(dd, F), (A, B, C)[i % 3], (B, C, A)[i % 3], ((2.6, 0.3), (0.4, 0.4), (1.4, 1.4))[i % 3], 1.35)

    def clear(d, x, z):
        return d @ UP > 0.55 or d @ F > 0.32 and d @ UP > -0.1

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 2, d, f, (A, W.BLUE)[k % 2], C, 1 + k % 3 // 2, 1.0, B)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (A if d @ UP > 0.62 else (B if (h // 3) % 2 else C)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C, B, A, W.BLUE)[int((lat + 1.6) * 4) % 4], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "parcel", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="chair")
    land.first(w, "slot", "screw", "inked", "spanner", "man", "bit", "bow", "crane", "sheet", "box", "folk", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(820, 60, 330), P(0, 0, 190), 108, UP),
    "bow": look(P(330, -230, 90), P(-10, 90, 300), 112, UP),
    "man": look(P(290, 330, 170), P(60, 180, 90), 106, UP),
    "screw": look(P(640, 470, 160), P(520, 230, 40), 106, UP + F),
    "drawing": look(P(640, -260, 250), P(420, -330, 60), 106, UP + F * 0.5),
    "under": look(P(-330, 0, 190), P(110, 60, 230), 112, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Workbench", "clumps"), "sky": "Alwaysasurprise"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Thistledown", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Birch", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tipula", "Space", 4), ("Rhamphorhynchus", "Charge", 4), ("Archaeopteryx", "Time", 4), ("Snakefly", "Mass", 4), ("Yi", "Charge", 4))]
HIVES = []

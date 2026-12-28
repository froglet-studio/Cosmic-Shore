"""Clouds at a boxing weigh-in, a small dark one and a huge white one, staring at each other.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cloudweighin"
SEED = 4861
NAME = "The Small One Has Got Thunder in It"
DESCRIPTION = "That is the big one, and it is mostly air. The small one has got thunder in it. They are not to touch until Saturday. Everybody has brought an umbrella to be on the safe side."
ORIGIN = {
    "maker": "the big one, and the small one",
    "today": "one pair of very large scales",
    "needs": "an umbrella each",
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


def face(w, c, g, u, k, hue, cross):
    s = np.cross(u, g)
    for e in (-1, 1):
        w.part = "face"
        w.plate(c + s * 38 * e * k + u * 6 * k, g, u, (21 * k, 13, 30 * k), hue)
        w.plate(c + s * 40 * e * k + u * 38 * k + g * 4, g, W.unit(s * e + u * cross), (14 * k, 13, 54 * k), hue)
    for m in range(4):
        w.part = "face"
        w.plate(c + s * 17 * (m - 1.5) * k - u * (38 + 4 * (m - 1.5) ** 2) * k + g * 3, g, s, (13 * k, 12, 17 * k), hue)


def rest(w):
    MID, HALF, DIP = 560, 330, 62
    for h in range(9):                                            # one pair of scales
        w.part = "post"
        hoop(w, P(0, 0, 32 + 62 * h), UP, F, 40 - 2.2 * h + 34 * (h == 0), 8 + 4 * (h == 0), 59, 15, (A, A, W.BLUE) if h % 2 else (A,), tilt=0, off=h % 2)
    end = [P(0, HALF * e, MID + DIP * e) for e in (-1, 1)]
    n = 18
    for m in range(n):
        t = (m + 0.5) / n
        p = end[0] + (end[1] - end[0]) * t
        v = W.unit(end[1] - end[0])
        q = 1 - abs(2 * t - 1)
        for e in (-1, 1):
            w.part = "beam"
            w.plate(p + UP * (12 + 22 * q) * e, W.unit(np.cross(v, F)), v, (31, 13, 2 * HALF / n * 0.98), A if m % 3 else W.BLUE)
    orb(w, P(0, 0, MID), UP, F, 47, ((A,), (A, W.BLUE)), "beam", 6, 26)
    for m in range(3):                                            # it is pointing at the small one
        w.part = "beam"
        w.plate(P(0, -14 - 12 * m, MID - 74 - 40 * m), F, W.unit(-UP - S * 0.3), (17 - 4 * m, 9, 39), A)
    pans = (P(0, -HALF, 96), P(0, HALF, 218))
    for top, pan, r in zip(end, pans, (126, 162)):
        for q in range(4):
            rr = r * (q + 0.6) / 4
            k = max(6, round(math.tau * rr / 40))
            for i in range(k):
                a = math.tau * (i + 0.5 * (q % 2)) / k
                o = F * math.cos(a) + S * math.sin(a)
                w.part = "pan"
                w.plate(pan + o * rr + UP * (rr / r) ** 2 * 34, W.unit(UP - o * 0.45 * rr / r), o, (math.tau * rr / k * 0.96, 12, r / 4 * 0.97), A if (i + q) % 4 else W.BLUE)
        for i in range(4):
            a = math.tau * (i + 0.5) / 4
            o = F * math.cos(a) + S * math.sin(a)
            p0 = pan + o * r * 0.98 + UP * 40
            m = round(float(np.linalg.norm(top - p0)) / 31)
            for j in range(m):
                w.part = "chain"
                v = W.unit(top - p0)
                w.plate(p0 + (top - p0) * (j + 0.5) / m, W.unit(np.cross(v, S if j % 2 else F)), v, (17, 7, 24), A if j % 3 else W.BLUE)
    b = pans[1] + UP * 122                                        # that is the big one, and it is mostly air
    for m, (x, y, z, r) in enumerate(((0, 0, 0, 96), (74, 32, -22, 72), (-74, 32, -22, 72), (0, 62, 30, 78), (54, 14, 58, 62), (-54, 14, 58, 62), (0, 30, 96, 58), (96, 66, 8, 52), (-96, 66, 8, 52))):
        puff(w, b + F * x + S * y + UP * z, UP, -S, r, W.BLUE, "big", m, 0.56, 22, C)
    face(w, b - S * 101 + UP * 10, -S, UP, 1.15, B, -0.35)
    b = pans[0] + UP * 78                                         # and the small one has got thunder in it
    for m, (x, y, z, r) in enumerate(((0, 0, 0, 56), (44, -16, -10, 42), (-44, -16, -10, 42), (0, -24, 38, 42), (30, 0, 34, 33), (-30, 0, 34, 33))):
        puff(w, b + F * x + S * y + UP * z, UP, S, r, B, "small", m, 0.60, 17, B)
    face(w, b + S * 60 + UP * 4, S, UP, 0.66, C, -0.75)
    for k in range(6):                                            # a little of it is getting out
        a = 1.1 * k + 0.4
        o = W.unit(F * math.cos(a) - S * abs(math.sin(a)) * 0.7 + UP * 0.35)
        p = b + o * 66
        for m in range(4):
            q = W.unit(o + UP * (0.9 if m % 2 else -0.8))
            w.part = "bolt"
            w.plate(p + q * 17, W.unit(np.cross(q, S + F * 0.2)), q, (13 - 2 * m, 8, 37), C)
            p = p + q * 35
    for e, c0, k in ((1, pans[1] + UP * 100 - S * 126, 1.0), (-1, pans[0] + UP * 62 + S * 92, 0.72)):
        for q in (-1, 1):                                         # they are not to touch until Saturday
            g = c0 + F * 78 * q * k
            orb(w, g, UP, -S * e, 34 * k, ((C, C, W.BLUE), (C,)), "glove", 5, 20 * k)
            orb(w, g + F * -24 * q * k + UP * 13 * k - S * 5 * e, UP, S, 15 * k, ((C,),), "glove", 3, 14 * k)
            w.part = "glove"
            hoop(w, g + S * 37 * e * k, S, UP, 21 * k, 7, 19 * k, 9, (W.BLUE, A), tilt=0)
    for m in range(9):                                            # the man with the piece of paper
        w.part = "carpet"
        w.plate(P(208 + 46 * m, 0, low(208 + 46 * m, 0) + 9), W.unit(P(208 + 46 * m, 0, low(208 + 46 * m, 0))), F, (96, 8, 47), C if m % 3 else W.BLUE)
    d = W.unit(P(190, 0, low(190, 0)))
    w.part = "man"
    person(w, d * (R + 26), d, turned(d, F), W.BLUE, B, (2.3, 0.9), 1.5)
    w.plate(d * (R + 172) + turned(d, F) * 62, turned(d, F), d, (58, 6, 74), W.BLUE)
    for row in range(5):                                          # everybody has brought an umbrella
        t = 0.98 + 0.21 * row
        n = round(math.tau * math.sin(t) * R / 128)
        for i in range(n):
            a = math.tau * (i + 0.5 * (row % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            if row < 4 and o @ F > 0.94:
                continue
            d = UP * math.cos(t) + o * math.sin(t)
            f = turned(d, UP)
            hue = (B, C, A)[(i + row) % 3]
            w.part = "folk"
            person(w, d * (R + 18), d, f, hue, (C, A, B)[(i + row) % 3], (0.5, 2.7), 0.82)
            if (i + row) % 2 == 0:
                p = d * (R + 172)
                for q in range(2):
                    w.part = "brolly"
                    hoop(w, p + d * (6 + 21 * q), d, f, (47, 21)[q], (10, 6)[q], (34, 27)[q], 8, (hue, W.BLUE) if q else (hue,), tilt=(0.55, 1.2)[q])
                w.plate(p - d * 20, f, d, (6, 6, 52), W.BLUE)

    def clear(d, x, z):
        return d @ UP > -0.42

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 4 == 1], C, 1 + k % 3 // 2, 1.0, A)
        else:
            k = k // 2
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 120, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("floor", ((B if (h + i) % 3 else W.BLUE) if d @ UP > 0.68 else ((C if (h // 2) % 2 else B) if d @ UP > -0.3 else A)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if math.sin(6 * lat + 2 * math.sin(q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "wheel", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "face", "bolt", "glove", "man", "carpet", "folk", "brolly", "small", "big", "chain", "pan", "beam", "post", "window", "door", "house", "roof", "tree", "floor", "core", "core")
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
    "whole": look(P(900, 90, 330), P(0, 0, 250), 106, UP),
    "big": look(P(120, -190, 250), P(-10, 280, 330), 108, UP),
    "small": look(P(190, -90, 200), P(-10, -320, 180), 104, UP),
    "between": look(P(300, 10, 330), P(-60, 0, 280), 116, UP),
    "up": look(P(200, 40, 80), P(0, 60, 420), 110, UP),
    "crowd": look(P(-560, 300, 130), P(0, 0, 260), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Fairsfair", "cytoplasm": ("Puddle", "clumps"), "sky": "Coal"}
FLORA = [
    {"species": "Birch", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rhamphorhynchus", "Space", 4), ("Nyctosaurus", "Charge", 4), ("Tapejara", "Time", 2), ("Merops", "Mass", 4), ("Sagittarius", "Mass", 4))]
HIVES = []

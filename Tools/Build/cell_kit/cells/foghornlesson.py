"""Four foghorns having a singing lesson, with a lighthouse on the piano.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "foghornlesson"
SEED = 4872
NAME = "From the Top, and This Time Together"
DESCRIPTION = "They only know the one note, and it is not the same one. From the top, and this time together. The lighthouse is doing the piano. Eleven ships have turned round and gone home."
ORIGIN = {
    "maker": "four foghorns, on a Tuesday",
    "today": "one piano, and a lighthouse to play it",
    "needs": "somebody who can hold a tune",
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


def horn(w, c, u, f, k, hue, open_):
    """a foghorn with its mouth open; you can go in at the front"""
    s = np.cross(u, f)
    b = c + u * 210 * k
    f = W.unit(f + u * 0.22)
    v = np.cross(f, s)
    if v @ u < 0:
        v = -v
    prof = (34, 34, 36, 40, 47, 57, 71, 90, 114, 140)
    for m, r in enumerate(prof):
        w.part = "horn"
        r = r * k * open_
        lean = 0 if m < 3 else -0.12 * (m - 2) / 1.6
        hoop(w, b + f * (-130 + 34 * m) * k, f, v, r, max(8, round(math.tau * r / 38)), 34 * k, 14, (hue, hue, hue, W.BLUE), tilt=lean, off=m % 2)
    r = prof[-1] * k * open_ + 12
    w.part = "lip"
    hoop(w, b + f * 196 * k, f, v, r, round(math.tau * r / 34), 17, 25, (C if hue != C else A, W.BLUE), tilt=0)
    tube(w, [b - f * 120 * k, b - f * 150 * k - u * 90 * k, c - f * 60 * k], 27 * k, (hue, W.BLUE), "horn", 27)
    for e in (-1, 1):
        w.part = "eye"
        orb(w, b + f * 60 * k + v * (62 * open_ + 15) * k + s * 32 * e * k, u, f, 23 * k, ((W.BLUE,), (W.BLUE,)), "eye", 4, 18 * k)
        w.part = "eye"
        w.plate(b + f * 83 * k + v * (62 * open_ + 21) * k + s * 32 * e * k, f, v, (13 * k, 9, 18 * k), B if hue != B else C)
        for h in range(3):
            w.part = "leg"
            w.plate(c + s * 58 * e * k + u * (14 + 42 * h) * k + s * e * 6 * (2 - h), f, W.unit(u - s * 0.14 * e), (21 * k, 21, 41 * k), hue if h % 2 else W.BLUE)
    for m in range(7):                                            # it is not the same one
        q = b + f * (250 + 58 * m) * k + v * 14 * m * math.sin(m + c[0])
        rr = (96 + 24 * m) * k
        if m % 2 == 0 and m < 5:
            w.part = "sound"
            hoop(w, q, f, v, rr, round(math.tau * rr / 52), 9, 9, (hue, W.BLUE), tilt=0.3)


def rest(w):
    who = ((-1.05, 0.98, B, 1.0), (-0.36, 1.12, C, 0.86), (0.36, 0.90, A, 1.1), (1.05, 1.06, B, 0.92))
    for i, (a, k, hue, o) in enumerate(who):
        q = -F * math.cos(a) + S * math.sin(a)
        d = W.unit(UP * R + q * 300)
        horn(w, d * (R + 18), d, turned(d, UP * R + F * 120 - d * R), k * 0.86, hue, o)
        for m in range(3):                                        # and a stand each
            c = W.unit(UP * R + q * 118) * (R + 22 + 40 * m)
            w.part = "stand"
            w.plate(c, q, UP, (9, 9, 38), W.BLUE)
        for e in (-1, 1):
            w.part = "page"
            t = np.cross(UP, q)
            w.plate(UP * (R + 136) + q * 112 + t * 24 * e, W.unit(q + UP * 0.5), W.unit(UP - q * 0.5), (44, 7, 56), W.BLUE if e > 0 else C)
    d = W.unit(P(330, 90, low(330, 90)))                          # the lighthouse is doing the piano
    f = turned(d, -F * 0.9 - S * 0.35)
    s = np.cross(d, f)
    b = d * (R + 18)
    for h in range(10):
        w.part = "tower"
        r = 66 - 3.2 * h
        hoop(w, b + d * (40 + 42 * h), d, f, r, round(math.tau * r / 35), 41, 14, (C, C, C, W.BLUE) if h % 2 else (W.BLUE, W.BLUE, A), tilt=0.07, off=h % 2)
    top = b + d * 466
    w.part = "tower"
    hoop(w, top, d, f, 62, 12, 12, 36, (B, W.BLUE), tilt=0)
    orb(w, top + d * 44, d, f, 28, ((A,), (A, W.BLUE)), "lamp", 5, 18)
    for i in range(8):
        a = math.tau * i / 8
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "tower"
        w.plate(top + d * 44 + o * 46, o, d, (8, 8, 78), C)
    for h in range(3):
        w.part = "tower"
        hoop(w, top + d * (94 + 25 * h), d, f, (54, 34, 14)[h], (10, 8, 5)[h], 29, 11, (C, C, W.BLUE), tilt=(0.6, 0.8, 1.2)[h], off=h % 2)
    for e in (-1, 1):                                             # with its glasses on
        w.part = "eye"
        hoop(w, b + d * 372 + W.unit(f + s * 0.42 * e) * 58, W.unit(f + s * 0.42 * e), d, 20, 8, 9, 10, (B,), tilt=0)
    pc = W.unit(P(196, 40, low(196, 40))) * (R + 18)              # the piano
    pu = W.unit(pc)
    pf = turned(pu, W.unit(P(330, 90, low(330, 90)) - pc))
    ps = np.cross(pu, pf)
    for i in range(7):
        for h in range(4):
            w.part = "piano"
            w.plate(pc - pf * 40 + ps * 41 * (i - 3) + pu * (25 + 46 * h), pf, pu, (39, 15, 44), B if (i + h) % 5 else W.BLUE)
        w.plate(pc - pf * 22 + ps * 41 * (i - 3) + pu * 212, pu, ps, (62, 13, 39), B)
        w.plate(pc + pf * 14 + ps * 41 * (i - 3) + pu * 92, pu, ps, (22, 15, 39), B)
    for i in range(20):
        w.part = "key"
        w.plate(pc + pf * 46 + pu * 100 + ps * 14 * (i - 9.5), pu, pf, (12, 9, 42), W.BLUE)
        if i % 7 not in (2, 6):
            w.plate(pc + pf * 38 + pu * 112 + ps * (14 * (i - 9.5) + 7), pu, pf, (7, 9, 24), C)
    for e in (-1, 1):
        tube(w, [b + d * 270 + s * 56 * e, b + d * 176 + s * 104 * e + f * 40, pc + pf * 62 + pu * 122 - ps * 78 * e], 17, (C, C, W.BLUE), "arm", 20)
    for k in range(11):                                           # eleven ships have turned round
        t = 1.95 + 0.235 * k
        c0, d0, f1, s0 = at_(t, 210 * math.sin(2.1 * k), 0)
        g = W.unit(f1 + s0 * 0.3 * math.cos(k))
        q = np.cross(d0, g)
        b0 = d0 * (R + 32)
        for m in range(7):
            x = (m - 3) / 3
            half = 32 * (1 - abs(x) ** 2.4 * 0.86)
            for e in (-1, 1):
                w.part = "ship"
                w.plate(b0 + g * 88 * x + q * half * e + d0 * (20 + 9 * x * x), W.unit(q * e + g * x * 0.4), g, (43, 11, 27), (B, C, A)[k % 3])
        for h in range(2):
            w.part = "ship"
            hoop(w, b0 + d0 * (62 + 31 * h) - g * 12, d0, g, 17, 7, 29, 9, (C, W.BLUE) if h else (W.BLUE,), tilt=0, off=h)
        for m in range(3):
            puff(w, b0 + d0 * (128 + 25 * m) - g * (22 + 18 * m), d0, g, 13 + 4 * m, W.BLUE, "smoke", m, 0.9, 6, W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.36 or d @ UP < 0.30 and math.atan2(d @ F, d @ UP) % math.tau < 4.6 and abs(d @ S) * R < 330 and d @ F > -0.9 or d @ UP < -0.2

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        hs(w, d * (rise(d) + 2), d, f, (B, W.BLUE, C)[k % 3], (C, B, A)[k % 3], 1 + k % 3, 1.05, A if k % 3 != 2 else B)
    spread(w, 112, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.36:
            return ("floor", (B if (i + h) % 2 else C) if (i + 2 * h) % 7 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("sea", (A if math.sin(9 * float(d @ F) + 7 * float(d @ S)) > -0.4 else W.BLUE) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 5) % 2 else A) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "note", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "eye", "key", "lamp", "page", "stand", "piano", "arm", "lip", "horn", "leg", "tower", "ship", "smoke", "sound", "window", "door", "house", "roof", "floor", "sea", "core", "core")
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
    "whole": look(P(560, -640, 430), P(-40, 0, 180), 108, UP),
    "choir": look(P(230, -80, 330), P(-230, 20, 190), 114, UP),
    "in": look(P(40, 70, 190), P(-290, 105, 80), 104, UP),
    "piano": look(P(0, 13, 241), P(300, 70, 210), 106, UP),
    "behind": look(P(-640, 60, 330), P(100, 20, 200), 106, UP),
    "ships": look(at_(1.72, -60, 230)[0], at_(2.45, 90, 60)[0], 108, at_(2.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Orbits", "cytoplasm": ("Seafront", "streams"), "sky": "Lattice"}
FLORA = [
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JugVine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "CobraLily", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Penguin", "Mass", 2), ("Toucan", "Time", 4), ("SlipperLobster", "Charge", 4), ("Porpita", "Space", 4), ("Amphiprion", "Charge", 4))]
HIVES = []

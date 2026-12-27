"""A railway that runs down the inside of a very long sleeve, looking for the hand.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sleevetrain"
SEED = 5155
NAME = "It Must Be Down Here Somewhere"
DESCRIPTION = "They passed the elbow at nine. It must be down here somewhere, says the driver, and there is a button at the end and it is shut."
ORIGIN = {
    "maker": "somebody, who is late, and has gone in at the shoulder",
    "today": "one jumper, and it has shrunk",
    "needs": "the hand",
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


def look_out(w, c, u, f, r, k, hue, brow=0.35, glance=(0.0, 0.0)):
    """two eyes and a pair of eyebrows, on something round"""
    s = np.cross(u, f)
    for q in (-1, 1):
        g = W.unit(f + s * 0.40 * q)
        w.part = "face"
        w.plate(c + g * r, g, u, (29 * k, 13, 32 * k), W.BLUE)
        w.plate(c + g * (r + 12) + s * 6 * glance[0] * k + u * 6 * glance[1] * k, g, u, (12 * k, 10, 14 * k), hue)
        w.plate(c + g * (r - 2) + u * 29 * k, g, W.unit(s * q + u * brow), (10 * k, 14, 37 * k), hue)


def rise(d):
    return R + 12


def rest(w):
    def rod(a, b0, wide, hue, part, step=40):
        v = b0 - a
        n = max(1, round(float(np.linalg.norm(v)) / step))
        for e in range(n):
            w.part = part
            w.plate(a + v * (e + 0.5) / n, W.unit(np.cross(v, F * 0.4 + S * 0.3 + UP * 0.31)), W.unit(v), (wide, wide, float(np.linalg.norm(v)) / n * 0.95), hue[e % len(hue)])

    def limb(a, b0, r0, r1, n, cols, part):
        ax = W.unit(b0 - a)
        for h in range(n):
            g = (h + 0.5) / n
            r = r0 * (1 - g) + r1 * g
            w.part = part
            hoop(w, a * (1 - g) + b0 * g, ax, S if abs(float(ax @ S)) < 0.9 else F, r, max(6, round(math.tau * r / 38)), float(np.linalg.norm(b0 - a)) / n * 0.95, 16, cols if h % 4 else (cols[-1],) * 2, off=h % 2)

    def hill(c, u, f, k, hue, part="queue", sm=1, eye=None):
        for h in range(5):
            r = (44, 43, 37, 28, 15)[h] * k
            w.part = part
            hoop(w, c + u * (12 + 24 * h) * k, u, f, r, max(5, round(r / 5.4 / k)), 25 * k, 14, (hue, hue, W.BLUE), tilt=0.08 + 0.13 * h, off=h % 2)
        for q in (-1, 1):
            w.part = "eye"
            w.plate(c + (f * 46 + np.cross(u, f) * 15 * q + u * 62) * k, f, u, (13 * k, 12, (17 if sm else 7) * k), (A if hue != A else C) if eye is None else eye)

    def mid(t):                                                   # it goes round one and three quarter times. it's long
        la = -0.86 + 1.72 * t
        v = 3.55 * math.pi * t
        return (UP * math.sin(la) + (F * math.cos(v) + S * math.sin(v)) * math.cos(la)) * 815
    n = 112
    ts = np.linspace(0, 1, 1401)
    pp = np.array([mid(t) for t in ts])
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))])
    def frame(s):
        t = float(np.interp(s * ln[-1], ln, ts))
        c = mid(t)
        ax = W.unit(mid(min(1, t + 0.003)) - mid(max(0, t - 0.003)))
        u = turned(ax, W.unit(c))
        return c, ax, u, np.cross(u, ax)
    step = ln[-1] / n
    for g in range(n):
        s = (g + 0.5) / n
        c, ax, u, sd = frame(s)
        r = 196 - 26 * s + (16 if g % 9 == 0 else 0)
        m = 11
        band = g % 9
        for j in range(m):
            v = math.tau * (j + 0.5 * (g % 2)) / m
            oo = u * math.cos(v) + sd * math.sin(v)
            if (7 * g + 3 * j) % 29 < 3 and band > 1:             # moths. they've done it a lot of good
                continue
            w.part = "sleeve"
            hue = B if band == 0 else ((A if j % 3 else W.BLUE) if band in (3, 6) else (C if (j + g) % 7 else W.BLUE))
            w.plate(c + oo * r, W.unit(oo + ax * 0.12 * (1 if g % 2 else -1)), ax, (math.tau * r / m * 0.94, 16, step * 0.95), hue)
        fl = c - u * (r - 44)
        w.part = "track"
        w.plate(fl, u, sd, (24, 11, 118), W.BLUE if g % 2 else B)
        for q in (-1, 1):
            w.plate(fl + u * 13 + sd * 36 * q, u, ax, (10, 13, step * 0.96), A)
    def car(s, hue, eng):                                         # that's the 9.02 from Shoulder
        c, ax, u, sd = frame(s)
        r = 196 - 26 * s
        b0 = c - u * (r - 74)
        for q in (-1, 1):
            for g in (-1, 0, 1):
                w.part = "train"
                w.plate(b0 + sd * 46 * q + ax * 50 * g + u * 14, sd * q, ax, (32, 13, 47), hue)
                if not eng:
                    w.plate(b0 + sd * 46 * q + ax * 50 * g + u * 50, sd * q, ax, (32, 11, 32), W.BLUE)
                hoop(w, b0 + sd * 50 * q + ax * 48 * g - u * 14, sd, u, 13, 6, 9, 8, (W.BLUE,))
        if eng:
            for g in range(4):
                w.part = "train"
                hoop(w, b0 + ax * (62 - 32 * g) + u * 46, ax, u, 37, 8, 30, 12, (hue, W.BLUE) if g % 2 else (hue,))
            hoop(w, b0 + ax * 52 + u * 100, u, ax, 15, 6, 40, 9, (B,), tilt=-0.2)
            w.plate(b0 + ax * 80 + u * 48, ax, u, (46, 9, 46), B)
            w.plate(b0 + ax * 86 + u * 52, ax, u, (18, 9, 18), W.BLUE)
            for q in (-1, 1):
                w.plate(b0 - ax * 58 + sd * 40 * q + u * 76, sd * q, u, (46, 11, 56), B)
            w.plate(b0 - ax * 58 + u * 110, u, sd, (56, 11, 104), A)
            person(w, b0 - ax * 58 + u * 34, u, ax, B, C, (1.6, 2.8), 0.7)
        else:
            for g in (-1, 0, 1):
                w.part = "train"
                w.plate(b0 + ax * 50 * g + u * 74, u, sd, (47, 11, 104), B if g else hue)
    for m1 in range(6):
        car(0.565 - 0.0245 * m1, (A, B, A, B, A, B)[m1], m1 == 0)
    for m1 in range(4):
        car(0.16 - 0.0245 * m1, (B, A, B, A)[m1], m1 == 0)
    for m1 in range(5):                                           # and it's got a steam problem
        c, ax, u, sd = frame(0.557 - 0.012 * m1)
        for e in range(6):
            v = math.tau * e / 6 + m1
            oo = u * math.cos(v) + sd * math.sin(v)
            w.part = "steam"
            w.plate(c + u * (84 + 5 * m1) + oo * (16 + 5 * m1), oo, ax, (18 + 4 * m1, 9, 26), W.BLUE)
    c, ax, u, sd = frame(0.43)                                    # that's Elbow. there's a buffet
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) == 4:
                continue
            w.part = "patch"
            w.plate(c + W.unit(u + sd * 0.30 * j) * 214 + ax * 66 * i, W.unit(u + sd * 0.30 * j), ax, (60, 14, 60), B if (i + j) % 2 else A)
    for q in range(10):
        v = math.tau * q / 10
        w.part = "stitch"
        w.plate(c + W.unit(u + sd * 0.80 * math.cos(v)) * 246 + ax * 190 * math.sin(v), W.unit(u + sd * 0.8 * math.cos(v)), W.unit(ax * math.sin(v) + sd * math.cos(v)), (12, 16, 40), W.BLUE)
    for s, hue in ((0.43, C), (0.27, A), (0.70, C), (0.86, A)):   # stations. it's all request stops
        c, ax, u, sd = frame(s)
        r = 196 - 26 * s
        for i in range(-2, 3):
            w.part = "platform"
            w.plate(c - u * (r - 78) + sd * 104 + ax * 62 * i, u, ax, (54, 13, 58), hue if i % 2 else W.BLUE)
        for i in (-1, 1):
            person(w, c - u * (r - 86) + sd * 104 + ax * 56 * i, u, -sd, (B, C)[i > 0], (A, B)[i > 0], (0.4, 2.7), 0.7)
        rod(c - u * (r - 84) + sd * 112, c - u * (r - 190) + sd * 112, 8, (W.BLUE,), "platform", 32)
        w.plate(c - u * (r - 196) + sd * 112, sd, ax, (28, 9, 76), hue)
    c, ax, u, sd = frame(0.999)                                   # and that's the button. it's shut
    for k in range(3):
        nn = (18, 13, 8)[k]
        for e in range(nn):
            v = math.tau * (e + 0.5) / nn
            oo = u * math.cos(v) + sd * math.sin(v)
            w.part = "button"
            r = (166, 118, 74)[k]
            w.plate(c + ax * (70 + 9 * (k == 0)) + oo * r, ax, oo, (math.tau * r / nn * 0.94, 24 if k == 0 else 15, 45), A if (e + k) % 4 else W.BLUE)
    for q in (-1, 1):
        rod(c + ax * 84 + (u + sd * q) * 26, c + ax * 84 - (u + sd * q) * 26, 13, (B,), "button", 30) if q > 0 else None
    c, ax, u, sd = frame(0.0)                                     # it's a very big shoulder
    for k in range(4):
        r = 214 + 30 * k
        w.part = "collar"
        hoop(w, c - ax * (26 + 34 * k), ax, u, r, round(math.tau * r / 74), 40, 20, (B, B, W.BLUE) if k % 2 else (B,), tilt=0.5, off=0.5 * (k % 2))
    hd = W.unit(-mid(1.0) * 0.2 + UP * 0.70 - F * 0.1 + S * 0.7)  # that's the hand. it's gone down the wrong one
    c = hd * (rise(hd) + 30)
    t = turned(hd, UP)
    s1 = np.cross(hd, t)
    for h in range(4):
        w.part = "hand"
        hoop(w, c + hd * (10 + 36 * h), hd, t, (46, 54, 62, 56)[h], 9, 38, 17, (C, C, W.BLUE) if h % 2 else (C,), flat=0.6, off=0.5 * (h % 2))
    for q in range(4):
        limb(c + hd * 150 + s1 * (33 * q - 50), c + hd * (236 - 14 * abs(q - 1.5)) + s1 * (46 * q - 69), 15, 11, 3, (C, W.BLUE), "hand")
    limb(c + hd * 84 + s1 * 60, c + hd * 140 + s1 * 126, 15, 12, 3, (C,), "hand")
    for m1 in range(9):                                           # they've all got jumpers on
        a = 0.3 + 0.7 * m1
        d = W.unit(UP * (0.35 if m1 % 2 else -0.45) + F * math.cos(a) + S * math.sin(a))
        hill(d * (rise(d) + 2), d, turned(d, UP), 0.72, (B, C, A)[m1 % 3], "out", m1 % 2, W.BLUE)
    def clear(d1, x, z):
        return False

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 5 < 2:
            hs(w, c1 + d1 * 2, d1, f1, (W.BLUE, B, A)[k // 2 % 3], (C, C, B)[k // 2 % 3], 1 + k // 2 % 2, 1.05, C)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 100, clear, put)
    ground(w, rise, 48, lambda d1, i, h: ("land", (A, W.BLUE, B, W.BLUE)[(i + int(3 * math.sin(h * 0.5))) // 2 % 4], (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "eye", "button", "hand", "train", "steam", "patch", "stitch", "platform", "track", "collar", "sleeve", "out", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 420 + S * 330 + UP * 940, -F * 120 + S * 60, 108, F),
    "inside": look(np.array([-6., -146., 822.]), np.array([-524., -40., 623.]), 104, np.array([-0.007, -0.175, 0.985])),
    "elbow": look(np.array([-700., 174., -440.]), np.array([-784., 113., 74.]), 106, np.array([-0.899, 0.204, -0.389])),
    "button": look(np.array([85., 682., -455.]), np.array([-361., 722., 113.]), 104, np.array([-0.153, 0.896, -0.416])),
    "shoulder": look(np.array([80., -751., 333.]), np.array([491., -626., -7.]), 104, np.array([0.192, -0.908, 0.373])),
    "round": look(-F * 640 + S * 520 + UP * 330, F * 240 - S * 640 - UP * 60, 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Knitting", "cytoplasm": ("Workbench", "clumps"), "sky": "River"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []

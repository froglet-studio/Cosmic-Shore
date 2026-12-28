"""A strait that two coasts keep trying to push shut like a drawer
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "coastdrawer"
SEED = 4951
NAME = "There Is Something in the Way"
DESCRIPTION = "The two coasts want it shut before the winter. There is something in the way at the back. It is Jersey, says somebody with a torch."
ORIGIN = {
    "maker": "two coasts, in a hurry",
    "today": "a strait, that sticks",
    "needs": "Jersey",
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


def gapw(a):
    """how far it is shut: it is worst at the back"""
    return 118 + 34 * math.cos(a) + 13 * math.sin(5 * a)


def rest(w):
    N = 66
    for i in range(N):                                            # the two sides of it, all the way along
        a = math.tau * i / N
        d = UP * math.cos(a) + F * math.sin(a)
        f = -UP * math.sin(a) + F * math.cos(a)
        g = gapw(a)
        for e in (-1, 1):
            for h in range(4):
                z = 18 + 37 * h + 9 * math.sin(3 * a + e)
                w.part = "cliff"
                w.plate(d * (R + z) + S * e * (g + 5 * h), -S * e, f, (36, 17, (R + z) * math.tau / N * 0.93), (C if e > 0 else B) if (i + 2 * h) % 5 else W.BLUE)
            w.part = "grass"
            for j in range(2):
                w.plate(d * (R + 158 - 12 * j) + S * e * (g + 40 + 46 * j), W.unit(d + S * e * 0.35), f, (45, 13, (R + 158) * math.tau / N * 0.93), (C if e > 0 else B) if (i + j) % 4 else A)
        if i % 2 == 0:
            for j in range(3):                                    # and what is left of the water
                w.part = "sea"
                w.plate(d * (R + 19) + S * g * 0.62 * (j - 1), d, f, (g * 0.58, 12, (R + 18) * math.tau / N * 1.86), A if (i // 2 + j) % 4 else W.BLUE)
    j0 = P(60, 0, 0)                                              # it is that
    for h in range(6):
        r = (112, 118, 112, 98, 78, 50)[h]
        w.part = "jersey"
        hoop(w, j0 + UP * (34 + 34 * h), UP, F, r, max(7, round(math.tau * r / 38)), 36, 16, (A, A, W.BLUE) if h % 2 else (A, A, A, B), tilt=(-0.15, 0, 0.15, 0.4, 0.6, 0.9)[h], off=h % 2)
    for i in range(6):
        o = F * math.cos(1.05 * i) + S * math.sin(1.05 * i)
        q = j0 + UP * 196 + o * (52 if i else 0)
        if i % 2:
            hs(w, q, W.unit(UP + o * 0.25), W.unit(np.cross(UP, o)), W.BLUE, C, 1, 0.62, B)
        else:
            for m in range(3):
                w.part = "tree"
                hoop(w, q + UP * (14 + 21 * m), UP, F, 23 - 7 * m, 6 - m, 24, 9, (B,), tilt=0.5, off=m % 2)
    for q in (-1, 1):                                             # it does not like it at all
        w.part = "face"
        w.plate(j0 + UP * 128 + W.unit(F + S * 0.36 * q) * 124, W.unit(F + S * 0.36 * q), UP, (39, 14, 43), W.BLUE)
        w.plate(j0 + UP * 128 + W.unit(F + S * 0.36 * q) * 135, W.unit(F + S * 0.36 * q), UP, (15, 10, 17), C)
        w.plate(j0 + UP * 164 + W.unit(F + S * 0.36 * q) * 122, F, W.unit(S * q - UP * 0.5), (13, 16, 52), B)
    hoop(w, j0 + UP * 74 + F * 128, F, UP, 23, 9, 17, 13, (C,), tilt=0)
    for e in (-1, 1):                                             # and shut
        hue, hue2 = (C, B) if e > 0 else (B, C)
        for m in range(3):
            aa = 0.80 * (m - 1)
            v = W.unit((UP * math.cos(aa) + F * math.sin(aa)) * 0.60 + S * 0.80 * e)
            ff = turned(v, -S * e)
            k = (0.72, 0.98, 0.72)[m]
            lean = W.unit(v - S * 0.28 * e)
            ff = W.unit(ff - lean * float(ff @ lean))
            giant(w, v * (R + 14), lean, ff, k, hue2 if m == 1 else A, hue, ([(-62, 236, 10), (-88, 232, 84), (-60, 236, 170)], [(62, 236, 10), (88, 232, 84), (60, 236, 170)]), (0, -0.4))
        for m in range(-2, 3):                                    # these are the knobs
            aa = 0.40 * m
            d = UP * math.cos(aa) + F * math.sin(aa)
            p = d * (R + 98) + S * e * (gapw(aa) + 96)
            orb(w, p, S * e, d, 25, ((W.BLUE,), (W.BLUE, hue2)), "knob", 4, 19)
    for i in range(8):                                            # the ferry has stopped running
        a = (0.72, 1.15, 1.62, 2.2, 2.9, 3.7, 4.6, 5.4)[i]
        d = UP * math.cos(a) + F * math.sin(a)
        f = -UP * math.sin(a) + F * math.cos(a)
        p = d * (R + 34) + S * 30 * math.sin(2.7 * i)
        for q in (-1, 1):
            for m in range(4):
                w.part = "ship"
                w.plate(p + f * 31 * (m - 1.5) + S * q * (24, 31, 29, 14)[m] + d * 10, W.unit(S * q - d * 0.35), f, (32, 9, 32), (C, B, W.BLUE)[i % 3])
        for m in range(2):
            w.plate(p + d * (38 + 25 * m) - f * 14, f, d, (30 - 8 * m, 40 - 12 * m, 23), W.BLUE if m == 0 else C)
        w.plate(p + d * 88 - f * 14, f, d, (13, 13, 28), B)
    pt, d, f, s = at_(0.86, 0, 40)                                # somebody with a torch
    w.part = "ship"
    for m in range(3):
        w.plate(pt - d * 8 + f * 29 * (m - 1), d, f, (52, 10, 27), W.BLUE)
    w.part = "folk"
    person(w, pt, d, -f, B, C, (1.5, 0.4), 1.2)
    for m in range(6):
        w.part = "torch"
        q = pt + d * 74 - f * (54 + 31 * m)
        hoop(w, q + d * 6 * m, -f, d, 7 + 5.5 * m, 6, 9, 6, (W.BLUE, C), tilt=0)

    def clear(d1, x, z):
        if abs(float(d1 @ S)) < 0.62:
            return True
        for m in range(3):
            aa = 0.80 * (m - 1)
            if d1 @ W.unit((UP * math.cos(aa) + F * math.sin(aa)) * 0.60 + S * 0.80 * (1 if d1 @ S > 0 else -1)) > 0.93:
                return True
        return False

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (W.BLUE, A, B)[k // 3 % 3] if d1 @ S > 0 else (W.BLUE, A, C)[k // 3 % 3], B if d1 @ S > 0 else C, 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 130, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if d1 @ S > 0 else B) if (i + 2 * h) % 5 else A, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "boat", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "face", "torch", "knob", "hand", "jersey", "tree", "window", "door", "house", "roof", "folk", "ship", "giant", "sea", "cliff", "grass", "land", "core", "core")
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
    "whole": look(P(620, -300, 560), P(40, 0, 60), 104, UP),
    "strait": look(at_(0.99, 40, 190)[0], at_(0.2, 0, 110)[0], 108, UP),
    "jersey": look(P(330, -30, 250), P(60, 0, 130), 104, UP),
    "push": look(P(330, 420, 330), P(0, 240, 60), 108, UP),
    "back": look(at_(3.6, 0, 110)[0], at_(2.9, 0, 80)[0], 108, at_(3.6, 0, 0)[1]),
    "over": look(P(-60, 0, 700), P(60, 0, 60), 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Shutitquickly", "cytoplasm": ("Seafront", "streams"), "sky": "Afteryounow"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Enhydra", "Charge", 4), ("Chiton", "Space", 4), ("SpinyLobster", "Time", 4), ("Flounder", "Mass", 4), ("Amblyrhynchus", "Mass", 4))]
HIVES = []

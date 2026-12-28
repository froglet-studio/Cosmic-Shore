"""Clouds on the platform for the ten past eight.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "cloudcommute"
SEED = 5614
NAME = "This One Is Only Going as Far as Leeds"
DESCRIPTION = "They're all stood on the platform, with their collars up. It's the same ones every day. There's a big dark one, and they've all left a bit of a space round it."
ORIGIN = {
    "maker": "some clouds, the same ones every day",
    "today": "a platform, and a bit of a space round that one",
    "needs": "it to say if it's going as far as Leeds",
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

    gold = math.pi * (3 - math.sqrt(5))
    clear_of = lambda p, r: all(np.linalg.norm(p - np.asarray(q["pos"])) > r for q in SHOTS.values())
    AX = W.unit(S * 0.99 + UP * 0.05)                             # they're all stood on the PLATFORM
    e1 = turned(AX, UP)
    e2 = np.cross(AX, e1)
    e2 = e2 if e2 @ F > 0 else -e2
    rad = lambda a: e1 * math.cos(a) + e2 * math.sin(a)
    tan = lambda a: -e1 * math.sin(a) + e2 * math.cos(a)
    LV = 525
    NA = 60
    for q in range(NA):
        a = math.tau * (q + 0.5) / NA
        d, g = rad(a), tan(a)
        L = lambda R: math.tau * R / NA - 1
        for j in range(5):                                        # you've to stand BEHIND the line
            w.part = "platform"
            pp = d * (LV + 62) + AX * (70 + 56 * j)
            if clear_of(pp, 74):
                w.plate(pp, d, g, (55, 20, L(LV + 62)), W.BLUE if j == 0 else (A if (j + q) % 5 else W.BLUE))
        w.part = "platform"
        if clear_of(d * (LV + 28) + AX * 48, 74):
            w.plate(d * (LV + 28) + AX * 46, AX, g, (54, 18, L(LV + 28)), C if q % 2 else W.BLUE)
        if q % 1 == 0:
            w.part = "sleeper"
            if clear_of(d * (LV - 2) - AX * 78, 74):
                w.plate(d * (LV - 6) - AX * 78, d, AX, (24, 16, 172), B)
        for e in (-1, 1):
            w.part = "rail"
            if clear_of(d * (LV + 16) + AX * (-78 + 50 * e), 72):
                w.plate(d * (LV + 14) + AX * (-78 + 50 * e), d, g, (12, 20, L(LV + 14)), W.BLUE)
        for h in range(5):                                        # there's POSTERS. it's for the seaside
            w.part = "wall1"
            pp = d * (LV + 34 + 50 * h) - AX * (206 + 4 * h)
            if clear_of(pp, 76):
                w.plate(pp, AX, g, (49, 20, L(LV + 34 + 50 * h)), W.BLUE if h in (2, 3) and q % 6 in (1, 2) else (C if h in (1, 2, 3) and q % 6 in (3, 4) else B))
        for h in range(3):
            w.part = "wall1"
            pp = d * (LV + 90 + 50 * h) + AX * 334
            if clear_of(pp, 76):
                w.plate(pp, AX, g, (49, 20, L(LV + 90 + 50 * h)), C if q % 10 in (0, 1) and h < 2 else (W.BLUE if h == 2 else B))
    for q in range(30):                                           # that's the ROOF. it's got the wooden bits on
        a = math.tau * (q + 0.5) / 30
        d, g = rad(a), tan(a)
        if math.cos(a - 2.0) < -0.55:
            continue
        for j in range(4):
            w.part = "roof1"
            pp = d * (LV + 312 + 12 * j) + AX * (290 - 62 * j)
            if clear_of(pp, 78):
                w.plate(pp, W.unit(d + AX * 0.2), g, (61, 13, math.tau * (LV + 316) / 30 - 1), C if j % 2 else W.BLUE)
        for k in range(3):
            w.part = "roof1"
            pp = d * (LV + 322) + AX * 66 + g * 54 * (k - 1)
            if clear_of(pp, 76):
                w.plate(pp, AX, W.unit(d), (30, 10, 52), C)
        if q % 3 == 0:
            for h in range(5):
                w.part = "post"
                pp = d * (LV + 98 + 46 * h) + AX * 262
                if clear_of(pp, 76):
                    w.plate(pp, AX, d, (18, 18, 45), W.BLUE)
    def cloud(a, x, k, hue, coat):                                # with their COLLARS up
        d, g = rad(a), tan(a)
        p = d * (LV + 74) + AX * x
        if not clear_of(p + d * 90, 92):
            return
        for e in (-1, 1):
            w.part = "leg"
            w.plate(p + d * 22 + g * 13 * e * k, AX, d, (11, 11, 42), W.BLUE)
            w.plate(p + d * 3 + g * 13 * e * k - AX * 8, d, AX, (15, 9, 27), W.BLUE)
        for (h, rr, n) in ((56, 28, 7), (86, 34, 8)):
            w.part = "coat"
            hoop(w, p + d * h * k, d, g, rr * k, n, 29 * k, 12, (coat,))
        for (y, h, rr) in ((-45, 122, 21), (0, 142, 27), (45, 121, 20)):
            w.part = "cloud"
            hoop(w, p + d * h * k + g * y * k, d, g, rr * k, 7, 32 * k, 12, (hue,), tilt=0.35)
        w.part = "collar"
        hoop(w, p + d * 106 * k, d, g, 40 * k, 8, 22 * k, 8, (coat,), tilt=-0.6)
        w.part = "case"
        w.plate(p + d * 28 + g * 47 * k, g, AX, (34, 16, 48), C if coat != C else B)
    TA = 2.55                                                     # there's a big DARK one, and they've all left a space
    for k in range(30):
        a = math.tau * k / 30 + 0.05 * math.sin(3 * k)
        if abs((a - TA + math.pi) % math.tau - math.pi) < 0.42 or math.cos(a - 5.2) > 0.96:
            continue
        cloud(a, 122 + 66 * (k % 3), 0.95 + 0.12 * (k % 2), W.BLUE if k % 3 else A, (A, C, A)[k % 3])
    cloud(TA, 180, 1.75, A, A)
    d, g = rad(TA), tan(TA)
    for q in range(6):
        w.part = "drip"
        w.plate(d * (LV + 104 + 0) + AX * (106 + 12 * q) + g * (22 * q - 55), AX, d, (8, 8, 26), W.BLUE)
    TB = 1.10                                                     # that's the ten past EIGHT
    for c in range(3):
        for i in range(4):
            a = TB - 0.335 * c - 0.080 * i
            d, g = rad(a), tan(a)
            ln = math.tau * 640 * 0.080 / math.tau - 1
            for (h, x) in ((34, 0), (84, 1), (134, 2)):
                for e in (-1, 1):
                    w.part = "train"
                    pp = d * (LV + 22 + h) + AX * (-78 + 76 * e)
                    if clear_of(pp, 76):
                        w.plate(pp, AX, g, (49, 16, 0.080 * (LV + 22 + h) - 1), W.BLUE if x == 1 and i % 2 else C)
            for j in range(3):
                w.part = "train"
                pp = d * (LV + 194 - 9 * abs(j - 1)) + AX * (-78 + 52 * (j - 1))
                if clear_of(pp, 76):
                    w.plate(pp, W.unit(d + AX * 0.35 * (j - 1)), g, (51, 16, 0.080 * (LV + 190) - 1), W.BLUE if j == 1 else C)
    d, g = rad(TB + 0.05), tan(TB + 0.05)
    for h in range(3):
        for j in range(3):
            w.part = "train"
            w.plate(d * (LV + 58 + 50 * h) + AX * (-78 + 48 * (j - 1)), g, AX, (49, 18, 47), W.BLUE if h == 1 else C)
    w.part = "lamp"
    for e in (-1, 1):
        hoop(w, d * (LV + 62) + AX * (-78 + 40 * e) + g * 16, g, d, 15, 7, 12, 14, (A,))
    CD = 0.15                                                     # and there's the CLOCK
    d, g = rad(CD), tan(CD)
    c = d * (LV + 226) + AX * 150
    for e in (-1, 1):
        w.part = "clock1"
        hoop(w, c + g * 13 * e, g, d, 62, 13, 24, 15, (C,))
        for i in range(2):
            n = 5 + 6 * i
            for q in range(n):
                a = math.tau * q / n
                o1 = d * math.cos(a) + AX * math.sin(a)
                w.plate(c + g * 14 * e + o1 * (12 + 26 * i), g, o1, (math.tau * (12 + 26 * i) / n - 1, 8, 25), W.BLUE)
        w.part = "tick"
        w.plate(c + g * 24 * e + AX * 14, g, AX, (8, 7, 34), B)
        w.plate(c + g * 24 * e - d * 15 + AX * 8 * e, g, d, (9, 7, 26), B)

    def clear(d1, x, z):
        return True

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
    ground(w, rise, 48, lambda d1, i, h: ("land", (C, W.BLUE, B, W.BLUE)[(i + int(3 * math.sin(h * 0.5))) // 2 % 4], (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "folk", "tick", "lamp", "clock1", "drip", "case", "collar", "leg", "coat", "cloud", "train", "rail", "sleeper", "platform", "post", "roof1", "wall1", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core", "core")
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
    "whole": look((UP * 0.021 + F * 1.000) * 690 - S * 40, (UP * 0.540 + F * 0.841) * 690 + S * 30, 108, (UP * 0.267 + F * 0.964)),
    "space": look((UP * -0.505 + F * 0.863) * 690 + S * 40, (UP * -0.830 + F * 0.558) * 690 + S * 190, 106, (UP * -0.666 + F * 0.746)),
    "up": look((UP * 0.673 + F * -0.740) * 1040 - S * 330, (UP * 0.945 + F * -0.327) * 620 + S * 60, 108, (UP * 0.835 + F * -0.551)),
    "east": look((UP * -0.490 + F * -0.872) * 700 + S * 20, (UP * 0.087 + F * -0.996) * 700 + S * 60, 108, (UP * -0.211 + F * -0.978)),
    "clock": look((UP * 0.814 + F * 0.581) * 700 + S * 60, (UP * 0.989 + F * 0.149) * 740 + S * 140, 106, (UP * 0.921 + F * 0.389)),
    "under": look((UP * -0.978 + F * -0.207) * 690 - S * 60, (UP * -0.691 + F * -0.723) * 690 + S * 30, 108, (UP * -0.897 + F * -0.443)),
}
PARTS = {"nucleus": "Peel", "membrane": "Girders", "cytoplasm": ("Puddle", "streams"), "sky": "Vigil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []

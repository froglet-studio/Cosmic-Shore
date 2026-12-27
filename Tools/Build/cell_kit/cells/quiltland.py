"""The land under a patchwork quilt, on the morning somebody will not get up.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "quiltland"
SEED = 5179
NAME = "Five More Minutes, It Says"
DESCRIPTION = "Two hills are its knees and there is a warm wind with a snore in it. Five more minutes, it says, and the farmers lean on their gates."
ORIGIN = {
    "maker": "a great grandmother, out of everybody's shirts",
    "today": "one knee, and then the other one",
    "needs": "it to be Saturday",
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

    K1, K2 = W.unit(UP + S * 0.52 + F * 0.25), W.unit(UP - S * 0.52 + F * 0.25)
    def top(d):                                                   # it goes up a bit when he breathes in
        k = 852 + 30 * math.sin(3.2 * (d @ F) + 2.1 * (d @ S)) + 22 * math.sin(5.0 * (d @ S) - 2 * (d @ UP))
        for q in (K1, K2):
            k += 175 * math.exp(-((1 - d @ q) / 0.055))
        return k + 60 * max(0.0, -(d @ UP)) + 0
    gold = math.pi * (3 - math.sqrt(5))
    NR = 20
    for k in range(NR):                                           # that's Uncle Des's good shirt. and that's a curtain
        th = 0.07 + 2.02 * (k + 0.5) / NR
        n = max(5, round(math.tau * 900 * math.sin(th) / 96))
        for j in range(n):
            v = math.tau * (j + 0.5 * (k % 2)) / n
            def at(t1, v1):
                d = UP * math.cos(t1) + (F * math.cos(v1) + S * math.sin(v1)) * math.sin(t1)
                return d * top(d)
            p = at(th, v)
            t = W.unit(at(th, v + 0.03) - at(th, v - 0.03))
            m1 = W.unit(at(th + 0.03, v) - at(th - 0.03, v))
            pk, pj = k // 2, int(j * round(n / 2) / n)
            hue = (A, C, B, W.BLUE, C, A, B)[(pj * 3 + pk * 2) % 7]
            w.part = "patch"
            w.plate(p, np.cross(t, m1), t, (92, 18, math.tau * np.linalg.norm(p) * math.sin(th) / n * 0.94), hue)
            if j % 2 == 0 and k % 2 == 0:                         # she did all that by hand. you can tell where the phone went
                w.part = "stitch"
                w.plate(p * 0.972 + m1 * 46, W.unit(p), W.unit(t + m1 * 0.6), (9, 10, 40), W.BLUE if hue != W.BLUE else C)
    for j in range(48):                                           # that's the edge. there's a draught under it
        v = math.tau * j / 48
        out = F * math.cos(v) + S * math.sin(v)
        d = W.unit(UP * math.cos(2.12) + out * math.sin(2.12))
        for g in range(2):
            w.part = "frill"
            w.plate(d * (900 + 30 * (j % 2)) - UP * 46 * g + out * 20 * g, W.unit(out + np.cross(UP, out) * (0.6 if j % 2 else -0.6)), UP, (100, 15, 52), B if g else W.BLUE)
    for k in range(9):                                            # and that's the mattress. it's older than any of us
        r = 60 + 108 * k
        n = max(5, round(math.tau * r / 108))
        for j in range(n):
            v = math.tau * (j + 0.5 * (k % 2)) / n
            out = F * math.cos(v) + S * math.sin(v)
            bt = (k % 2 == 1) and j % 2 == 0
            y = -640 + (0 if bt else 20)
            if math.hypot(r, y) > 1130:
                continue
            w.part = "mattress"
            w.plate(UP * y + out * r, UP, np.cross(UP, out), (102, 22, math.tau * r / n * 0.94), (W.BLUE if (j // 1) % 2 else A) if not bt else C)
    for m in range(16):                                           # that's a spring. everybody knows which one
        a = 2.4 * m
        r = 150 + 44 * m
        c = (F * math.cos(a) + S * math.sin(a)) * r - UP * 664
        for g in range(14):
            b1 = 1.05 * g
            p = c + (F * math.cos(b1) + S * math.sin(b1)) * (40 + (12 if g in (0, 13) else 0)) - UP * 16 * g
            if np.linalg.norm(p) < 1135:
                w.part = "spring"
                w.plate(p, W.unit(F * math.cos(b1) + S * math.sin(b1)), W.unit(np.cross(UP, F * math.cos(b1) + S * math.sin(b1)) - UP * 0.35), (12, 11, 43), B if m != 5 else C)
    for q, u in ((1, K1), (-1, K2)):                              # and those are his knees. they've got a farm on
        ax = u
        for h in range(7):
            r = 176 * math.cos(0.215 * h) + 6
            n = max(5, round(math.tau * r / 74))
            f1 = turned(ax, F)
            hoop(w, ax * (rise(ax) - 10 + 42 * h), ax, f1, r, n, math.tau * r / n * 0.94, 52, ((B, B, W.BLUE) if q > 0 else (C, C, W.BLUE)) if h % 3 else ((A,)), tilt=0.10 * h)
        hs(w, ax * (rise(ax) + 292), ax, turned(ax, F), A, B if q < 0 else C, 1, 1.1)
    for m in range(10):                                           # and those are toes. that one's St. Mary's
        q = -1 if m < 5 else 1
        i = m if m < 5 else 9 - m
        d = W.unit(F * 0.95 + S * q * (0.12 + 0.125 * i) + UP * (0.26 - 0.035 * i))
        rr = (88, 62, 58, 52, 44)[i]
        c = d * (rise(d) + 40)
        rod(d * (rise(d) - 4), c, rr * 0.7, (C, W.BLUE), "toe", 40)
        orb(w, c + d * rr * 0.6, d, turned(d, UP), rr, ((C,), (C, C, C, W.BLUE)), "toe", 5, 36)
        w.part = "toe"
        w.plate(c + d * rr * 0.9 + turned(d, UP) * rr * 0.86, W.unit(turned(d, UP) + d * 0.5), W.unit(d - turned(d, UP) * 0.5), (rr * 0.9, 10, rr * 0.8), W.BLUE)
    c = -F * 640 + UP * 210 + S * 60                              # that's our Alan. he's got a torch, and he's on chapter nine
    u = W.unit(c)
    person(w, u * (rise(u) + 2), u, turned(u, UP + S * 0.4), B, C, (1.7, 1.4), 1.7)
    ax = W.unit(turned(u, UP) + u * 0.35)
    for g in range(9):
        w.part = "torch"
        hoop(w, u * (rise(u) + 190) + ax * (50 + 46 * g), ax, u, 16 + (13 * (g - 2) if g > 2 else 0), 6 if g < 4 else 9, 18 if g < 3 else (16 + 13 * (g - 2)) * 0.36, 26 if g < 3 else 9, (A, W.BLUE) if g < 3 else (C,))
    for m in range(14):                                           # there's a cat in here somewhere. it's that lump
        v = 2.0 + 0.10 * m
        d = W.unit((F * math.cos(v) + S * math.sin(v)) + UP * (0.10 + 0.05 * math.sin(m)))
        rr = (14, 14, 15, 17, 20, 42, 56, 62, 62, 60, 54, 44, 52, 40)[m]
        orb(w, d * (rise(d) + 66), d, turned(d, UP), rr, ((A,), (A, W.BLUE) if m % 2 else (A,)), "cat", 4, 34)
    dc = W.unit((F * math.cos(3.32) + S * math.sin(3.32)) + UP * 0.16)
    look_out(w, dc * (rise(dc) + 78), dc, turned(dc, F * math.cos(4.6) + S * math.sin(4.6)), 54, 0.6, C, 0.2, (0.5, 0.0))
    for m in range(40):                                           # they were told eight o'clock
        z = 0.62 - 1.36 * m / 39
        a = gold * m + 0.4
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ F > 0.80 or abs(d @ K1) > 0.88 or d @ K2 > 0.88 or d @ u > 0.93:
            continue
        f1 = turned(d, UP + S * 0.3 * (-1) ** m)
        s1 = np.cross(d, f1)
        c = d * (rise(d) + 2)
        if m % 3 == 0:
            hs(w, c, d, f1, (B, C, A)[m % 3 + (m // 3) % 3 - 0 if (m // 3) % 3 < 3 else 0], (C, B, C)[(m // 3) % 3], 1, 1.2)
        elif m % 3 == 1:                                          # and lean on the gate until then
            for e in (-1, 1):
                rod(c + s1 * 78 * e, c + s1 * 78 * e + d * 84, 9, (W.BLUE,), "gate", 42)
            for h in range(3):
                w.part = "gate"
                w.plate(c + d * (24 + 24 * h), f1, s1, (14, 11, 140), B)
            person(w, c - f1 * 44, d, f1, (A, C)[m % 2], (C, B)[m % 2], (1.3, 1.3), 1.15)
        else:
            for g in range(3):
                orb(w, c + s1 * 74 * (g - 1) + d * 34, d, f1, 27, ((W.BLUE,), (W.BLUE, A)), "sheep", 4, 26)
                w.part = "sheep"
                w.plate(c + s1 * 74 * (g - 1) + d * 42 + f1 * 34, f1, d, (20, 14, 24), B)
    for m in range(12):                                           # that's the wind. it's mostly out of the west, and then it whistles
        for g in range(6):
            t = g / 5
            a = 0.55 * m + 0.10 * g + 1.0
            y = 330 - 58 * m + 24 * math.sin(math.tau * t)
            r = 745 + 16 * math.sin(m)
            out = F * math.cos(a) + S * math.sin(a)
            w.part = "snore"
            w.plate(out * math.sqrt(max(1.0, r * r - y * y)) + UP * y, out, W.unit(np.cross(UP, out) + UP * 0.5 * math.cos(math.tau * t)), (22 - 2.5 * g, 9, 68), W.BLUE if g % 2 else (A, B)[m % 2])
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
    ground(w, rise, 48, lambda d1, i, h: ("land", (A, W.BLUE, C, W.BLUE)[(i + int(3 * math.sin(h * 0.5))) // 2 % 4], (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "face", "eye", "torch", "toe", "cat", "gate", "sheep", "window", "door", "house", "out", "roof", "snore", "spring", "stitch", "frill", "patch", "mattress", "tree", "land", "core", "core")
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
    "whole": look(-F * 700 + UP * 330 + S * 330, F * 240 + UP * 330 - S * 60, 112, UP),
    "knees": look(-F * 330 + UP * 690, F * 420 + UP * 620, 108, UP),
    "toes": look(F * 620 + S * 420 + UP * 190, F * 640 - S * 330 + UP * 60, 106, UP),
    "alan": look(-F * 560 - S * 430 + UP * 260, -F * 640 + S * 160 + UP * 260, 106, UP),
    "cat": look(S * 700 - F * 60 + UP * 160, S * 260 - F * 660 + UP * 60, 106, UP),
    "under": look(S * 560 - UP * 470 - F * 330, -S * 200 - UP * 640 + F * 420, 110, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Knitting", "cytoplasm": ("Midnight", "clumps"), "sky": "Spiral"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []

"""The land under a patchwork quilt, on the morning somebody will not get up.
"""
import math

import numpy as np

import land
import room
import terrain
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
G0 = 440.0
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


GROUND = terrain.Ground("meadow", "topiary", "barn", SEED, UP, (A, B, C))


def rise(d):
    return GROUND.rise(d)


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

    def prop(kind, c, u, f, m, k=1.0):
        s = np.cross(u, f)
        h1, h2 = ((A, C), (B, A), (C, B))[m % 3]
        P = lambda x, y, z: c + (s * x + f * y + u * z) * k
        L = lambda p, nn, l, a, b0, e, hue: w.plate(p, nn, l, (a * k, b0 * k, e * k), hue)
        w.part = "prop"
        if kind == "umbrella":
            for q in range(4):
                L(P(0, 0, 18 + 34 * q), f, u, 9, 9, 32, W.BLUE)
            for q in range(3):
                hoop(w, P(0, 0, 150 - 13 * q), u, f, (18 + 27 * q) * k, 8, 30 * k, 8 * k, (h1, h1, h2, h2), tilt=(1.25, 1.05, 0.8)[q])
            L(P(0, 0, 166), f, u, 6, 6, 20, W.BLUE)
        elif kind == "clock":
            for q in range(3):
                L(P(0, 0, 22 + 40 * q), f, u, 34, 26, 38, h1)
            hoop(w, P(0, 4, 150), f, u, 34 * k, 10, 26 * k, 15 * k, (h2,))
            L(P(0, 2, 150), f, u, 48, 10, 48, W.BLUE)
            L(P(0, 12, 161), f, u, 7, 6, 28, h1)
            L(P(10, 12, 150), f, s, 7, 6, 24, h1)
        elif kind == "lamp":
            for q in range(4):
                L(P(0, 0, 20 + 38 * q), f, u, 14 - 2 * q, 14 - 2 * q, 36, W.BLUE)
            for q, z in enumerate((168, 194, 216)):
                hoop(w, P(0, 0, z), u, f, (20, 24, 12)[q] * k, 6, 25 * k, 9 * k, (C if q == 1 else h1,), tilt=(-0.3, 0.1, 0.9)[q])
        elif kind == "bobbin":
            for z in (8, 118):
                hoop(w, P(0, 0, z), u, f, 36 * k, 9, 40 * k, 13 * k, (W.BLUE,), tilt=99.0)
            for q in range(4):
                hoop(w, P(0, 0, 26 + 25 * q), u, f, (36 + 5 * (q in (1, 2))) * k, 9, 23 * k, 13 * k, (h1, h1, h2) if q % 2 else (h1,))
        elif kind == "bouquet":
            for q in range(3):
                hoop(w, P(0, 0, 22 + 30 * q), u, f, (12 + 11 * q) * k, 7, 30 * k, 8 * k, (W.BLUE, h2), tilt=-0.35)
            for q in range(7):
                b0 = math.tau * q / 6
                rr = 38 if q else 0
                p = P(rr * math.cos(b0), rr * math.sin(b0), 118 + (22 if q == 0 else 0))
                L(p, u, W.unit(f * math.cos(b0) + s * math.sin(b0)), 34, 14, 34, h1 if q % 2 else (C if h1 != C else B))
                L(p + u * 11 * k, u, f, 13, 9, 13, W.BLUE)
        elif kind == "chairs":
            for e in (-1, 1):
                L(P(0, 40 * e, 38), u, f, 42, 9, 42, h1 if e > 0 else h2)
                L(P(0, 63 * e, 74), f, u, 42, 9, 62, h1 if e > 0 else h2)
                for x in (-1, 1):
                    for y in (-1, 1):
                        L(P(16 * x, (40 + 16 * y) * e, 16), f, u, 7, 7, 33, W.BLUE)
            hoop(w, P(0, 0, 58), u, f, 13 * k, 6, 24 * k, 8 * k, (W.BLUE,), tilt=99.0)
            L(P(0, 0, 27), f, u, 8, 8, 50, W.BLUE)
        elif kind == "bulb":
            for q, (z, rr) in enumerate(((14, 17), (34, 19), (58, 30), (86, 44), (116, 46), (142, 32))):
                hoop(w, P(0, 0, z), u, f, rr * k, 6 if q < 2 else 9, (19 if q < 2 else 27) * k, 9 * k, (W.BLUE,) if q < 2 else (h1, h1, h2) if m % 4 else (C,), tilt=(0, 0, -0.5, -0.2, 0.25, 0.95)[q])
            L(P(0, 0, 160), u, f, 26, 8, 26, C)
        elif kind == "boxes":
            for q in range(3 + m % 3):
                x = 8 * math.sin(2.1 * q + m)
                L(P(x, 0, 22 + 42 * q), f, s, 40, 62 - 6 * q, 78 - 9 * q, (h1, h2, W.BLUE)[q % 3])
                L(P(x, 0, 44 + 42 * q), u, f, 12, 5, 64 - 6 * q, C if h1 != C else B)
        elif kind == "teacup":
            hoop(w, P(0, 0, 7), u, f, 46 * k, 10, 36 * k, 8 * k, (W.BLUE, h2), tilt=1.35)
            for q in range(3):
                hoop(w, P(0, 0, 24 + 24 * q), u, f, (24, 33, 38)[q] * k, 9, 25 * k, 9 * k, (h1,) if q != 1 else (h2, W.BLUE), tilt=(-0.6, -0.25, -0.12)[q])
            hoop(w, P(53, 0, 48), f, u, 17 * k, 6, 10 * k, 9 * k, (h1,))
            L(P(0, 0, 70), u, f, 50, 6, 50, C if h1 != C else B)
        elif kind == "numbers":
            for q in range(3):
                L(P(7 * math.sin(q + m), 0, 30 + 58 * q), W.unit(f + s * 0.25 * math.sin(2.0 * q + m)), u, 56, 54, 55, (h1, h2, W.BLUE)[q])
                L(P(7 * math.sin(q + m), 30, 30 + 58 * q), f, u, 10, 8, 38, C if q != 1 or h2 == A else B)
        elif kind == "stool":
            for q in range(4):
                b0 = math.tau * q / 4 + 0.78
                L(P(26 * math.cos(b0), 26 * math.sin(b0), 36), f, u, 10, 10, 70, W.BLUE)
            hoop(w, P(0, 0, 76), u, f, 20 * k, 8, 38 * k, 12 * k, (h1, h2), tilt=99.0)
        elif kind == "tuft":
            for q in range(7):
                b0 = math.tau * q / 7
                o1 = f * math.cos(b0) + s * math.sin(b0)
                L(c + (o1 * 16 + u * 26) * k, W.unit(np.cross(o1, u)), W.unit(u + o1 * 0.55), 9, 7, 52, h1 if q % 3 else W.BLUE)
        elif kind == "coats":
            for q in range(4):
                L(P(0, 0, 20 + 40 * q), f, u, 11, 11, 38, W.BLUE)
            for q in range(4):
                b0 = math.tau * q / 4 + 0.4
                o1 = f * math.cos(b0) + s * math.sin(b0)
                L(c + (o1 * 30 + u * 112) * k, o1, W.unit(u - o1 * 0.18), 46, 16, 76, (h1, h2, W.BLUE, h1)[q])
                L(c + (o1 * 16 + u * 162) * k, np.cross(o1, u), W.unit(o1 + u * 0.6), 9, 9, 34, W.BLUE)
        elif kind == "barrel":
            for q in range(3):
                hoop(w, P(0, 0, 20 + 32 * q), u, f, (32, 38, 32)[q] * k, 9, 31 * k, 10 * k, (h1, h1, h2) if q == 1 else (h1,), tilt=(-0.25, 0, 0.25)[q])
            L(P(0, 0, 100), u, f, 40, 8, 40, W.BLUE)
        elif kind == "bell":
            for e in (-1, 1):
                L(P(46 * e, 0, 72), f, u, 12, 12, 142, W.BLUE)
            L(P(0, 0, 146), f, s, 13, 13, 108, W.BLUE)
            for q in range(3):
                hoop(w, P(0, 0, 60 + 26 * q), u, f, (34, 26, 18)[q] * k, 8, 27 * k, 9 * k, (h1, h1, h2) if q == 0 else (h1,), tilt=0.28)
            L(P(0, 0, 42), f, u, 12, 12, 16, C if h1 != C else B)
        elif kind == "flag":
            for q in range(5):
                L(P(0, 0, 20 + 39 * q), f, u, 10, 10, 37, W.BLUE)
            for q in range(3):
                L(P(24 + 36 * q, 9 * math.sin(1.7 * q + m), 176), W.unit(f + s * 0.4 * math.cos(1.7 * q + m)), u, 34, 7, 50, (h1, h2, h1)[q])
        elif kind == "mushroom":
            for q in range(2):
                hoop(w, P(0, 0, 20 + 34 * q), u, f, 14 * k, 6, 33 * k, 9 * k, (W.BLUE,))
            for q in range(3):
                hoop(w, P(0, 0, 74 + 17 * q), u, f, (50, 38, 19)[q] * k, 9 - 2 * (q == 2), 28 * k, 10 * k, (h1, h1, h2), tilt=(0.6, 0.85, 1.2)[q])
        elif kind == "books":
            for q in range(5):
                v = W.unit(f + s * 0.35 * math.sin(2.3 * q + m))
                L(P(0, 0, 11 + 21 * q), u, v, 74 - 6 * (q % 3), 18, 94 - 8 * (q % 2), (h1, h2, W.BLUE)[(q + m) % 3])
        elif kind == "bucket":
            for q in range(3):
                hoop(w, P(0, 0, 16 + 27 * q), u, f, (22, 27, 32)[q] * k, 8, 26 * k, 8 * k, (h1,) if q != 1 else (h1, h2), tilt=-0.18)
            for q in range(5):
                b0 = math.pi * (q + 0.5) / 5
                L(P(34 * math.cos(b0), 0, 84 + 34 * math.sin(b0)), f, W.unit(-s * math.sin(b0) + u * math.cos(b0)), 7, 7, 21, W.BLUE)
        elif kind == "boat":
            for q in range(5):
                x = q - 2
                for e in (-1, 1):
                    L(P((25 - 5.5 * x * x) * e, 33 * x, 24 + 2.4 * x * x), W.unit(s * e - u * 0.5), f, 34, 9, 33, h1)
            L(P(0, 0, 14), u, f, 22, 9, 120, W.BLUE)
            L(P(0, 6, 88), s, u, 9, 9, 130, W.BLUE)
            for q in range(3):
                L(P(0, -14 - 8 * (2 - q) * 0.5, 62 + 34 * q), s, f, 32, 7, 62 - 19 * q, h2)
        elif kind == "cake":
            for q in range(3):
                hoop(w, P(0, 0, 16 + 28 * q), u, f, (46, 34, 21)[q] * k, 10 - 2 * q, 27 * k, 11 * k, (h1, h1) if q % 2 == 0 else (h2,))
                hoop(w, P(0, 0, 31 + 28 * q), u, f, (40, 28, 13)[q] * k, 9 - 2 * q, 16 * k, 6 * k, (W.BLUE,), tilt=99.0)
            L(P(0, 0, 104), f, u, 8, 8, 24, C)
        elif kind == "cone":
            for q in range(4):
                hoop(w, P(0, 0, 18 + 30 * q), u, f, (8, 15, 23, 31)[q] * k, 6 + q, 29 * k, 8 * k, (W.BLUE, h2), tilt=-0.27)
            for q in range(3):
                hoop(w, P(0, 0, 134 + 21 * q), u, f, (36, 32, 17)[q] * k, 9 - 2 * (q == 2), 24 * k, 9 * k, (h1,), tilt=(0.0, 0.45, 1.0)[q])
        elif kind == "sign":
            for q in range(4):
                L(P(0, 0, 20 + 39 * q), f, u, 13, 13, 37, W.BLUE)
            for q in range(3):
                b0 = 1.9 * q + 0.8 * m
                v = f * math.cos(b0) + s * math.sin(b0)
                L(c + (u * (150 - 30 * q) + v * 42) * k, np.cross(u, v), v, 25, 9, 84, (h1, h2, C if h1 != C else B)[q])
        elif kind == "pot":
            for q in range(2):
                hoop(w, P(0, 0, 15 + 27 * q), u, f, (24, 30)[q] * k, 8, 26 * k, 9 * k, (h1,), tilt=-0.2)
            for q in range(5):
                b0 = math.tau * q / 5
                v = f * math.cos(b0) + s * math.sin(b0)
                L(c + (u * 86 + v * 22) * k, W.unit(np.cross(v, u)), W.unit(u + v * 0.5), 16, 7, 66, h2 if q % 2 else W.BLUE)
                L(c + (u * 122 + v * 40) * k, W.unit(u + v), W.unit(np.cross(v, u)), 25, 9, 25, C if h2 != C else B)
        elif kind == "candle":
            hoop(w, P(0, 0, 8), u, f, 34 * k, 8, 32 * k, 9 * k, (h2,), tilt=1.3)
            for q in range(3):
                hoop(w, P(0, 0, 30 + 38 * q), u, f, 16 * k, 7, 36 * k, 9 * k, (W.BLUE,) if q % 2 else (h1,))
            L(P(0, 0, 140), f, u, 18, 13, 26, C)
            L(P(0, 0, 160), f, u, 9, 9, 16, C)
        elif kind == "letterbox":
            for q in range(4):
                hoop(w, P(0, 0, 17 + 33 * q), u, f, 27 * k, 8, 32 * k, 9 * k, (h1,) if q else (W.BLUE,))
            for q in range(2):
                hoop(w, P(0, 0, 142 + 10 * q), u, f, (28, 13)[q] * k, 8 - 2 * q, 25 * k, 9 * k, (h1,), tilt=(0.9, 1.35)[q])
            L(P(0, 32, 104), f, s, 11, 8, 36, W.BLUE)
            L(P(0, 32, 82), f, u, 25, 7, 24, h2)
        elif kind == "drum":
            for z in (10, 74):
                hoop(w, P(0, 0, z), u, f, 45 * k, 10, 13 * k, 13 * k, (h2,))
            hoop(w, P(0, 0, 42), u, f, 42 * k, 10, 48 * k, 8 * k, (h1, h1, W.BLUE, h1, W.BLUE))
            L(P(0, 0, 80), u, f, 56, 7, 56, W.BLUE)
            for e in (-1, 1):
                L(P(14 * e, 0, 96), W.unit(np.cross(u, f + s * e)), W.unit(f + s * 0.7 * e + u * 0.25), 8, 8, 74, C)
        elif kind == "hat":
            hoop(w, P(0, 0, 9), u, f, 48 * k, 10, 36 * k, 9 * k, (h1,), tilt=99.0)
            for q in range(3):
                hoop(w, P(0, 0, 24 + 26 * q), u, f, 28 * k, 8, 25 * k, 9 * k, (h2,) if q == 0 else (h1,), tilt=-0.06)
            L(P(0, 0, 90), u, f, 40, 9, 40, h1)
        elif kind == "teapot":
            for q in range(4):
                hoop(w, P(0, 0, 16 + 21 * q), u, f, (32, 42, 40, 26)[q] * k, 9, 24 * k, 9 * k, (h1,) if q != 1 else (h1, h2), tilt=(-0.45, -0.1, 0.35, 0.8)[q])
            L(P(0, 0, 97), u, f, 34, 9, 34, h2)
            L(P(0, 0, 108), u, f, 13, 13, 13, C)
            for q in range(3):
                L(P(0, 46 + 13 * q, 40 + 17 * q), s, W.unit(f + u * 1.1), 15 - 2 * q, 14, 25, h1)
            hoop(w, P(0, -50, 52), s, f, 22 * k, 7, 10 * k, 9 * k, (h2,))
        elif kind == "ladder":
            for e in (-1, 1):
                for q in range(4):
                    L(P(21 * e, -30 + 10 * q, 24 + 45 * q), s, W.unit(u + f * 0.22), 9, 9, 44, h1)
            for q in range(6):
                L(P(0, -30 + 6.6 * q, 24 + 30 * q), u, s, 9, 8, 33, W.BLUE if q % 2 else h2)
        elif kind == "stone":
            for q in range(4):
                v = W.unit(f + s * 0.6 * math.sin(2.7 * q + m))
                L(P(6 * math.sin(3 * q + m), 5 * math.cos(2 * q + m), 14 + 25 * q), W.unit(u + s * 0.09 * math.sin(q + m)), v, 78 - 16 * q, 24, 64 - 12 * q, (h1, W.BLUE, h2, W.BLUE)[q])
        elif kind == "feather":
            for q in range(6):
                L(P(0, 3 * q * q * 0.5, 15 + 27 * q), s, W.unit(u + f * 0.11 * q), 7, 7, 27, W.BLUE)
                if q > 0:
                    for e in (-1, 1):
                        L(P(17 * e * (1.15 - 0.15 * q), 3 * q * q * 0.5, 24 + 27 * q), f, W.unit(s * e + u * 0.8), 23, 6, 42 - 4 * q, h1 if q % 3 else h2)
        elif kind == "wheel":
            hoop(w, P(0, 0, 56), f, u, 46 * k, 11, 14 * k, 15 * k, (h1,))
            for q in range(4):
                v = u * math.cos(q * 0.785) + s * math.sin(q * 0.785)
                L(P(0, 0, 56), f, v, 7, 7, 78, W.BLUE)
            L(P(0, 0, 56), f, u, 19, 24, 19, h2)


    def near(c):                                                  # keep the street out of every picture's way
        for q in SHOTS.values():
            v = c - np.asarray(q["pos"])
            far = np.linalg.norm(v)
            if far < 165 or (far < 300 and v @ W.unit(np.asarray(q["target"]) - np.asarray(q["pos"])) > 0.72 * far):
                return True
        return False

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k + F * -0.4)
        c1 = d1 * rise(d1)
        if near(c1 + d1 * 60):
            return
        if k % 7 == 2:
            GROUND.home(w, c1 + d1 * 2, d1, f1, k)
        else:
            prop("bobbin" if k % 5 < 3 else "candle", c1 + d1 * 2, d1, f1, k, 0.97 + 0.12 * (k % 3))
    spread(w, 82, clear, put)
    ground(w, rise, 48, GROUND.paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "face", "eye", "torch", "toe", "cat", "gate", "sheep", "prop", "window", "door", "house", "out", "roof", "snore", "spring", "stitch", "frill", "patch", "mattress", "tree", "land", "core", "core")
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
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 4), ("Lacewing", "Space", 5), ("MoleCricket", "Time", 4), ("Badger", "Mass", 4), ("Rootvole", "Time", 3))]
HIVES = []

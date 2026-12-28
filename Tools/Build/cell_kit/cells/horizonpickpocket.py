"""The sea has been through the pockets of everybody who went in.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "horizonpickpocket"
SEED = 5647
NAME = "It Was Going to Give Them Back"
DESCRIPTION = "It's got it all laid out. There's four hundred and six sixpences and a set of teeth. It's put them in order. It's kept a glass eye because it likes it."
ORIGIN = {
    "maker": "the sea, it was going to give them back",
    "today": "a glass eye, and four hundred and six sixpences",
    "needs": "everybody to turn out their pockets",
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

    def dr(th, a):
        return AX * math.cos(th) + (f * math.cos(a) + s * math.sin(a)) * math.sin(th)
    def sea(th0, th1, ns, c1, c2, lift=25):
        for i in range(ns):
            th = th0 + (th1 - th0) * (i + 0.5) / ns
            n = max(6, int(math.tau * 530 * math.sin(th) / 60))
            for q in range(n):
                a = math.tau * (q + 0.5 * (i % 2)) / n
                d = dr(th, a)
                wv = 15 * math.sin(9 * th - 2 * a) + 7 * math.sin(7 * a)
                w.part = "sea"
                if clear_of(d * 530, 78):
                    w.plate(d * (rise(d) + lift + wv), W.unit(d + np.cross(AX, d) * 0.012 * wv), np.cross(AX, d), ((th1 - th0) * 530 / ns * 0.98, 14, math.tau * 530 * math.sin(th) / n - 1), W.BLUE if (i * 3 + q) % 9 == 0 else (c1 if i % 5 else c2))
    AX = W.unit(UP * 0.98 + S * 0.03)                             # it's got it all laid OUT
    f = W.unit(F - AX * (F @ AX))
    s = np.cross(AX, f)
    TH = 1.02
    for i in range(14):                                           # that's its CLOTH. it's a good one
        th = TH * (i + 0.5) / 14
        n = max(4, int(math.tau * 535 * math.sin(th) / 54))
        for q in range(n):
            a = math.tau * (q + 0.5 * (i % 2)) / n
            d = dr(th, a)
            w.part = "cloth"
            if clear_of(d * 540, 78):
                w.plate(d * (rise(d) + 32), d, np.cross(AX, d), (TH * 535 / 14 * 0.98, 14, math.tau * 535 * math.sin(th) / n - 1), W.BLUE if i in (12, 6) else B)
    sea(1.12, 2.07, 10, A, A)
    sea(2.07, 2.93, 9, B, A)
    def at(th, a):
        d = dr(th, a)
        g = W.unit(f - d * (f @ d))
        return d * (rise(d) + 42), d, g, np.cross(d, g)
    for (ring, n) in ((0.80, 22), (0.92, 26)):                    # it's put them in ORDER
        for k in range(n):
            p, d, g, r = at(ring, math.tau * (k + 0.5) / n)
            hh = 1 + (k * 7) % 5
            for h in range(hh):
                hoop(w, p + d * (8 + 17 * h), d, g, 19, 7, 15, 21, (C if (h + k) % 4 else W.BLUE,))
    p, d, g, r = at(0.0, 0.0)                                     # it's kept that one because it LIKES it
    hoop(w, p + d * 26, d, g, 92, 14, 50, 26, (W.BLUE,))
    ec = p + d * 176
    v = W.unit(f + d * 0.35)
    orb(w, ec, v, d, 132, ((W.BLUE,),), "eye", 9, 44)
    q0 = ec + v * 134
    u = W.unit(d - v * (d @ v))
    for (R, n, hue) in ((62, 13, A), (34, 8, A)):
        hoop(w, q0 + v * (8 if R > 40 else 16), v, u, R, n, 14, 27, (hue,))
    w.part = "eye"
    w.plate(q0 + v * 22, v, u, (38, 13, 38), B)
    for k in range(2):                                            # whose are THEY
        p, d, g, r = at(0.52, 0.55)
        for q in range(-4, 5):
            a = 0.30 * q
            w.part = "teeth"
            c = p + g * 78 * math.cos(a) + r * 78 * math.sin(a) + d * (34 + 62 * k)
            o1 = g * math.cos(a) + r * math.sin(a)
            w.plate(c, o1, d, (21, 17, 34), W.BLUE)
            w.plate(c - d * 28 * (1 - 2 * k), o1, np.cross(d, o1), (22, 26, 23), C)
    p, d, g, r = at(0.52, -0.6)                                   # there's a WATCH. it's still going. it isn't right
    n1 = W.unit(d * 0.6 + g * 0.8)
    u1 = W.unit(d - n1 * (d @ n1))
    c = p + d * 96
    hoop(w, c, n1, u1, 82, 14, 36, 26, (C,))
    r1 = np.cross(u1, n1)
    for x in range(-2, 3):
        for y in range(-2, 3):
            if x * x + y * y < 6:
                w.part = "watch"
                w.plate(c + r1 * 29 * x + u1 * 29 * y, n1, u1, (28, 11, 28), W.BLUE)
    for (a, L) in ((0.5, 52), (2.3, 36)):
        o1 = u1 * math.cos(a) + r1 * math.sin(a)
        w.part = "hand"
        w.plate(c + o1 * L * 0.5 + n1 * 14, n1, o1, (11, 11, L), B)
    hoop(w, c + u1 * 112, r1, u1, 20, 7, 11, 12, (C,))
    KEYS = ((0.55, 1.7), (0.55, 2.35), (0.55, 3.0), (0.55, 3.7), (0.55, 4.4))
    for (k, (th, a)) in enumerate(KEYS):                          # and there's KEYS. there's always keys
        p, d, g, r = at(th, a)
        if not clear_of(p + d * 40, 100):
            continue
        hue = (C, A)[k % 2]
        g1 = W.unit(g * math.cos(k) + r * math.sin(k))
        r1 = np.cross(d, g1)
        if k % 2 == 0:
            hoop(w, p + d * 14 - g1 * 52, d, g1, 32, 9, 15, 17, (hue,))
            for h in range(3):
                w.part = "key"
                w.plate(p + d * 14 + g1 * (4 + 34 * h), d, g1, (17, 15, 33), hue)
            for h in range(2):
                w.plate(p + d * 14 + g1 * (52 + 24 * h) + r1 * 22, d, r1, (15, 15, 26), hue)
        else:                                                     # one BUCKET. one SPADE
            for h in range(3):
                hoop(w, p + d * (24 + 28 * h) - r1 * 34, d, g1, 32 + 6 * h, 8, 27, 12, (hue if h != 1 else W.BLUE,))
            for h in range(3):
                w.part = "key"
                w.plate(p + d * 12 + r1 * 52 + g1 * (34 * h - 40), d, g1, (13, 13, 33), W.BLUE)
            w.plate(p + d * 12 + r1 * 52 - g1 * 84, d, g1, (46, 14, 52), hue)
    for (a, sg) in ((2.75, 1), (3.55, -1)):                       # that's its HAND. it's just having a look at them
        PT = []
        for h in range(8):
            t = h / 7
            dd = dr(1.55 - 0.90 * t, a + 0.16 * sg * math.sin(3 * t))
            PT.append(dd * (rise(dd) + 40 + 290 * math.sin(math.pi * (0.06 + 0.66 * t))))
        for h in range(7):
            g1 = W.unit(PT[h + 1] - PT[h])
            hoop(w, (PT[h] + PT[h + 1]) / 2, g1, W.unit(PT[h]), 64 - 4 * h, 10, 43, np.linalg.norm(PT[h + 1] - PT[h]) - 1, (A,))
        dd = W.unit(PT[-1])
        in1 = W.unit(AX - dd * (AX @ dd) - dd * 0.35)
        rr = W.unit(np.cross(dd, in1))
        orb(w, PT[-1] + in1 * 36, in1, rr, 50, ((A,),), "arm", 5, 35)
        for q in range(4):
            for h in range(2):
                w.part = "arm"
                w.plate(PT[-1] + in1 * (98 + 42 * h) + rr * 31 * (q - 1.5) - dd * 24 * h, rr, W.unit(in1 - dd * (0.2 + 0.7 * h)), (25, 25, 44), W.BLUE if h else A)
    for k in range(44):                                           # they've all got their pockets inside OUT
        a = gold * k
        th = 1.22 + 1.45 * (k + 0.5) / 44
        d = dr(th, a)
        p = d * (rise(d) + 34)
        if not clear_of(p + d * 60, 104):
            continue
        g = turned(d, AX)
        r = np.cross(d, g)
        hue = (C, B)[k % 2]
        person(w, p, d, g, hue, W.BLUE, (0.5, 0.5), 1.35)
        for e in (-1, 1):
            w.part = "pocket"
            w.plate(p + d * 56 + r * 40 * e + g * 6, W.unit(g + r * e), d, (17, 9, 23), W.BLUE)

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
    ground(w, rise, 48, lambda d1, i, h: ("land", (C, W.BLUE, C, W.BLUE)[(i + int(3 * math.sin(h * 0.5))) // 2 % 4], (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "folk", "pocket", "hand", "watch", "eye", "teeth", "key", "arm", "cloth", "sea", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core", "core")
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
    "whole": look(F * 660 + UP * 850 + S * 60, -F * 60 + UP * 520, 108, UP),
    "eye": look(F * 330 + UP * 620 - S * 160, UP * 640 + S * 40, 106, UP),
    "up": look(F * 200 + UP * 560 + S * 60, -F * 330 + UP * 760, 112, UP),
    "east": look(S * 512 + UP * 284 + F * 10, S * 560 + F * 660 + UP * 60, 110, UP),
    "hands": look(-F * 60 + UP * 830 + S * 420, -F * 360 + UP * 460 - S * 60, 108, UP),
    "under": look(F * 420 - UP * 420 - S * 160, -F * 300 - UP * 760, 110, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Beads", "cytoplasm": ("Seafront", "clumps"), "sky": "Smoke"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []

"""The inside of an egg with a sitting room in it, on the last day.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "egginside"
SEED = 5183
NAME = "He Says There Is an Outside"
DESCRIPTION = "The walls are cream and there is a nice yellow sofa. He says there is an outside, says the lamp, and somebody taps."
ORIGIN = {
    "maker": "a hen, and she has gone to see about something",
    "today": "one egg, and a rug",
    "needs": "about ten more minutes",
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

    def egg(d, k=0.0):                                            # it's fatter at the bottom. so is everybody
        y = d @ UP
        return d * ((905 + 105 * y * y + 30 * y - 60 * y ** 3) * (1.0) + k)
    ck = W.unit(F * 0.72 + UP * 0.52 + S * 0.20)                  # that's where he's getting in
    cf = turned(ck, UP)
    cs = np.cross(ck, cf)
    nb = 24
    for i in range(nb):
        la = -1.47 + 2.94 * (i + 0.5) / nb
        n = max(4, round(math.tau * 960 * math.cos(la) / 122))
        for j in range(n):
            v = math.tau * (j + 0.5 * (i % 2)) / n
            d = UP * math.sin(la) + (F * math.cos(v) + S * math.sin(v)) * math.cos(la)
            g = d @ ck
            a = math.atan2(d @ cs, d @ cf)
            if g > 0 and math.acos(min(1, g)) < 0.20 + 0.06 * math.sin(5 * a) + 0.03 * math.sin(9 * a):
                continue
            t = W.unit(np.cross(UP, d))
            m1 = W.unit(egg(W.unit(d + np.cross(d, t) * 0.03)) - egg(W.unit(d - np.cross(d, t) * 0.03)))
            spot = (7 * i + 5 * j) % 17 == 0
            w.part = "eggshell"
            w.plate(egg(d), np.cross(t, m1), t, (116, 24, math.tau * 960 * math.cos(la) / n * 0.95), A if spot else ((W.BLUE, (A, C, B, C, A, B)[i // 4])[(i + j) % 2]))
    for q in range(9):                                            # and that's how far it's gone since breakfast
        a = math.tau * q / 9 + 0.2
        p0 = 0.24
        for g in range(4 + q % 3):
            a += 0.34 * (1 if g % 2 else -1)
            p1 = p0 + 0.10
            d0, d1 = (ck * math.cos(p) + (cf * math.cos(a) + cs * math.sin(a)) * math.sin(p) for p in (p0, p1))
            w.part = "crack"
            w.plate(egg(W.unit(d0 + d1), -34), W.unit(d0 + d1), W.unit(d1 - d0), (24 - 3 * g, 12, 106), C)
            p0 = p1
    for q in range(8):                                            # he's let the light in. it's all over the rug
        a = math.tau * q / 8
        for g in range(5):
            p = ck * (850 - 74 * g) + (cf * math.cos(a) + cs * math.sin(a)) * (120 + 13 * g)
            w.part = "ray"
            w.plate(p, W.unit(cf * math.cos(a) + cs * math.sin(a)), ck, (15, 8, 56), C if g % 2 else W.BLUE)
    for e in (-1, 1):                                             # that's a beak. it isn't theirs
        for g in range(5):
            r = 62 - 12 * g
            w.part = "beak"
            w.plate(ck * (1010 - 46 * g) + cf * e * (12 + 0.5 * r), W.unit(cf * e - ck * 0.35), ck, (2 * r + 12, 15, 48), C)
    c = UP * (rise(UP) + 2)                                       # it's a good rug. it was a wedding present
    for k in range(3):
        for j in range(8 + 8 * k):
            a = math.tau * (j + 0.5 * k) / (8 + 8 * k)
            d = W.unit(UP + (F * math.cos(a) + S * math.sin(a)) * (0.12 + 0.15 * k))
            w.part = "rug"
            w.plate(d * (rise(d) + 10), d, np.cross(d, turned(d, UP)), (66, 12, math.tau * (62 + 74 * k) / (8 + 8 * k) * 0.92), (A, B, A)[k] if j % 2 else W.BLUE)
    def sofa(d, f, K, hue, h2):
        c1 = d * (rise(d) + 16)
        s1 = np.cross(d, f)
        for i in range(-2, 3):
            for g in range(2):
                w.part = "sofa"
                w.plate(c1 + s1 * 56 * K * i + d * 46 * K + f * (44 * g - 14) * K, d, f, (52 * K, 38 * K, 41 * K), hue if i % 2 else h2)
                w.plate(c1 + s1 * 56 * K * i + d * (92 + 46 * g) * K - f * 46 * K, W.unit(f + d * 0.2), d, (52 * K, 24 * K, 43 * K), hue)
        for e in (-1, 1):
            for g in range(3):
                w.part = "sofa"
                w.plate(c1 + s1 * 158 * K * e + d * (28 + 36 * g) * K + f * 6 * K, s1, f, (33 * K, 32 * K, 98 * K), h2 if g == 2 else hue)
        return c1, s1
    d = W.unit(UP - F * 0.38)
    c1, s1 = sofa(d, turned(d, F), 1.25, C, W.BLUE)               # they said it was yellow in the shop. it's more yellow than that
    for i, (x, h1, h2) in enumerate(((-84, B, A), (0, A, C), (84, B, W.BLUE))):
        person(w, c1 + s1 * x + d * 62 + turned(d, F) * 18, d, turned(d, F), h1, h2, (1.2, 1.5), 1.05)
    dl = W.unit(UP - F * 0.16 - S * 0.58)                         # and that's the lamp. it's been reading
    cl = dl * (rise(dl) + 2)
    hoop(w, cl + dl * 9, dl, turned(dl, F), 44, 8, 36, 16, (B,))
    rod(cl + dl * 14, cl + dl * 268, 9, (W.BLUE, B), "lamp", 50)
    for k in range(3):
        hoop(w, cl + dl * (262 + 38 * k), dl, turned(dl, F), 98 - 22 * k, 11, 52 - 11 * k, 38, (B, B, C) if k % 2 else (B,), tilt=0.5)
    look_out(w, cl + dl * 296, dl, turned(dl, F), 90, 0.9, C, 0.3, (0.3, 0.4))
    for m in range(5):                                            # that's the family. that's all of them as eggs
        a = 1.9 + 0.36 * m
        d = W.unit(UP * 0.36 + F * math.cos(a) * -1 + S * math.sin(a))
        q = egg(d, -46)
        f1 = turned(d, UP)
        s1 = np.cross(d, f1)
        for e in range(4):
            x, y = ((1, 0), (0, 1), (-1, 0), (0, -1))[e]
            w.part = "frame"
            w.plate(q + s1 * 66 * x + f1 * 82 * y, d, f1 if x else s1, (17, 20, 178 if x else 112), B)
        for k in range(3):
            w.part = "frame"
            w.plate(q + f1 * (32 * (k - 1) - 4), d, s1, (30, 10, (62, 74, 50)[k]), W.BLUE if k != 1 else (C, A)[m % 2])
    gold = math.pi * (3 - math.sqrt(5))
    for m in range(40):                                           # and it's quite a decent size, further down
        z = 0.72 - 1.45 * m / 39
        a = gold * m
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ W.unit(UP - F * 0.38) > 0.86:
            continue
        f1 = turned(d, UP + F * 0.4)
        c1 = d * (rise(d) + 2)
        if m % 4 == 1:                                            # that's a hot water bottle. that's how they keep it up
            for h in range(3):
                hoop(w, c1 + d * (28 + 50 * h), d, f1, (54, 60, 34)[h], 8, (44, 49, 28)[h], 46, (B, W.BLUE) if h == 1 else (B,))
        elif m % 4 == 2:
            person(w, c1, d, f1, (A, C)[m % 8 // 4], (C, B)[m % 8 // 4], (2.6, 1.5), 1.2)
        elif m % 4 == 3 and m % 8 == 3:
            sofa(d, f1, 0.72, (A, B)[m % 16 // 8], W.BLUE)
        else:
            hs(w, c1, d, f1, (W.BLUE, B, A)[m % 3], (C, A, B)[m % 3], 1, 1.05 + 0.1 * (m % 3))
    y1 = -UP                                                      # and that's the yolk. it's what's left. it's for later
    for k in range(6):
        la = -0.2 + 0.30 * k
        r = 190 * math.cos(la)
        n = max(5, round(math.tau * r / 74))
        hoop(w, -UP * (770 - 0) + UP * 150 * math.sin(la), UP, F, r, n, math.tau * r / n * 0.93, 54, (C, C, C, W.BLUE), tilt=la)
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
    land.first(w, "face", "eye", "lamp", "beak", "ray", "crack", "rug", "sofa", "frame", "window", "door", "house", "out", "roof", "eggshell", "tree", "land", "core", "core")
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
    "whole": look(-F * 650 + UP * 420 - S * 200, F * 360 + UP * 330, 112, UP),
    "sofa": look(F * 330 + UP * 700 - S * 160, -F * 260 + UP * 540, 104, UP),
    "beak": look(-F * 60 + UP * 660 + S * 330, F * 700 + UP * 500 + S * 190, 106, UP),
    "side": look(S * 740 + UP * 110 + F * 60, S * 440 - F * 600 + UP * 160, 108, UP),
    "under": look(F * 520 - UP * 480 + S * 240, -F * 140 - UP * 760 - S * 60, 110, UP),
    "lamp": look(-S * 520 + UP * 640 + F * 260, -S * 160 + UP * 560 - F * 330, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Crazing", "cytoplasm": ("Feather", "clumps"), "sky": "Dawn"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []

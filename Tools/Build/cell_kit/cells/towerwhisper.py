"""Three towers passing on a message, and it changes on the way
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "towerwhisper"
SEED = 4921
NAME = "It Said Something About Soup"
DESCRIPTION = "The one at the gate has seen an army. It has told the next one, and that one has told the next. It said something about soup, says the last one, and it has rung the bell for soup."
ORIGIN = {
    "maker": "a tower, at the gate",
    "today": "two more, that are a bit deaf",
    "needs": "an army, coming over the hill",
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


def tower(w, t, y, lean, look_, hue, tall, r0, ear):
    """one that leans over: lean is how far, look_ which way along F it talks"""
    p, d, f, s = at_(t, y, 20)
    v = W.unit(d + f * lean)
    n = round(tall / 37)
    c = p
    g = f * look_
    for h in range(n):
        q = h / n
        v = W.unit(d + f * lean * q * 1.5)
        r = r0 - 12 * q
        w.part = "tower"
        hoop(w, c + v * 18, v, f, r, max(6, round(math.tau * r / 36)), 38, 15, (hue, hue, hue, W.BLUE) if h % 3 else (hue, W.BLUE), tilt=0, off=h % 2)
        c = c + v * 37
    w.part = "top"
    hoop(w, c + v * 10, v, f, r0 + 14, max(8, round(math.tau * (r0 + 14) / 36)), 34, 17, (hue,), tilt=-0.25)
    for i in range(9):                                            # battlements
        a = math.tau * i / 9
        x = np.cross(v, f)
        o = W.unit(turned(v, f)) * math.cos(a) + x * math.sin(a)
        w.part = "top"
        w.plate(c + v * 48 + o * (r0 + 20), o, v, (33, 17, 36), W.BLUE if i % 3 else C)
    fc = c - v * 74
    gg = turned(v, g + s * 0.25)
    x = np.cross(v, gg)
    for e in (-1, 1):
        w.part = "face"
        w.plate(fc + gg * (r0 + 2) + x * 26 * e, gg, v, (23, 12, 34), C if hue != C else B)
        w.plate(fc + gg * (r0 + 12) + x * 24 * e, gg, v, (10, 10, 15), W.BLUE)
    w.part = "face"
    if ear:
        w.plate(fc + gg * (r0 + 4) - v * 48, gg, x, (13, 12, 26), C if hue != C else B)
    else:
        hoop(w, fc + gg * (r0 + 4) - v * 50, gg, v, 15, 6, 15, 10, (C if hue != C else B,), tilt=0)
    return c, v, gg, x, fc


def bowl(w, c, u, f, r, hue, part="soup"):
    for h in range(3):
        q = r * (0.55, 0.85, 1.0)[h]
        w.part = part
        hoop(w, c + u * r * (0.12 + 0.24 * h), u, f, q, max(6, round(math.tau * q / max(14, r * 0.42))), r * 0.30, 6 + r * 0.05, (hue, W.BLUE) if h == 2 else (hue,), tilt=(-0.9, -0.4, -0.1)[h], off=h % 2)
    for q in (0.66, 0.24):
        w.part = "broth"
        hoop(w, c + u * r * 0.56, u, f, r * q, max(4, round(math.tau * q * r / max(14, r * 0.42))), r * 0.40, 6, (C,), tilt=1.56)


def soldier(w, d, f, k, hue):
    c = d * (R + 24)
    s = np.cross(d, f)
    w.part = "army"
    for e in (-1, 1):
        w.plate(c + d * 14 * k + s * 7 * k * e + f * 5 * k * e, s, d, (9 * k, 8 * k, 27 * k), W.BLUE)
    w.plate(c + d * 40 * k, f, d, (26 * k, 16 * k, 28 * k), hue)
    w.plate(c + d * 63 * k, f, d, (15 * k, 15 * k, 15 * k), W.BLUE)
    w.plate(c + d * 76 * k, d, f, (21 * k, 10 * k, 21 * k), C)
    w.plate(c + d * 46 * k + s * 21 * k + f * 6 * k, s, d, (4 * k, 4 * k, 94 * k), C)
    w.plate(c + d * 40 * k + f * 14 * k - s * 8 * k, f, d, (21 * k, 5 * k, 27 * k), C if hue != C else B)


def rest(w):
    T = (-0.66, 0.0, 0.66)
    a = tower(w, T[0], 0, 0.34, 1, B, 400, 74, 0)                 # the one at the gate has seen it
    b1 = tower(w, T[1], 0, 0.30, 1, A, 430, 70, 0)                # it has told the next one
    c1 = tower(w, T[2], 0, -0.16, -1, C, 400, 76, 1)              # and the last one has rung the bell
    for q, hue, e in ((a, B, 1), (b1, A, 1)):                     # with its hand up, so nobody hears
        c, v, gg, x, fc = q
        tube(w, [fc - v * 120 + x * 70, fc - v * 96 + x * 118 + gg * 50, fc - v * 40 + x * 70 + gg * 104], 15, (hue, W.BLUE), "arm", 24)
        for m in range(3):
            w.part = "arm"
            w.plate(fc - v * (54 - 26 * m) + x * 56 + gg * 116, W.unit(x + gg * 0.2), gg, (22, 10, 44), hue)
    for k, (q, n) in enumerate(((a, 3), (b1, 3))):                # what it said
        c, v, gg, x, fc = q
        for m in range(n):
            p0 = fc - v * 46 + gg * (128 + 40 * m) - x * (30 + 20 * m) + v * 30 * m
            for z in range(3 + m):
                w.part = "said"
                w.plate(p0 + v * 22 * (z - 1 - m / 2), gg, x, (8, 7, 26 + 14 * ((z + m + k) % 3)), (C, W.BLUE)[(z + m) % 2])
    c, v, gg, x, fc = c1
    for e in (-1, 1):                                             # the bell is for soup
        w.part = "bell"
        w.plate(c + v * 92 + x * 52 * e, x, v, (17, 17, 110), W.BLUE)
    w.plate(c + v * 150, v, x, (17, 17, 124), W.BLUE)
    for h, r in enumerate((17, 26, 31, 42)):
        w.part = "bell"
        hoop(w, c + W.unit(v + x * 0.35) * (128 - 21 * h) - x * 20, W.unit(v + x * 0.35), gg, r, max(5, round(math.tau * r / 24)), 23, 9, (B, B, W.BLUE), tilt=(1.0, 0.2, 0.05, -0.4)[h], off=h % 2)
    hd = [fc - v * 110 + x * 76, fc - v * 60 + x * 128, fc + v * 20 + x * 112]
    tube(w, hd, 15, (C, W.BLUE), "arm", 24)
    for i in range(34):                                           # the wall, between them and out both sides
        t = -1.18 + 0.0725 * i
        if min(abs(t - q) for q in T) < 0.155:
            continue
        for h in range(4):
            p, d, f, s = at_(t, 0, 22 + 40 * h)
            for e in (-1, 1):
                w.part = "wall"
                w.plate(p + s * 30 * e, s, f, (39, 15, 35), (B if h % 2 else W.BLUE) if (i + h) % 4 else C)
        p, d, f, s = at_(t, 0, 178)
        w.part = "wall"
        w.plate(p, d, f, (74, 11, 35), W.BLUE if i % 2 else B)
        if i % 2:
            for e in (-1, 1):
                w.plate(p + s * 34 * e + d * 20, s, f, (28, 10, 30), B)
    for i in range(18):                                           # the army, which is real
        for j in range(5):
            t = -1.36 - 0.082 * i
            y = 58 * (j - 2) + 10 * (-1) ** i
            p, d, f, s = at_(t, y, 0)
            soldier(w, d, f, 1.0, (B, B, W.BLUE, B, B)[j])
        if i % 4 == 0:
            p, d, f, s = at_(-1.32 - 0.082 * i, 172, 0)
            for m in range(5):
                w.part = "army"
                w.plate(d * (R + 40 + 34 * m), s, d, (8, 8, 33), W.BLUE)
            for m in range(3):
                w.plate(d * (R + 178) - f * (24 + 30 * m) + d * 5 * math.sin(2 * m), W.unit(s + f * 0.3 * (-1) ** m), f, (44 - 9 * m, 6, 29), C if m % 2 else B)
    dk = at_(1.42, 0, 0)                                          # and the soup, which is as well
    bowl(w, dk[1] * (R + 62), dk[1], dk[2], 132, A, "pot")
    for i in range(9):
        aa = 2.4 * i
        w.part = "fire"
        o = dk[2] * math.cos(aa) + dk[3] * math.sin(aa)
        w.plate(dk[1] * (R + 40) + o * (40 + 6 * i), W.unit(o), W.unit(dk[1] + o * 0.3), (24, 12, 46), C if i % 2 else B)
    for i in range(9):
        aa = 1.9 * i
        w.part = "steam"
        o = dk[2] * math.cos(aa) + dk[3] * math.sin(aa)
        w.plate(dk[1] * (R + 170 + 32 * i) + o * (24 + 7 * i), o, np.cross(dk[1], o), (26, 10, 42), W.BLUE)
    for m in range(9):                                            # somebody is stirring it
        vv = W.unit(dk[1] + dk[3] * 0.55)
        w.part = "spoon"
        w.plate(dk[1] * (R + 130) + dk[3] * 20 + vv * 36 * m, dk[2], vv, (13, 13, 35), W.BLUE if m % 3 else B)
    for i in range(26):                                           # everybody has come out with a bowl
        aa = 2.399 * i
        r = 0.42 + 0.028 * i ** 0.9
        d = W.unit(dk[1] * math.cos(r) + (dk[2] * math.cos(aa) + dk[3] * math.sin(aa)) * math.sin(r))
        if d @ UP > 0.72:
            continue
        f = turned(d, dk[1])
        w.part = "folk"
        person(w, d * (R + 22), d, f, (A, B, W.BLUE)[i % 3], (C, W.BLUE, B)[i % 3], (1.5, 1.5) if i % 2 else (1.5, 2.6), 1.3)
        bowl(w, d * (R + 22) + d * 62 + f * 40, d, f, 21, (B, A)[i % 2])

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        y = abs(float(d1 @ S)) * R
        return y < 132 and -1.4 < t < 1.2 or y < 226 and t < -1.2 or d1 @ dk[1] > 0.62

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k % 4 % 3], C, 1 + k % 3 // 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if (h // 3) % 2 else (B if d1 @ F < -0.2 else C)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "letter", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="crown")
    land.first(w, "face", "said", "bell", "arm", "top", "tower", "steam", "spoon", "broth", "soup", "pot", "fire", "folk", "army", "wall", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(60, -860, 330), P(0, 0, 200), 110, UP),
    "whisper": look(P(-120, -420, 470), P(-60, 0, 370), 108, UP),
    "heard": look(P(-150, 170, 560), P(430, 0, 300), 104, UP),
    "army": look(at_(-1.1, 120, 330)[0], at_(-1.9, 0, 50)[0], 110, at_(-1.1)[1]),
    "soup": look(at_(0.95, 250, 330)[0], at_(1.42, 0, 90)[0], 108, at_(1.0)[1]),
    "along": look(at_(-1.15, 90, 330)[0], at_(-0.2, 0, 300)[0], 108, at_(-0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Shehasletitgrow", "cytoplasm": ("Dig", "streams"), "sky": "Shafts"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Mass", 4), ("Micromys", "Time", 4), ("Raphus", "Charge", 4), ("Ant", "Mass", 2), ("Helix", "Space", 4))]
HIVES = []

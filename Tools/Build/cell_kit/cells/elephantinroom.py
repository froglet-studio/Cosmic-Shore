"""The elephant in the room, and everybody talking about the curtains
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "elephantinroom"
SEED = 5363
NAME = "They Are Lovely Curtains"
DESCRIPTION = "There is an elephant in the room. Nobody has said anything. It has got its bottom against the piano. They have all moved up a bit on the sofa and somebody is handing a plate of sandwiches round it, and she says, are those new curtains."
ORIGIN = {
    "maker": "nobody's saying",
    "today": "one elephant, one room, and a very long talk about curtains",
    "needs": "somebody to say it, but not him",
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
    HX, HY, HZ = 780, 590, 560
    def flat(c, n1, a1, a2, L1, L2, t1, t2, part, hue):           # it's a nice room. it's a good size. it was a good size
        m1, m2 = max(1, round(2 * L1 / t1)), max(1, round(2 * L2 / t2))
        for i in range(m1):
            for j in range(m2):
                p = c + a1 * (2 * L1 * (i + 0.5) / m1 - L1) + a2 * (2 * L2 * (j + 0.5) / m2 - L2)
                k = hue(i, j)
                if k is None:
                    continue
                w.part = part
                w.plate(p, n1, a1, (2 * L2 / m2 * 0.95, 15, 2 * L1 / m1 * 0.95), k)
    paper = lambda i, j: (B if i % 3 else W.BLUE) if j > 1 else (C if j == 1 else W.BLUE)
    flat(-UP * HY, UP, F, S, HX, HZ, 74, 74, "floor", lambda i, j: C if (i + j) % 2 else W.BLUE)
    flat(UP * HY, UP, F, S, HX, HZ, 74, 74, "floor", lambda i, j: None if 2 <= i <= 18 and 2 <= j <= 12 and i % 5 and j % 5 != 2 else (W.BLUE if (i + j) % 2 else C))
    flat(S * HZ, S, F, UP, HX, HY, 58, 84, "wall", paper)
    flat(-S * HZ, S, F, UP, HX, HY, 58, 84, "wall", lambda i, j: None if 8 <= i <= 18 and 5 <= j <= 11 else paper(i, j))
    flat(F * HX, F, S, UP, HZ, HY, 58, 84, "wall", lambda i, j: None if 7 <= i <= 11 and j <= 6 else paper(i, j))
    flat(-F * HX, F, S, UP, HZ, HY, 58, 84, "wall", paper)
    for q in range(30):                                           # they ARE lovely curtains. where did you get them. are they lined
        x = -370 + 740 * q / 29
        if 0.36 < q / 29 < 0.64:
            continue
        for h in range(9):
            w.part = "curtain"
            w.plate(F * x - S * (HZ - 34 - 13 * (q % 2)) + UP * (HY - 70 - 82 * h), W.unit(S + F * (0.7 if q % 2 else -0.7)), UP, (32, 12, 79), C if (q // 2) % 2 or h == 6 else W.BLUE)
    rod(-F * 440 - S * (HZ - 40) + UP * (HY - 26), F * 440 - S * (HZ - 40) + UP * (HY - 26), 19, (C,), "curtain", 60)
    HD = F * 520 + UP * 178                                       # (that's its face. don't look at it. LOOK at the curtains)
    for q in range(9):
        z = (q - 4) / 4.5
        r1 = 158 * math.sqrt(1 - z * z)
        w.part = "elephant"
        hoop(w, HD + F * 33 * (q - 4), F, UP, r1, max(7, round(r1 / 6.8)), 32, 17, (A, A, A, W.BLUE))
    p, d = HD + F * 118 - UP * 40, W.unit(F * 0.8 - UP * 0.6)
    for q in range(17):
        r1 = 54 - 2.0 * q
        w.part = "elephant"
        hoop(w, p, d, S, r1, max(6, round(r1 / 4.6)), 31, 14, (A,) if q % 3 else (A, W.BLUE))
        p = p + d * 33
        g = 0.40 if q < 3 else (0.02 if q < 9 else -0.36)
        d = W.unit(d * math.cos(g) + W.unit(np.cross(d, S)) * math.sin(g) * (1 if W.unit(np.cross(d, S)) @ (-UP) > 0 or q > 8 else -1))
        if abs(p @ F) > HX - 60:
            d = W.unit(d - F * 0.8)
    for e in (-1, 1):
        ec = HD - F * 70 + S * 196 * e + UP * 24
        n1 = W.unit(F * 0.9 + S * 0.32 * e)
        for q in range(4):
            w.part = "ear"
            hoop(w, ec + F * 8 * q, n1, UP, 166 - 42 * q, max(6, round((166 - 42 * q) / 6.4)), 16, 38, (B, B, A) if q == 0 else (A,), tilt=0.0, flat=1.0)
        w.part = "eye"
        w.plate(HD + F * 104 + S * 104 * e + UP * 52, W.unit(F * 0.7 + S * 0.7 * e), UP, (30, 14, 38), W.BLUE)
        w.plate(HD + F * 112 + S * 112 * e + UP * 48, W.unit(F * 0.7 + S * 0.7 * e), UP, (14, 14, 18), C)
        limb(HD + F * 96 + S * 64 * e - UP * 92, HD + F * 226 + S * 82 * e - UP * 96, 23, 12, 5, (W.BLUE,), "elephant")
        for x in (-1, 1):
            for h in range(5):
                r1 = 92
                w.part = "leg"
                hoop(w, F * (232 * x) + S * 182 * e - UP * (396 + 38 * h), UP, F, r1, 15, 36, 17, (A, A, W.BLUE) if h == 4 else (A,))
    limb(-F * 462 + UP * 150, -F * 560 - UP * 150, 15, 10, 8, (A,), "elephant")
    clear_of = lambda p, r: all(np.linalg.norm(p - np.asarray(q["pos"])) > r for q in SHOTS.values())
    for e in (-1, 1):                                             # they've all moved up a bit. it's fine. it's FINE. I've got half a cheek on
        for q in range(-3, 4):
            c = F * 124 * q + S * (HZ - 92) * e - UP * (HY - 14)
            f = -S * e
            w.part = "sofa"
            w.plate(c + UP * 42, UP, F, (92, 40, 118), B if q % 2 else C)
            w.plate(c + UP * 104 - f * 54, S, F, (96, 26, 118), C if q % 2 else B)
            if q == 0 and e == 1:
                continue
            w.part = "folk"
            k = 1.25
            hu = (C, W.BLUE, B)[(q + 3 * e) % 3]
            b = c + UP * 62 + f * 8
            w.plate(b + UP * 32 * k, f, UP, (31 * k, 18 * k, 48 * k), hu)
            w.plate(b + UP * 70 * k, f, UP, (20 * k, 20 * k, 20 * k), W.BLUE)
            w.plate(b + UP * 85 * k, UP, f, (30 * k, 9 * k, 28 * k), (B, C)[q % 2])
            w.plate(b + UP * 8 * k + f * 30 * k, UP, f, (27 * k, 13 * k, 40 * k), hu)
            w.plate(b - UP * 22 * k + f * 48 * k, f, UP, (27 * k, 12 * k, 46 * k), W.BLUE)
            w.plate(b + UP * 40 * k + f * 30 * k + F * 20 * k, W.unit(UP + f * 0.2), f, (10 * k, 10 * k, 42 * k), hu)
    PN = -F * 640 - UP * (HY - 8)                                 # and that's its bottom against the piano. nobody's said. it's in E flat
    for h in range(4):
        for j in range(-3, 4):
            w.part = "piano"
            w.plate(PN + UP * (36 + 66 * h) + S * 56 * j, F, UP, (53, 74, 62), W.BLUE if h == 3 else C)
    for j in range(-12, 13):
        w.part = "piano"
        w.plate(PN + F * 62 + UP * 138 + S * 15.5 * j, UP, F, (13, 13, 54), W.BLUE if j % 2 else A)
    TY = F * 560 + S * 280 - UP * (HY - 10)                       # sandwich? they're only ham. just pop your arm round. that's it, round the leg
    person(w, TY, UP, W.unit(-F * 0.5 + S * 0.1), B, C, (1.5, 1.5), 2.2)
    for i in range(-1, 2):
        for j in range(-1, 2):
            w.part = "tray"
            w.plate(TY + UP * 150 + W.unit(-F + S * 0.2) * (84 + 24 * i) + S * 26 * j, UP, F, (23, 8, 22), W.BLUE)
            w.plate(TY + UP * 164 + W.unit(-F + S * 0.2) * (84 + 24 * i) + S * 26 * j, UP, F, (17, 18, 17), (C, A)[(i + j) % 2])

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
    ground(w, rise, 48, lambda d1, i, h: ("land", (A, A, W.BLUE, W.BLUE)[(i + int(3 * math.sin(h * 0.5))) // 2 % 4], (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "eye", "tray", "folk", "elephant", "ear", "leg", "piano", "sofa", "curtain", "floor", "prop", "window", "out", "house", "roof", "door", "wall", "tree", "land", "core", "core")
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
    "whole": look(F * 660 + UP * 420 + S * 430, F * 60 - UP * 20 - S * 60, 104, UP),
    "face": look(F * 640 - UP * 130 - S * 420, F * 470 + UP * 130 + S * 40, 100, UP),
    "up": look(-F * 640 + UP * 470 + S * 440, F * 100 + UP * 60 - S * 440, 104, UP),
    "sofa": look(F * 420 - UP * 380 + S * 330, -F * 420 - UP * 480 + S * 470, 104, UP),
    "curtains": look(F * 20 + UP * 520 + S * 460, F * 0 + UP * 180 - S * 560, 100, UP),
    "under": look(-F * 420 - UP * 440 - S * 330, F * 380 - UP * 500 + S * 120, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Knitting", "cytoplasm": ("Pockets", "even"), "sky": "Window"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []

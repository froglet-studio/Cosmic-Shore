"""A tide that has gone out and will not come back in until somebody says sorry.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "tidesulk"
SEED = 5601
NAME = "It Knows What You Said"
DESCRIPTION = "It's gone right out. It's sat with its back to everybody, past the pier. They've sent the mayor out with a bunch of flowers, and all the boats are lying on their sides."
ORIGIN = {
    "maker": "the tide, you know what you said",
    "today": "a back, a pier and a lot of wet sand",
    "needs": "somebody to say sorry first",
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
    AX = W.unit(UP * 0.98 + S * 0.03)                             # it's sat with its BACK to everybody
    f = W.unit(F - AX * (F @ AX))
    s = np.cross(AX, f)
    b = AX * (rise(AX) - 10) + f * 150
    def prof(y):
        return 300 * math.sqrt(max(0.03, 1 - ((y - 0.22) / 0.80) ** 2)) * (1 - 0.30 * y)
    for i in range(15):                                           # that's the TIDE. it's gone right out
        y = (i + 0.5) / 15
        R0 = prof(y)
        n = max(6, int(math.tau * R0 / 58))
        for q in range(n):
            a = math.tau * (q + 0.5 * (i % 2)) / n
            o1 = f * math.cos(a) * 0.72 + s * math.sin(a)
            wv = 1 + 0.05 * math.sin(7 * a + 9 * y)
            p = b + AX * 420 * y + o1 * R0 * wv
            if not clear_of(p, 78) or np.linalg.norm(p) < rise(W.unit(p)) + 8 or np.linalg.norm(p) > 1130:
                continue
            w.part = "tide"
            w.plate(p, W.unit(f * math.cos(a) + s * math.sin(a) * 0.72 + AX * 0.9 * (y - 0.25)), W.unit(-f * math.sin(a) * 0.72 + s * math.cos(a)), (420 / 15 * 1.25, 20, math.tau * R0 * 0.87 / n - 1), W.BLUE if (i + int(2 * math.sin(3 * a))) % 5 == 0 else A)
    c = b + AX * 458                                              # it's got its nose in the AIR
    for i in range(6):
        th = math.pi * (i + 0.5) / 6
        n = max(5, int(math.tau * 112 * math.sin(th) / 48))
        for q in range(n):
            a = math.tau * (q + 0.5 * (i % 2)) / n
            h1 = f * math.cos(a) + s * math.sin(a)
            o1 = AX * math.cos(th) + h1 * math.sin(th)
            w.part = "tide"
            if np.linalg.norm(c + o1 * 112) < 1130:
                w.plate(c + o1 * 112, o1, np.cross(AX, h1), (math.pi * 112 / 6, 16, math.tau * 112 * math.sin(th) / n - 1), W.BLUE if i == 0 else A)
    for k in range(4):                                            # its HAIR's all foam. it's done it up
        w.part = "foam"
        a = 0.9 * k
        hoop(w, c + AX * (112 + 27 * k) - f * (10 + 12 * k), W.unit(AX - f * 0.3), s, 84 - 17 * k, 9 - k, 24, 18, (W.BLUE,))
    w.part = "foam"
    for q in range(3):
        w.plate(c + f * (126 + 15 * q) + AX * (16 + 13 * q), s, W.unit(f + AX * 0.5), (34 - 7 * q, 34, 24), A)
    for e in (-1, 1):                                             # and its arms are FOLDED
        P0 = b + AX * 320 + s * 226 * e
        P1 = b + AX * 205 + s * 306 * e + f * 30
        P2 = b + AX * 190 + f * 250 + s * 40 * e
        for (u1, v1) in ((P0, P1), (P1, P2)):
            L = np.linalg.norm(v1 - u1)
            d1 = W.unit(v1 - u1)
            n = max(1, int(L / 56))
            for h in range(n):
                w.part = "arm"
                p = u1 + d1 * L * (h + 0.5) / n
                if clear_of(p, 74):
                    hoop(w, p, d1, turned(d1, AX), 50, 7, L / n - 1, 20, (A,))
    PR = lambda t: W.unit(AX * math.cos(t) - f * math.sin(t))     # that's the PIER. it doesn't reach
    for k in range(17):
        t = 0.30 + 0.105 * k
        d = PR(t)
        g = W.unit(PR(t + 0.05) - PR(t - 0.05))
        r = np.cross(d, g)
        p = d * 640
        for j in range(-1, 2):
            if clear_of(p + s * 56 * j, 78):
                w.part = "pier"
                w.plate(p + s * 56 * j, d, s, (640 * 0.105 - 1, 18, 55), C if (k + j) % 2 else W.BLUE)
        if k % 2 == 0:
            for e in (-1, 1):
                w.part = "leg"
                if clear_of(d * 570 + s * 74 * e, 78):
                    w.plate(d * 566 + s * 74 * e, s, d, (18, 18, 124), C)
                w.part = "rail"
                w.plate(p + s * 80 * e + d * 32, s, d, (9, 9, 46), W.BLUE)
                if k % 4 == 0:
                    hoop(w, p + s * 80 * e + d * 66, d, s, 14, 6, 21, 9, (B,))
    d = PR(0.44)                                                  # they've sent the MAYOR out. he's got flowers
    g = W.unit(AX - d * (AX @ d))
    p = d * 652
    person(w, p, d, g, B, C, (1.5, 1.3), 1.35)
    for q in range(7):
        a = math.tau * q / 7
        w.part = "flower"
        o1 = s * math.cos(a) + d * math.sin(a)
        w.plate(p + g * 78 + d * 104 + o1 * (24 if q else 0), g, s, (21, 13, 21), (C, B, W.BLUE)[q % 3])
        w.plate(p + g * 60 + d * 72 + o1 * 8, s, W.unit(d + g * 0.5), (5, 5, 44), A) if q < 3 else None
    for k in range(9):                                            # and the BAND's come
        t = 0.66 + 0.105 * (k // 2)
        d = PR(t)
        person(w, d * 652 + s * 40 * (-1) ** k, d, W.unit(AX - d * (AX @ d)), (C, B)[k % 2], W.BLUE, (1.3, 1.5), 0.95)
    d = PR(1.92)
    for q in range(10):                                           # the end of the pier's got a DOME on
        pass
    w.part = "dome"
    g = W.unit(AX - d * (AX @ d))
    for h in range(4):
        hoop(w, d * (664 + 34 * h), d, g, 118 * math.cos(0.36 * h), 13 - 2 * h, 38, 16, (B if h % 2 else C,), tilt=0.30 * h)
    hoop(w, d * 806, d, g, 16, 6, 34, 11, (W.BLUE,))
    for m in range(150):                                          # all the boats are lying on their SIDES
        z = 0.80 - 1.74 * (m + 0.5) / 150
        a = gold * m
        d = AX * z + (f * math.cos(a) + s * math.sin(a)) * math.sqrt(1 - z * z)
        if not clear_of(d * 550, 112) or abs(d @ s) < 0.24 and d @ f < 0.25 or d @ W.unit(AX + f * 0.3) > 0.80:
            continue
        t1 = turned(d, AX)
        r1 = np.cross(d, t1)
        p = d * (rise(d) + 32)
        if m % 3 == 0:
            hue = (C, B)[m // 3 % 2]
            tl = W.unit(d * 0.42 + r1)
            t2 = np.cross(tl, t1)
            for i in range(-2, 3):
                hf = 34 * (1 - (abs(i) / 3.0) ** 2)
                for e in (-1, 1):
                    w.part = "boat"
                    w.plate(p + t1 * 42 * i + t2 * hf * e, W.unit(t2 * e - tl * 0.5), t1, (42, 13, 41), hue)
            w.plate(p + tl * 92 + d * 12, t2, tl, (10, 10, 150), W.BLUE)
            for h in range(3):
                w.part = "sail"
                w.plate(p + tl * (56 + 33 * h) + t1 * (30 - 7 * h) + d * 12, t2, t1, (31, 9, 60 - 17 * h), W.BLUE if h == 1 else hue)
        elif m % 3 == 1:
            person(w, d * (rise(d) + 14), d, W.unit(AX - d * (AX @ d)), (C, B)[m % 2], W.BLUE, (0.4, 0.4), 1.15)
        else:                                                     # there's just WET bits
            w.part = "wet"
            hoop(w, d * (rise(d) + 11), d, t1, 38, 8, 9, 30, (A,))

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
    land.first(w, "folk", "flower", "rail", "foam", "mayor", "arm", "tide", "pier", "leg", "dome", "sail", "boat", "wet", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core", "core")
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
    "whole": look(-F * 640 + UP * 860 + S * 300, UP * 680 + F * 40, 108, UP),
    "mayor": look(-F * 420 + UP * 690 - S * 130, F * 130 + UP * 800, 104, UP),
    "up": look(F * 800 + UP * 800 - S * 260, UP * 780, 110, UP),
    "east": look(S * 512 + UP * 284 + F * 10, S * 560 + F * 660 + UP * 60, 110, UP),
    "pier": look(-F * 860 + UP * 330 + S * 150, UP * 760, 110, UP),
    "under": look(F * 420 - UP * 420 - S * 160, -F * 300 - UP * 760, 110, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Webs", "cytoplasm": ("Tideline", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []

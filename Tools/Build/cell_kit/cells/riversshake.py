"""Two rivers shaking hands on a bridge and neither letting go first
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riversshake"
SEED = 4910
NAME = "It Has Been Very Nice to Meet You"
DESCRIPTION = "The two rivers have been introduced. They are shaking hands on the bridge, up and down, and there are fish going both ways. Neither of them wants to be the one to let go first."
ORIGIN = {
    "maker": "two rivers, that have heard so much about each other",
    "today": "a bridge, in the middle",
    "needs": "somebody to say well then",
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


def river(w, e, hue, eye):
    """one of them: it comes round the world, stands up, and puts its hand out"""
    f = -F * e                                                    # looking at the other one
    base = P(300 * e, 0, low(300, 0) + 24)
    v = W.unit(UP - F * 0.10 * e)
    n = 11
    for h in range(n):
        r = (128, 116, 104, 96, 92, 92, 96, 104, 108, 98, 70)[h]
        w.part = "body"
        hoop(w, base + v * (10 + 37 * h), v, f, r, max(6, round(math.tau * r / 40)), 39, 15, (hue, hue, hue, W.BLUE) if h % 3 else (hue, W.BLUE, hue), tilt=0.12 * (h - 6) if h > 6 else -0.12 * (3 - min(h, 3)), off=h % 2)
    hd = base + v * 472 + f * 16
    orb(w, hd, v, f, 78, ((hue,), (hue, hue, W.BLUE)), "body", 7, 34)
    s = S
    for g in (-1, 1):
        w.part = "face"
        w.plate(hd + W.unit(f + s * 0.38 * g + v * 0.14) * 94, f, v, (25, 11, 33), W.BLUE)
        w.plate(hd + W.unit(f + s * 0.35 * g + v * 0.10) * 104, f, v, (12, 10, 15), eye)
        w.plate(hd + W.unit(f + s * 0.4 * g + v * 0.52) * 94, f, W.unit(s * g + v * 0.35), (9, 12, 36), eye)
    for m in range(5):
        a = math.pi * (m + 0.5) / 5
        w.part = "face"
        w.plate(hd + f * 92 - v * (22 + 22 * math.sin(a)) + s * 42 * math.cos(a), f, W.unit(s * math.sin(a) - v * math.cos(a)), (10, 12, 26), eye)
    for m in range(9):                                            # its hair is a waterfall, down the back
        for j in range(3):
            q = hd + v * (70 - 44 * m) - f * (60 + 58 * math.sin(min(1.5, 0.35 * m)) + 5 * m) + s * 35 * (j - 1)
            w.part = "fall"
            w.plate(q, W.unit(-f + v * max(0.0, 0.7 - 0.25 * m)), W.unit(v + f * max(0.0, 0.7 - 0.25 * m)), (33, 11, 42), W.BLUE if (m + j) % 3 else hue)
    sh = base + v * 350
    hand = P(16 * e, 8 * e, 330)                                  # this is the hand
    tube(w, [sh + s * 88 * e + f * 10, sh + s * 96 * e + f * 96 - v * 44, hand - f * 26], 23, (hue, hue, W.BLUE), "arm", 31)
    for m in range(4):
        w.part = "finger"
        w.plate(hand + f * 22 + s * 25 * e + UP * (22 - 15 * m), s, f, (13, 13, 52), hue)
    w.part = "finger"
    w.plate(hand + UP * 38 - s * 4 * e, UP, W.unit(f + s * 0.3 * e), (17, 13, 40), hue)
    tube(w, [sh - s * 88 * e + f * 6, sh - s * 142 * e + f * 40 - v * 70, sh - s * 96 * e + f * 86 - v * 160], 21, (hue, W.BLUE), "arm", 29)
    for i in range(44):                                           # and all of the rest of it, that is still arriving
        t = e * (0.72 + 0.052 * i)
        y = 74 * math.sin(0.30 * i) * smooth(0, 8, i)
        y2 = 74 * math.sin(0.30 * (i + 1)) * smooth(0, 8, i + 1)
        p, d, f1, s1 = at_(t, y, 0)
        p2 = at_(e * (0.72 + 0.052 * (i + 1)), y2, 0)[0]
        g = turned(d, p2 - p)
        x = np.cross(d, g)
        for j in range(3):
            w.part = "stream"
            w.plate(d * (R + 27) + x * 36 * (j - 1), W.unit(d + x * 0.16 * (j - 1)), g, (35, 12, 27), hue if (i + j) % 4 else W.BLUE)


def fish(w, c, f, u, k, hue):
    s = np.cross(u, f)
    for i, (a, h) in enumerate(((16, 14), (26, 24), (20, 19), (9, 9))):
        w.part = "fish"
        w.plate(c + f * (24 - 16 * i) * k, u, f, (a * 0.7 * k, h * k, 16 * k), hue if i != 1 else W.BLUE)
    for e in (-1, 1):
        w.part = "fish"
        w.plate(c - f * 40 * k + u * 9 * k * e, s, W.unit(-f + u * 0.8 * e), (11 * k, 6 * k, 22 * k), hue)


def rest(w):
    river(w, 1, A, C)
    river(w, -1, B, C)
    for i in range(16):                                           # there are fish going both ways
        a = math.pi * (i % 8 + 0.5) / 8
        e = 1 if i < 8 else -1
        c = P(-150 * math.cos(a) * e, 62 * e, 330 + 118 * math.sin(a))
        f = W.unit(F * math.sin(a) * e + UP * math.cos(a))
        fish(w, c, f, W.unit(np.cross(f, S) * (1 if np.cross(f, S) @ UP > 0 else -1)), 0.95, C if i % 2 else (A if e > 0 else B))
    for i in range(4):                                            # up and down
        for e in (-1, 1):
            w.part = "shake"
            w.plate(P(0, 0, 330 + e * (66 + 17 * i)), W.unit(UP), S, (30 - 5 * i, 6, 76 - 14 * i), W.BLUE if i % 2 else C)
    for i in range(23):                                           # the bridge, across the middle of it all
        a = 1.05 * (i / 11 - 1)
        y = 430 * math.sin(a) / math.sin(1.05)
        z = 96 - 210 * (1 - math.cos(a))
        t = W.unit(S * math.cos(a) - UP * 0.5 * math.sin(a))
        n = W.unit(np.cross(F, t))
        n = n if n @ UP > 0 else -n
        for j in range(3):
            w.part = "deck"
            w.plate(P(38 * (j - 1), y, z), n, t, (37, 13, 41), C if (i + j) % 4 else W.BLUE)
        for e in (-1, 1):
            w.part = "rail"
            w.plate(P(58 * e, y, z + 24), F, t, (33, 9, 41), W.BLUE if i % 2 else C)
            if abs(y) > 60 and i % 2 == 0:
                for h in range(4):
                    zz = z - 26 - 40 * h
                    if zz > low(58, y) + 20:
                        w.part = "pier"
                        w.plate(P(52 * e, y, zz), F, UP, (34, 20, 39), C if h % 2 else B)
        if i % 3 == 1:                                            # everybody else has got a hand ready as well
            w.part = "folk"
            for e in (-1, 1):
                person(w, P(22 * e, y + 8 * e, z + 8), n, -F * e, (A, B, C)[(i // 3 + e) % 3], (C, W.BLUE, A)[i // 3 % 3], (1.4, 0.3), 0.85)

    def clear(d1, x, z):
        return d1 @ UP > 0.60 or abs(float(d1 @ S)) * R < 138 or abs(float(d1 @ F)) < 0.2 and d1 @ UP > 0.35

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)

    def paint(d1, i, h):
        side = float(d1 @ F) > 0
        return ("land", ((C if (h // 2) % 2 else (B if side else A)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.cos(q) > 0 else B) if (int(q * 5) + int((lat + 1.6) * 5)) % 4 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "boat", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "face", "finger", "shake", "fish", "folk", "rail", "deck", "pier", "arm", "body", "fall", "stream", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(60, -780, 330), P(0, 0, 230), 108, UP),
    "hands": look(P(20, -330, 370), P(0, 20, 330), 100, UP),
    "between": look(P(10, 200, 470), P(-220, -40, 370), 112, UP),
    "bridge": look(P(0, 420, 170), P(0, -120, 170), 106, UP),
    "over": look(P(560, 220, 640), P(-120, 0, 240), 104, UP),
    "arriving": look(at_(1.9, 90, 250)[0], at_(1.2, 0, 60)[0], 110, at_(1.9)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Pond", "streams"), "sky": "Moonrise"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WaterBug", "Mass", 4), ("Dytiscus", "Charge", 4), ("Gerris", "Time", 4), ("Argyroneta", "Space", 4), ("Pipa", "Mass", 4))]
HIVES = []

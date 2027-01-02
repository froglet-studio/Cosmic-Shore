"""A harbour full of boats tucked up under one enormous quilt, being sung to by a crane
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "harbourlullaby"
SEED = 4903
NAME = "The Little One Wants Another Verse"
DESCRIPTION = "They are all in for the night, with a quilt right up to their masts. The crane is doing the song. It only knows the one. The little one wants another verse, and the tide has nodded off already."
ORIGIN = {
    "maker": "a harbour, that has had its bath",
    "today": "a quilt, up to the masts",
    "needs": "a crane that knows one song",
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


def sheet(w, xs, ys, z, col, part, tile, thick=11):
    """one cloth over whatever is underneath: z(x, y) is its height, col(i, j) its colour or None"""
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            h = col(i, j)
            if h is None:
                continue
            e = 12
            tx = F * 2 * e + UP * (z(x + e, y) - z(x - e, y))
            ty = S * 2 * e + UP * (z(x, y + e) - z(x, y - e))
            n = np.cross(tx, ty)
            n = W.unit(n if n @ UP > 0 else -n)
            t = W.unit(tx)
            w.part = part
            w.plate(P(x, y, z(x, y)), n, t, (tile * 0.95 * min(1.5, float(np.linalg.norm(ty)) / 24), thick, tile * 0.95 * min(1.5, float(np.linalg.norm(tx)) / 24)), h)


def rise(d):
    return R + 12


BOATS = [(-30 + 26 * (i % 2), 122 * (i - 2), (104, 122, 98, 116, 70)[i]) for i in range(5)]


def bumps(x, y):
    z = 20
    for bx, by, h in BOATS:
        z = max(z, 20 + h * math.exp(-((y - by) / 44) ** 2) * smooth(-300, -170, x) * (1 - smooth(230, 330, x)))
    return z


def rest(w):
    st = 42
    xs = [st * (i - 7.5) + 6 for i in range(14)]
    ys = [st * (j - 7) for j in range(15)]
    def col(i, j):                                                # a patch for every winter
        if i == 13:
            return W.BLUE
        a, b1 = i // 2, j // 2
        if i % 2 and j % 2 and (a + b1) % 3 == 0:
            return W.BLUE
        return (B, C)[(a + b1) % 2]
    sheet(w, xs, ys, lambda x, y: bumps(x, y) + 24, col, "quilt", st, 14)
    for e in (-1, 1):                                             # hanging down at the sides
        for i in range(14):
            for m in range(3):
                y = e * (312 + 9 * m)
                x = xs[i]
                w.part = "quilt"
                w.plate(P(x, y, 20 - 41 * m), W.unit(S * e + UP * 0.2), UP, (40, 13, 39), (B, C)[(i // 2 + (1 if e > 0 else 0)) % 2])
    for n, (bx, by, h) in enumerate(BOATS):                       # their heads are on the pillows
        c = P(280, by, 52)
        s = S
        hue = (C, A, B, C, A)[n]
        k = (1.1, 1.18, 1.06, 1.14, 0.72)[n]
        for i in range(4):
            for e in (-1, 1):
                for m in range(2):
                    w.part = "boat"
                    w.plate(c + F * 31 * (i - 0.5) * k + s * e * (42 - 11 * i) * k + UP * (30 * m + 4 * i) * k, W.unit(s * e + F * 0.34 * (i > 0)), W.unit(F - s * e * 0.34 * (i > 0)), (29 * k, 11, 32 * k), hue if m else W.BLUE)
            w.part = "boat"
            w.plate(c + F * 31 * (i - 0.5) * k + UP * (47 + 4 * i) * k, UP, F, ((74 - 21 * i) * k, 9, 31 * k), W.BLUE if i % 2 else hue)
        for e in (-1, 1):
            w.part = "face"
            q = c + F * 66 * k + s * e * 25 * k + UP * 34 * k
            if n == 4:                                            # the little one wants another verse
                w.plate(q, W.unit(s * e + F * 0.4), UP, (27, 13, 31), W.BLUE)
                w.plate(q + W.unit(s * e + F * 0.4) * 10, W.unit(s * e + F * 0.4), UP, (8, 8, 11), B)
            else:
                w.plate(q, W.unit(s * e + F * 0.4), W.unit(F - s * e * 0.4), (10, 15, 37), B if hue != B else C)
        for j in range(3):
            for i in range(2):
                w.part = "pillow"
                w.plate(P(352 + 44 * i, by + 35 * (j - 1), 18 - 14 * i), W.unit(UP + F * 0.1 * i), F, (34, 26, 43), B if i == 0 else W.BLUE)
        for m in range(2 + int(5 * k)):                           # and their masts are out
            w.part = "mast"
            w.plate(P(bx, by, bumps(bx, by) + 46 + 33 * m), S, UP, (12, 12, 32), W.BLUE)
        t = P(bx, by, bumps(bx, by) + 46 + 33 * (2 + int(5 * k)))
        for h1, r in enumerate((27, 20, 12)):                     # in nightcaps
            w.part = "cap"
            hoop(w, t + UP * (4 + 27 * h1) - F * 7 * h1 * h1, W.unit(UP - F * 0.3 * h1), F, r, max(5, round(math.tau * r / 25)), 27, 9, (hue if hue != W.BLUE else C, W.BLUE) if h1 == 0 else (hue,), tilt=0.3, off=h1 % 2)
        w.part = "cap"
        w.plate(t + UP * 74 - F * 50, UP, F, (16, 16, 16), W.BLUE)
    kb = P(-392, 40, 0)                                           # the crane is doing the song
    for h in range(11):
        for e in (-1, 1):
            for g in (-1, 1):
                z = low(-392, 40) + 20 + 50 * h
                w.part = "crane"
                w.plate(P(-392 + 33 * g, 40 + 33 * e, z), S, UP, (13, 13, 49), C)
        for a, o in ((S, F), (F, S)):
            for e in (-1, 1):
                w.part = "crane"
                w.plate(P(-392, 40, low(-392, 40) + 20 + 50 * h) + a * 34 * e, a, W.unit(o + UP * 0.75 * (-1) ** h), (8, 7, 74), C if h % 3 else W.BLUE)
    top = low(-392, 40) + 20 + 50 * 11
    for i in range(14):                                           # with its arm out over them
        x = -392 + 47 * i + 40
        z = top + 26 + 5 * i
        for e in (-1, 1):
            w.part = "crane"
            w.plate(P(x, 40 - 2.4 * i + 24 * e, z), S, F, (12, 12, 46), C)
            w.plate(P(x, 40 - 2.4 * i + 13 * e, z + 24), S, W.unit(F + UP * 0.9 * (-1) ** i), (8, 7, 56), W.BLUE)
        w.plate(P(x, 40 - 2.4 * i, z + 50), UP, F, (12, 12, 46), C)
    cab = P(-392, 40, top + 40)
    orb(w, cab, UP, F, 58, ((B,), (B, B, W.BLUE)), "cab", 6, 29)
    for e in (-1, 1):
        w.part = "face"
        w.plate(cab + W.unit(F + S * 0.38 * e + UP * 0.16) * 70, F, W.unit(S * e - UP * 0.35), (8, 10, 25), W.BLUE)
    for m in range(6):
        a = math.tau * m / 6
        w.part = "face"
        w.plate(cab + W.unit(F - UP * 0.34) * 70 + (S * math.cos(a) + UP * math.sin(a)) * 13, F, S * -math.sin(a) + UP * math.cos(a), (6, 10, 13), C)
    hk = P(100, 14, top + 76)                                     # there is a moon on the hook
    for m in range(5):
        w.part = "hook"
        w.plate(hk - UP * (20 + 30 * m), S, UP, (6, 6, 28), W.BLUE)
    mc = hk - UP * 236
    for m in range(19):
        a = -2.35 + 4.7 * m / 18
        q = 1 - (a / 2.6) ** 2
        o = -F * math.cos(a) + UP * math.sin(a)
        for e in (-1, 1):
            w.part = "moon"
            w.plate(mc + o * (62 + 10 * (1 - q)) + S * e * 12 * q, W.unit(o * 0.5 + S * e), np.cross(S, o), (50 * q + 8, 12, 20), C if e > 0 else W.BLUE)
    for i in range(6):                                            # and stars to go round it
        a = math.tau * i / 6
        o = F * math.cos(a) + S * math.sin(a)
        p = hk - UP * 160 + o * 150
        w.part = "hook"
        w.plate(hk - UP * 118 + o * 75, UP, o, (8, 8, 142), W.BLUE)
        for m in range(5):
            t = math.tau * m / 5
            v = UP * math.cos(t) + np.cross(UP, o) * math.sin(t)
            w.part = "moon"
            w.plate(p - UP * (52 + 24 * (i % 2)) + v * 19, o, v, (13, 11, 27), (C, A)[i % 2])
    for i in range(12):                                           # it only knows the one
        x = -300 + 56 * i
        p = P(x, 130 + 70 * math.sin(0.8 * i), top - 60 - 17 * i + 30 * math.sin(1.7 * i))
        w.part = "note"
        w.plate(p, S, W.unit(F + UP * 0.35), (19, 12, 27), A if i % 2 else B)
        w.plate(p + F * 13 + UP * 36, S, UP, (6, 6, 52), A if i % 2 else B)
        w.plate(p + F * 26 + UP * 56, S, W.unit(F - UP * 0.6), (9, 6, 25), W.BLUE)
    for i in range(46):                                           # the harbour wall
        a = math.tau * i / 46
        if abs(math.sin(a)) > 0.93 and math.sin(a) < 0:
            continue
        r = 0.93
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        g = np.cross(d, turned(d, UP))
        for m in range(2):
            w.part = "quay"
            w.plate(d * (R + 32 + 34 * m), W.unit(turned(d, UP)), g, (33, 38, 57), (B if (i + m) % 3 else C) if m == 0 else W.BLUE)
    e0 = at_(0.62, 440, 0)                                        # the tide has nodded off
    f0 = turned(e0[1], UP)
    s0 = np.cross(e0[1], f0)
    for i in range(9):
        for m in range(7):
            b1 = 0.2 + 0.42 * m
            rr = 92 * (1 - 0.05 * (i - 4) ** 2)
            q = e0[1] * (R + 26) + s0 * 38 * (i - 4) - f0 * 60 + e0[1] * rr * math.sin(b1 * 0.85) + f0 * rr * (1 - math.cos(b1 * 0.85))
            w.part = "tide"
            w.plate(q, W.unit(e0[1] * math.cos(b1 * 0.85) - f0 * math.sin(b1 * 0.85)), s0, (rr * 0.36, 12, 37), A if m < 5 else W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        w.plate(e0[1] * (R + 92) + s0 * 44 * e + f0 * 22, f0, W.unit(s0 * e - e0[1] * 0.3), (9, 11, 34), C)
    for m in range(3):
        k = 17 + 9 * m
        p = e0[1] * (R + 170 + 52 * m) + s0 * (40 + 26 * m)
        w.part = "note"
        w.plate(p + e0[1] * k * 0.8, f0, s0, (7, 8, k * 1.6), C)
        w.plate(p - e0[1] * k * 0.8, f0, s0, (7, 8, k * 1.6), C)
        w.plate(p, f0, W.unit(e0[1] + s0 * 0.9), (7, 8, k * 1.7), C)

    def clear(d1, x, z):
        return d1 @ UP > 0.54 or d1 @ e0[1] > 0.90

    def put(k, d1, x, z):                                         # everybody else has the light off
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 != 1:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k % 4 % 3], C, 1 + k % 3 // 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 118, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if d1 @ UP > 0.6 else (C if (h // 3) % 2 else A)) if (i + 2 * h) % 5 else (B if d1 @ UP < 0.6 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 6) % 2 else A) if int(q * 5) % 5 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "anchor", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="pillow")
    land.first(w, "face", "cap", "mast", "boat", "pillow", "note", "moon", "hook", "cab", "crane", "quilt", "quay", "tide", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(560, -660, 460), P(-40, 0, 170), 110, UP),
    "faces": look(P(610, 50, 290), P(230, -10, 90), 100, UP),
    "song": look(P(300, 230, 270), P(-120, 20, 430), 112, UP),
    "little": look(P(520, 290, 130), P(300, 220, 80), 96, UP),
    "above": look(P(40, 0, 690), P(20, 0, 0), 114, F),
    "tide": look(at_(0.30, 420, 330)[0], at_(0.62, 440, 80)[0], 104, at_(0.62, 440)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Midnight", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mola", "Charge", 2), ("Aurelia", "Time", 4), ("Uca", "Space", 4), ("Remora", "Mass", 4), ("HorseshoeCrab", "Time", 4))]
HIVES = []

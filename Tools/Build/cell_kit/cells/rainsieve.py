"""The rain being sieved for lumps before it is let go.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rainsieve"
SEED = 4854
NAME = "No Lumps, Please"
DESCRIPTION = "It has to go through the sieve first. No lumps, please. What is left is hail, and they put it in a bucket for the spring. Somebody small is under it with his tongue out, seeing if it is ready."
ORIGIN = {
    "maker": "two sisters, with their sleeves up",
    "today": "one good sieve",
    "needs": "a bucket for the hail",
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


def rise(d):
    return R + 16 + 11 * math.sin(6 * float(d @ F) + 4 * float(d @ S)) * (1 - smooth(0.75, 0.9, float(d @ UP)))


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


H = 350


def dip(x, y):
    """it is not quite flat, with all that in it"""
    return H - 34 * (1 - (x * x + y * y) / (290 * 290))


def rest(w):
    for h in range(3):                                            # a good one, it was their mother's
        w.part = "rim"
        r = 296 + 11 * h
        hoop(w, P(0, 0, H + 4 + 41 * h), UP, F, r, round(math.tau * r / 46), 41, 17, ((C, C, W.BLUE), (C,), (B, C))[h], tilt=0.24, off=h % 2)
    for q in range(2):
        for i in range(13):
            a = 45 * (i - 6)
            half = math.sqrt(max(0, 290 * 290 - a * a))
            n = max(2, round(2 * half / 42))
            for m in range(n):
                b0 = half * (2 * (m + 0.5) / n - 1)
                x, y = (a, b0) if q else (b0, a)
                w.part = "wire"
                w.plate(P(x, y, dip(x, y) + 5 * q), UP, S if q else F, (8, 6, 2 * half / n * 0.97), A if (i + m) % 5 else W.BLUE)
    for m in range(8):
        w.part = "rim"
        w.plate(P(-346 - 36 * m, 0, H + 44 + 3 * m), UP, F, (38, 19, 35), C if m % 3 else W.BLUE)
    for k in range(30):                                           # that is hail
        r = 21 + 8 * (k % 3)
        q = 15 + 41 * math.sqrt(k + 0.4)
        a = 2.39996 * k
        x, y = q * math.cos(a), q * math.sin(a)
        if q > 262:
            continue
        orb(w, P(x, y, dip(x, y) + r + 12), UP, F, r, ((W.BLUE,), (W.BLUE, A)), "hail", 4, 19)
    for m, (x, y, z, r) in enumerate(((0, 0, 566, 92), (104, 40, 556, 70), (-100, 36, 556, 72), (20, -100, 558, 70), (10, 112, 552, 66), (-64, -84, 548, 58), (90, -72, 548, 54))):
        puff(w, P(x, y, z), UP, F, r, B, "cloud", m, 0.60, 17, W.BLUE)
    for k in range(64):                                           # it is being let go now
        a = 2.39996 * k + 1
        q = 180 * math.sqrt((k + 0.5) / 64)
        w.part = "drop"
        w.plate(P(q * math.cos(a), q * math.sin(a), 466 - 13 * (k % 5)), F, UP, (7, 7, 27), A if k % 3 else W.BLUE)
    for k in range(150):
        a = 2.39996 * k
        q = 278 * math.sqrt((k + 0.5) / 150)
        x, y = q * math.cos(a), q * math.sin(a)
        for m in range(3):
            z = 286 - 88 * m - 27 * (k % 3)
            if z < low(x, y) + 34 or abs(x - 30) < 58 and abs(y) < 58 and z < 190:
                continue
            w.part = "drop"
            w.plate(P(x, y, z), F, UP, (5, 5, 21), A if (k + m) % 4 else W.BLUE)
    w.part = "boy"                                                # seeing if it is ready
    person(w, P(30, 0, 2), UP, W.unit(F + S * 0.3), C, B, (0.8, 0.8), 1.4)
    for e in (-1, 1):                                             # two sisters
        d = W.unit(P(10, 410 * e, low(10, 410)))
        g = turned(d, -S * e)
        w.part = "sister"
        person(w, d * (R + 18), d, g, (B, A)[e > 0], C, (1.9, 1.9), 2.6)
        b = d * (R + 18)
        s = np.cross(d, g)
        for q in (-1, 1):
            tube(w, [b + d * 218 + s * 60 * q + g * 10, b + d * 300 + s * 74 * q + g * 24, P(60 * q * -e, 312 * e, H + 30)], 19, ((B, W.BLUE), (A, W.BLUE))[e > 0], "sister", 22)
    for k in range(3):                                            # they put it in a bucket for the spring
        c, d, f, s = at_(1.02 + 0.10 * (k == 1), 150 * (k - 1), 0)
        b = d * rise(d)
        for h in range(4):
            w.part = "bucket"
            r = 50 + 8 * h
            hoop(w, b + d * (18 + 32 * h), d, f, r, round(math.tau * r / 34), 32, 12, (A, A, W.BLUE) if h != 2 else (B,), tilt=-0.22, off=h % 2)
        for m in range(8):
            a = 2.4 * m
            orb(w, b + d * (134 + 5 * (m % 3)) + (f * math.cos(a) + s * math.sin(a)) * 15 * math.sqrt(m), d, f, 19, ((W.BLUE,), (W.BLUE, A)), "hail", 4, 18)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.62 or d @ UP > 0.35 and abs(d @ F) < 0.35 or abs(t - 1.07) < 0.22 and abs(y) < 225

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 4 == 0:                                            # a flower that is waiting for it
            for h in range(3):
                w.part = "flower"
                w.plate(c + d * (20 + 36 * h), f, d, (10, 10, 35), A)
            for m in range(6):
                a = math.tau * m / 6
                o = f * math.cos(a) + s * math.sin(a)
                w.part = "flower"
                w.plate(c + d * 122 + o * 30, W.unit(d - o * 0.5), W.unit(o + d * 0.5), (27, 9, 38), C if k % 8 else B)
            w.plate(c + d * 116, d, f, (20, 13, 20), W.BLUE)
        elif k % 4 == 2:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 8 == 2], C, 1 + (k // 4) % 2, 0.95, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((C, C, W.BLUE), (B, B, W.BLUE))[k % 4 == 1], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 118, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (((A if (i + h) % 3 else W.BLUE) if d @ UP > 0.86 else (C if (h // 3) % 2 else B)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "drop", "washing", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "wire", "hail", "drop", "boy", "sister", "rim", "cloud", "bucket", "flower", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(860, 240, 330), P(0, 0, 230), 104, UP),
    "under": look(P(183, 53, 47), P(-30, -20, 330), 112, UP),
    "boy": look(P(239, 181, 154), P(20, 0, 110), 98, UP),
    "in": look(P(250, 130, 470), P(-60, -40, 340), 110, UP),
    "sister": look(P(430, 60, 260), P(0, -330, 180), 106, UP),
    "bucket": look(at_(1.55, 60, 230)[0], at_(1.05, 0, 100)[0], 106, at_(1.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Whosturnisit", "cytoplasm": ("Puddle", "streams"), "sky": "Well"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Space", 4), ("Phyllosoma", "Mass", 4), ("Lepas", "Time", 4), ("VelvetWorm", "Charge", 4), ("Wasp", "Mass", 4))]
HIVES = []

"""The northern lights drying over a radiator.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "skyradiator"
SEED = 4836
NAME = "They Will Be Stiff in the Morning"
DESCRIPTION = "The northern lights got wet, and they have been put over the radiator. They will be stiff in the morning. You can walk about underneath and it is all green and it drips. Do not touch the knob, it comes off."
ORIGIN = {
    "maker": "somebody who had left the sky out",
    "today": "a radiator, on low",
    "needs": "nobody to touch the knob",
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



def rise(d):
    return R + 14


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def base(x, y):
    return math.sqrt(max(1, R * R - x * x - y * y)) - R


def radiator(w):
    for i in range(12):
        y = 56 * (i - 5.5)
        for e in (-1, 1):
            for h in range(8):
                w.part = "iron"
                hoop(w, P(30 * e, y, -10 + 46 * h), UP, F, 21, 6, 45, 11, (C,) if h % 4 else (W.BLUE,), tilt=0, off=h % 2)
        for z in (-30, 356):
            w.part = "iron"
            w.plate(P(0, y, z), UP, F, (50, 28, 102), C)
        if i in (1, 10):
            for h in range(3):
                w.part = "iron"
                hoop(w, P(0, y, -52 - 28 * h), UP, F, 24 + 4 * h, 7, 27, 12, (C,), tilt=-0.2)
    for m in range(4):                                            # it comes off
        w.part = "knob"
        hoop(w, P(0, 372 + 24 * m, -18), S, UP, (22, 22, 47, 40)[m], 9, 23, 12, (W.BLUE, B) if m > 1 else (C,), tilt=0, off=m % 2)
    for h in range(4):
        w.part = "iron"
        hoop(w, P(0, 372, -60 - 42 * h), UP, F, 17, 6, 41, 10, (C,), tilt=0)


def lights(w):
    """over the top, and down both sides, and it is all pleats"""
    n = 64
    for i in range(n):
        q = i / (n - 1)
        y = -352 + 704 * q
        ph = 23 * q
        fold = 30 * math.sin(ph)
        slope = 30 * 23 / 704 * math.cos(ph)
        for e in (-1, 1):
            long = (330 + 74 * math.sin(6 * q + e)) if e > 0 else (270 + 60 * math.sin(5 * q))
            m = int(long / 45)
            for h in range(m):
                a = h / m
                x = e * (72 + fold * min(1, a * 2.2) + 62 * a * a)
                z = 398 - 45 * h - 8
                w.part = "light"
                w.plate(P(x, y, z), W.unit(F * e - S * slope * min(1, a * 2.2) + UP * 0.22 * a), W.unit(UP - F * e * 0.24 * a), (12.6, 9, 43), (B if h == m - 1 or h == 0 else A) if (i + h) % 9 else W.BLUE)
        for g in (-1, 0, 1):
            w.part = "light"
            w.plate(P(48 * g, y, 402 - 8 * abs(g)), W.unit(UP + F * 0.3 * g), F, (10.6, 9, 46), B if i % 8 else W.BLUE)


def rest(w):
    radiator(w)
    lights(w)
    for k in range(34):                                           # and it drips
        y = -340 + 20.5 * k
        x = (156 + 16 * math.sin(3 * k)) * (1 if k % 3 else -1)
        for h in range(3):
            z = -14 - 40 * h - 9 * (k % 4)
            if z < base(x, y) + 24:
                continue
            w.part = "drip"
            w.plate(P(x, y, z), F, UP, (9, 9, 22), A if k % 2 else B)
    for k in range(13):                                           # somebody is walking about underneath
        x, y = 250 + 34 * (k % 3), 58 * (k - 6)
        d = W.unit(P(x, y, 0))
        w.part = "folk"
        person(w, d * (R + 20), d, turned(d, -F + S * 0.4 * (-1) ** k), (C, W.BLUE, B)[k % 3], (B, C, A)[k % 3], (2.6, 0.6), 0.9)
        if k % 2 == 0:
            s = np.cross(d, turned(d, -F))
            for m in range(7):
                a = math.tau * m / 7
                f = turned(d, -F)
                o = f * math.cos(a) + s * math.sin(a)
                w.part = "brolly"
                w.plate(d * (R + 128) + o * 29, W.unit(d + o * 0.55), W.unit(o - d * 0.55), (28, 7, 46), C if m % 2 else W.BLUE)
    for q in range(4):                                            # the rest of the sky is on the airer
        t = 1.42 + 1.0 * q
        c, d, f, s = at_(t, 96 * (-1) ** q, 0)
        for e in (-1, 1):
            for h in range(5):
                w.part = "airer"
                w.plate(c + s * (150 * e) + d * (26 + 45 * h) + f * (62 - 13 * h) * (1 if h % 2 else -1) * 0.3, f, d, (13, 13, 44), W.BLUE)
        for g in range(3):
            z = 238 - 74 * g
            x = 50 * (g - 1)
            for i in range(7):
                w.part = "airer"
                w.plate(c + s * 44 * (i - 3) + f * x + d * z, d, s, (11, 11, 42), C)
            for i in range(9):
                w.part = "light"
                for h in range(2 + (i + g + q) % 2):
                    w.plate(c + s * 32 * (i - 4) + f * (x + 13 * (-1) ** i) + d * (z - 26 - 33 * h), W.unit(f + s * 0.5 * (-1) ** i), d, (33, 8, 32), (A, B, C)[(g + q) % 3] if i % 4 else W.BLUE)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return d @ UP > 0.58 or any(abs(t - (1.42 + q)) < 0.28 and abs(y - 96 * (-1) ** q) < 235 for q in range(4))

    def put(k, d, x, z):                                          # there is a bucket under each bit
        f = turned(d, UP + S * 0.3 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 3 == 0:
            for h in range(3):
                w.part = "bucket"
                hoop(w, c + d * (18 + 30 * h), d, f, 31 + 6 * h, 10, 29, 10, (C, W.BLUE) if h == 2 else (C,), tilt=-0.2, off=h % 2)
            w.part = "wet"
            for m in range(3):
                a = math.pi * m / 3
                w.plate(c + d * (68 + 3 * m), d, f * math.cos(a) + s * math.sin(a), (30, 5, 62), A)
        elif k % 3 == 1:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], (C, B)[k % 2], 1 + k % 2, 0.92, C if k % 2 == 0 else A)
        else:                                                     # a pair of clouds' socks
            for e in (-1, 1):
                for m, (x0, z0) in enumerate(((0, 76), (0, 44), (4, 16), (34, 12))):
                    w.part = "sock"
                    w.plate(c + s * 27 * e + f * x0 + d * z0, f if m < 3 else d, d if m < 3 else f, (28, 22, 31), W.BLUE if m == 1 else (B, C)[k % 2])
    spread(w, 96, clear, put)

    def paint(d, i, h):                                           # the floor is wet where it has been
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        wet = d @ UP > 0.80 + 0.05 * math.sin(9 * float(d @ S)) or any(math.hypot((t - (1.42 + q)) * R, y - 96 * (-1) ** q) < 150 for q in range(4))
        return ("floor", (A if wet else (B if (i // 2) % 2 else C)) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(6 * lat + math.sin(2 * q)) > 0 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "sock", "washing", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="chair")
    land.first(w, "knob", "drip", "folk", "brolly", "window", "door", "house", "roof", "airer", "light", "iron", "wet", "bucket", "sock", "floor", "core", "core")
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
    "whole": look(P(760, 360, 420), P(0, 0, 190), 104, UP),
    "pleats": look(P(270, 260, 130), P(80, -120, 230), 110, UP),
    "drips": look(P(400, -40, 60), P(60, 40, 240), 108, UP),
    "knob": look(P(210, 640, 130), P(0, 330, 120), 104, UP),
    "airer": look(at_(1.02, 330, 250)[0], at_(1.42, 60, 110)[0], 106, at_(1.3)[1]),
    "top": look(P(-330, -330, 600), P(20, 30, 350), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Drizzle", "cytoplasm": ("Puddle", "layers"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shieldbug", "Charge", 4), ("Wasp", "Time", 4), ("MoleCricket", "Mass", 4), ("OrchidMantis", "Space", 4), ("Micromys", "Space", 4))]
HIVES = []

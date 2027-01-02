"""A saucepan lid the size of a sky being lifted off the morning by a cook.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nightlid"
SEED = 4868
NAME = "Mind the Steam"
DESCRIPTION = "He takes the lid off at about six. Mind the steam. It has been on since last night, very low, and there is a sun in it that has just gone soft. He puts a bit more cloud in and has a taste."
ORIGIN = {
    "maker": "somebody who gets up early",
    "today": "a very big pan, on very low",
    "needs": "a taste",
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
    return R + 14


BIG = 372                                                         # how wide the pan is
RIM = 210


def rest(w):
    for h in range(9):                                            # the pan goes right down round the town
        z = RIM - 44 * h - 20
        w.part = "pan"
        hoop(w, UP * (R + z), UP, F, BIG, 52, 43, 16, (B, B, B, W.BLUE) if h != 2 else (A, B, B), tilt=0, off=h % 2)
    w.part = "rim"
    hoop(w, UP * (R + RIM + 8), UP, F, BIG + 12, 54, 13, 44, (C, C, W.BLUE), tilt=0)
    for m in range(9):                                            # the handle
        w.part = "rim"
        for e in (-1, 1):
            w.plate(UP * (R + RIM - 22 + 6 * m) - F * (BIG + 38 + 44 * m) + S * 21 * e, UP, F, (40, 27, 42), B if m % 3 else W.BLUE)
    lid = UP * (R + 430) + F * 150 - S * 40                       # he takes the lid off at about six
    v = W.unit(UP - F * 0.62 + S * 0.16)
    g = turned(v, F)
    for h in range(8):
        q = (h + 0.5) / 8
        r = BIG * math.sin(math.pi / 2 * (1 - q) * 0.98 + 0.03)
        z = 128 * math.cos(math.pi / 2 * (1 - q))
        w.part = "lid"
        hoop(w, lid + v * z, v, g, r, max(5, round(math.tau * r / 50)), 50, 14, (A, A, A, W.BLUE) if h else (C, W.BLUE), tilt=(0.35, 0.4, 0.55, 0.8, 1.2, 1.9, 3.4, 8)[h], off=h % 2)
    for k in range(70):                                           # there is still some night stuck to the inside
        a = 2.39996 * k
        r = 330 * math.sqrt((k + 0.5) / 70)
        o = g * math.cos(a) + np.cross(v, g) * math.sin(a)
        w.part = "star"
        w.plate(lid + o * r + v * (96 * math.sqrt(max(0, 1 - (r / BIG) ** 2)) - 14), v, W.unit(o + g * 0.3), (13 + 5 * (k % 3), 7, 13 + 5 * (k % 3)), W.BLUE if k % 3 else C)
    orb(w, lid + v * 166, v, g, 38, ((C,), (C, W.BLUE)), "knob", 5, 24)
    c = P(0, 0, 150)                                              # and there is a sun in it that has just gone soft
    for h in range(4):
        w.part = "yolk"
        r = (112, 92, 62, 26)[h]
        hoop(w, c + UP * (8 + 24 * h - 2 * h * h), UP, F, r, round(math.tau * r / 38), 38, 13, (C, C, C, W.BLUE) if h else (C,), tilt=(0.6, 0.9, 1.5, 3)[h], off=h % 2)
    for q in range(5):                                            # in a lot of cloud
        rr = 152 + 41 * q
        k = round(math.tau * rr / 74)
        for i in range(k):
            a = math.tau * (i + 0.5 * (q % 2)) / k
            o = F * math.cos(a) + S * math.sin(a)
            puff(w, UP * (R + 144 + 11 * math.sin(3 * a + q)) + o * rr, UP, o, 33 + 5 * ((i + q) % 3), W.BLUE, "soup", i + 7 * q, 0.80, 8, (W.BLUE, C)[(i * 3 + q) % 5 == 0])
    for k in range(9):                                            # mind the steam
        a = 2.39996 * k
        for m in range(4):
            r = 60 + 23 * k + 13 * m
            puff(w, UP * (R + 262 + 66 * m) + (F * (math.cos(a) * r - 26 * m) + S * math.sin(a) * r), UP, F, 21 + 6 * m, W.BLUE, "steam", k + m, 0.92, 6, A)
    b = P(-300, 300, low(300, 300))
    d = W.unit(b)                                                 # him, in a tall hat, having a taste
    f = turned(d, UP * R - b * 0.9 + F * 200)
    b = d * (R + 18)
    s = np.cross(d, f)
    w.part = "cook"
    for e in (-1, 1):
        for h in range(4):
            w.plate(b + s * 34 * e + d * (22 + 43 * h), f, d, (40, 40, 41), B if h % 2 else W.BLUE)
    for h in range(6):
        w.part = "cook"
        r = (84, 90, 88, 78, 70, 56)[h]
        hoop(w, b + d * (200 + 42 * h), d, f, r, 12, 41, 14, (W.BLUE, W.BLUE, A), tilt=(0, 0, 0.1, 0.2, 0.2, 0.6)[h], off=h % 2)
    h0 = b + d * 496
    orb(w, h0, d, f, 54, ((C,), (C, W.BLUE)), "cook", 6, 28)
    for e in (-1, 1):
        w.part = "cook"
        w.plate(h0 + W.unit(f + s * 0.4 * e + d * 0.2) * 60, f, d, (11, 10, 18), B)
        w.plate(h0 + f * 62 + s * 17 * e - d * 14, f, W.unit(s * e - d * 0.35), (13, 12, 34), B)
    for h in range(4):
        w.part = "hat"
        hoop(w, h0 + d * (52 + 34 * h), d, f, (50, 50, 66, 58)[h], (11, 11, 14, 12)[h], 33, 13, (W.BLUE, W.BLUE, A), tilt=(0, 0.0, -0.3, 0.7)[h], off=h % 2)
    hand = lid + v * 150 + np.cross(v, g) * 60
    sh = b + d * 412
    tube(w, [sh + s * 70 * (1 if (hand - sh) @ s > 0 else -1), (sh + hand) / 2 + d * 70, hand], 27, (W.BLUE, A, W.BLUE), "cook", 29)
    spoon = P(-96, 92, 214)
    q0 = sh + s * 70 * (-1 if (hand - sh) @ s > 0 else 1) - d * 26
    tube(w, [q0, (q0 + spoon) / 2 + S * 40 + UP * 24, spoon + UP * 60 + (q0 - spoon) * 0.25], 25, (W.BLUE, A, W.BLUE), "cook", 27)
    t = W.unit((q0 - spoon) * 0.25 + UP * 60)
    for m in range(7):
        w.part = "spoon"
        w.plate(spoon + t * (30 + 34 * m), S, t, (15, 15, 32), C if m % 3 else W.BLUE)
    for i in range(8):
        a = math.tau * i / 8
        o = W.unit(F * math.cos(a) + S * math.sin(a))
        w.part = "spoon"
        w.plate(spoon - UP * 6 + o * 34, W.unit(UP - o * 0.8), o, (27, 10, 36), C)
    for i in range(34):                                           # it has been on since last night, very low
        a = math.tau * i / 34
        o = F * math.cos(a) + S * math.sin(a)
        d0 = W.unit(-UP * 0.10 + o)
        for m in range(2):
            w.part = "flame"
            w.plate(d0 * (R + 38 + 38 * m) + UP * 20 * m, d0, W.unit(UP + o * 0.4), (27 - 13 * m, 11, 52), (C, A)[m])

    def clear(d, x, z):
        return d @ UP > -0.24 or math.acos(min(1, float(d @ W.unit(b)))) < 0.42

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3:
            hs(w, c + d * 2, d, f, (B, W.BLUE, A)[k % 3], (C, A)[k % 2], 1 + k % 2, 1.0, C)
        else:
            k = k // 3
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("floor", ((C if (h // 2) % 3 else A) if d @ UP < 0.25 else B) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0) if d @ UP < 0.62 else None, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 5) % 2 else B) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "pumpkin", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "star", "spoon", "knob", "hat", "cook", "yolk", "soup", "steam", "flame", "lid", "rim", "pan", "window", "door", "house", "roof", "tree", "floor", "core", "core")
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
    "whole": look(P(-640, -620, 420), P(20, 40, 200), 108, UP),
    "in": look(P(-300, -60, 330), P(110, 20, 260), 112, UP),
    "lid": look(P(-40, -34, 248), P(150, -40, 480), 114, UP),
    "cook": look(P(180, -190, 270), P(-200, 230, 260), 108, UP),
    "over": look(P(-330, -160, 560), P(60, 10, 200), 108, UP),
    "under": look(at_(2.1, -330, 330)[0], at_(1.2, 60, 200)[0], 108, at_(1.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Giveitabang", "cytoplasm": ("Kitchen", "streams"), "sky": "Onthree"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "Pomegranate", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.58},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raphus", "Mass", 4), ("Heloderma", "Charge", 4), ("Basilisk", "Space", 4), ("Cordylus", "Time", 4), ("Snakefly", "Space", 4))]
HIVES = []

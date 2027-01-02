"""A garden where all of the shadows have been planted in rows, and are coming up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shadowrows"
SEED = 4873
NAME = "They Do Better in the Afternoon"
DESCRIPTION = "He puts them in at about ten, when they are small. They do better in the afternoon. By six they are right over the wall and next door has complained. You have to get them in before it is dark or you can not find them."
ORIGIN = {
    "maker": "some shadows, small ones",
    "today": "one garden, with plenty of sun",
    "needs": "somebody in a big hat",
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


# flat people and trees and cats, in squares: each row from the bottom up
MAN = (" ## ##", " ## ##", " ## ##", " #####", "#######", "#######", "# ### #", "  ###", "  ###", " #####")
TREE = ("   #", "   #", " #####", "#######", "#######", " #####", " #####", "  ###")
CAT = (" #  #", " #  #", " #####  #", " ##### #", "######", "###", "# #")
HOUSE = ("#######", "### ###", "### ###", "#######", "#########", " #######", "  #####", "   ###", "     #")
BIRD = ("  #", "  #", " ###", "#####", " #####", "   ###", "   # ")


def shade(w, c, u, side, plan, k, grown, hue):
    """it stands up out of the ground as far as it has got"""
    rows = max(1, round(len(plan) * grown))
    wide = max(len(r) for r in plan)
    n = np.cross(u, side)
    for h in range(rows):
        row = plan[len(plan) - rows + h]                          # the top of it comes up first
        i = 0
        while i < len(row):
            if row[i] != "#":
                i += 1
                continue
            j = i
            while j < len(row) and row[j] == "#" and j - i < 3:
                j += 1
            w.part = "shade"
            w.plate(c + side * ((i + j - 1) / 2 - (wide - 1) / 2) * k + u * (h + 0.5) * k, n, u, ((j - i) * k * 0.98, 9, k * 0.97), hue if (h + i) % 5 else W.BLUE)
            i = j


def rest(w):
    plans = (MAN, TREE, CAT, HOUSE, BIRD)
    for r in range(17):                                           # in rows, all of the way round, and bigger as it gets later
        t = -1.35 + 0.235 * r
        for j in range(-3, 4):
            y = 118 * j + (30 if r % 2 else -30)
            if abs(y) > 380:
                continue
            c, d, f, s = at_(t, y, 0)
            if d @ UP > 0.955:
                continue
            g = min(1.0, max(0.18, (t + 1.55) / 3.1))
            k = 11 + 17 * g
            plan = plans[(r + 2 * j) % 5]
            shade(w, d * (R + 26), d, s, plan, k, min(1.0, 0.30 + 0.85 * g), B if (r + j) % 4 else C)
            for m in range(2):                                    # a label each, so that he knows
                if g < 0.75:
                    w.part = "label"
                    w.plate(d * (R + 34 + 22 * m) - f * 44, f, d, (26 if m else 6, 6, 22), W.BLUE if m else A)
        c0, d0, f0, s0 = at_(t - 0.118, 0, 0)
        for j in range(-9, 10):
            v = W.unit(d0 * R + s0 * 44 * j)
            w.part = "soil"
            w.plate(v * (R + 28), v, turned(v, f0), (42, 13, 21), C if j % 4 else W.BLUE)
    d = W.unit(P(-30, 130, low(30, 130)))                         # he puts them in at about ten, when they are small
    f = turned(d, -F * 0.8 - S * 0.8)
    s = np.cross(d, f)
    b = d * (R + 18)
    for e in (-1, 1):
        for h in range(4):
            w.part = "man"
            w.plate(b + s * 27 * e + d * (20 + 36 * h) , f, d, (33, 33, 35), A if h else B)
    for h in range(5):
        w.part = "man"
        hoop(w, b + d * (160 + 34 * h) + f * 9 * h, d, f, (54, 57, 55, 50, 38)[h], 10, 33, 12, (C, C, W.BLUE) if h % 2 else (A, A), tilt=(0, 0, 0.1, 0.2, 0.7)[h], off=h % 2)
    h0 = b + d * 352 + f * 48
    orb(w, h0, d, f, 36, ((W.BLUE,), (W.BLUE, C)), "man", 5, 22)
    for q, r in enumerate((94, 66, 38, 30)):
        w.part = "hat"
        hoop(w, h0 + d * (26 + (0, 5, 14, 38)[q]), d, f, r, round(math.tau * r / 25), (28, 28, 25, 24)[q], 10, (C, C, W.BLUE), tilt=(4, 4, 0.4, 0.8)[q], off=q % 2)
    for e in (-1, 1):
        hand = b + d * (150 if e < 0 else 210) + f * 120 + s * 56 * e
        tube(w, [b + d * 292 + s * 50 * e + f * 40, b + d * 216 + s * 86 * e + f * 66, hand], 16, (C, C, W.BLUE), "man", 19)
        if e > 0:                                                 # a watering can, with some dusk in it
            for h in range(2):
                w.part = "can"
                hoop(w, hand + f * 36 + d * (-34 + 30 * h), d, f, 32 - 4 * h, 8, 29, 10, (B, W.BLUE) if h else (B,), tilt=0, off=h)
            for m in range(4):
                w.plate(hand + f * (72 + 21 * m) + d * (-30 + 17 * m), s, W.unit(f + d * 0.8), (12, 12, 25), B)
            for m in range(14):
                a = 2.4 * m
                w.part = "drop"
                w.plate(hand + f * (154 + 7 * math.sqrt(m) * math.cos(a)) + s * 9 * math.sqrt(m) * math.sin(a) - d * (8 + 13 * (m % 7)), f, d, (6, 6, 16), B if m % 2 else W.BLUE)
        else:
            shade(w, hand + f * 6 - d * 30, d, s, CAT, 9, 1.0, B)
    sun = P(-420, 60, 390)                                        # it does all of the work
    orb(w, sun, UP, F, 122, ((C, C, C, W.BLUE), (C, C, C)), "sun", 9, 41)
    for i in range(13):
        a = math.tau * i / 13
        o = UP * math.cos(a) + S * math.sin(a)
        for m in range(3):
            w.part = "ray"
            w.plate(sun + o * (152 + 31 * m), F, o, (34 - 10 * m, 11, 29), C if m != 1 else W.BLUE)
    for e in (-1, 1):
        for i in range(38):                                       # by six they are right over the wall
            t = -1.55 + 3.95 * i / 37
            c, d, f, s = at_(t, 452 * e, 0)
            for h in range(3):
                w.part = "wall"
                w.plate(d * (R + 30 + 36 * h), s * e, f, (34, 21, R * 0.56 * 3.95 / 37 * 0.96), B if (i + h) % 4 else W.BLUE)
    for i in range(9):                                            # and next door has complained
        t = 1.75 + 0.115 * i
        c, d, f, s = at_(t, 424, 0)
        w.part = "long"
        for m in range(5):
            w.plate(d * (R + 150 + 13 * math.sin(m)) + s * (26 * m - 30), d, s, (39, 9, 25), B if (i + m) % 4 else W.BLUE)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, abs(d @ S) * R
        t = t if t < 4.7 else t - math.tau
        return y < 480 and -1.7 < t < 2.6 and y < 470 or d @ UP > 0.9

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 4 == 1], C, 1 + k % 3 // 2, 1.05, A)
        else:
            k = k // 2
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 118, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("lawn", (A if (h // 2) % 3 else C) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if math.sin(6 * lat + math.sin(2 * q)) > 0 else C) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "flower", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "label", "drop", "can", "hat", "man", "shade", "long", "soil", "sun", "ray", "wall", "window", "door", "house", "roof", "tree", "lawn", "core", "core")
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
    "whole": look(P(330, 860, 430), P(-20, 0, 120), 108, UP),
    "man": look(P(-200, -150, 200), P(0, 110, 210), 106, UP),
    "rows": look(at_(0.30, 30, 150)[0], at_(1.15, 0, 90)[0], 110, at_(0.7)[1]),
    "late": look(at_(2.55, -30, 230)[0], at_(1.75, 30, 130)[0], 110, at_(2.1)[1]),
    "small": look(at_(-0.55, -40, 130)[0], at_(-1.15, 0, 60)[0], 108, at_(-0.8)[1]),
    "sun": look(P(210, -90, 330), P(-420, 60, 360), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Trellis", "cytoplasm": ("Hedgerow", "layers"), "sky": "Firstprizeagain"}
FLORA = [
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("VampireSquid", "Time", 4), ("Duskbat", "Space", 4), ("Opabinia", "Charge", 4), ("Chauliodus", "Mass", 4), ("Zeus", "Mass", 4))]
HIVES = []

"""Eight geysers trying to go off at the same time and one of them always early
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "eightgeysers"
SEED = 4952
NAME = "After Three, Not On Three"
DESCRIPTION = "They have been practising since the morning. There are eight of them and one is always early. After three, says the big one, not on three."
ORIGIN = {
    "maker": "eight geysers, and one of them is keen",
    "today": "a big one, with a stick",
    "needs": "a kettle, or something like it",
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


def rise(d):
    return R + 12


def geyser(w, p, u, f, k, hue, mood, plume):
    """a cone, with somebody in it"""
    s = np.cross(u, f)
    for h in range(6):
        r = (92, 82, 71, 60, 51, 46)[h] * k
        w.part = "cone"
        hoop(w, p + u * (14 + 27 * h) * k, u, f, r, max(7, round(math.tau * r / 34)), 30 * k, 14, (hue, hue, W.BLUE) if h % 2 else (hue, hue, hue), tilt=0.32, off=h % 2)
    w.part = "lip"
    hoop(w, p + u * 176 * k, u, f, 52 * k, 9, 18 * k, 20 * k, (W.BLUE, hue), tilt=0)
    for q in (-1, 1):
        g = W.unit(f + s * 0.36 * q + u * 0.25)
        e = p + u * 122 * k + W.unit(f + s * 0.36 * q) * 62 * k
        w.part = "face"
        w.plate(e, g, u, (24 * k, 12, 27 * k), W.BLUE)
        w.plate(e + g * 10 + (u * 5 if mood == "early" else -u * 3) * k, g, u, (10 * k, 9, 12 * k), B if hue != B else C)
        if mood == "early":
            w.plate(e + u * 26 * k, g, W.unit(s * q - u * 0.6), (8 * k, 12, 28 * k), B if hue != B else C)
        else:
            w.plate(e + u * 23 * k, g, W.unit(s * q + u * 0.5), (8 * k, 12, 28 * k), B if hue != B else C)
        orb(w, p + u * 88 * k + W.unit(f + s * 0.95 * q) * 84 * k, u, f, 21 * k, ((hue,), (hue, W.BLUE)), "cheek", 3, 21 * k)
    w.part = "face"
    if mood == "early":
        w.plate(p + u * 84 * k + f * 80 * k, W.unit(f + u * 0.3), s, (10 * k, 12, 38 * k), W.BLUE)
    else:
        hoop(w, p + u * 84 * k + f * 78 * k, W.unit(f + u * 0.3), u, 13 * k, 6, 14 * k, 10, (W.BLUE,), tilt=0)
    n = plume
    for h in range(n):                                            # up it goes
        r = (20 + 5.2 * h ** 1.15) * (k if n < 4 else 1.0)
        a = p + u * (196 * k + 33 * h)
        w.part = "steam" if n < 4 else "plume"
        hoop(w, a, u, f, r, max(5, round(math.tau * r / 31)), 33, 11, (A, W.BLUE) if h % 2 else (A, A, W.BLUE), tilt=-0.18, off=h % 2)


def rest(w):
    for i in range(8):                                            # they are in height order
        a = -1.42 + 2.84 * i / 7
        r = 352
        early = i == 5
        o = F * math.cos(a) + S * math.sin(a)
        d = W.unit(o * r + UP * (R + 12 + low(r, 0)))
        u = W.unit(d + UP * 0.7)
        k = (1.02, 0.96, 0.91, 0.86, 0.81, 0.88, 0.75, 0.70)[i]
        f = W.unit(-o - u * float(-o @ u))
        geyser(w, d * (R + 14), u, f, k, C if i % 2 else B, "early" if early else "ready", 13 if early else 1 + i % 3)
    c = P(-104, 0, 14)                                            # a box, to stand on
    for h in range(2):
        for m in range(4):
            w.part = "box"
            w.plate(c + UP * (15 + 27 * h) + (F * math.cos(math.pi / 2 * m) + S * math.sin(math.pi / 2 * m)) * 78, F * math.cos(math.pi / 2 * m) + S * math.sin(math.pi / 2 * m), UP, (146, 14, 26), W.BLUE if h else A)
    w.part = "box"
    for m in range(-1, 2):
        for j in range(-1, 2):
            w.plate(c + UP * 58 + F * 51 * m + S * 51 * j, UP, F, (49, 13, 49), A if (m + j) % 2 else W.BLUE)
    b0 = c + UP * 64
    top = giant(w, b0, UP, F, 0.92, B, C, ([(-62, 236, 10), (-128, 262, 40), (-152, 330, 66)], [(62, 236, 10), (128, 214, 70), (104, 248, 152)]), (0.8, 0.0))
    for m in range(4):                                            # the stick
        w.part = "stick"
        w.plate(b0 + (S * -152 + UP * 330 + F * 66) * 0.92 + W.unit(UP + S * 0.5 + F * 0.2) * (26 + 34 * m), F, W.unit(UP + S * 0.5 + F * 0.2), (11 - 2 * m, 11 - 2 * m, 34), W.BLUE)
    for m in range(5):                                            # tails
        for q in (-1, 1):
            w.part = "tails"
            w.plate(b0 - F * (108 + 5 * m) * 0.92 + S * 24 * q + UP * (170 - 34 * m), -F, UP, (39, 11, 35), C)
    for m in range(9):                                            # hair, it was up already
        a = math.pi * (m / 8 - 0.5)
        o = S * math.sin(a) + UP * math.cos(a)
        w.part = "tails"
        w.plate(top + UP * 58 + o * 76 - F * 10, W.unit(o), W.unit(o - F * 0.4), (15, 10, 43), W.BLUE)
    for i in range(24):                                           # row A have been here before
        a = -1.25 + 2.5 * (i % 12) / 11
        e = 1.02 + 0.24 * (i // 12)
        o = F * math.cos(a) + S * math.sin(a)
        d = W.unit(UP * math.cos(e) + o * math.sin(e))
        f = turned(d, UP)
        p = d * (R + 16)
        w.part = "folk"
        person(w, p, d, f, (A, B, W.BLUE, C)[i % 4], (C, A, B, W.BLUE)[i % 4], (1.5, 2.9) if i % 2 else (0.4, 0.4), 1.05)
        if i % 2:
            s = np.cross(d, f)
            w.part = "brolly"
            hoop(w, p + d * 150 + s * 14, d, f, 34, 8, 41, 8, ((C, B, A)[i // 2 % 3], W.BLUE), tilt=1.15)
            w.plate(p + d * 128 + s * 14, f, d, (6, 6, 44), W.BLUE)
    for i in range(33):                                           # it comes down as well
        a = 2.399 * i
        th = -1.42 + 2.84 * 5 / 7
        o = F * math.cos(th) + S * math.sin(th)
        q = o * (352 + 7.2 * i * math.cos(a) * 0.5) + np.cross(UP, o) * 5.0 * i * math.sin(a) + UP * (R + 330 - 5.0 * i)
        if float(np.linalg.norm(q)) < R + 60:
            continue
        w.part = "drop"
        w.plate(q, F, W.unit(UP + S * 0.1 * math.sin(a)), (9, 9, 25), A if i % 2 else W.BLUE)

    def clear(d1, x, z):
        return d1 @ UP > 0.22 and d1 @ F > -0.1 or d1 @ UP > 0.8

    def put(k, d1, x, z):                                         # the rest of the field, tuning up
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if k % 4 == 0:
            for h in range(3):
                w.part = "cone"
                hoop(w, c1 + d1 * (12 + 24 * h), d1, f1, 48 - 11 * h, max(5, 9 - 2 * h), 27, 12, ((B, C)[k // 4 % 2], (B, C)[k // 4 % 2], W.BLUE), tilt=0.4, off=h % 2)
            for h in range(3):
                w.part = "steam"
                hoop(w, c1 + d1 * (92 + 27 * h) + s1 * 6 * h, d1, f1, 13 + 7 * h, 5 + h, 21, 9, (A, W.BLUE), tilt=0.1, off=h % 2)
        elif k % 4 == 2:                                          # pools, with the hot part in the middle
            for m, r in enumerate((15, 40, 63)):
                w.part = "pool"
                hoop(w, c1 + d1 * (6 + 5 * m), d1, f1, r, (4, 8, 12)[m], 10, 23, ((A,), (A, W.BLUE), (C, C, B))[m], tilt=0)
        else:
            for m in range(4):
                a = 2.399 * m + k
                o = f1 * math.cos(a) + s1 * math.sin(a)
                w.part = "rock"
                for h in range(2):
                    w.plate(c1 + o * 37 + d1 * (13 + 21 * h), W.unit(d1 + o * 0.3), W.unit(o + s1 * 0.4), (34 - 12 * h, 20, 36 - 12 * h), C if h == 0 or m % 2 else W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (B if (i // 3 + h // 2) % 3 else A) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "drop", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="clock")
    land.first(w, "face", "stick", "hand", "cheek", "tails", "lip", "steam", "brolly", "drop", "plume", "giant", "box", "cone", "folk", "rock", "pool", "land", "core", "core")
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
    "whole": look(P(830, -330, 470), P(120, 60, 170), 100, UP),
    "choir": look(P(-230, -150, 470), P(250, 40, 70), 108, UP),
    "baton": look(P(330, -120, 330), P(-90, 0, 300), 106, UP),
    "early": look(P(150, 0, 400), P(200, 300, 260), 106, UP),
    "row": look(P(690, -210, 130), P(260, 40, 100), 106, UP),
    "over": look(P(40, 0, 760), P(90, 30, 90), 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Steam", "cytoplasm": ("Puddle", "clumps"), "sky": "Thatsnotoneofus"}
FLORA = [
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wasp", "Charge", 4), ("Dynastes", "Mass", 4), ("Alucita", "Time", 4), ("Equus", "Space", 2), ("OrchidMantis", "Charge", 4))]
HIVES = []

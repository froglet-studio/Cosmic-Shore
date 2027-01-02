"""a lift for boats made of two giants taking turns to stand up
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "giantslock"
SEED = 4756
NAME = "Your Turn, I Think"
DESCRIPTION = "There are two giants under this canal, back to back, and each one has got a bit of water on their head. When a boat comes one of them stands up and the other one sits down. They have been doing it since they were young. They do not look, but they always know."
ORIGIN = {
    "maker": "two brothers, who were good at taking turns",
    "today": "a canal, and nobody to say when",
    "needs": "a boat, every now and again",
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


def rise(d):
    return R + 12


HIGH, LOW = 430, 262


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def limb(w, a, b, r, hue, part="limb", m=9):
    v = W.unit(b - a)
    L = float(np.linalg.norm(b - a))
    n = max(2, int(round(L / 36)))
    ref = UP if abs(v @ UP) < 0.8 else S
    for i in range(n):
        w.part = part
        hoop(w, a + v * L * (i + 0.5) / n, v, ref, r, m, L / n * 0.96, 14, (hue, hue, W.BLUE), tilt=0)


def giant(w, e, top, hue, hat):
    """they do not look"""
    x0 = 128 * e
    head = top - 62
    hip = 156 if top > 380 else 44
    neck = head - 44
    for h in range(int((neck - hip) // 38)):
        q = h / max(1, (neck - hip) // 38 - 1)
        w.part = "chest"
        hoop(w, P(x0, 0, hip + 20 + 38 * h), UP, F, 66 + 16 * q, 13, 36, 15, (hue, hue, hue, W.BLUE), tilt=0.05)
    for i in range(5):
        a = -1.05 + 2.1 * i / 4
        w.part = "head"
        hoop(w, P(x0 + 6 * e, 0, head + 44 * math.sin(a)), UP, F, 52 * math.cos(a) + 5, 11, 26, 14, (W.BLUE, C) if i % 2 else (C,), tilt=-a * 0.8)
    g = F * e
    for k in (-1, 1):
        w.part = "eye"
        w.plate(P(x0 + 64 * e, 21 * k, head + 9), g, UP, (17, 13, 20), W.BLUE)
        w.plate(P(x0 + 71 * e, 21 * k + 3, head + 8), g, UP, (8, 9, 9), B)
        w.plate(P(x0 + 64 * e, 21 * k, head + 27), g, W.unit(S * k + UP * 0.2), (8, 14, 24), hat)
    for k in range(-2, 3):
        w.part = "beard"
        for h in range(2 + (abs(k) < 2)):
            w.plate(P(x0 + (62 - 4 * abs(k)) * e, 16 * k, head - 26 - 21 * h), g, UP, (15, 13, 20), hat)
    for k in (-1, 1):
        foot = P(x0 + (28 if top > 380 else 158) * e, 66 * k, 14)
        if top > 380:                                             # stood up
            limb(w, P(x0, 44 * k, hip), foot + UP * 20, 31, B if hue != B else A)
        else:                                                     # sat down
            knee = P(x0 + 124 * e, 70 * k, 128)
            limb(w, P(x0 + 20 * e, 46 * k, hip + 16), knee, 31, B if hue != B else A)
            limb(w, knee, foot + UP * 24, 27, B if hue != B else A)
        w.part = "boot"
        w.plate(foot + g * 24 + UP * 8, UP, g, (52, 32, 84), hat)
        sh = P(x0, 84 * k, neck - 20)                             # both hands on it
        el = P(x0 + 26 * e, 172 * k, neck + 6)
        hand = P(x0, 138 * k, top - 8)
        limb(w, sh, el, 22, hue)
        limb(w, el, hand, 19, hue)
        w.part = "hand"
        w.plate(hand + UP * 2, S * k, UP, (46, 18, 36), C)


def trough(w, e, top, boat):
    """a bit of water on its head"""
    x0 = 128 * e
    for i in range(-3, 4):
        for j in range(-3, 4):
            w.part = "tray"
            w.plate(P(x0 + 33 * i, 42 * j, top + 6), UP, F, (41, 13, 32), B if (i + j) % 3 else W.BLUE)
            if abs(j) < 3:
                w.part = "water"
                w.plate(P(x0 + 33 * i, 42 * j, top + 40), UP, F, (41, 9, 32), A if (i + 2 * j) % 5 else W.BLUE)
        for k in (-1, 1):
            w.part = "tray"
            w.plate(P(x0 + 33 * i, 142 * k, top + 36), S, UP, (32, 14, 52), B)
    for k in (-1, 1):
        for j in range(-3, 4):
            w.part = "tray"
            w.plate(P(x0 + 119 * k, 42 * j, top + 36), F, UP, (41, 12, 52), C if j % 2 else W.BLUE)
    if boat:
        c = P(x0, 0, top + 46)
        ship(w, c, UP, S, C)


def ship(w, c, d, f, hue):
    """a long thin one, with flowers on"""
    s = np.cross(d, f)
    for i in range(6):
        b = 34 if 0 < i < 5 else 20
        for e in (-1, 1):
            w.part = "boat"
            w.plate(c + f * 36 * (i - 2.5) + s * b * e + d * 19, W.unit(s * e - d * 0.2), f, (34, 11, 35), hue if i % 3 else W.BLUE)
        if 1 <= i <= 4:
            for e in (-1, 1):
                w.part = "cabin"
                w.plate(c + f * 36 * (i - 2.5) + s * 24 * e + d * 50, s, f, (26, 9, 34), W.BLUE if i % 2 else A)
            w.plate(c + f * 36 * (i - 2.5) + d * 68, d, f, (58, 9, 35), B)
    for k in range(3):
        w.part = "flower"
        w.plate(c + f * (34 * k - 34) + d * 80 + s * 9 * (-1) ** k, d, f, (14, 14, 14), C if hue != C else A)
    w.part = "folk"
    person(w, c - f * 104 + d * 10, d, f, B, C, (1.2, 0.8), 0.66)


def lock(w):
    giant(w, 1, HIGH, B, A)
    giant(w, -1, LOW, C, B)
    trough(w, 1, HIGH, True)
    trough(w, -1, LOW, False)
    # the canal comes in low at the back, and goes away high at the front
    for i in range(12):
        for j in range(-2, 3):
            x = 268 + 40 * i
            w.part = "high"
            if j in (-2, 2):
                w.plate(P(x, 40 * j, HIGH + 34), S, F, (50, 14, 39), C if i % 3 else W.BLUE)
            else:
                w.plate(P(x, 40 * j, HIGH + 26), UP, F, (39, 13, 39), A if (i + j) % 4 else W.BLUE)
        for k in (-1, 1):
            w.part = "high"
            w.plate(P(268 + 40 * i, 80 * k, HIGH + 2), UP, F, (34, 12, 39), B)
    for i in range(4):                                            # on arches
        x = 290 + 130 * i
        d = W.unit(P(x, 0, 0) - UP * 0)
        for k in (-1, 1):
            z0 = float(math.sqrt(max(0.0, (R + 14) ** 2 - x * x)) - R - 14)
            n = int((HIGH - z0) // 44)
            for h in range(n):
                w.part = "pier"
                w.plate(P(x, 62 * k, z0 + 22 + 44 * h), F, UP, (34, 34, 42), W.BLUE if h % 4 == 3 else C)
    ship(w, P(470, 0, HIGH + 34), UP, F, B)
    for i in range(30):                                           # the low one, round the back
        t = -0.66 - 0.071 * i
        for j in range(-2, 3):
            c, d, f, s = at_(t, 40 * j + 30 * math.sin(2.2 * t), 6)
            w.part = "low"
            if j in (-2, 2):
                w.plate(c + d * 14, s, f, (34, 14, 0.071 * R * 0.97), C if i % 3 else W.BLUE)
            else:
                w.plate(c + d * 4, d, f, (39, 12, 0.071 * R * 0.97), A if (i + j) % 4 else W.BLUE)
    for i, y in enumerate((232, 186, 134, 76)):                   # and up to him, by steps
        for j in (-1, 0, 1):
            w.part = "step"
            w.plate(P(-290 - 38 * i, 44 * j, y + 20 - 20 * i), UP, F, (43, 16, 38), A if j else W.BLUE)
    for k in range(3):
        t = -1.1 - 0.42 * k
        c, d, f, s = at_(t, 30 * math.sin(2.2 * t), 16)
        ship(w, c, d, f, (C, B, C)[k])
    for k in range(7):                                            # having their lunch on the bank
        c, d, f, s = at_(-0.78 - 0.17 * k, (138 + 14 * math.sin(k)) * (-1) ** k, 2)
        w.part = "folk"
        person(w, c, d, W.unit(-s * (-1) ** k), (B, A, W.BLUE)[k % 3], (C, C, A)[k % 3], (0.9, 0.9), 0.9)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -2.9 < t < 1.2 and abs(y) < 130 or abs(t) < 0.75 and abs(y) < 230

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 3 % 3], (B, C, C)[k // 3 % 3], 1 + k % 2, 0.95, A)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (62 + 27 * h), d, f, (25, 34, 22)[h], (6, 8, 6)[h], 27, 12, ((B, C)[k % 2], (B, C)[k % 2], W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 24, f, d, (12, 12, 46), W.BLUE)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -2.85 < t < -0.62 and abs(y - 30 * math.sin(2.2 * t)) < 96:
            return None
        return ("land", ((B if d @ S > 0 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(6 * lat) > 0.2 else ((W.BLUE if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lock(w)
    rest(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="pot")
    land.first(w, "eye", "flower", "beard", "hand", "folk", "boot", "cabin", "boat", "step", "head", "limb", "chest", "water", "tray", "pier", "high", "low", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(S * 940 + UP * 860 + F * 160, UP * 640 + F * 40, 106, UP),
    "low": look(at_(-1.05, 40, 250)[0], P(-120, 0, 200), 106, at_(-0.7)[1]),
    "high": look(P(620, -260, 700), P(140, 0, 430), 100, UP),
    "heads": look(P(-30, 520, 330), P(0, 0, 250), 98, UP),
    "canal": look(at_(-2.75, 20, 170)[0], at_(-1.7, 0, 40)[0], 106, at_(-2.2)[1]),
    "face": look(P(-430, -240, 330), P(-60, 0, 230), 100, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bulrushes", "cytoplasm": ("Pond", "layers"), "sky": "Onthree"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Frogspawn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aix", "Space", 4), ("Beaver", "Mass", 2), ("Heron", "Charge", 4), ("Gharial", "Time", 2), ("Calopteryx", "Time", 4))]
HIVES = []

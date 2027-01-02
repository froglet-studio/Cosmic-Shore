"""The world is a jumper, it has been worn a great deal, and somebody is darning it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "jumperwithholes"
SEED = 4637
NAME = "Nobody Has Been Cold Since April"
DESCRIPTION = "There are three holes, and you can see the core through them. The moths did one, and the other two were elbows. An old lady goes round with a needle as long as a ship and wool in the wrong colour. The sheep stand on it and look at it as if they knew it. One end has come loose, and a cat has it, and it is going round the back very quickly. The villages are the bobbles. Fly in at one elbow and out at the other, and along the loose end to the cat."
ORIGIN = {
    "maker": "an aunt",
    "today": "one jumper, with somebody in it",
    "needs": "wool, but not that colour",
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


SH = 598                                                          # how far out the wool is


def rise(d):
    return SH + 9


HOLES = [(W.unit(UP * 0.8 + F * 0.62), 0.33), (W.unit(-UP * 0.1 + S * 0.9 - F * 0.42), 0.36), (W.unit(-F * 0.72 - UP * 0.6 - S * 0.25), 0.27)]


def torn(d):
    """how far outside the nearest hole, in radians, a bit ragged"""
    best = 9.0
    for h, r in HOLES:
        a = math.acos(max(-1.0, min(1.0, d @ h)))
        f = turned(h, F + S * 0.3)
        q = math.atan2(d @ np.cross(h, f), d @ f)
        best = min(best, a - r - 0.03 * math.sin(5 * q) - 0.02 * math.sin(11 * q + 1))
    return best


def pattern(row, j):
    k = row % 13
    if k in (0, 12):
        return C
    if k in (2, 10):
        return B if j % 2 else W.BLUE
    if k in (4, 5, 6, 7, 8):                                      # somebody could do reindeer, but not legs
        return W.BLUE if (j % 6) in (abs(k - 6), 5 - abs(k - 6)) else B
    return A


def wool(w):
    n = 37
    for i in range(n):
        lat = -1.40 + 2.80 * (i + 0.5) / n
        m = max(6, int(math.tau * math.cos(lat) * SH / 50))
        for j in range(m):
            q = math.tau * (j + 0.5) / m
            d = UP * math.sin(lat) + (F * math.cos(q) + S * math.sin(q)) * math.cos(lat)
            if torn(d) < 0:
                continue
            up = W.unit(UP - d * (UP @ d))
            s = np.cross(d, up)
            wide = math.tau * math.cos(lat) * SH / m
            w.part = "wool"
            for e in (-1, 1):
                w.plate(d * SH + s * wide * 0.245 * e, W.unit(d + s * 0.13 * e), W.unit(up + s * 0.42 * e), (wide * 0.44, 12, 2.8 * SH / n * 0.84), pattern(i, j))
            if (i + j) % 3 == 0:
                w.sow(d * (SH + 9), d, (W.BED, W.CLIMB, W.LEDGE)[j % 3])
    w.part = "fray"                                               # and it is getting bigger
    for h, r in HOLES:
        f = turned(h, F + S * 0.3)
        s = np.cross(h, f)
        for j in range(26):
            q = math.tau * j / 26
            o = f * math.cos(q) + s * math.sin(q)
            a = r + 0.03 * math.sin(5 * q) + 0.02 * math.sin(11 * q + 1)
            d = W.unit(h * math.cos(a) + o * math.sin(a))
            g = W.unit(-o + h * 0.25 * math.sin(3 * j))
            for k in range(1 + (j * 5) % 3):
                w.plate(d * (SH - 7 - 9 * k * k) + g * (6 + 25 * k), turned(g, h), W.unit(g - d * 0.3 * k), (9, 9, 26), (A, C, B)[j % 3])


def darn(w):
    """in the wrong colour"""
    h, r = HOLES[0]
    f = turned(h, F)
    s = np.cross(h, f)
    w.part = "darn"
    c = h * (SH - 4) - h * (1 - math.cos(r)) * SH
    L = math.sin(r) * SH
    for i in range(9):
        x = -L * 0.88 + 1.76 * L * i / 8
        half = math.sqrt(max(0.0, L * L - x * x)) + 12
        m = max(2, int(2 * half / 43))
        for j in range(m):
            z = -half + 2 * half * (j + 0.5) / m
            w.plate(c + f * x + s * z + h * 10 * (1 if (i + j) % 2 else -1), h, s, (13, 8, 2 * half / m * 0.93), C)
    for i in range(4):                                            # she has got as far as here
        z = -L * 0.82 + 0.23 * L * i
        half = math.sqrt(max(0.0, L * L - z * z)) + 8
        m = max(2, int(2 * half / 43))
        for j in range(m):
            x = -half + 2 * half * (j + 0.5) / m
            w.plate(c + f * x + s * z + h * 27, h, f, (13, 8, 2 * half / m * 0.93), W.BLUE if i % 2 else C)
    w.part = "needle"
    a = c + s * L * 0.18 - f * 60 + h * 20
    v = W.unit(f * 0.55 + h * 0.75 + s * 0.3)
    for i in range(9):
        w.plate(a + v * (24 + 38 * i), turned(v, h), v, (6 + 1.6 * i, 6 + 1.2 * i, 37), W.BLUE if i % 3 else B)
    hoop(w, a + v * 376, np.cross(v, W.unit(np.cross(v, h))), v, 21, 8, 16, 9, (W.BLUE,))
    w.part = "yarn"
    b = a + v * 376
    e = W.unit(c - s * L * 0.55 + f * L * 0.9 - b)
    for i in range(9):
        u = (i + 0.5) / 9
        q0 = b + (c - s * L * 0.55 + f * L * 0.9 - b) * (i / 9) + h * 74 * math.sin(math.pi * i / 9)
        q1 = b + (c - s * L * 0.55 + f * L * 0.9 - b) * ((i + 1) / 9) + h * 74 * math.sin(math.pi * (i + 1) / 9)
        w.plate((q0 + q1) / 2, turned(W.unit(q1 - q0), h), q1 - q0, (9, 9, float(np.linalg.norm(q1 - q0)) * 0.88), C)
    w.part = "aunt"                                               # she can hear it going behind her
    d = W.unit(h * math.cos(r + 0.13) - (s * 0.75 - f * 0.65) * math.sin(r + 0.13))
    g = W.unit(h * SH - d * SH)
    person(w, d * (SH + 12), d, W.unit(g - d * (g @ d)), B, W.BLUE, (1.5, 2.5), 1.9)


def loose(w):
    """and a cat has it"""
    h = HOLES[1][0]
    P = []
    for i in range(41):
        q = 0.4 + 0.074 * i
        d = W.unit(UP * (0.05 + 0.2 * math.sin(2.1 * q)) + F * math.cos(q) + S * -math.sin(q))
        P.append(d * (SH + 24 + 9 * math.sin(3 * i)))
    w.part = "yarn"
    for a, b in zip(P, P[1:]):
        if torn(W.unit(a)) > 0.02:
            w.plate((a + b) / 2, W.unit(a), b - a, (12, 11, float(np.linalg.norm(b - a)) * 0.9), C)
    d = W.unit(P[0])
    f = W.unit(P[0] - P[2])
    f = W.unit(f - d * (f @ d))
    s = np.cross(d, f)
    c = d * (SH + 12) + f * 105
    w.part = "cat"
    g = -f
    for k in range(4):
        x = 30 * k - 45
        rr = (27, 31, 28, 20)[k]
        hoop(w, c - g * x + d * (56 + 6 * k), g, d, rr, 8, 29, 9, (B, B, W.BLUE))
    for x in (-44, 44):
        for e in (-1, 1):
            w.plate(c - g * x + s * 19 * e + d * 19, g, d, (13, 13, 36), W.BLUE if x < 0 else B)
    q = c + g * 74 + d * 46
    for y, rr in ((-14, 17), (3, 23), (19, 14)):
        hoop(w, q + d * y, d, g, rr, 7, 17, 8, (B, W.BLUE, B), tilt=0.4 * (y > 10) - 0.4 * (y < -10))
    for e in (-1, 1):
        w.plate(q + d * 37 + s * 13 * e, g, W.unit(d + s * 0.3 * e), (15, 6, 20), B)
    for k in range(6):
        w.plate(c - g * (70 + 13 * k) + d * (84 + 27 * k), s, W.unit(d - g * (0.9 - 0.25 * k)), (10, 10, 28), B if k % 2 else W.BLUE)
    w.part = "ball"                                               # it is mostly this by now
    o = c + f * 190 + d * 50
    for k in range(6):
        a = W.unit(d * math.cos(1.05 * k) + s * math.sin(1.05 * k) + f * 0.6 * math.sin(2 * k))
        hoop(w, o, a, turned(a, f), 47 + 5 * k, 11, 26, 9, (C,) if k % 2 else (C, C, W.BLUE))


def bobbles(w):
    def clear(d, x, z):
        return torn(d) < 0.13 or abs(d @ UP - (0.05 + 0.2 * math.sin(2.1 * math.atan2(-(d @ S), d @ F))) * 0.98) < 0.13 and 0 < math.atan2(-(d @ S), d @ F) < 3.6 or abs(d @ UP) > 0.93

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, B, C)[k // 3 % 3], (C, C, B)[k // 3 % 3], 1.0, 1, C if k // 3 % 3 != 2 else A)
        elif k % 3 == 1:                                          # they look at it as if they knew it
            w.part = "sheep"
            for q in range(2):
                g = W.unit(f * math.cos(2 * q + k) + s * math.sin(2 * q + k))
                o = c + s * (30 * q - 15) * 1.6
                hoop(w, o + d * 27, g, d, 15, 6, 30, 10, (W.BLUE,))
                w.plate(o + d * 34 + g * 26, d, g, (11, 12, 17), B)
                for e in (-1, 1):
                    w.plate(o + d * 8 + g * 9 * e, g, d, (7, 14, 13), B)
        else:
            w.part = "bobble"
            for h_, r in ((0, 20), (1, 27), (2, 17)):
                hoop(w, c + d * (12 + 20 * h_), d, f, r, 7, 20, 9, (C, B, W.BLUE) if k % 2 else (A, A, W.BLUE), tilt=(h_ - 1) * 0.6)
    spread(w, 130, clear, put)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if abs(math.sin(3 * q + 5 * lat)) < 0.3 else (W.BLUE if int(q * 6) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    darn(w)
    loose(w)
    bobbles(w)
    wool(w)
    core(w)
    air.fill(w, "scissors", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "aunt", "cat", "needle", "yarn", "darn", "fray", "ball", "sheep", "bobble", "window", "door", "house", "roof", "wool", "core", "core")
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
    "whole": look(HOLES[0][0] * 1120 + S * 560, HOLES[0][0] * 430, 104, UP),
    "darn": look(HOLES[0][0] * 830 - S * 190, HOLES[0][0] * 600 + S * 40, 104, F),
    "elbow": look(HOLES[1][0] * 850 + UP * 60, HOLES[1][0] * 480, 104, UP),
    "inside": look(HOLES[1][0] * 505, W.unit(HOLES[1][0] + F * 0.9) * 500, 108, HOLES[1][0]),
    "cat": look(W.unit(F * 0.92 - S * 0.02 + UP * 0.34) * 850, W.unit(F * 0.98 - S * 0.25 + UP * 0.12) * 620, 104, UP),
    "far": look(-F * 990 - S * 420 + UP * 130, -F * 330, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Shutitquickly", "cytoplasm": ("Button", "streams"), "sky": "Fifteenlove"}
FLORA = [
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Seal", "Mass", 2), ("Butterfly", "Space", 3), ("Fregata", "Charge", 4), ("FanWorm", "Time", 4), ("Siskin", "Mass", 4))]
HIVES = []

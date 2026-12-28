"""A town at the feet of a giant who has got a cold, just before he sneezes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "blessyou"
SEED = 4593
NAME = "He Has Got His Head Back"
DESCRIPTION = "He is a very nice giant and he always puts his hand up first so that they know. That is when the bell rings. The washing comes in and the cats come in, and everybody takes hold of the railings that they had put up specially, and the boats are tied on twice. Last time they lost the bandstand. He has got his head back and his eyes shut and his mouth is open. Fly up over the roofs and in between his fingers and his nose."
ORIGIN = {
    "maker": "somebody who left a window open on a mountain",
    "today": "one giant, one feather",
    "needs": "a very big handkerchief",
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


def rise(d):
    return R + 10 + 5 * math.sin(5 * (d @ X)) * math.cos(6 * (d @ Z))


# he is sitting behind the town, and he looks along F
def J(x, y, z):
    return G(x - 190, y, z)


def tube(w, P, r0, r1, m, cols, thick=13, long=None):
    """a limb, through the places P"""
    L = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]
    n = max(2, int(sum(L) / 40))
    for i in range(n):
        g = (i + 0.5) / n * sum(L)
        for k, l in enumerate(L):
            if g <= l or k == len(L) - 1:
                break
            g -= l
        v = W.unit(P[k + 1] - P[k])
        c = P[k] + v * g
        r = r0 + (r1 - r0) * (i + 0.5) / n
        hoop(w, c, v, UP if abs(v @ UP) < 0.9 else F, r, m, sum(L) / n * 0.96, thick, cols, off=0.5 * (i % 2))


LEAN = W.unit(UP - F * 0.34)                                      # his head is back


def giant(w):
    w.part = "coat"
    for h in range(8):
        y = 26 + 40 * h
        r = (178, 184, 180, 170, 158, 146, 130, 104)[h]
        hoop(w, J(-60 - 5 * h, y, 0), UP, F, r, 20, 39, 15, (B, B, W.BLUE, B) if h % 2 else (B,), off=0.5 * (h % 2))
    w.part = "button"
    for h in range(4):
        y = 66 + 62 * h
        r = (184, 178, 164, 140)[h]
        hoop(w, J(-60 - 8 * h + r + 14, y, 0), F, UP, 9, 6, 9, 10, (C,))
    w.part = "leg"                                                # one on each side of the town
    for e in (-1, 1):
        tube(w, [J(30, 62, 128 * e), J(190, 88, 232 * e), J(330, 32, 262 * e)], 62, 46, 12, (A, A, W.BLUE))
        w.part = "boot"
        for h in range(4):
            hoop(w, J(372, 30 + 26 * h - 28, 268 * e), UP, F, 52 - 5 * h, 11, 25, 12, (C, C, W.BLUE) if h == 3 else (C,), tilt=0.12)
        w.part = "leg"
    w.part = "head"
    c = J(-128, 430, 0)
    f = W.unit(F - LEAN * (F @ LEAN))
    s = np.cross(LEAN, f)
    H = lambda x, y, z: c + f * x + LEAN * y + s * z
    for h in range(9):
        a = math.pi * ((h + 0.5) / 9 - 0.5)
        r = 112 * math.cos(a)
        m = max(6, int(math.tau * r / 40))
        for j in range(m):
            q = math.tau * (j + 0.5 * (h % 2)) / m
            o = f * math.cos(q) + s * math.sin(q)
            x, y, z = r * math.cos(q), 120 * math.sin(a), r * math.sin(q)
            if x > 60 and abs(z) < 44 and -74 < y < -18:          # his mouth is open
                continue
            hair = (y > 56 and x < 74) or x < -52
            w.part = "hair" if hair else "head"
            w.plate(H(x, y, z) + (o * 9 if hair else o * 0), W.unit(o * math.cos(a) + LEAN * math.sin(a)), W.unit(LEAN * math.cos(a) - o * math.sin(a)), (math.tau * r / m * 0.95, 13, 39), (C if (j + h) % 3 else W.BLUE) if hair else A)
    w.part = "mouth"                                              # you can go right in
    for h in range(3):
        hoop(w, H(98 - 25 * h, -46, 0), f, LEAN, 44 - 7 * h, 11, 23, 9, (C, C, B)[h:h + 1])
    w.part = "nose"
    for h in range(4):
        hoop(w, H(116 + 21 * h, 10 - 4 * h, 0), W.unit(f - LEAN * 0.1), LEAN, (20, 27, 31, 22)[h], 9, 21, 10, (C, C, W.BLUE) if h == 0 else (C,), tilt=(0, 0, 0.1, 0.9)[h])
    w.part = "eye"                                                # and his eyes are shut
    for e in (-1, 1):
        for k in range(5):
            a = (k - 2) * 0.42
            w.plate(H(108 - 6 * abs(k - 2), 40 - 9 * math.cos(a), 46 * e + 25 * math.sin(a)), f, W.unit(s * math.cos(a) + LEAN * math.sin(a)), (9, 10, 14), W.BLUE)
        for k in range(3):
            w.plate(H(106, 70 + 4 * k * 1, (30 + 17 * k) * e), f, W.unit(s * e + LEAN * 0.3), (12, 12, 18), C)
        w.part = "ear"
        hoop(w, H(-6, 4, 119 * e), s, LEAN, 27, 8, 15, 11, (A, W.BLUE), tilt=0.2 * e)
        w.part = "eye"
    w.part = "arm"                                                # he always puts his hand up first
    tube(w, [J(-96, 316, 128), J(30, 262, 232), J(108, 372, 172)], 50, 36, 11, (B, B, W.BLUE))
    tube(w, [J(-96, 316, -128), J(10, 200, -214), J(96, 118, -176)], 50, 36, 11, (B, B, W.BLUE))
    w.part = "hand"
    p = J(128, 414, 142)
    n = W.unit(-F - S * 0.45 + UP * 0.15)
    u = W.unit(UP - S * 0.5 - n * (W.unit(UP - S * 0.5) @ n))
    t = np.cross(u, n)
    for i in range(3):
        for j in range(3):
            w.plate(p + u * (-22 + 28 * i) + t * (j - 1) * 29, n, u, (27, 17, 26), A)
    for j in range(4):
        for i in range(4):
            bend = 0.28 * i
            w.plate(p + u * (62 + 25 * i - 3 * i * i) + t * (j - 1.5) * 25 + n * 7 * i * i * 0.6, W.unit(n - u * bend), W.unit(u + n * bend), (19, 16, 24), A if i != 3 else W.BLUE)
    for i in range(3):
        w.plate(p + t * (-52 - 13 * i) + u * (2 + 22 * i) + n * 8, n, W.unit(u - t * 0.6), (20, 16, 25), A)
    p = J(112, 88, -166)
    for i in range(3):
        for j in range(3):
            w.plate(p + F * 27 * i + S * (j - 1) * 28 - UP * 3 * i, UP, F, (26, 17, 25), A)
    w.part = "hanky"                                              # there was not one big enough
    for i in range(5):
        for j in range(5):
            w.plate(J(168 + 33 * i, 64 - 11 * i + 7 * math.sin(i + 2 * j), -166 + 33 * (j - 2)), W.unit(UP + F * 0.3 * math.cos(i + 2 * j)), F, (31, 5, 31), W.BLUE if (i + j) % 2 else C)
    w.part = "feather"                                            # this is what did it
    for i in range(6):
        w.plate(J(150, 520 + 9 * i, -60 + 13 * i), W.unit(F + UP * 0.3), W.unit(S + UP * 0.6), (22 - 2 * i, 5, 13), W.BLUE if i % 2 else A)


def town(w):
    w.part = "railing"                                            # that they had put up specially
    for k in range(26):
        q = math.tau * k / 26
        x, z = 138 + 104 * math.cos(q), 124 * math.sin(q)
        w.plate(G(x, 30, z), F * math.cos(q) + S * math.sin(q), UP, (8, 8, 44), C)
        w.plate(G(x, 54, z), UP, W.unit(-F * math.sin(q) * 104 + S * math.cos(q) * 124), (8, 8, 27), C if k % 2 else A)
        if k % 3 == 1:
            w.part = "townsman"                                   # holding on, all of them
            o = W.unit(F * math.cos(q) + S * math.sin(q))
            person(w, G(x, 8, z) + o * 30, UP, -o, (B, C, A)[k % 9 // 3], (C, A, B)[k % 9 // 3], (1.45, 1.45), 0.74)
            w.part = "railing"
    w.part = "bell"
    c = G(138, 8, 0)
    for e in (-1, 1):
        for h in range(3):
            w.plate(c + S * 42 * e + UP * (22 + 40 * h), S, UP, (14, 14, 38), B)
    w.plate(c + UP * 136, UP, S, (16, 14, 108), C)
    for h in range(4):
        hoop(w, c + UP * (112 - 15 * h) + F * 5 * h, W.unit(UP - F * 0.3), F, 11 + 5 * h, 8, 16, 7, (C,), tilt=0.2)
    person(w, c + F * 50, UP, -F, C, B, (2.7, 2.5), 0.7)
    w.part = "washing"
    n = 0
    for x0, z0, x1, z1 in ((268, -96, 330, 90), (20, 190, 170, 186)):
        a, b = G(x0, 96, z0), G(x1, 96, z1)
        v = W.unit(b - a)
        for i in range(7):
            p = a + (b - a) * (i + 0.5) / 7
            n += 1
            w.plate(p - UP * 20 + F * 4 * math.sin(i), W.unit(np.cross(v, UP)), UP, (20, 5, 32), (W.BLUE, C, A)[i % 3])
        stick(w, a, b, 5, 5, W.BLUE)
        for e in (a, b):
            w.plate(e - UP * 42, F, UP, (9, 9, 92), B)

    def clear(d, x, z):
        p = d * (BASE / max(0.2, d @ UP)) if d @ UP > 0.2 else d * 9999
        a, b = p @ F, p @ S
        return (-470 < a < 262 and abs(b) < 330 and not (a > 20 and abs(b) < 10)) or (abs(b) < 150 and 0 < a < 350)

    def put(k, d, x, z):
        f = turned(d, -F + UP * 0.2)
        if k % 7 == 6:
            c = d * rise(d)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 32), (2, 20)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            return
        home(w, d, f, (B, W.BLUE, C)[k % 3], (C, C, A)[k % 3], 1.0, 1 + k % 3 % 2 + (k % 5 == 0), C if k % 3 != 2 else A)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        return ("street", (B, W.BLUE, B, C)[(i + 2 * h) % 4], (i + h) % 3 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if int(q * 2) % 2 else A, 0) if abs(math.sin(3 * lat + q)) < 0.2 else (B if int((lat + 2) * 5) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    giant(w)
    town(w)
    core(w)
    air.fill(w, "leaf", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="house")
    land.first(w, "button", "eye", "feather", "nose", "mouth", "hand", "ear", "head", "hair", "arm", "coat", "boot", "leg", "hanky", "townsman", "railing", "bell", "washing", "window", "house", "roof", "tree", "street", "core", "core")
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
    "whole": look(F * 960 - S * 520 + UP * 1010, UP * 790, 104, UP),
    "face": look(G(250, 560, -170), G(-300, 440, 10), 104, UP),
    "mouth": look(G(-60, 440, -20), G(-330, 420, 0), 108, UP),
    "town": look(G(330, 150, 60), G(-190, 330, 0), 106, UP),
    "bell": look(G(271, 115, -21), G(120, 90, -10), 106, UP),
    "far": look(-F * 760 + S * 760 + UP * 820, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Pappus", "streams"), "sky": "Gauze"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 4), ("Platypus", "Charge", 3), ("Hornet", "Mass", 4), ("Penguin", "Time", 3), ("Lepas", "Time", 4))]
HIVES = []

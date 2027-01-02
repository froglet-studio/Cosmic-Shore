"""Everybody's front garden is on the roof because the street has been let to a river.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverlodger"
SEED = 4672
NAME = "It Is Only Till March"
DESCRIPTION = "They signed for it. It is a quiet river and pays by the week. The lawn mowers go up in the lift. A man waters the roses off the edge and it rains on the postman, who has a boat. They have got used to stepping out of the bedroom window. The fish look in at the ground floor and there is a table laid for them. The road signs are still up and it does twenty. Somebody has asked if it could keep the noise down over the weir. The swans have been given a key. Fly down the river between the front doors, under the bridges of planks, and up over the gardens."
ORIGIN = {
    "maker": "the landlord, and it was in writing",
    "today": "one river, by the week",
    "needs": "somebody to speak to it about the weir",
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


T0, T1 = -1.9, 1.9


def rise(d):
    return R + 9 + 6 * math.sin(6 * (d @ X)) * math.cos(6 * (d @ Z)) * smooth(210, 300, abs(math.asin(max(-1.0, min(1.0, d @ S))) * R))


def deep(t):
    """it is a quiet one, up to there"""
    return 40 + 52 * smooth(0.98, 0.86, t)


def river(w):
    n = 78
    for i in range(n):
        t = T0 + (T1 - T0) * (i + 0.5) / n
        L = (T1 - T0) / n * (R + 80) * 0.96
        for j in range(5):
            z = 34 * (j - 2)
            y = deep(t) + 4 * math.sin(9 * t + j)
            p, d, f, s = at_(t, z, y)
            slope = (deep(t + 0.01) - deep(t - 0.01)) / 0.02 / (R + 60)
            w.part = "river"
            w.plate(p, W.unit(d - f * slope), W.unit(f + d * slope), (32.5, 8, L * math.sqrt(1 + slope * slope)), (A if (i * 2 + 3 * j) % 7 else W.BLUE) if abs(slope) < 0.3 else (W.BLUE if (i + j) % 2 else A))
    w.part = "foam"
    for i in range(26):
        p, d, f, s = at_(1.02 + 0.05 * math.sin(3 * i), 6.2 * (i - 13), 52 + 9 * math.cos(5 * i))
        w.plate(p, W.unit(d + f * math.sin(i)), s, (13, 10, 13), W.BLUE)


def terrace(w):
    """and the gardens are on the top"""
    k = 0
    for i in range(17):
        t = T0 + 0.1 + 0.2313 * i * 0.97
        for e in (-1, 1):
            k += 1
            p, d, f, s = at_(t, 138 * e, 0)
            n = -s * e
            hue, tile = (B, C, B, W.BLUE, C)[k % 5], (C, W.BLUE, C, B, B)[k % 5]
            tall = 3 + (k * 3) % 2
            for h in range(tall):
                y = 24 + 47 * h
                for g in (-1, 1):
                    win = h > 0 or g * e > 0
                    w.part = "pane" if win else "door"
                    w.plate(p + n * 33 + f * 23 * g + d * (y + 1), n, d, (21, 5, 28 if win else 40), C if hue != C else A)
                    w.part = "house"
                    w.plate(p + n * 26 + f * 23 * g + d * y, n, d, (46, 9, 45), hue)
                    w.plate(p - n * 26 + f * 23 * g + d * y, n, d, (46, 9, 45), hue if h % 2 else W.BLUE)
                    w.plate(p + f * 46 * g + d * y, f, d, (44, 8, 45), hue)
            top = p + d * (47 * tall + 6)
            w.part = "lawn"
            for g in (-1, 1):
                w.plate(top + f * 24 * g, d, f, (68, 11, 47), A if (k + (g > 0)) % 4 else W.BLUE)
            w.part = "hedge"
            for g in (-1, 1):
                w.plate(top + f * 46 * g + d * 16, f, n, (24, 9, 66), A)
            w.plate(top - n * 32 + d * 14, n, f, (19, 8, 84), tile)
            kind = k % 5
            w.part = "garden"
            if kind == 0:                                         # off the edge, and on to the postman
                w.part = "man"
                person(w, top + n * 14 + d * 5, d, n, W.BLUE, C, (1.2, 1.2), 0.8)
                w.part = "drip"
                for h in range(6):
                    w.plate(top + n * (42 + 3 * h) + d * (44 - 24 * h), f, d, (4, 4, 14), A)
            elif kind == 1:
                for g in range(4):
                    q = top + f * (22 * g - 33) + n * 20
                    w.plate(q + d * 15, f, d, (5, 5, 20), A)
                    hoop(w, q + d * 31, d, f, 9, 5, 13, 6, (C if g % 2 else B,), tilt=0.6)
            elif kind == 2:                                       # they go up in the lift
                w.plate(top + d * 18, d, f, (24, 16, 32), C)
                w.plate(top + d * 14 - f * 20, f, n, (14, 14, 32), W.BLUE)
                for g in (-1, 1):
                    w.plate(top + d * 32 + f * 34 + n * 11 * g, n, W.unit(f + d * 0.8), (5, 5, 42), W.BLUE)
            elif kind == 3:
                w.plate(top + d * 17 + n * 4, f, d, (12, 12, 26), C)
                hoop(w, top + d * 48 + n * 4, d, f, 24, 7, 25, 9, (A, A, W.BLUE), tilt=-0.3)
                hoop(w, top + d * 70 + n * 4, d, f, 17, 7, 19, 9, (A,), tilt=0.6)
            else:
                for g in (-1, 1):
                    w.plate(top + d * 26 + f * (22 * g), f, d, (34, 6, 40), B)
                w.plate(top + d * 52, d, f, (42, 7, 58), C)


def afloat(w):
    for i in range(8):                                            # planks, and you step out of the window
        t = -1.72 + 0.3478 * i
        p, d, f, s = at_(t + 0.115, 0, 166)
        w.part = "plank"
        for j in range(6):
            w.plate(p + s * (36 * j - 90) - d * 5 * math.cos((j - 2.5) / 1.6), d, s, (31, 6, 34), C if j % 2 else W.BLUE)
        w.part = "man"
        if i % 2:
            person(w, p + s * 20 * math.sin(3 * i), W.unit(d), s * (-1) ** (i // 2), (A, B, W.BLUE)[i % 3], (B, C, A)[i % 3], (0.4, 2.2), 0.82)
    for i in range(9):
        t = -1.6 + 0.29 * i
        if t > 0.8:
            continue
        p, d, f, s = at_(t, 34 * math.sin(2 * i + 1), deep(t) + 9)
        w.part = "boat"
        g = f if i % 2 else -f
        for e in (-1, 1):
            w.plate(p + d * 11 + s * 14 * e, W.unit(s * e - d * 0.5), g, (24, 7, 76), (C, B)[i % 2])
        w.plate(p + d * 3, d, g, (20, 6, 64), W.BLUE)
        w.part = "man"
        person(w, p + d * 6, d, g, (W.BLUE, A)[i % 2], C if i % 2 else B, (1.2, 1.2), 0.78)
    for i in range(7):                                            # they have been given a key
        p, d, f, s = at_(1.15 + 0.09 * i, 40 * math.sin(2.2 * i), deep(1.3) + 11)
        w.part = "swan"
        w.plate(p + d * 9, d, f, (22, 19, 38), W.BLUE)
        for h in range(3):
            w.plate(p + d * (24 + 15 * h) + f * (20 + 3 * h), s, W.unit(d + f * 0.2), (8, 8, 16), W.BLUE)
        w.plate(p + d * 62 + f * 32, d, f, (10, 9, 17), W.BLUE)
        w.plate(p + d * 60 + f * 44, d, f, (7, 6, 10), C)
    for i in range(6):                                            # and it does twenty
        t = -1.5 + 0.56 * i
        e = (-1) ** i
        p, d, f, s = at_(t, 88 * e, 0)
        w.part = "sign"
        for h in range(4):
            w.plate(p + d * (20 + 36 * h), f, d, (6, 6, 34), W.BLUE)
        hoop(w, p + d * 168, f, d, 19, 8, 15, 7, (B,), tilt=9)
        for g in range(2):
            w.plate(p + d * 168 + s * (9 * g - 5), f, d, (5, 6, 17), C)
    for i in range(24):                                           # there is a table laid for them
        t = T0 + 0.12 + 0.114 * i
        if t > 0.85:
            continue
        p, d, f, s = at_(t, 66 * math.sin(2.4 * i), 26 + 24 * ((i * 0.37) % 1))
        w.part = "fish"
        g = f * (-1) ** i
        w.plate(p, s, g, (15, 7, 28), C if i % 3 else B)
        w.plate(p - g * 19, s, d, (12, 5, 17), C if i % 3 else B)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return T0 - 0.2 < t < T1 + 0.2 and abs(z) < 215

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 0:
            home(w, d, f, (W.BLUE, B)[k // 4 % 2], C, 0.95, 1, C)
        else:                                                     # this is where it used to live
            w.part = "reed" if k % 4 == 1 else "tree"
            if k % 4 == 1:
                for h in range(6):
                    a = 2.4 * h
                    o = f * math.cos(a) + np.cross(d, f) * math.sin(a)
                    w.plate(c + o * 7 * math.sqrt(h + 1) + d * 34, o, W.unit(d + o * 0.15), (7, 5, 62), C if h % 2 else B)
            else:
                w.plate(c + d * 14, f, d, (10, 10, 26), C)
                for h, r in ((0, 24), (1, 31), (2, 19)):
                    hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if T0 < t < T1 and abs(z) < 86:
            return ("road", B if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (C, B, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A if int(q * 20) % 6 else W.BLUE, 0) if abs(lat - 0.2 * math.sin(2 * q)) < 0.3 else ((C if int((lat + 2) * 5) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    afloat(w)
    terrace(w)
    river(w)
    rest(w)
    core(w)
    air.fill(w, "pot", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="house")
    land.first(w, "drip", "fish", "swan", "man", "boat", "sign", "garden", "plank", "pane", "door", "hedge", "lawn", "house", "foam", "river", "window", "roof", "reed", "tree", "road", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 740 - F * 240, UP * 460, 104, UP),
    "street": look(at_(-1.75, 0, 134)[0], at_(-0.9, 0, 96)[0], 106, at_(-1.3)[1]),
    "gardens": look(at_(-0.62, 190, 330)[0], at_(0.0, 80, 180)[0], 106, at_(-0.3)[1]),
    "bridge": look(at_(0.3, -30, 132)[0], at_(0.95, 10, 110)[0], 106, at_(0.6)[1]),
    "weir": look(at_(1.5, 30, 110)[0], at_(0.9, 0, 80)[0], 104, at_(1.2)[1]),
    "down": look(at_(-0.2, 10, 460)[0], at_(-0.15, 0, 60)[0], 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Lilypads", "cytoplasm": ("Pond", "streams"), "sky": "Veil"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manatee", "Mass", 2), ("Heron", "Time", 4), ("Jacana", "Charge", 4), ("Sunbittern", "Space", 4), ("Mudskipper", "Space", 4))]
HIVES = []

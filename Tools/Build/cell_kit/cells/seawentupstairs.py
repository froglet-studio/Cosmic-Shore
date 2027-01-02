"""the sea has gone upstairs to lie down, and left the ships in the hall
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seawentupstairs"
SEED = 4745
NAME = "It Said Not to Be Woken Before Six"
DESCRIPTION = "The sea has gone upstairs to lie down. It has left its boots on the bottom step and all the ships in the hall. There is a wet mark up the stair carpet and one starfish that could not keep up. The landing is full of fish waiting outside a bedroom door, being very quiet."
ORIGIN = {
    "maker": "the sea, which had been up since the beginning",
    "today": "a lie down, and the big bed",
    "needs": "somebody to sit with the ships",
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
    return R + 12


UPST = 316


def fish(w, c, d, f, k, hue):
    """one of the ones being quiet"""
    s = np.cross(d, f)
    w.part = "fish"
    for i in range(3):
        for e in (-1, 1):
            w.plate(c + f * (22 * i - 20) + s * 9 * e, W.unit(s * e + d * 0.1), f, ((26, 40, 28)[i], 12, 22), hue if i != 1 else W.BLUE)
    w.plate(c - f * 42, s, W.unit(-f + d * 0.6), (15, 10, 30), hue)
    w.plate(c - f * 42 - d * 10, s, W.unit(-f - d * 0.6), (15, 10, 30), hue)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + f * 20 + d * 9 + s * 17 * e, s, f, (9, 8, 9), B if hue != B else C)


def ship(w, c, d, f, hue, k):
    """left in the hall"""
    s = np.cross(d, f)
    w.part = "hull"
    for i in range(6):
        u = (i - 2.5) / 3
        b = 34 * (1 - abs(u) ** 2.4) + 7
        for e in (-1, 1):
            w.plate(c + f * 35 * (i - 2.5) + s * b * e + d * (31 + 9 * u * u), W.unit(s * e - d * 0.45 + f * 0.55 * u * abs(u)), f, (46, 12, 35), hue if i % 3 else W.BLUE)
    for m in (-1, 1):
        q = c + f * 42 * m
        w.part = "mast"
        for h in range(4):
            w.plate(q + d * (48 + 41 * h), f, d, (9, 9, 40), C if hue != C else B)
        for h in range(3):
            w.part = "sail"
            for j in (-1, 0, 1):
                w.plate(q + d * (82 + 42 * h) + s * (29 - 4 * h) * j + f * (17 - 5 * abs(j)), W.unit(f + s * 0.25 * j), d, (27 - 4 * h, 9, 38), W.BLUE if (h + j) % 2 else A)


def stairs(w):
    for i in range(14):
        t, y = -0.62 + 0.066 * i, 24 * i
        for j in range(-2, 3):
            c, d, f, s = at_(t, 53 * j, y)
            wet = abs(j) < 2
            w.part = "step"
            w.plate(c + d * 6, d, f, (51 * (R + 12 + y) / R, 12, 0.066 * (R + y) * 0.95), (A if (i + j) % 4 else W.BLUE) if wet else C)
            w.plate(c - d * 7 - f * 0.033 * (R + y), f, s, (15, 12, 50 * (R + y) / R), W.BLUE if wet else C)
        for e in (-1, 1):
            c, d, f, s = at_(t, 139 * e, y)
            w.part = "rail"
            w.plate(c + d * 46, f, d, (10, 10, 66), W.BLUE)
            w.plate(c + d * 88, W.unit(d - f * 0.7), W.unit(f + d * 0.7), (24, 13, 0.066 * (R + y) * 1.3), C)
            w.part = "side"
            n = max(0, int(y // 46))
            for h in range(n):
                w.plate(at_(t, 139 * e, y - 26 - 47 * h)[0], s, d, (0.066 * (R + y) * 0.9, 13, 44), B if (i + h) % 5 else W.BLUE)
    for e in (-1, 1):                                             # its boots on the bottom step
        c, d, f, s = at_(-0.75, 44 * e - 34, 0)
        g = W.unit(f + s * 0.3 * e)
        for h in range(3):
            w.part = "boot"
            hoop(w, c + d * (24 + 31 * h), d, g, 27 + 2 * h, 8, 30, 12, (B, B, W.BLUE), tilt=0)
        w.plate(c - g * 44 + d * 14, d, g, (42, 25, 48), B)
    c, d, f, s = at_(-0.30, -30, 24 * 5 + 24)                     # could not keep up
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "star"
        w.plate(c + o * 29, W.unit(d + o * 0.3), o, (17, 11, 34), C)
        w.plate(c + o * 54 - d * 4, W.unit(d + o * 0.6), o, (10, 9, 20), C)
    w.plate(c + d * 4, d, f, (20, 13, 20), W.BLUE)


def landing(w):
    for i in range(23):
        t = 0.33 + 0.063 * i
        wide = 2 if i < 7 else 4
        for j in range(-wide, wide + 1):
            c, d, f, s = at_(t, 53 * j, UPST)
            w.part = "floor"
            w.plate(c, d, f, (51 * (R + UPST) / R, 14, 0.063 * (R + UPST) * 0.95), (A if abs(j) < 2 and i < 7 else (B if (i + j) % 4 else W.BLUE)))
    for i in range(5):                                            # what it stands on
        for e in (-1, 1):
            for h in range(6):
                c, d, f, s = at_(0.42 + 0.31 * i, (120 if i == 0 else 205) * e, 22 + 50 * h)
                w.part = "post"
                w.plate(c, f, d, (27, 27, 48), C if h % 3 else W.BLUE)
    for k in range(11):
        t = 0.40 + 0.075 * (k % 5)
        c, d, f, s = at_(t, 41 * ((k * 2) % 5 - 2), UPST + 46 + 13 * (k % 3) + (74 if k > 5 else 0))
        fish(w, c, d, f, k, (C, B, C, A)[k % 4])
    for j in range(-4, 5):                                        # a bedroom door
        for h in range(8):
            c, d, f, s = at_(0.80, 53 * j, UPST + 30 + 41 * h)
            if abs(j) < 2 and h < 6:
                continue
            w.part = "wall"
            w.plate(c, f, d, (51 * (R + UPST + 30 + 41 * h) / R, 14, 40), (C if abs(j) == 2 and h < 7 or h == 6 and abs(j) < 2 else (B if (j + h) % 4 else W.BLUE)))
    c, d, f, s = at_(0.80, 80, UPST)
    x = W.unit(-f * 0.85 - s * 0.5)
    n = np.cross(x, d)
    for i in range(4):
        for h in range(6):
            w.part = "door"
            w.plate(c + x * (24 + 38 * i) + d * (30 + 40 * h), n, d, (36, 13, 38), W.BLUE if 1 <= i <= 2 and h in (1, 3, 4) else C)
    w.part = "knob"
    w.plate(c + x * 138 + d * 130 + n * 15, n, d, (17, 16, 17), A)
    w.plate(c + x * 138 + d * 130 - n * 15, n, d, (17, 16, 17), A)


def bed(w):
    """the big one"""
    T0, T1 = 0.98, 1.60
    for e in (-1, 1):                                             # the two ends
        t = T1 + 0.05 if e > 0 else T0 - 0.05
        for j in range(-3, 4):
            for h in range(5 if e > 0 else 3):
                c, d, f, s = at_(t, 49 * j, UPST + 34 + 41 * h + (16 * math.cos(j * 0.5) if h else 0))
                w.part = "frame"
                w.plate(c, f, d, (47 * (R + UPST + 60) / R, 17, 40), C if (h + j) % 4 else W.BLUE)
    n = 13
    for i in range(n):                                            # and it is in it
        t = T0 + (T1 - T0) * (i + 0.5) / n
        q = i / (n - 1)
        for j in range(9):
            a = math.pi * (j + 0.5) / 9
            swell = 1 + 0.16 * math.sin(2.1 * i)
            y = 42 + (92 + 26 * math.sin(math.pi * q)) * math.sin(a) ** 0.75 * swell * (1 if i < 10 else 0.72)
            c, d, f, s = at_(t, 152 * math.cos(a), UPST + y)
            quilt = i < 7
            w.part = "sea"
            w.plate(c, W.unit(d * math.sin(a) + s * math.cos(a) * 0.9 + f * 0.3 * math.cos(2.1 * i)), f, (47 * 1.75, 15, (T1 - T0) / n * (R + UPST + 100) * 0.93), (C if (i // 2 + j // 2) % 2 else B) if quilt else (W.BLUE if i in (7, 9) else A))
    for e in (-1, 1):                                             # the pillow
        for i in range(3):
            c, d, f, s = at_(T1 - 0.015, 50 * (2 * i - 2) * 0.62 + 24 * e, UPST + 192)
            w.part = "pillow"
            w.plate(c, W.unit(d - f * 0.8), s, (52, 24, 74), W.BLUE)
    c, d, f, s = at_(T1 - 0.17, 0, UPST + 158)
    u = W.unit(f + d * 0.35)
    g = W.unit(d - f * 0.35)
    for h in range(4):
        r = (50, 62, 58, 38)[h]
        w.part = "head"
        hoop(w, c + g * (12 + 21 * h), g, u, r, (9, 11, 10, 7)[h], 21, 13, (A,), tilt=0.35 * (h - 1))
    w.plate(c + g * 92, g, u, (52, 13, 52), A)
    for e in (-1, 1):                                             # shut
        for i in (-1, 0, 1):
            w.part = "eye"
            w.plate(c + g * (104 - 0) + s * (27 * e + 9 * i) + u * (4 - 5 * (i == 0)), g, W.unit(s + u * -0.5 * i), (6, 8, 11), B)
    w.plate(c + g * 104 - u * 22, g, s, (8, 8, 15), C)
    for k in range(9):                                            # foam
        a = math.pi * k / 8
        w.part = "foam"
        w.plate(c + g * 78 + (s * math.cos(a) + u * math.sin(a)) * 68, W.unit(g + (s * math.cos(a) + u * math.sin(a))), u, (22, 19, 22), W.BLUE)


def hall(w):
    for i, (t, z, a, hue) in enumerate(((-1.05, -120, 0.3, C), (-1.12, 130, -0.4, B), (-1.52, 0, 0.1, A), (-1.62, 240, 0.9, C), (-1.55, -250, -0.7, B), (-2.02, -110, 0.2, C), (-2.06, 130, -0.2, B), (-0.55, 300, 1.2, A), (-0.5, -310, -1.1, C))):
        c, d, f, s = at_(t, z, 2)
        ship(w, c, d, W.unit(f * math.cos(a) + s * math.sin(a)), hue, i)
    c, d, f, s = at_(-0.86, 215, 0)                               # and a stand for the oars
    for h in range(3):
        w.part = "stand"
        hoop(w, c + d * (18 + 30 * h), d, f, 27, 8, 28, 10, (B, W.BLUE), tilt=0)
    for k in range(4):
        w.part = "stand"
        v = W.unit(d + (f * math.cos(1.7 * k) + s * math.sin(1.7 * k)) * 0.2)
        w.plate(c + v * 118, f, v, (8, 8, 82), C)
        w.plate(c + v * 176, W.unit(np.cross(v, s)), v, (20, 7, 34), W.BLUE)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -2.3 < t < 1.9 and abs(y) < 400

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 2:
            ship(w, c, d, f, (A, B, C)[k % 3], k)
        else:                                                     # what was at the bottom of it
            for h in range(4):
                for j in (-1, 1):
                    w.part = "weed"
                    w.plate(c + d * (18 + 30 * h) + s * (14 * j + 9 * math.sin(h + k)), W.unit(s + f * 0.3 * math.sin(h)), W.unit(d + s * 0.4 * math.cos(h + k)), (15, 9, 31), (B, C)[k // 2 % 2] if h % 2 else W.BLUE)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if -2.4 < t < 0.2:
            return ("tile", B if (i // 2 + h) % 2 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("tile", C if (i // 2 + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(2 * q + 3 * lat)) < 0.3 else (A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    stairs(w)
    landing(w)
    bed(w)
    hall(w)
    rest(w)
    core(w)
    air.fill(w, "anchor", "steps", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="pillow")
    land.first(w, "eye", "knob", "star", "foam", "mast", "fish", "sail", "boot", "stand", "weed", "rail", "pillow", "head", "step", "door", "frame", "hull", "sea", "post", "wall", "side", "floor", "tile", "core", "core")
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
    "whole": look(S * 900 + UP * 760 - F * 260, UP * 520 + F * 200, 104, UP),
    "stairs": look(at_(-0.98, 20, 190)[0], at_(-0.1, 0, 250)[0], 106, at_(-0.7)[1]),
    "landing": look(at_(0.24, -40, UPST + 190)[0], at_(0.8, 0, UPST + 130)[0], 106, at_(0.4)[1]),
    "bed": look(at_(0.90, 0, UPST + 330)[0], at_(1.5, 0, UPST + 150)[0], 108, at_(1.1)[1]),
    "hall": look(at_(-2.4, 0, 210)[0], at_(-1.5, 0, 90)[0], 108, at_(-2.0)[1]),
    "down": look(at_(0.45, 60, UPST + 210)[0], at_(-0.7, 0, 60)[0], 108, at_(0.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Labyrinths", "cytoplasm": ("Puddle", "streams"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "SeaHolly", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WhaleShark", "Time", 2), ("Chimaera", "Mass", 4), ("Euprymna", "Space", 4), ("Cowfish", "Charge", 4), ("Lybia", "Space", 4))]
HIVES = []

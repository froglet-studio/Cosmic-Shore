"""A stone woman with wings and no head, being slid very slowly down the grandest staircase in the country on two planks.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lastonedownthestairs"
SEED = 4446
NAME = "She Has Not Moved for Fifty Years"
DESCRIPTION = "There is going to be a war, and the great museum is being emptied in three days. The stone woman with wings stands at the very top of the stairs, she weighs as much as five elephants, and she is made of a thousand pieces that were glued together. So they have built her a wooden slide, tied ropes to her, and are letting her down one inch at a time. Everybody is holding a rope or holding their breath. The empty frames are still on the walls, with the names written in chalk."
ORIGIN = {
    "maker": "some very careful people with no lorry big enough",
    "today": "two planks, a hand winch and all of the rope",
    "needs": "three days",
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


def rise(d):
    return table(d, 468, 1.0)


NS = 20                                                           # steps
X0, X1, HIGH = -150.0, 262.0, 228.0
DX, DY = (X1 - X0) / NS, HIGH / NS
SLOPE = W.unit(F * (X1 - X0) - UP * HIGH)                         # down the slide
LIFT = W.unit(np.cross(SLOPE, S)) if np.cross(SLOPE, S) @ UP > 0 else -W.unit(np.cross(SLOPE, S))


def tread(x):
    return HIGH * (1 - (x - X0) / (X1 - X0)) if x > X0 else HIGH


def lady(w):
    """she has not got a head, and nobody minds"""
    x = 6.0
    o = G(x, tread(x) + 34, 0)
    u = W.unit(UP * 0.96 + LIFT * 0.3)
    s = S
    f = W.unit(np.cross(s, u)) if np.cross(s, u) @ F > 0 else -W.unit(np.cross(s, u))
    k = 1.0
    w.part = "gown"
    for h, (r, lean) in enumerate(((58, 0), (54, 3), (47, 6), (41, 9), (37, 13), (33, 17))):
        m = 13
        for j in range(m):
            q = math.tau * (j + 0.5 * (h % 2)) / m
            v = f * math.cos(q) * 0.86 + s * math.sin(q)
            fold = 5 * math.sin(3 * q + 0.6 * h)
            w.plate(o + u * (30 + 27 * h) + f * lean + v * (r + fold), W.unit(v - u * 0.12), W.unit(u + np.cross(u, v) * 0.25), (math.tau * r / m * 0.86, 7, 29), C)
    w.part = "chest"
    for h, (r, lean) in enumerate(((32, 21), (36, 25), (35, 28), (25, 29), (13, 29))):
        hoop(w, o + u * (190 + 21 * h) + f * lean, W.unit(u + f * 0.12), f, r, 10, 19, 8, (C,), tilt=(0, 0.1, 0.1, 0.5, 0.1)[h], off=0.5 * (h % 2), flat=0.8)
    w.part = "gown"
    for m in range(5):                                            # the wind is still blowing in it
        for g in (-1, 1):
            w.plate(o + u * (46 + 24 * m) - f * (70 + 9 * m - 6 * abs(m - 2)) + s * 26 * g, W.unit(f + s * 0.3 * g), W.unit(u - f * 0.5), (34, 6, 32), C)
    w.part = "wing"
    for g in (-1, 1):
        root = o + u * 232 + f * 4 + s * 34 * g
        a = W.unit(-f * 0.62 + u * 0.62 + s * g * 0.48)           # along the top edge
        b = W.unit(-f * 0.75 - u * 0.62 + s * g * 0.22)           # the way that the feathers hang
        n = np.cross(a, b)
        n = W.unit(n)
        b = W.unit(b - a * (a @ b))
        for m in range(8):
            w.plate(root + a * (12 + 25 * m), n, a, (21, 13, 24), W.BLUE)
        for row, (d0, long_) in enumerate(((26, 30), (56, 34), (94, 56))):
            nn = (9, 9, 9)[row]
            for m in range(nn):
                t = 6 + 24 * m
                ll = long_ * (0.55 + 0.5 * m / nn) if row == 2 else long_
                w.plate(root + a * t + b * (d0 + (ll - long_) / 2) + n * 3 * (-1) ** m, W.unit(n + a * 0.12), b, (22, 6, ll * 0.95), (C, C, B)[row])
    w.part = "cradle"                                             # planks, straps and an enormous amount of felt
    for g in (-1, 1):
        w.plate(o + LIFT * -9 + S * 38 * g + SLOPE * 4, LIFT, SLOPE, (17, 15, 176), A)
        stick(w, o + SLOPE * 74 + S * 40 * g, o + u * 172 + S * 36 * g + f * 22, 9, 9, A)
        stick(w, o - SLOPE * 70 + S * 40 * g, o + u * 172 + S * 36 * g - f * 14, 9, 9, A)
    for m in range(4):
        w.plate(o + LIFT * 5 + SLOPE * (44 * (m - 1.5) + 4), LIFT, S, (15, 11, 104), B)
    w.part = "rope"
    for g in (-1, 1):
        for y, z in ((60, 34), (178, 32)):
            a = o + u * y + S * z * g - f * (62 if y < 100 else 16)
            b = G(-262, HIGH + 40, 66 * g)
            for m in range(5):
                stick(w, a + (b - a) * (m + 0.03) / 5, a + (b - a) * (m + 0.97) / 5, 5, 5, C)


def slide(w):
    w.part = "slide"
    a, b = G(X0 - 6, HIGH + 11, 0), G(X1 + 20, 9, 0)
    for g in (-1, 1):
        for m in range(8):
            stick(w, a + (b - a) * (m + 0.02) / 8 + S * 38 * g, a + (b - a) * (m + 0.98) / 8 + S * 38 * g, 24, 9, B)
    for m in range(15):
        w.plate(a + (b - a) * (m + 0.5) / 15, LIFT, S, (13, 8, 48), W.BLUE)


def stairs(w):
    w.part = "step"
    for i in range(NS):
        x = X0 + DX * (i + 0.5)
        for k in range(8):
            z = 51 * (k - 3.5)
            if abs(z) < 40:
                w.plate(G(x, HIGH - DY * (i + 1), z), UP, S, (DX * 0.93, 8, 48), A)
            else:
                w.plate(G(x, HIGH - DY * (i + 1), z), UP, S, (DX * 0.93, 10, 48), A if (i // 2 + k) % 4 else W.BLUE)
    w.part = "landing"
    for i in range(5):
        for k in range(8):
            w.plate(G(X0 - 27 - 47 * i, HIGH - 5, 51 * (k - 3.5)), UP, S, (44, 10, 48), W.BLUE if (i + k) % 2 else A)
    w.part = "side"
    for g in (-1, 1):
        for i in range(9):
            x = -340 + 74 * i
            t = tread(x + 30) if x > -200 else HIGH
            for h in range(max(1, round(t / 74))):
                hh = t / max(1, round(t / 74))
                if t > 14:
                    w.plate(G(x, hh * (h + 0.5) - 6, 212 * g), S, F, (hh * 0.93, 9, 71), B if (i + h) % 3 else W.BLUE)


def hands(w):
    n = 0
    for g in (-1, 1):                                             # all down both sides, holding their breath
        for i in range(8):
            n += 1
            x = -128 + 50 * i
            i_ = int((x - X0) / DX)
            c = G(X0 + DX * (i_ + 0.5), HIGH - DY * (i_ + 1) + 6, (118 + 34 * (i % 2)) * g)
            person(w, c, UP, W.unit(-S * g + F * 0.3 * (-1 if x > 20 else 1)), (B, W.BLUE, A)[n % 3], (C, B, W.BLUE)[n % 3], ((1.5, 1.5), (0.4, 1.9), (2.0, 2.0))[n % 3], 0.8)
        for i in range(4):                                        # and on the ropes
            n += 1
            person(w, G(-176 - 27 * i, HIGH + 1, 66 * g + 17 * (-1) ** i), UP, F, (A, B)[i % 2], C, (1.4, 1.4), 0.8)
        w.part = "winch"
        c = G(-272, HIGH + 34, 66 * g)
        hoop(w, c, S, UP, 20, 9, 44, 8, (B, C, B))
        for e in (-1, 1):
            w.plate(c + S * 30 * e - UP * 8, S, UP, (38, 7, 50), A)
            stick(w, c + S * 36 * e, c + S * 36 * e + UP * 36, 6, 6, C)
    person(w, G(X1 + 66, 2, 0), UP, -F, C, W.BLUE, (2.7, 2.7), 1.0)      # stop. no. go on


def crates(w):
    w.part = "crate"
    for k in range(13):
        q = 2.4 * k
        x, z = 330 + 60 * ((k * 0.618) % 1), 44 * (k - 6)
        if abs(z) < 60 or math.hypot(x, z) > 432:
            continue
        s = 34 + 14 * (k % 3)
        c = G(x, s / 2 + 1, z)
        w.plate(c, UP, F, (s, s, s), C if k % 2 else B)
        w.plate(c + UP * (s / 2 + 4), UP, W.unit(F + S), (6, 5, s * 1.2), W.BLUE)
        if k % 3 == 1:
            w.plate(c + UP * (s / 2 + 22), UP, F, (26, 26, 30), A)


def walls(w):
    for g in (-1, 1):
        for i in range(10):
            x = -384 + 76 * i
            edge = math.sqrt(max(0, 452 ** 2 - 236 ** 2))
            if abs(x) > edge:
                continue
            base = max(0, tread(x + 30)) if x > -200 else HIGH
            base = 0 if x > X1 else base
            w.part = "wall"
            hh = (430 - base) / 5
            for h in range(5):
                w.plate(G(x, base + hh * (h + 0.5), 236 * g), S, F, (hh * 0.94, 9, 72), B if h in (0, 4) else W.BLUE)
            w.part = "frame"                                      # there used to be something in these
            wide, high = (54, 70) if i % 2 else (46, 96)
            c = G(x, base + 146, 227 * g)
            for e in (-1, 1):
                w.plate(c + F * wide / 2 * e, S, UP, (8, 6, high + 6), C)
                w.plate(c + UP * high / 2 * e, S, F, (8, 6, wide - 10), C)
            w.part = "chalk"
            w.plate(c + UP * 6, S, W.unit(F + UP * 0.1), (4, 3, 26), A)
            w.plate(c - UP * 8, S, W.unit(F + UP * 0.1), (4, 3, 18), A)
    w.part = "rib"                                                # a round roof with a slot of sky down the middle
    for i in range(10):
        x = -384 + 76 * i
        if abs(x) > 386:
            continue
        for k in range(12):
            q = math.pi * (k + 0.5) / 12
            if 5 <= k <= 6 and i % 2 == 0:
                continue
            v = S * math.cos(q) + UP * math.sin(q)
            w.plate(G(x, 436, 0) + v * 226, v, F, (math.pi * 226 / 12 * 0.94, 8, 72 if i % 2 == 0 else 30), (A if k % 3 else W.BLUE) if i % 2 == 0 else C)


def floor_(w):
    w.part = "floor"
    for i in range(4):
        for k in range(17):
            x, z = X1 + 26 + 47 * i, 47 * (k - 8)
            if math.hypot(x, z) < 440:
                w.plate(G(x, -4, z), UP, F, (44, 8, 44), W.BLUE if (i + k) % 2 else A)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.40

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        if k % 5 == 2:                                            # lorries, going a long way away
            c = d * (rise(d) + 4)
            w.part = "lorry"
            w.plate(c + d * 40 - s * 14, d, s, (42, 44, 78), (B, C)[k % 2])
            w.plate(c + d * 31 + s * 44, d, s, (38, 32, 28), A)
            for x in (-36, 0, 40):
                for g in (-1, 1):
                    hoop(w, c + d * 11 + s * x + f * 20 * g, f, d, 10, 8, 7, 5, (W.BLUE,))
            return
        home(w, d, f, (W.BLUE, B, W.BLUE)[k % 3], (A, C, B)[k % 3], 1.15, 2 + k % 3, C)
    spread(w, 124, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", W.BLUE, False, 0)
        return ("land", A if d @ F > 0 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    lady(w)
    slide(w)
    hands(w)
    stairs(w)
    crates(w)
    walls(w)
    floor_(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lady(w)
    slide(w)
    hands(w)
    stairs(w)
    crates(w)
    walls(w)
    floor_(w)
    town(w)
    core(w)
    air.fill(w, "parcel", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="post")
    land.first(w, "gown", "chest", "wing", "cradle", "rope", "hat", "arm", "man", "winch", "slide", "crate", "chalk", "frame", "lorry", "step", "landing", "side", "rib", "wall", "floor", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 860 - S * 460 + UP * 1010, UP * 700, 104, UP),
    "below": look(G(372, 120, 60), G(0, 260, 0), 104, UP),
    "side": look(G(150, 330, 150), G(-20, 270, -10), 108, UP),
    "behind": look(G(-300, 400, 20), G(60, 210, 0), 108, UP),
    "down": look(G(-20, 520, 40), G(30, 160, 0), 108, F),
    "far": look(F * 900 + S * 600 + UP * 640, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tracery", "cytoplasm": ("Feather", "even"), "sky": "Notafish"}
FLORA = [
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.05},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kestrel", "Charge", 2), ("Archaeopteryx", "Space", 4), ("Yi", "Time", 4), ("Macroglossum", "Mass", 4), ("Quetzalcoatlus", "Space", 2))]
HIVES = []

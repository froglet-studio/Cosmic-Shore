"""A suit for a giant, half made, with tailors on ladders all the way up him and the sleeves still held on with pins.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "abouthebuttons"
SEED = 4496
NAME = "He Has Changed His Mind About the Buttons"
DESCRIPTION = "He has been told to stand still. He came down out of the hills on Monday to be measured for his sister's wedding, and there was not a tape long enough, so they used the one from the fire engine. Forty-one tailors have been going up and down him ever since with chalk in their teeth. One leg is done. The other is only pinned, so do not touch it. The thread comes off a reel that takes four people to turn, and somebody threads the needle by walking through it. Yesterday they had finished the front, and he looked down for a long time and asked if they could be brass."
ORIGIN = {
    "maker": "forty-one tailors and a sister's wedding",
    "today": "three fields of wool and the tape from the fire engine",
    "needs": "somebody to walk the thread through the needle",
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
    return table(d, 460, 1.0)


def tube(w, a, b, r0, r1, m, wide, cols, gap=None, squash=1.0, ref=None):
    """cloth round a limb, from a to b. gap(i, j) leaves a piece out"""
    v = W.unit(b - a)
    L = float(np.linalg.norm(b - a)) / m
    ref = F if ref is None else ref
    e = W.unit(ref - v * (ref @ v))
    g = np.cross(v, e)
    for i in range(m):
        c = a + (b - a) * (i + 0.5) / m
        r = r0 + (r1 - r0) * (i + 0.5) / m
        n = max(8, int(math.tau * r / wide))
        for j in range(n):
            q = math.tau * (j + 0.5 * (i % 2)) / n
            if gap and gap(i, q):
                continue
            o = e * math.cos(q) * squash + g * math.sin(q)
            nn = W.unit(e * math.cos(q) + g * math.sin(q) * squash)
            w.plate(c + o * r, nn, v, (math.tau * r / n * 0.95 * (0.5 + 0.5 * squash), 9, L * 0.95), cols(i, j, n))


def giant(w):
    H = G(0, 0, 0)
    w.part = "boot"
    for g in (-1, 1):
        for m in range(4):
            w.plate(G(-26 + 34 * m, 22 - 3 * m, 74 * g), UP, F, (74 - 4 * m, 42 - 7 * m, 32), A)
    w.part = "trouser"                                            # one leg is done
    tube(w, G(0, 44, 74), G(0, 262, 62), 50, 64, 7, 34, lambda i, j, n: B)
    w.part = "pinned"                                             # and the other is only pinned
    tube(w, G(0, 44, -74), G(0, 262, -62), 50, 64, 7, 34, lambda i, j, n: B if (i + j) % 3 else W.BLUE, lambda i, q: i in (1, 4) and math.cos(q) > 0.2)
    w.part = "coat"
    def front(i, q):
        return abs(math.atan2(math.sin(q), math.cos(q))) < 0.26 + 0.05 * i and i > 3        # where the shirt shows
    tube(w, G(0, 232, 0), G(0, 470, 0), 128, 134, 8, 44, lambda i, j, n: B, front, 0.72)
    w.part = "shirt"
    for i in range(4):
        for j in range(3):
            w.plate(G(92 + 1 * i, 366 + 30 * i, 26 * (j - 1)), F, UP, (24, 8, 28), W.BLUE)
    w.part = "lapel"
    for g in (-1, 1):
        for m in range(4):
            w.plate(G(106 + 1 * m, 346 + 34 * m, (18 + 13 * m) * g), W.unit(F + S * 0.3 * g), W.unit(UP + S * 0.38 * g), (22 + 5 * m, 8, 33), A)
    w.part = "button"                                             # he asked if they could be brass
    for m in range(4):
        hoop(w, G(103, 246 + 27 * m, 0), F, UP, 9, 6, 9, 9, (C,))
    w.part = "tie"
    for m in range(4):
        w.plate(G(106 + 1 * m, 370 + 27 * m, 0), F, UP, (22 - 3 * m, 7, 25), C)
    w.part = "sleeve"                                             # he holds his arms out, as he was told
    a, b = G(0, 432, 140), G(0, 452, 330)
    tube(w, a, b, 54, 38, 7, 30, lambda i, j, n: B if i < 6 else A, ref=UP)
    w.part = "pinned"
    a, b = G(0, 432, -140), G(0, 452, -330)
    tube(w, a, b, 54, 38, 7, 30, lambda i, j, n: B if (i + j) % 3 else W.BLUE, lambda i, q: i in (2, 5) and math.cos(q) < 0.1, ref=UP)
    w.part = "pin"
    for m in range(16):
        t = (m + 0.5) / 16
        q = 1.1 * m
        c = G(0, 441 + 11 * t, -146 - 180 * t)
        o = UP * math.cos(q) + F * math.sin(q)
        w.plate(c + o * 66, F, o, (4, 4, 34), W.BLUE)
        w.plate(c + o * 85, o, F, (11, 8, 11), C)
        c = G(0, 60 + 200 * t, -74 + 12 * t)
        o = F * math.cos(q) + S * math.sin(q)
        w.plate(c + o * 76, UP, o, (4, 4, 30), W.BLUE)
        w.plate(c + o * 93, o, UP, (11, 8, 11), C)
    w.part = "hand"
    for g in (-1, 1):
        w.plate(G(0, 452, 356 * g), UP, S, (50, 26, 46), C)
        for m in range(4):
            w.plate(G(-20 + 13.5 * m, 454, 402 * g), UP, S, (11, 14, 44 - 5 * abs(m - 1.5)), C)
        w.plate(G(34, 456, 356 * g), UP, W.unit(F + S * g), (13, 14, 34), C)
    w.part = "neck"
    hoop(w, G(0, 482, 0), UP, F, 34, 9, 26, 12, (W.BLUE,))
    w.part = "face"                                               # and he is looking down at it
    k = G(16, 556, 0)
    u = W.unit(UP * 0.93 + F * 0.36)
    f = W.unit(F * 0.93 - UP * 0.36)
    for lat in range(7):
        y = 60 * math.sin(-1.2 + 0.4 * lat)
        r = 58 * math.cos(-1.2 + 0.4 * lat)
        hoop(w, k + u * y * 1.08, u, f, max(r, 12), max(6, int(math.tau * r / 27)), 24, 10, (C,), tilt=(-1.2 + 0.4 * lat) * 0.8, off=0.5 * (lat % 2))
    for g in (-1, 1):
        w.part = "eye"
        w.plate(k + f * 62 + S * 21 * g + u * 10, W.unit(f + S * 0.3 * g), u, (17, 8, 12), W.BLUE)
        w.plate(k + f * 67 + S * 21 * g + u * 7, W.unit(f + S * 0.3 * g), u, (7, 6, 7), B)
        w.plate(k + f * 63 + S * 22 * g + u * 25, W.unit(f + S * 0.3 * g), W.unit(S + u * 0.25 * -g), (8, 9, 27), A)
        w.part = "ear"
        hoop(w, k + S * 66 * g, S, u, 13, 7, 8, 9, (C,))
    w.part = "eye"
    w.plate(k + f * 72 - u * 8, f, u, (15, 20, 26), C)
    w.plate(k + f * 60 - u * 31, f, S, (8, 8, 36), B)
    w.part = "hair"
    for lay in range(4):
        n = 11 - 2 * lay
        for m in range(n):
            a = math.tau * (m + 0.5 * lay) / n
            o = f * math.cos(a) + S * math.sin(a)
            if lay < 2 and o @ f > 0.45:
                continue
            w.plate(k + u * (34 + 17 * lay) + o * (62 - 13 * lay), W.unit(o + u * (0.2 + 0.3 * lay)), W.unit(u - o * 0.3), (30, 12, 27), A)


def tailors(w):
    n = 0
    for x, z, y, lean in ((130, 84, 210, 0.1), (130, -80, 190, 0.1), (-132, 30, 430, 0.12), (132, 34, 330, 0.12), (66, 250, 410, 0.05), (66, -246, 410, 0.05), (-130, -60, 300, 0.1), (24, -330, 420, 0.03)):
        sg = 1 if x > 0 else -1                                   # ladders all the way up him
        a, b = G(x + sg * lean * y * 1.5, 4, z), G(x, y, z)
        v = W.unit(b - a)
        w.part = "ladder"
        k = max(3, int(np.linalg.norm(b - a) / 62))
        for g in (-1, 1):
            for m in range(k):
                p, q = a + (b - a) * m / k, a + (b - a) * (m + 1) / k
                stick(w, p + S * 15 * g, q + S * 15 * g, 5, 5, W.BLUE)
        for m in range(int(np.linalg.norm(b - a) / 27)):
            w.plate(a + v * (15 + 27 * m), F, S, (5, 5, 24), C)
        for t in (0.42, 0.92):
            n += 1
            person(w, a + (b - a) * t + F * sg * 15, UP, -F * sg, (A, W.BLUE, A)[n % 3], (C, B, W.BLUE)[n % 3], (2.4, 1.5), 0.74)
    w.part = "tape"                                               # the one from the fire engine
    for m in range(26):
        q = math.tau * m / 26
        o = F * math.cos(q) * 0.74 + S * math.sin(q)
        t = W.unit(-F * math.sin(q) * 0.74 + S * math.cos(q))
        w.plate(G(0, 318, 0) + o * 150, np.cross(t, UP), t, (17, 5, 26.5), C if m % 2 else W.BLUE)
    for m in range(8):
        w.plate(G(128 + 4 * m, 306 - 38 * m, 52), F, UP, (17, 5, 36), C if m % 2 else W.BLUE)
    for m in range(11):                                           # and the rest of the forty-one, on the ground
        a = 0.35 + 0.52 * m
        x, z = 236 * math.cos(a), 250 * math.sin(a)
        person(w, G(x, 3, z), UP, W.unit(G(0, 0, 0) - G(x, 0, z)), (A, B, W.BLUE)[m % 3], (C, A, B)[m % 3], ((2.3, 0.4), (0.5, 0.5), (1.4, 1.4))[m % 3], 0.8)


def table_things(w):
    c = G(250, 0, 190)                                            # the reel takes four people to turn
    w.part = "reel"
    for g in (-1, 1):
        hoop(w, c + UP * (54 + 48 * g), UP, F, 52, 12, 12, 26, (W.BLUE,))
        hoop(w, c + UP * (54 + 48 * g), UP, F, 24, 7, 12, 30, (W.BLUE,))
    for m in range(5):
        hoop(w, c + UP * (18 + 18 * m), UP, F, 40 + 3 * (m % 2), 10, 16, 14, (B,))
    for m in range(4):
        a = math.tau * m / 4 + 0.4
        v = F * math.cos(a) + S * math.sin(a)
        person(w, c + v * 86, UP, np.cross(UP, v), A, C, (1.5, 1.5), 0.78)
    w.part = "needle"                                             # somebody walks through it
    n0 = G(290, 6, -110)
    for g in (-1, 1):
        for m in range(4):
            y = 14 + 28 * m
            z = 27 * (1, 1.12, 1.0, 0.6)[m]
            w.plate(n0 + UP * y + S * z * g, S, UP, (12, 9, 27), W.BLUE)
    for m in range(8):
        w.plate(n0 + UP * (126 + 36 * m) + S * 0, F, UP, (15 - 1.3 * m, 13 - 1.1 * m, 35), W.BLUE)
    person(w, n0 + F * 12, UP, -S * 0.2 - F, C, A, (1.2, 1.2), 0.74)
    w.part = "thread"
    pts = [c + UP * 84 + F * 44, G(330, 60, 110), G(350, 14, 20), G(338, 10, -60), n0 + F * 24 + UP * 42, n0 - F * 70 + UP * 20, G(150, 20, -150), G(96, 96, -112)]
    for p, q in zip(pts, pts[1:]):
        k = max(1, int(np.linalg.norm(q - p) / 34))
        for m in range(k):
            stick(w, p + (q - p) * m / k, p + (q - p) * (m + 1) / k, 6, 6, B)
    w.part = "scissors"
    o = G(-250, 12, -170)
    for g in (-1, 1):
        v = W.unit(F * math.cos(0.2) + S * 0.35 * g)
        for m in range(5):
            w.plate(o + v * (20 + 34 * m), UP, v, (24 - 3.6 * m, 8, 33), W.BLUE)
        hoop(w, o - W.unit(F + S * -0.55 * g) * 56 , UP, F, 26, 8, 9, 9, (C,))


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, A, W.BLUE)[k % 3], (C, B, C)[k % 3], 1.15, 1 + k % 2, C)
        if k % 3 == 0:                                            # the wedding
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (rise(d) + 4) + f * 82
            w.part = "bunting"
            for g in (-1, 1):
                w.plate(c + s * 46 * g + d * 44, f, d, (6, 6, 84), W.BLUE)
            for m in range(4):
                w.plate(c + s * 23 * (m - 1.5) + d * (74 - 7 * (1.5 - abs(m - 1.5))), f, d, (17, 4, 20), (C, B)[m % 2])
    spread(w, 124, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("square", W.BLUE if (i + h) % 4 else A, False, 0)
        return ("land", (C if d @ F > -0.1 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(9 * lat) > -0.2 else (B, 0))


def build(w):
    giant(w)
    tailors(w)
    table_things(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    giant(w)
    tailors(w)
    table_things(w)
    town(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="crown")
    land.first(w, "pin", "eye", "button", "tie", "ear", "hat", "arm", "man", "thread", "needle", "tape", "hair", "face", "lapel", "shirt", "neck", "hand", "boot", "ladder", "sleeve", "trouser", "pinned", "coat", "reel", "scissors", "bunting", "window", "house", "wall", "roof", "square", "land", "core", "core")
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
    "whole": look(F * 900 + S * 360 + UP * 900, UP * 780, 104, UP),
    "up": look(G(210, 60, 60), G(0, 400, 0), 108, UP),
    "face": look(G(200, 480, -90), G(0, 540, 10), 104, UP),
    "arm": look(G(90, 520, 330), G(0, 440, -60), 106, UP),
    "down": look(G(170, 600, -120), G(150, 60, 30), 108, F),
    "far": look(-F * 820 - S * 420 + UP * 1000, UP * 760, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Departmentstore", "cytoplasm": ("Pockets", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argusianus", "Space", 4), ("Diplodocus", "Mass", 2), ("Llama", "Time", 2), ("Pachycephalosaurus", "Charge", 2), ("Lampris", "Charge", 4))]
HIVES = []

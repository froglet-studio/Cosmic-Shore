"""A cathedral that one man has been building on his own for fifty years, out of whatever anybody was throwing away.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wouldneverfit"
SEED = 4318
NAME = "Nobody Told Him It Would Not Fit"
DESCRIPTION = "He was a farmer and he had never built anything. He had a book about castles. The pillars are oil drums filled with cement, the arches were bent round a tractor tyre, and the round window is a bicycle wheel. There are bricks that the brickworks said were wrong. The dome went up when he was seventy, with six nephews and a rope. He is up there now, and he is ninety, and there is only the other tower to do. Fly in at the great door between the oil drum pillars, up into the ribs of the dome where you can see the sky, and out past the man on the ladder"
ORIGIN = {
    "maker": "a farmer with a book about castles",
    "today": "oil drums, bicycle wheels, and bricks that came out wrong",
    "needs": "fifty years, and the other tower to do",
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


BAY = 104.0


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 6 + 26 * smooth(1.35, 1.9, q) * (1 + math.sin(4 * math.atan2(d @ S, d @ F) + 3 * q))


def P(x, z, y):
    # one flat floor, because of the book
    return UP * (R + 14 + y) + F * x + S * z


def bricks(w, x, z, y, n, u, wide, tall, k):
    # that the brickworks said were wrong
    w.part = "brick"
    t = np.cross(u, n)
    rows = max(1, int(tall / 27))
    for h in range(rows):
        m = max(1, int(wide / 46))
        for i in range(m):
            q = P(x, z, y) + t * wide * ((i + 0.5) / m - 0.5) + u * tall * ((h + 0.5) / rows - 0.5)
            e = 0.13 * math.sin(3.1 * i + 5.3 * h + k)
            w.plate(q + n * 4 * math.sin(2 * i + 3 * h + k), W.unit(n + t * e), W.unit(t + u * e * 0.6), (tall / rows * 0.91, 13, wide / m * 0.93), (B, B, W.BLUE, B, C)[(3 * i + 2 * h + k) % 5])


def drums(w, x, z, n):
    # oil drums, filled with cement
    for h in range(n):
        w.part = "drum"
        c = P(x + 2.5 * math.sin(2.4 * h + x), z + 2.5 * math.cos(1.7 * h), 21 + 42 * h)
        hoop(w, c, UP, F, 17, 9, 38, 7, ((C, A, C)[h % 3],))
        w.part = "rim"
        w.plate(c + UP * 21, UP, F, (31, 5, 31), W.BLUE)


def arch(w, a, b, up, m, wide, hue, part="rib"):
    w.part = part
    last = None
    for i in range(m + 1):
        q = i / m
        p = a + (b - a) * q + UP * up * math.sin(math.pi * q) ** 0.75
        if last is not None:
            v = p - last
            u = W.unit(v)
            s = W.unit(np.cross(u, UP) + W.unit(np.cross(b - a, UP)) * 0.01)
            w.plate((p + last) / 2, s, u, (wide, wide, float(np.linalg.norm(v)) * 0.94), hue)
        last = p


def wheel(w, c, n, r, hue, k=12):
    # a bicycle wheel, and the window
    u = W.unit(np.cross(n, UP + F * 0.01))
    v = np.cross(n, u)
    w.part = "tyre"
    hoop(w, c, n, u, r, 9, 11, 2 * k, (hue,))
    w.part = "spoke"
    for i in range(k):
        o = u * math.cos(math.tau * i / k) + v * math.sin(math.tau * i / k)
        w.plate(c + o * r * 0.54, n, o, (5, 5, r * 0.76), W.BLUE)
    w.part = "tyre"
    hoop(w, c, n, u, r * 0.13, 6, 13, 6, (hue,))


def nave(w):
    for i in range(6):
        x = -300 + BAY * i
        for g in (-1, 1):
            drums(w, x, 92 * g, 5)
            if i < 5:
                arch(w, P(x + 8, 92 * g, 214), P(x + BAY - 8, 92 * g, 214), 44, 6, 13, C)
                if i != 2:
                    bricks(w, x + BAY / 2, 196 * g, 76, -S * g, UP, BAY, 150, i + 3 * g)
                    wheel(w, P(x + BAY / 2, 196 * g, 190), S, 33, (A, C)[i % 2], 8)
                    arch(w, P(x + BAY / 2 - 46, 196 * g, 158), P(x + BAY / 2 + 46, 196 * g, 158), 78, 6, 13, B)
            arch(w, P(x, 98 * g, 214), P(x, 194 * g, 160), 34, 5, 11, C)
        if i not in (3, 4):
            arch(w, P(x, -88, 226), P(x, 88, 226), 132, 10, 13, C)
    w.part = "pew"
    for i in range(7):
        for g in (-1, 1):
            w.plate(P(-250 + 54 * i, 44 * g, 17), UP, S, (20, 7, 56), W.BLUE)
            w.plate(P(-260 + 54 * i, 44 * g, 32), F, S, (24, 6, 56), W.BLUE)
            if (i + g) % 3 == 0:
                person(w, P(-250 + 54 * i, 36 * g, 21), UP, F, A, B, (1.0, 1.0), 0.66)
    w.part = "floor"
    for i in range(12):
        for j in range(7):
            w.plate(P(-292 + 50 * i, 56 * (j - 3), 0), UP, F, (53, 9, 47), W.BLUE if (i + j) % 2 else A)


def front(w):
    x = -346
    for g in (-1, 1):
        bricks(w, x, 128 * g, 118, -F, UP, 132, 232, 5 * g)
    arch(w, P(x, -58, 96), P(x, 58, 96), 74, 9, 17, C, "door")
    bricks(w, x, 0, 200, -F, UP, 110, 54, 9)
    wheel(w, P(x - 9, 0, 302), F, 66, C, 16)
    arch(w, P(x, -84, 290), P(x, 84, 290), 108, 10, 18, B)
    for g, tall in ((-1, 5), (1, 3)):                             # there is only that one to do
        for h in range(tall):
            for a in range(6):
                q = math.tau * a / 6
                o = F * math.cos(q) + S * math.sin(q)
                w.part = "tower"
                w.plate(P(x + 4, 172 * g, 262 + 43 * h) + o * 34, o, UP, (36, 10, 40), (B, W.BLUE, B, C)[(a + h) % 4])
        if g < 0:
            w.part = "spire"
            for h in range(4):
                hoop(w, P(x + 4, -172, 494 + 27 * h), UP, F, 29 - 7 * h, 7, 32, 7, (A,), 0.3)
            w.part = "tyre"
            wheel(w, P(x + 4, -172, 611), F, 15, C, 6)
        else:
            for a in range(4):                                    # and he is up there now
                q = math.tau * (a + 0.5) / 4
                p = P(x + 4 + 58 * math.cos(q), 172 + 58 * math.sin(q), 0)
                w.part = "pole"
                for h in range(6):
                    w.plate(p + UP * (240 + 42 * h), F, UP, (6, 6, 40), W.BLUE)
            w.part = "ladder"
            a, b = P(x - 66, 172, 262), P(x - 44, 172, 452)
            for y in (-1, 1):
                w.plate((a + b) / 2 + S * 11 * y, F, W.unit(b - a), (6, 6, 190), C)
            for h in range(9):
                w.plate(a + (b - a) * (h + 0.5) / 9, F, S, (5, 5, 17), C)
            person(w, a + (b - a) * 0.74 - F * 13, UP, F, W.BLUE, C, (2.5, 1.7), 0.92)
            w.part = "bucket"
            hoop(w, P(x + 4, 172, 427), UP, F, 10, 5, 20, 6, (A,), -0.2)
            w.plate(P(x + 4, 172, 469), F, UP, (5, 5, 60), W.BLUE)


def dome(w):
    # with six nephews and a rope
    c = P(64, 0, 0)
    w.part = "drumwall"
    for i in range(18):
        a = math.tau * i / 18
        o = F * math.cos(a) + S * math.sin(a)
        w.plate(c + UP * 250 + o * 116, o, UP, (37, 10, 46), B if i % 3 else W.BLUE)
        w.plate(c + UP * 298 + o * 116, o, np.cross(UP, o), (11, 13, 38), C)
    for i in range(14):
        a = math.tau * i / 14
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "rib"
        for h in range(7):
            q0, q1 = math.pi / 2 * h / 7.6, math.pi / 2 * (h + 1) / 7.6
            p0 = c + o * 112 * math.cos(q0) + UP * (306 + 176 * math.sin(q0))
            p1 = c + o * 112 * math.cos(q1) + UP * (306 + 176 * math.sin(q1))
            w.plate((p0 + p1) / 2, np.cross(UP, o), W.unit(p1 - p0), (9, 9, float(np.linalg.norm(p1 - p0)) * 0.95), A)
            if h in (1, 3, 5):
                t = np.cross(UP, o)
                w.plate(p1 + t * math.pi * 112 * math.cos(q1) / 14, W.unit(o + UP * 0.6), W.unit(t - o * 0.22), (7, 7, math.tau * 112 * math.cos(q1) / 14 * 0.86), A)
    w.part = "tyre"
    hoop(w, c + UP * 492, UP, F, 22, 9, 13, 10, (C,))
    wheel(w, c + UP * 528, F, 22, C, 6)
    w.part = "rope"
    for k, z in enumerate((-1, 1)):
        d, f, s = axes(150, 330 * z)
        q = d * (rise(d) + 4)
        a, b = c + UP * 470 + S * 50 * z, q + d * 70 
        for h in range(6):
            w.plate(a + (b - a) * (h + 0.5) / 6, F, W.unit(b - a), (6, 6, float(np.linalg.norm(b - a)) / 6 * 0.95), W.BLUE)
        for i in range(3):
            person(w, q + s * 40 * i * z, W.unit(d + s * 0.3 * z), -s * z, (A, C, A)[i], (W.BLUE, B)[i % 2], (1.9, 2.1), 0.95)


def yard(w):
    # what anybody was throwing away
    n = 0
    for i in range(200):
        a = 2.399963 * i
        d = spot(a, 0.92 + 0.62 * ((i * 0.618) % 1))
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(d @ S) * R
        if abs(x) < 450 and abs(z) < 290 or i % 3 == 0:
            continue
        n += 1
        f = turned(d, F * math.cos(n) + S * math.sin(n))
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        m = n % 6
        if m == 0:
            w.part = "drum"
            for h in range(3):
                hoop(w, c + s * 40 * (h - 1) + d * 20, d, f, 17, 9, 36, 7, ((C, A)[h % 2],))
        elif m == 1:
            w.part = "tyre"
            for h in range(3):
                hoop(w, c + d * (9 + 15 * h) + f * 3 * math.sin(h), d, f, 27, 13, 12, 10, (B,))
        elif m == 2:
            wheel(w, c + d * 30, f, 27, C, 8)
        elif m == 3:
            w.part = "brick"
            for h in range(3):
                for g in range(3 - h):
                    w.plate(c + d * (8 + 15 * h) + s * (30 * g - 30 + 15 * h), d, s, (18, 13, 27), B)
        elif m == 4:
            person(w, c, d, f, (A, W.BLUE)[n % 4 // 2], (C, B)[n % 3 % 2], (0.4, 2.3), 0.9)
        else:
            w.part = "bath"
            w.plate(c + d * 12, d, f, (24, 7, 52), W.BLUE)
            for g in (-1, 1):
                w.plate(c + d * 34 + s * 23 * g, s, f, (20, 6, 56), W.BLUE)
                w.plate(c + d * 34 + f * 40 * g, f, s, (20, 6, 26), W.BLUE)


def village(w):
    made = []
    k = 0
    for i in range(420):
        d = spot(2.399963 * i, math.acos(0.02 - 1.0 * (i + 0.5) / 420))
        if any(d @ e > 0.960 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if k % 2:
            home(w, d, f, W.BLUE, C, 0.95, 1, B)
        else:
            w.part = "olive"
            stick(w, c, c + d * 40 + f * 9, 14, 14, B)
            hoop(w, c + d * 62 + f * 9, d, f, 36, 10, 34, 9, (A,), 0.4)
            hoop(w, c + d * 88 + f * 9, d, f, 16, 24, 9, 7, (A,), 1.1)


def field(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        return ("earth", (B if q > 1.3 else C) if (i + h) % 2 else W.BLUE, (i + 2 * h) % 3 == 0 and q > 1.1, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    nave(w)
    front(w)
    dome(w)
    yard(w)
    village(w)
    field(w)
    core(w)
    air.fill(w, "wheel", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="parcel")
    land.first(w, "hat", "head", "arm", "man", "spoke", "tyre", "rim", "ladder", "rope", "bucket", "pole", "bath", "pew", "rib", "door", "spire", "drum", "drumwall", "tower", "brick", "floor", "window", "house", "roof", "olive", "earth", "core")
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
    "whole": look(-F * 760 - S * 460 + UP * 900, UP * 620, 104, UP),
    "in": look(P(-318, 0, 130), P(120, 0, 210), 104, UP),
    "dome": look(P(20, -26, 90), P(74, 6, 420), 104, F),
    "ladder": look(P(-560, 60, 470), P(-330, 120, 390), 104, UP),
    "side": look(P(-90, -560, 270), P(-30, 0, 270), 104, UP),
    "far": look(F * 860 + S * 520 + UP * 700, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Vault", "membrane": "Arkworks", "cytoplasm": ("Repairs", "even"), "sky": "Steeples"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Space", 4), ("Butterfly", "Time", 3), ("Cicada", "Charge", 3), ("Lacewing", "Time", 3), ("Grasshopper", "Time", 3))]
HIVES = []

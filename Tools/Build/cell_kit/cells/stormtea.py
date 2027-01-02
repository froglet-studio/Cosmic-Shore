"""Four seasons sharing one house and not washing up
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stormtea"
SEED = 4882
NAME = "Winter Has Used All the Milk"
DESCRIPTION = "Four seasons share a house. Autumn has left leaves all over the stairs. Summer will not shut the windows. There is a note on the fridge, and winter has used all the milk."
ORIGIN = {
    "maker": "one house, with four of everything",
    "today": "winter, spring, summer, autumn",
    "needs": "somebody to do the washing up",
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
    return R + 12


def box(w, c, u, f, a, b, h, hue, part="thing", tile=44):
    """a by b on the floor, h high, and no underneath"""
    s = np.cross(u, f)
    for e in (-1, 1):
        for (o, t, l, off) in ((f, s, a, b), (s, f, b, a)):
            n, m = max(1, round(l / tile)), max(1, round(h / tile))
            for i in range(n):
                for j in range(m):
                    w.part = part
                    w.plate(c + o * e * off / 2 + t * ((i + 0.5) / n - 0.5) * l + u * (j + 0.5) / m * h, o, u, (l / n * 0.95, 8, h / m * 0.95), hue)
    n, m = max(1, round(a / tile)), max(1, round(b / tile))
    for i in range(n):
        for j in range(m):
            w.part = part
            w.plate(c + s * ((i + 0.5) / n - 0.5) * a + f * ((j + 0.5) / m - 0.5) * b + u * (h + 3), u, f, (a / n * 0.95, 8, b / m * 0.95), hue)


def rest(w):
    Hs = (C, B, A, W.BLUE)                                        # autumn, summer, spring, winter
    T = 218                                              # half the house, and how high a room is
    base = UP * (R + 30)
    for fl in range(3):                                           # the floors go right through
        for i in range(12):
            for j in range(6):
                if fl == 1 and 5 <= i <= 6 and j > 1:             # the stairs come up here
                    continue
                w.part = "boards"
                w.plate(base + S * 50 * (i - 5.5) + F * 47 * (j - 2.5) + UP * T * fl, UP, F, (49, 14, 46), B if fl == 1 else C if (i + j) % 7 else W.BLUE)
    for fl in range(2):
        for e in (-1, 1):
            hue = Hs[fl * 2 + (e > 0)]
            for h in range(4):
                for i in range(6):                                # the back wall, one paper for each of them
                    w.part = "paper"
                    if h in (1, 2) and i in (2, 3):
                        continue                                  # that is a window
                    w.plate(base - F * 140 + S * e * (24 + 50 * (i + 0.5)) + UP * (T * fl + 32 + 50 * h), F, UP, (49, 12, 48), hue if (h + i) % 4 else (W.BLUE if hue != W.BLUE else A))
                for j in range(5):
                    if hue == B and h in (1, 2) and j in (1, 2):
                        continue                                  # summer will not shut the windows
                    w.part = "wall"
                    w.plate(base + S * e * 326 + F * 50 * (j - 2.2) + UP * (T * fl + 32 + 50 * h), S * e, UP, (48, 14, 48), W.BLUE if (h + j) % 5 == 0 else (B if hue != B else C))
    for e in (-1, 1):                                             # the roof
        for i in range(7):
            for j in range(6):
                w.part = "tiles"
                v = W.unit(S * -e * 330 + UP * 120)
                w.plate(base + UP * (2 * T - 6) + S * e * 366 + v * (28 + 56 * i) + F * 50 * (j - 2.5), W.unit(np.cross(F, v)) * (1 if np.cross(F, v) @ UP > 0 else -1), F, (55, 13, 48), W.BLUE if (i + j) % 6 == 0 else A)
        for h in range(3):
            w.part = "stack"
            hoop(w, base + S * e * 190 - F * 70 + UP * (2 * T + 92 + 44 * h), UP, F, 33, 6, 42, 11, (C, B), tilt=0, off=h % 2)
    for i in range(13):                                           # the stairs, and autumn has been down them
        c = base + F * (128 - 17 * i) + UP * (12 + 16.6 * i)
        w.part = "stair"
        w.plate(c, UP, S, (22, 15, 47), W.BLUE)
        for m in range(3):
            w.part = "leaf"
            q = 2.4 * (3 * i + m)
            w.plate(c + S * (13 * (m - 1)) + UP * (17 + 5 * m) + F * 5 * math.sin(q), W.unit(UP + S * 0.5 * math.sin(q) + F * 0.4 * math.cos(q)), W.unit(S * math.cos(q) + F * math.sin(q)), (12, 5, 16), (C, B)[m % 2])
    for i in range(46):                                           # they go all the way out of the door
        a = 2.4 * i
        r = 26 * math.sqrt(i + 2)
        d = W.unit(P(260 + r * 1.2 * math.cos(a) + 40, r * math.sin(a), low(260 + r * math.cos(a), r * math.sin(a))))
        w.part = "leaf"
        w.plate(d * (R + 27 + 9 * (i % 3)), W.unit(d + S * 0.4 * math.sin(i) + F * 0.4 * math.cos(i)), W.unit(F * math.cos(i) + S * math.sin(i)), (24, 7, 34), C if i % 3 else B)
    k = base - S * 176                                            # the kitchen, and this is autumn's side
    box(w, k - S * 104 - F * 92, UP, F, 74, 62, 176, W.BLUE, "fridge")
    w.part = "note"
    w.plate(k - S * 104 - F * 54 + UP * 122, F, UP, (32, 6, 40), C)
    for m in range(4):
        w.plate(k - S * 104 - F * 49 + UP * (134 - 8 * m), F, S, (4, 4, 22), B)
    box(w, k + S * 30 - F * 98, UP, F, 152, 52, 82, A, "sink")
    for i in range(3):                                            # the washing up
        for h in range(8 - 2 * i):
            q = k + S * (-18 + 48 * i) - F * 98 + UP * (94 + 11 * h) + S * 4 * math.sin(2 * h + i)
            w.part = "plate"
            hoop(w, q, UP, F, 11 + 3 * (h % 2), 6, 13, 7, ((W.BLUE, C, B)[(h + i) % 3],), tilt=1.45, off=h % 2)
    c = base - S * 150 + F * 44                                   # there is only the one table
    for h in range(2):
        w.part = "table"
        w.plate(c + UP * (18 + 34 * h), F, UP, (20, 20, 32), B)
    for r, n in ((22, 6), (56, 12)):
        hoop(w, c + UP * 74, UP, F, r, n, 33, 10, (B,), tilt=1.57)
    for i, hue in enumerate((C, B, A)):
        a = 0.6 + 2.1 * i
        w.part = "table"
        hoop(w, c + UP * 90 + (F * math.cos(a) + S * math.sin(a)) * 42, UP, F, 10, 6, 19, 6, (hue if hue != B else W.BLUE,), tilt=0)
    p = base + S * 176                                            # summer's room, where it is always two in the afternoon
    for j in range(2):
        for i in range(3):
            w.part = "bed"
            w.plate(p + S * (30 + 42 * j - 20) + F * (44 * (i - 1)) + UP * (30 + (27 * (i == 0))), W.unit(UP + F * (0.8 if i == 0 else 0)), F, (40, 9, 43), C if (i + j) % 2 else W.BLUE)
    w.part = "folk"
    person(w, p + S * 92 + F * 30 + UP * 8, UP, W.unit(F - S), C, B, (2.7, 2.7), 1.5)
    orb(w, p - S * 82 + UP * 176 - F * 60, UP, F, 40, ((C, C), (C, B)), "sun", 5, 22)
    for i in range(10):
        a = math.tau * i / 10
        v = UP * math.cos(a) + S * math.sin(a)
        w.part = "sun"
        w.plate(p - S * 82 + UP * 176 - F * 60 + v * 64, F, v, (11, 9, 27), C)
    p = base + UP * T - S * 176                                   # spring, upstairs, and everything is coming up through the floor
    for i in range(16):
        q = p + S * (52 * (i % 5 - 2) + 13 * math.sin(i)) + F * (52 * (i // 5 - 1) + 10 * math.cos(2 * i))
        hh = 46 + 17 * (i % 4)
        for h in range(2):
            w.part = "stem"
            w.plate(q + UP * (11 + hh / 2 * (h + 0.5)), F, UP, (7, 7, hh / 2 * 0.95), W.BLUE)
        for m in range(5):
            a = math.tau * m / 5
            v = F * math.cos(a) + S * math.sin(a)
            w.part = "bloom"
            w.plate(q + UP * (hh + 18) + v * 12, W.unit(v - UP * 0.2), UP, (13, 6, 25), (C, B, A)[i % 3])
    w.part = "folk"
    person(w, p + S * 110 + F * 60 + UP * 8, UP, W.unit(F + S * -0.6), A, C, (1.4, 2.6), 1.5)
    p = base + UP * T + S * 176                                   # and winter, who has got the best room
    for h in range(3):                                            # a snowman, who is only stopping the weekend
        w.part = "snow"
        orb(w, p + S * 70 - F * 30 + UP * (48 + 57 * h - 6 * h * h), UP, F, 40 - 9 * h, ((W.BLUE,), (W.BLUE, A)), "snow", 5 - h, 22)
    w.part = "snow"
    w.plate(p + S * 70 - F * 30 + UP * 188, UP, F, (50, 7, 50), B)
    w.plate(p + S * 70 - F * 30 + UP * 205, F, UP, (30, 30, 26), B)
    w.plate(p + S * 70 + F * 4 + UP * 144, UP, F, (7, 7, 26), C)
    for i in range(30):
        w.part = "flake"
        w.plate(p + S * (232 * ((i * 0.618) % 1) - 112) + F * (190 * ((i * 0.382) % 1) - 80) + UP * (30 + 160 * ((i * 0.271) % 1)), F, W.unit(UP + S), (9, 5, 9), W.BLUE)
    for i in range(10):
        w.part = "ice"
        for h in range(2):
            w.plate(base + UP * (T - 15 - 30 * h) + S * (56 + 26 * i) + F * 152, F, UP, (12 - 5 * h, 10 - 4 * h, 28), W.BLUE)
    w.part = "folk"
    person(w, p - S * 72 + F * 70 + UP * 8, UP, F, W.BLUE, A, (1.7, 0.4), 1.5)
    for m in range(4):                                            # and it has all four of the bottles
        w.part = "milk"
        hoop(w, p - S * (118 - 24 * m) + F * 112 + UP * 26, UP, F, 9, 6, 32, 6, (W.BLUE,), tilt=0.1)
        w.plate(p - S * (118 - 24 * m) + F * 112 + UP * 46, UP, F, (12, 7, 12), C)

    def clear(d, x, z):
        return d @ UP > 0.66 or d @ F > 0.45 and abs(d @ S) < 0.22 and d @ UP > 0

    def quarter(d):
        return int((math.atan2(d @ S, d @ F) + math.pi) / (math.pi / 2)) % 4

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        q = quarter(d)
        for h in range(2):
            w.part = "tree"
            w.plate(c + d * (22 + 42 * h), f, d, (16, 16, 40), W.BLUE if q != 0 else B)
        if q == 0:                                                # nothing on it
            for m in range(6):
                a = math.tau * m / 6 + k
                o = f * math.cos(a) + s * math.sin(a)
                w.part = "tree"
                w.plate(c + d * (100 + 9 * (m % 3)) + o * 26, W.unit(np.cross(o, d)), W.unit(o + d * 1.1), (8, 8, 58), W.BLUE)
            return
        for h, r in enumerate((40, 44, 26)):
            w.part = "tree"
            hoop(w, c + d * (98 + 33 * h), d, f, r, 9 - 2 * (h == 2), 34, 10, ((A, A, W.BLUE), (B, B, A), (C, C, B))[q - 1], tilt=(-0.4, 0.3, 1.0)[h], off=h % 2)
    spread(w, 108, clear, put)

    def paint(d, i, h):
        q = quarter(d)
        return ("land", ((W.BLUE, A, B, C)[q] if (i + 2 * h) % 6 else (A, W.BLUE, A, B)[q]), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((W.BLUE, A, B, C)[int(q / (math.pi / 2)) % 4] if int((lat + 1.6) * 6) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "teapot", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "note", "milk", "leaf", "plate", "flake", "bloom", "stem", "ice", "snow", "sun", "folk", "bed", "table", "sink", "fridge", "stair", "paper", "boards", "wall", "tiles", "stack", "tree", "land", "core", "core")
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
    "whole": look(P(720, -330, 520), P(0, 0, 250), 108, UP),
    "front": look(P(470, 0, 320), P(0, 0, 290), 116, UP),
    "kitchen": look(P(120, -90, 170), P(-90, -230, 110), 112, UP),
    "summer": look(P(130, 100, 150), P(-80, 200, 130), 112, UP),
    "spring": look(P(120, -80, 395), P(-70, -210, 330), 112, UP),
    "winter": look(P(150, 40, 400), P(-70, 220, 330), 112, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Dryingweather", "cytoplasm": ("Orchard", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Skua", "Time", 3), ("Balistoides", "Mass", 4), ("Penguin", "Space", 3), ("Megaptera", "Charge", 2), ("Chimaera", "Charge", 4))]
HIVES = []

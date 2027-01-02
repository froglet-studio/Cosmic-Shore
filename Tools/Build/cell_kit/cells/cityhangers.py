"""A town hung up in a wardrobe on coat hangers.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cityhangers"
SEED = 4835
NAME = "Mind the Moth"
DESCRIPTION = "The houses go on hangers for the winter, or they crease. The church has a wooden one. Mind the moth. It is a nice moth, but it has had two streets and the end of the pier, and it is looking at the station."
ORIGIN = {
    "maker": "somebody who hates ironing",
    "today": "one good rail",
    "needs": "not too many moths",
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



def rise(d):
    return R + 14


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def hanger(w, top, u, a, k, hue):
    """top is where the rail is; a is along the shoulders"""
    o = np.cross(u, a)
    for m in range(6):                                            # the hook
        b = -0.9 + 4.0 * m / 5
        w.part = "hanger"
        w.plate(top - u * 4 * k + (a * math.sin(b) * 0 + o * math.sin(b) + u * math.cos(b)) * 25 * k, a, o * math.cos(b) - u * math.sin(b), (10 * k, 10 * k, 23 * k), W.BLUE)
    w.plate(top - u * 44 * k, o, u, (12 * k, 12 * k, 34 * k), W.BLUE)
    for e in (-1, 1):
        for m in range(3):
            w.part = "hanger"
            v = W.unit(a * e - u * (0.28 + 0.14 * m))
            w.plate(top - u * (66 + 9 * m + 3 * m * m) * k + a * e * (17 + 32 * m) * k, o, v, (21 * k, 14 * k, 33 * k), hue)
    for m in range(5):
        w.part = "hanger"
        w.plate(top - u * 104 * k + a * 34 * k * (m - 2), o, a, (8 * k, 9 * k, 33 * k), hue)


def rail(w, a, b, u, n):
    v = W.unit(b - a)
    L = float(np.linalg.norm(b - a))
    for i in range(n):
        w.part = "rail"
        hoop(w, a + v * L * (i + 0.5) / n, v, u, 15, 6, L / n * 0.97, 9, (C,) if i % 3 else (W.BLUE,), tilt=0)


def moth(w, c, u, f, k, hue):
    s = np.cross(u, f)
    for m in range(6):
        r = (13, 20, 23, 21, 17, 11)[m] * k
        w.part = "moth"
        hoop(w, c + f * (3 - m) * 27 * k, f, u, r, 8, 26 * k, 10, (hue, hue, W.BLUE) if m % 2 else (W.BLUE, hue), tilt=0, off=m % 2)
    for e in (-1, 1):
        for j, (x0, ang, span) in enumerate(((52, 0.45, 5), (-20, -0.55, 4))):
            v = W.unit(s * e * math.cos(ang) + f * math.sin(ang) + u * 0.42)
            q = W.unit(np.cross(np.cross(v, f), v))
            for m in range(span):
                wide = (58 + 21 * m - 3 * m * m) * k
                for h in range(2):
                    w.part = "wing"
                    w.plate(c + f * x0 * k + v * (44 + 41 * m) * k + q * wide / 2 * (h - 0.5) * 1.02, np.cross(v, q), v, (wide / 2 * 0.95, 9, 39 * k), (hue if (m + h) % 2 else W.BLUE) if m != 2 else C if hue != C else A)
        w.part = "feeler"
        for m in range(4):
            v = W.unit(f + s * 0.45 * e + u * (0.5 - 0.1 * m))
            w.plate(c + f * 88 * k + s * 9 * e * k + v * (18 + 29 * m) * k, s, v, (8 * k, 6, 28 * k), W.BLUE)
        w.part = "eye"
        w.plate(c + f * 98 * k + s * 12 * e * k + u * 9 * k, f, u, (15 * k, 11, 17 * k), C if hue != C else A)


def church(w, c, u, f, k):
    s = np.cross(u, f)
    for h in range(4):
        for e in (-1, 1):
            w.part = "church"
            w.plate(c + u * (24 + 46 * h) * k + s * 27 * k * e, s, u, (50 * k, 11, 44 * k), A if h % 2 else W.BLUE)
            w.plate(c + u * (24 + 46 * h) * k + f * 27 * k * e, f, u, (50 * k, 11, 44 * k), A)
    for h in range(3):
        w.part = "church"
        hoop(w, c + u * (212 + 40 * h) * k, u, f, (31, 20, 9)[h] * k, 6, 42 * k, 11, (C, C, W.BLUE), tilt=0.3)
    w.part = "pane"
    w.plate(c + u * 126 * k + f * 35 * k, f, u, (21 * k, 9, 40 * k), C)
    w.plate(c + u * 30 * k + f * 35 * k, f, u, (25 * k, 9, 46 * k), B)


def rest(w):
    H = 470
    rail(w, P(0, -410, H), P(0, 410, H), UP, 18)
    for i in range(7):                                            # they go on hangers for the winter
        y = 112 * (i - 3)
        k = 1.12
        hanger(w, P(0, y, H), UP, F if i % 2 == 0 else W.unit(F + S * 0.2), k, C if i == 3 else (A, W.BLUE)[i % 2])
        a = 0.09 * math.sin(3 * i)
        u = W.unit(UP + S * a)
        c = P(0, y, H - 118 * k)
        if i == 3:
            church(w, c - u * 334, u, F, 1.02)
        else:
            t = 1 + (i % 3 == 0)
            hs(w, c - u * (150 + 52 * (t - 1)), u, W.unit(F * (-1) ** i + S * 0.1), (B, A, W.BLUE)[i % 3], (C, B, B)[i % 3], t, 1.18, C if i % 3 != 0 else A)
    for e in (-1, 1):                                             # the wardrobe
        for i in range(7):
            for h in range(12):
                x, z = 46 * (i - 3), -90 + 52 * h
                w.part = "wood"
                w.plate(P(x, 424 * e, z), S, UP, (44, 15, 50), B if (i + h) % 7 else W.BLUE)
        for i in range(6):                                        # with its doors open
            for h in range(11):
                g = W.unit(F * 0.88 + S * 0.47 * e)
                w.part = "wood"
                w.plate(P(172, 430 * e, -56 + 52 * h) + g * 44 * (i + 0.5), np.cross(g, UP), UP, (42, 15, 50), (B if (h % 10 and i % 5) else C) if (i + h) % 7 else W.BLUE)
    for j in range(18):
        for i in range(6):
            w.part = "wood"
            w.plate(P(52 * (i - 2.5), 48 * (j - 8.5), 556), UP, S, (50, 15, 46), B if (i + j) % 6 else W.BLUE)
    moth(w, P(250, -120, 372), W.unit(UP + F * 0.3), W.unit(-F + S * 0.5 - UP * 0.1), 1.25, C)
    for k in range(9):                                            # the people come too
        w.part = "folk"
        person(w, P(118 + 20 * (k % 3), 84 * (k - 4), -26), UP, W.unit(-F + S * 0.3 * (-1) ** k), (A, C, B)[k % 3], (C, B, A)[k % 3], (2.7, 2.7) if k % 3 == 0 else (0.6, 0.6), 0.9)
    for q in range(5):                                            # more rails, for the suburbs
        t = 1.32 + 0.91 * q
        for e in (-1, 1):
            c, d, f, s = at_(t, 0, 0)
            p = c + s * 215 * e
            for h in range(6):
                w.part = "post"
                w.plate(p + d * (24 + 40 * h), f, d, (17, 17, 38), W.BLUE if h % 3 == 2 else A)
        rail(w, c - s * 232 + d * 256, c + s * 232 + d * 256, d, 10)
        for i in range(4):
            y = 104 * (i - 1.5)
            u = W.unit(d + s * 0.08 * math.sin(4 * i + q))
            hanger(w, c + s * y + d * 256, d, f, 0.86, (C, A)[(i + q) % 2])
            hs(w, c + s * y + d * 24, u, f * (-1) ** (i + q), (W.BLUE, B, A)[(i + q) % 3], (C, C, B)[(i + q) % 3], 2 if (i + q) % 4 == 0 else 1, 0.92, A if (i + q) % 3 != 2 else C)
    moth(w, at_(2.68, -40, 330)[0], at_(2.68)[1], -at_(2.68)[2], 0.9, A)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return d @ UP > 0.60 or any(abs(t - (1.32 + 0.91 * q)) < 0.14 for q in range(5)) and abs(y) < 290

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 2:                                                 # mothballs
            for m, (y, h) in enumerate(((-24, 20), (24, 20), (0, 58))):
                orb(w, c + s * y + d * h, d, f, 21, ((W.BLUE,), (A,)), "balls", 4, 17)
        else:                                                     # and somebody's shoes
            for e in (-1, 1):
                for m in range(3):
                    w.part = "shoe"
                    w.plate(c + s * 29 * e + f * (33 * (m - 1)) + d * (20 - 4 * m), d, f, (32, 26 - 5 * m, 31), (C, B)[k % 4 == 0])
                w.plate(c + s * 29 * e - f * 34 + d * 46, f, d, (31, 25, 34), (C, B)[k % 4 == 0])
    spread(w, 92, clear, put)
    ground(w, rise, 54, lambda d, i, h: ("board", (((A if (i // 2) % 3 else B) if d @ S > 0 else (A if (i // 2) % 3 else C)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 5) % 2 else C) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "button", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "pane", "eye", "feeler", "hanger", "folk", "window", "door", "house", "roof", "church", "moth", "wing", "rail", "post", "balls", "shoe", "wood", "board", "core", "core")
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
    "whole": look(P(830, 330, 330), P(0, 0, 250), 104, UP),
    "rail": look(P(190, 330, 330), P(0, -90, 290), 110, UP),
    "moth": look(P(330, 150, 300), P(230, -140, 380), 104, UP),
    "church": look(P(330, 10, 130), P(0, 0, 330), 104, UP),
    "back": look(P(-560, -260, 420), P(0, 0, 300), 104, UP),
    "suburb": look(at_(1.72, 170, 300)[0], at_(1.32, 0, 110)[0], 108, at_(1.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Dryingweather", "cytoplasm": ("Pockets", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Seal", "Mass", 2), ("Dachshund", "Space", 4), ("Greyhound", "Charge", 4), ("Silverfish", "Time", 4), ("YetiCrab", "Mass", 4))]
HIVES = []

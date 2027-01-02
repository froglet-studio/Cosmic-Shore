"""two lighthouses learning semaphore, with arms
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wavinglighthouses"
SEED = 4769
NAME = "He Says He Has Got Some Soup On"
DESCRIPTION = "Two lighthouses have been on two rocks for a hundred years and they have only just thought of waving. They have got flags. Between them there are forty ships who think that it is for them, and have all turned left. He says that he has got some soup on."
ORIGIN = {
    "maker": "a lighthouse, that had never thought of it before",
    "today": "two flags each, and arms",
    "needs": "somebody to wave back",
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


T0 = 0.92


def rise(d):
    t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, float(d @ S)))) * R
    q = min(math.hypot((t - T0) * R, y), math.hypot((t + T0) * R, y))
    return R + 10 + 62 * smooth(200, 70, q)


def lighthouse(w, t, e, A_, B_, up, out):
    """with its arms"""
    c, d, f, s = at_(t, 0, 0)
    c = d * rise(d)
    g = W.unit(f * -e)                                            # looks at the other one
    x = np.cross(d, g)
    for h in range(9):
        r = 72 - 3.6 * h
        w.part = "tower"
        hoop(w, c + d * (22 + 41 * h), d, g, r, max(8, round(math.tau * r / 42)), 40, 15, ((A_,), (A_, A_, W.BLUE), (B_,))[h % 3], tilt=0.08)
    w.part = "rail"
    hoop(w, c + d * 384, d, g, 62, 12, 11, 38, (B_, W.BLUE), tilt=0)
    for h in range(2):
        w.part = "glass"
        hoop(w, c + d * (412 + 34 * h), d, g, 36, 8, 32, 9, (W.BLUE, A_), tilt=0)
    for h, r in ((0, 48), (1, 33), (2, 16)):
        w.part = "roof"
        hoop(w, c + d * (462 + 22 * h), d, g, r, (9, 7, 5)[h], 30, 12, (B_,), tilt=0.75)
    for i in (-1, 1):
        w.part = "face"
        w.plate(c + d * 322 + g * 54 + x * 20 * i, g, d, (19, 13, 26), W.BLUE)
        w.plate(c + d * 319 + g * 62 + x * 20 * i, g, d, (9, 9, 12), B if A_ != B else C)
    for i in range(-2, 3):
        w.plate(c + d * (276 + 2.6 * i * i) + g * 58 + x * 11 * i, g, x, (9, 11, 12), B if A_ != B else C)
    for i, a in ((-1, out), (1, up)):                             # and it is saying something
        v = W.unit(x * i * math.cos(a) + d * math.sin(a))
        p = c + d * 246 + x * 58 * i
        for k in range(5):
            w.part = "arm"
            hoop(w, p + v * (14 + 34 * k), v, g, 17 - 1.2 * k, 6, 32, 11, (A_, A_, W.BLUE), tilt=0)
        q = p + v * 196
        n = W.unit(np.cross(v, g))
        w.part = "flag"
        for k in range(6):
            w.plate(q + v * (22 * k - 6), n, v, (8, 8, 21), W.BLUE)
        for a1 in range(5):                                       # half one colour, half the other
            for b1 in range(5):
                m = q + v * (112 - 27 * b1) + n * i * (19 + 27 * a1) + g * 9 * math.sin(a1 * 0.9)
                w.plate(m, g, v, (26, 9, 26), C if a1 + b1 < 5 else B)


def ship(w, c, d, f, hue, k=1.0):
    s = np.cross(d, f)
    for i in range(5):
        q = (i - 2) / 2
        wide = 40 * (1 - 0.62 * max(0, q) ** 2) * k
        w.part = "hull"
        for e in (-1, 1):
            w.plate(c + f * 34 * (i - 2) * k + s * wide * 0.5 * e + d * 13 * k, W.unit(s * e + d * -0.3 + f * 0.5 * max(0, q)), f, (28 * k, 9 * k, 33 * k), hue)
        w.part = "deck"
        w.plate(c + f * 34 * (i - 2) * k + d * 27 * k, d, f, (wide * 0.8, 7 * k, 32 * k), W.BLUE)
    w.part = "funnel"
    w.plate(c - f * 14 * k + d * 45 * k, f, d, (26 * k, 34 * k, 26 * k), W.BLUE)
    for i in (-1, 1):
        for h in range(2):
            hoop(w, c + f * (17 * i - 14) * k + d * (72 + 21 * h) * k, d, f, 7.5 * k, 5, 20 * k, 6, (hue, W.BLUE) if h else (hue,), tilt=0)


def fleet(w):
    lighthouse(w, T0, 1, A, W.BLUE, 0.95, -0.42)
    lighthouse(w, -T0, -1, B, W.BLUE, 0.35, 1.05)
    n = 0
    for i in range(8):                                            # and have all turned left
        for j in range(5):
            t = -0.56 + 0.16 * i
            y = 104 * (j - 2) + 40 * (i % 2)
            if abs(t) > 0.62:
                continue
            c, d, f, s = at_(t, y, 0)
            ship(w, c, d, W.unit(s * -1 + f * 0.25 * math.sin(3.1 * i + j)), (C, A, B, C, A)[(i * 2 + j) % 5], 0.92 if (i + j) % 3 else 1.15)
            n += 1
    c, d, f, s = at_(T0 - 0.13, 88, 0)                            # the soup
    c = d * rise(d)
    for h in range(2):
        w.part = "pot"
        hoop(w, c + d * (24 + 21 * h), d, f, 25, 8, 20, 9, (C, W.BLUE), tilt=0)
    w.plate(c + d * 53, d, f, (34, 7, 34), W.BLUE)
    for k in range(6):
        w.plate(c + d * (72 + 22 * k) + s * 11 * math.sin(1.4 * k), f, W.unit(d + s * 0.6 * math.cos(1.4 * k)), (8, 8, 19), W.BLUE)
    person(w, c - s * 0 + f * 50, d, W.unit(-f), A, B, (1.3, 2.2), 1.2)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return min(math.hypot((t - T0) * R, y), math.hypot((t + T0) * R, y)) < 250 or abs(t) < 0.72 and abs(y) < 320

    def put(k, d, x, z):
        f = turned(d, S + F * 0.3 * (k % 3 - 1))
        c = d * rise(d)
        if k % 3 == 0:
            ship(w, c, d, f, (C, A, B)[k // 3 % 3], 1.25)
        elif k % 3 == 1:                                          # rocks, with gulls on
            for h, r in ((0, 40), (1, 25)):
                w.part = "rock"
                hoop(w, c + d * (13 + 26 * h), d, f, r, 7 - h, 32, 12, (B, B, W.BLUE), tilt=0.5)
            w.part = "gull"
            for e in (-1, 1):
                w.plate(c + d * 78 + np.cross(d, f) * 15 * e, W.unit(d - np.cross(d, f) * 0.5 * e), np.cross(d, f), (11, 6, 28), W.BLUE)
        else:                                                     # a buoy
            for h in range(3):
                w.part = "buoy"
                hoop(w, c + d * (13 + 24 * h), d, f, (24, 17, 9)[h], (8, 6, 5)[h], 23, 9, ((C,), (W.BLUE,), (A,))[h], tilt=0.3)
    spread(w, 175, clear, put)

    def paint(d, i, h):
        q = rise(d) - R - 10
        if q > 6:
            return ("rockland", C if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
        v = math.sin(9 * (d @ F) + 3 * math.sin(4 * (d @ S)))
        return ("sea", W.BLUE if v > 0.72 else (C if abs(d @ F) < 0.42 else A if d @ F < 0 else B), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.35 else ((A if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    fleet(w)
    rest(w)
    core(w)
    air.fill(w, "lamp", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "face", "flag", "gull", "pot", "rail", "glass", "deck", "funnel", "arm", "buoy", "rock", "hull", "roof", "tower", "rockland", "sea", "core", "core")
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
    "whole": look(S * 900 + UP * 760, UP * 420, 108, UP),
    "one": look(at_(0.18, 60, 330)[0], at_(T0, 0, 300)[0], 104, at_(0.6)[1]),
    "other": look(at_(-0.2, -80, 320)[0], at_(-T0, 0, 300)[0], 104, at_(-0.6)[1]),
    "ships": look(at_(0.5, -40, 190)[0], at_(-0.25, 20, 30)[0], 108, at_(0.1)[1]),
    "between": look(at_(0, 420, 330)[0], at_(0, 0, 90)[0], 110, UP),
    "soup": look(at_(0.52, 230, 220)[0], at_(T0 - 0.05, 40, 170)[0], 106, at_(0.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Telegraph", "cytoplasm": ("Tideline", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelmon", "Mass", 4), ("Amphiprion", "Time", 4), ("Guitarfish", "Space", 4), ("Amblyrhynchus", "Charge", 4), ("SpinyLobster", "Space", 4))]
HIVES = []

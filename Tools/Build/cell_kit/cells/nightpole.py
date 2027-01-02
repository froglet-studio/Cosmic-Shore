"""the night is a tent held up by one man and a pole while they change the pole
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nightpole"
SEED = 4750
NAME = "Has Somebody Got the Other End"
DESCRIPTION = "The night is a very big tent, and it has only got one pole. Today they are changing the pole. Everybody who could be spared is holding up the edge with a broom. There is a bit where it has sagged and three stars have rolled down into the dip."
ORIGIN = {
    "maker": "the night, which has only got the one",
    "today": "a new pole, and anybody with a broom",
    "needs": "somebody to take the other end",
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


def rise(d):
    return R + 12


DIP = W.unit(UP * 0.80 + F * 0.22 - S * 0.56)
TENT = 356


def top(a, d):
    """how high it hangs, so far from the pole"""
    y = TENT + 176 * max(0.0, 1 - a / 0.62) ** 1.6 - 150 * smooth(0.55, 1.18, a)
    b = math.acos(max(-1.0, min(1.0, float(d @ DIP))))
    y -= 172 * math.exp(-(b / 0.20) ** 2)
    return y + 9 * math.sin(9 * math.atan2(d @ S, d @ F)) * smooth(0.5, 1.1, a)


def dome(a, q):
    return W.unit(UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a))


def tent(w):
    rows = 17
    for h in range(rows):
        a = 0.10 + 1.10 * (h + 0.5) / rows
        n = max(9, round(math.tau * math.sin(a) * (R + 340) / 66))
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            d = dome(a, q)
            p = d * (R + top(a, d))
            d1, d2 = dome(a + 0.02, q), dome(a - 0.02, q)
            v = d1 * (R + top(a + 0.02, d1)) - d2 * (R + top(a - 0.02, d2))
            e1, e2 = dome(a, q + 0.03), dome(a, q - 0.03)
            u = e1 * (R + top(a, e1)) - e2 * (R + top(a, e2))
            nrm = np.cross(u, v)
            nrm = W.unit(nrm if nrm @ d > 0 else -nrm)
            g = float(np.linalg.norm(v)) / 0.04
            star = (h * 7 + i * 3) % 19 == 0
            w.part = "night"
            w.plate(p, nrm, W.unit(v), (math.tau * math.sin(a) * (R + 340) / n * 0.96, 11, 1.10 / rows * g * 0.94), W.BLUE if star else B)
            if star:                                              # sewn on
                s = np.cross(nrm, W.unit(v))
                for k in range(5):
                    b = math.tau * k / 5
                    o = W.unit(v) * math.cos(b) + s * math.sin(b)
                    w.part = "star"
                    w.plate(p - nrm * 15 + o * 19, nrm, o, (10, 9, 23), C)
    for k in range(3):                                            # have rolled down into the dip
        g = turned(DIP, F)
        s = np.cross(DIP, g)
        b = 2.1 * k
        c = DIP * (R + top(math.acos(DIP @ UP), DIP) + 34 + 8 * k) + (g * math.cos(b) + s * math.sin(b)) * 34
        for j in range(5):
            x = W.unit(DIP * math.cos(j * math.tau / 5 + k) + (g * math.cos(b) + s * math.sin(b)) * math.sin(j * math.tau / 5 + k))
            w.part = "star"
            w.plate(c + x * 27, np.cross(x, g + s * 0.3), x, (15, 14, 34), C)


def poles(w):
    """the old one coming out and the new one going in"""
    for h in range(12):
        w.part = "pole"
        hoop(w, UP * (R + 30 + 43 * h) + S * 0, UP, F, 25, 8, 42, 13, (C, C, W.BLUE) if h % 3 else (A,), tilt=0)
    a = at_(0.10, 0, 420)[0]
    b = at_(0.98, 40, 60)[0]
    v = W.unit(b - a)
    L = float(np.linalg.norm(b - a))
    n = int(L // 42)
    for i in range(n):
        w.part = "pole"
        hoop(w, a + v * L * (i + 0.5) / n + F * 40, v, UP, 23, 8, L / n * 0.97, 13, (A, A, W.BLUE) if i % 3 else (C,), tilt=0)
    for i in range(4):                                            # has somebody got the other end
        for e in (-1, 1):
            t = 0.80 + 0.09 * i
            c, d, f, s = at_(t, 40 + 62 * e, 2)
            w.part = "folk"
            person(w, c, d, W.unit(-s * e - f * 0.4), (C, A, W.BLUE, C)[i], (A, B, C, A)[i], (2.3, 2.3), 1.05)
    for k in range(6):                                            # and they are all holding this one
        q = math.tau * k / 6 + 0.3
        d = dome(0.15, q)
        w.part = "folk"
        person(w, d * (R + 14), d, W.unit(turned(d, UP)), (A, C, W.BLUE)[k % 3], (C, A, A)[k % 3], (1.6, 1.6), 1.1)
    for k in range(16):                                           # guy ropes
        q = math.tau * k / 16
        d0, d1 = dome(1.19, q), dome(1.44, q)
        p, z = d0 * (R + top(1.19, d0) + 4), d1 * (R + 20)
        v = W.unit(z - p)
        L = float(np.linalg.norm(z - p))
        for i in range(5):
            w.part = "rope"
            w.plate(p + v * L * (i + 0.5) / 5, d1, v, (8, 8, L / 5 * 0.7), W.BLUE)
        w.part = "peg"
        w.plate(z + d1 * 6, F, W.unit(d1 + d0 * 0.5), (14, 14, 44), C)


def brooms(w):
    """anybody who could be spared"""
    for k in range(19):
        q = math.tau * k / 19 + 0.1
        a = 0.98 + 0.07 * math.sin(3 * k)
        d = dome(a, q)
        y = top(a, d)
        g = W.unit(turned(d, UP))
        s = np.cross(d, g)
        c = d * (R + 14)
        w.part = "folk"
        person(w, c, d, g, (C, A, W.BLUE)[k % 3], (A, W.BLUE, C)[k % 3], (2.6, 2.4), 1.0)
        n = max(2, int((y - 74) // 38))
        for i in range(n):
            w.part = "stick"
            w.plate(d * (R + 78 + (y - 84 - 20) * (i + 0.5) / n) + s * 24, g, d, (9, 9, (y - 104) / n * 0.95), W.BLUE)
        w.part = "bristle"
        w.plate(d * (R + y - 20) + s * 24, d, s, (24, 18, 62), C if k % 2 else A)
    c, d, f, s = at_(-0.62, 60, 2)                                # the man with the drawing
    w.part = "folk"
    person(w, c, d, f, W.BLUE, C, (0.7, 0.7), 1.2)
    for i in (-1, 0, 1):
        w.part = "paper"
        w.plate(c + d * 88 + f * 34 + s * 24 * i, W.unit(d - f * 0.8), s, (40, 7, 23), A if i else W.BLUE)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        a = math.acos(max(-1.0, min(1.0, float(d @ UP))))
        return a < 0.38 or 0.86 < a < 1.12 or -0.8 < t < 1.25 and abs(y) < 120 or abs(a - 1.44) < 0.09

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if d @ UP > 0.35 or k % 2:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k % 3], (A, C, B)[k % 3], 1 + k % 2, 0.9, C)
        else:
            for h, r in ((0, 26), (1, 20), (2, 12)):
                w.part = "tree"
                hoop(w, c + d * (34 + 25 * h), d, f, r, 7 - h, 27, 9, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        inside = d @ UP > math.cos(1.2)
        return ("land", ((A if inside else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (math.sin(5 * q) > 0.8) else (W.BLUE if lat > 0 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tent(w)
    poles(w)
    brooms(w)
    rest(w)
    core(w)
    air.fill(w, "star", "washing", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="lamp")
    land.first(w, "paper", "star", "stick", "bristle", "peg", "rope", "folk", "pole", "window", "door", "house", "roof", "tree", "night", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 620 - S * 320, UP * 420, 104, UP),
    "edge": look(at_(1.42, -60, 110)[0], at_(0.6, 0, 190)[0], 108, at_(1.0)[1]),
    "poles": look(at_(0.50, -190, 110)[0], at_(0.12, 0, 250)[0], 108, at_(0.3)[1]),
    "up": look(at_(-0.30, -110, 90)[0], at_(0.0, 0, 480)[0], 108, at_(-0.1)[2]),
    "dip": look(DIP * (R + 420) + UP * 210 + F * 200, DIP * (R + 210), 106, UP),
    "brooms": look(dome(0.70, 2.0) * (R + 130), dome(1.0, 2.6) * (R + 130), 106, dome(0.85, 2.3)),
}
PARTS = {"nucleus": "Peel", "membrane": "Thistimeanet", "cytoplasm": ("Midnight", "streams"), "sky": "Upwelling"}
FLORA = [
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bathypterois", "Mass", 4), ("Orthocone", "Time", 4), ("Actias", "Space", 4), ("Whale", "Mass", 2), ("Acherontia", "Charge", 4))]
HIVES = []

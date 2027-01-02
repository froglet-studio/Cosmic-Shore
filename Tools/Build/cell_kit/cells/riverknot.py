"""A river that has got itself into a knot.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverknot"
SEED = 4730
NAME = "Do Not Pull It"
DESCRIPTION = "A river went back for something and has got itself into a knot. Two towns have a hold of the ends and are both pulling. A heron has been brought in who is good at shoelaces. There is a barge in the very middle that has been under the same bridge nine times."
ORIGIN = {
    "maker": "a heron, who is good at shoelaces",
    "today": "two towns, and a river in between",
    "needs": "both of them to stop pulling",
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
    return R + 12 + 8 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z)) * smooth(0.95, 0.75, abs(d @ UP))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def wide_(a, y):
    """along the river, which goes round the world the other way"""
    d = UP * math.cos(a) + S * math.sin(a)
    return d * (rise(d) + y), d


def loop(u):
    """it went back for something"""
    x, y, z = u ** 3 - 3 * u, u ** 4 - 4 * u * u, u ** 5 / 5 - 2 * u
    return UP * (R + 176 - 58 * y) + S * 112 * x + F * 78 * z


def course():
    P = [loop(-2.03 + 4.06 * i / 74) for i in range(75)]
    out = []
    for e in (-1, 1):
        a0 = P[0] if e < 0 else P[-1]
        z0 = float(a0 @ F)
        L = []
        for i in range(1, 27):
            q = i / 26
            ang = math.atan2(abs(float(a0 @ S)), float(a0 @ UP)) + (1.72 - 0.4) * q
            g, d = wide_(e * ang * (1 if a0 @ S * e > 0 else -1), 0)
            y = (float(np.linalg.norm(a0)) - rise(W.unit(a0))) * (1 - smooth(0, 0.3, q)) + 20
            L.append(d * (rise(d) + y) + F * z0 * (1 - smooth(0.1, 0.8, q)))
        out.append(L)
    return out[0][::-1] + P + out[1]


def river(w):
    P = course()
    n = len(P)
    for i in range(n - 1):
        v = P[i + 1] - P[i]
        L = float(np.linalg.norm(v))
        c = (P[i] + P[i + 1]) / 2
        d = turned(W.unit(v), W.unit(c))
        w.part = "river"
        air = float(np.linalg.norm(c)) - rise(W.unit(c)) > 34
        m = 8
        for j in range(m):
            a = math.tau * (j + 0.5) / m
            x = np.cross(W.unit(v), d)
            o = d * math.cos(a) + x * math.sin(a)
            if not air and math.cos(a) < 0.3:
                continue
            w.plate(c + o * 32, o, W.unit(v), (24, 11, L * 0.97), A if (i + 2 * j) % 7 else W.BLUE)
        if i % 9 == 4:                                            # and all the fish have gone the wrong way
            p = c + d * 50
            g = W.unit(v) * (-1) ** i
            w.part = "fish"
            w.plate(p, d, g, (9, 17, 27), C)
            w.plate(p - g * 21, d, W.unit(g + d * 0.5), (6, 19, 13), C)


def heron(w):
    """brought in, who is good at shoelaces"""
    c, d, f, s = put_(0.86, 40)
    g = turned(d, -f)
    s = np.cross(d, g)
    for e in (-1, 1):
        for h in range(7):
            w.part = "stilt"
            w.plate(c + s * 24 * e + d * (17 + 31 * h) + g * 8 * math.sin(math.pi * h / 6) * -1, g, d, (11, 11, 30), C)
        for i in (-1, 0, 1):
            w.plate(c + s * (24 * e + 12 * i) + g * 17 + d * 5, d, W.unit(g + s * 0.6 * i), (8, 7, 32), C)
    b = c + d * 262
    v = W.unit(g * 0.8 + d * 0.45)
    for i in range(6):
        r = (24, 46, 58, 56, 40, 22)[i]
        w.part = "body"
        hoop(w, b + v * (34 * i - 96), v, d, r, max(7, round(math.tau * r / 34)), 35, 12, (W.BLUE, W.BLUE, B), tilt=0.1)
    for e in (-1, 1):
        for i in range(5):
            w.part = "wing"
            w.plate(b + v * (30 - 32 * i) + s * 64 * e - d * 3 * i, W.unit(s * e + d * 0.2), W.unit(v + d * 0.2), (52 - 6 * i, 11, 36), B)
    p = b + v * 100
    for i in range(9):                                            # with a bend in it
        q = i / 8
        w.part = "neck"
        w.plate(p + d * 118 * q + g * (34 * math.sin(math.tau * q) + 26 * q), g, W.unit(d * 118 + g * (34 * math.tau * math.cos(math.tau * q) + 26)), (20, 19, 25), W.BLUE)
    h = p + d * 134 + g * 34
    w.part = "head"
    w.plate(h, d, g, (27, 26, 50), W.BLUE)
    w.plate(h - g * 38 + d * 9, d, W.unit(g - d * 0.3), (9, 7, 48), B)
    for i in range(4):
        w.part = "beak"
        w.plate(h + g * (38 + 23 * i) - d * (4 + 7 * i), d, W.unit(g - d * 0.3), (15 - 3 * i if i < 3 else 6, 13 - 2 * i, 24), C)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(h + g * 9 + s * 15 * e + d * 5, s, d, (10, 6, 11), C)


def pullers(w):
    """two towns have a hold of the ends"""
    for e in (-1, 1):
        for k in range(12):
            a = e * (1.3 + 0.085 * k)
            p, d = wide_(a, 0)
            for z in (-1, 1):
                c = d * rise(d) + F * 54 * z
                c = W.unit(c) * rise(W.unit(c))
                d2 = W.unit(c)
                g = turned(d2, S * e * math.cos(a) * 1.0 - UP * e * math.sin(a))
                w.part = "folk"
                person(w, c, W.unit(d2 + g * 0.35), -g, (B, C, W.BLUE)[(k + (z > 0)) % 3] if e > 0 else (C, W.BLUE, B)[(k + (z > 0)) % 3], (W.BLUE, B, C)[k % 3], (1.35, 1.35), 0.86)
    c = loop(0.0)                                                 # it has been under the same bridge nine times
    v = W.unit(loop(0.05) - loop(-0.05))
    d = turned(v, UP)
    x = np.cross(v, d)
    for i in range(7):
        w.part = "barge"
        w.plate(c + v * 26 * (i - 3) + d * 45, d, v, (48 - 8 * (i in (0, 6)), 15, 25), C)
    for i in range(2):
        w.plate(c - v * (42 - 26 * i) + d * 64, d, v, (36, 22, 25), B)
    w.plate(c - v * 16 + d * 84, d, v, (9, 21, 9), W.BLUE)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        o = x * math.cos(a) + d * math.sin(a)
        w.part = "bridge"
        for j in (-1, 1):
            w.plate(c + v * (92 + 15 * j) + o * 96, o, W.unit(d * math.cos(a) - x * math.sin(a)), (28, 17, 33), W.BLUE if (i + (j > 0)) % 2 else B)


def rest(w):
    def clear(d, x, z):
        s0 = abs(d @ F) * R
        return s0 < 96 or d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        far = d @ S > 0
        if k % 3:
            hs(w, c + d * 3, d, f, (B, W.BLUE, B)[k % 3] if far else (C, W.BLUE, C)[k % 3], C if far else B, 1 + (k * 5 % 4) // 2, 0.97, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE) if far else (C, C, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), W.BLUE)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        if abs(d @ F) * R < 30 and d @ UP < 0.4:
            return None
        return ("land", ((B if d @ S > 0 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(q + 1.5 * lat)) < 0.35 else ((B if lat > 0 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    river(w)
    heron(w)
    pullers(w)
    rest(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="fish")
    land.first(w, "eye", "beak", "head", "neck", "wing", "stilt", "body", "barge", "bridge", "fish", "folk", "river", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 960 + UP * 780, UP * 620, 104, UP),
    "knot": look(F * 420 + UP * 900 + S * 300, UP * 760, 104, UP),
    "under": look(F * 60 + UP * 560 - S * 330, UP * 740, 108, UP),
    "heron": look(at_(0.35, 280, 270)[0], at_(0.75, 30, 280)[0], 106, at_(0.6)[1]),
    "towns": look(W.unit(S * 0.5 + UP * 0.7 + F * 0.5) * 790, S * 560 + UP * 60, 104, UP),
    "barge": look(loop(0.0) + UP * 130 + F * 170 + S * 90, loop(0.0) + UP * 40, 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Hehasgotthebottom", "cytoplasm": ("Pond", "streams"), "sky": "Twilight"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Salvinia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Podiceps", "Space", 4), ("Cygnus", "Time", 4), ("Pipa", "Charge", 4), ("Sunbittern", "Mass", 4), ("Sturgeon", "Time", 4))]
HIVES = []

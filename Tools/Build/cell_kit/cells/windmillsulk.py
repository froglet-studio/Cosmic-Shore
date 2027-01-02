"""a windmill with its arms folded, and its back to the wind
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "windmillsulk"
SEED = 4796
NAME = "It Has Got Its Arms Folded"
DESCRIPTION = "The windmill has got its arms folded. It has turned its back on the wind and it will not say what the matter is. The wind has been round to the front twice and it turned round again. There is no flour. The miller has been up the ladder with a bun. It was something the wind said about its hat."
ORIGIN = {
    "maker": "something the wind said",
    "today": "a windmill, and its hat",
    "needs": "somebody to say sorry",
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
    q = math.acos(max(-1.0, min(1.0, float(d @ UP))))
    return R + 12 + 34 * smooth(0.55, 0.28, q)


Z0 = R + 46
H = 372


def rad(z):
    return 138 - 62 * (z / H) ** 0.85


def P(a, r, z):
    return UP * (Z0 + z) + (F * math.cos(a) + S * math.sin(a)) * r


def mill(w):
    for h in range(9):
        z = (h + 0.5) * H / 9
        r = rad(z)
        w.part = "tower"
        hoop(w, UP * (Z0 + z), UP, F, r, round(math.tau * r / 45), H / 9 * 0.95, 14, (B, B, B, W.BLUE) if h % 3 else (B, B), tilt=0.17, off=h % 2)
    for h, r in ((0, 92), (1, 78), (2, 56), (3, 28)):             # its hat
        w.part = "hat"
        hoop(w, UP * (Z0 + H + 16 + 29 * h), UP, F, r, max(5, round(math.tau * r / 45)), 34, 14, (C, C, W.BLUE) if h % 2 else (C,), tilt=(0.12, 0.45, 0.75, 1.0)[h])
    g, x = F, S
    c = P(0, rad(296) + 9, 296)
    for e in (-1, 1):                                             # it will not say what the matter is
        a = 0.44 * e
        n = W.unit(F * math.cos(a) + S * math.sin(a))
        t = np.cross(UP, n)
        q = P(a, rad(300) + 15, 300)
        w.part = "face"
        w.plate(q, n, UP, (56, 11, 46), W.BLUE)
        w.plate(q + n * 10 + t * 14 - UP * 5, n, UP, (21, 10, 25), C)    # looking the other way
        w.plate(q + n * 13 + UP * 32, n, W.unit(t - UP * 0.55 * e), (17, 15, 70), C)
    for k in range(5):
        a = (k - 2) * 0.13
        n = W.unit(F * math.cos(a) + S * math.sin(a))
        w.part = "face"
        w.plate(P(a, rad(240) + 14, 246 - 6 * (k - 2) ** 2), n, W.unit(np.cross(UP, n) - UP * 0.5 * (k - 2) / 2), (15, 12, 18), C)
    for e in (-1, 1):                                             # its arms, folded
        a0 = P(1.45 * e, rad(200) + 24, 214)
        a1 = P(0.86 * e, 232, 150 + 8 * e)
        a2 = P(-0.62 * e, 176 + 26 * (e > 0), 172 + 14 * e)
        for p, q, n in ((a0, a1, 5), (a1, a2, 7)):
            v = W.unit(q - p)
            out = W.unit(p + q - UP * 2 * (Z0 + 200))
            out = W.unit(out - v * (out @ v))
            y = np.cross(out, v)
            L = float(np.linalg.norm(q - p))
            for i in range(n):
                c = p + v * L * (i + 0.5) / n
                w.part = "spar"
                w.plate(c + out * 8, out, v, (13, 12, L / n * 0.96), C)
                w.part = "sail"
                for m in (-1, 1):
                    w.plate(c + y * 30 * m, out, v, (42, 8, L / n * 0.88), W.BLUE if (i + m) % 4 else A)
    for e in (-1, 1):                                             # and the other two, crossed
        p, q = P(0.95 * e, rad(120) + 16, 120), P(-0.25 * e, 196 + 14 * e, 14)
        v = W.unit(q - p)
        out = W.unit(F + UP * 0.6)
        out = W.unit(out - v * (out @ v))
        L = float(np.linalg.norm(q - p))
        for i in range(5):
            w.part = "spar"
            w.plate(p + v * L * (i + 0.5) / 5, out, v, (15, 14, L / 5 * 0.95), C)
            w.part = "sail"
            w.plate(p + v * L * (i + 0.5) / 5 + np.cross(out, v) * 28, out, v, (38, 7, L / 5 * 0.86), W.BLUE)


def wind(w):
    """it has been round to the front twice"""
    for lane in range(4):
        n = 74
        z0, r0 = 60 + 88 * lane, 316 + 34 * (lane % 2)

        def pt(q):
            a = math.pi + (1 if lane % 2 else -1) * q * (4.6 + 0.5 * lane)
            r = r0 + 270 * (1 - q) ** 2.2 - 40 * q
            return P(a, r, z0 + 70 * q + 24 * math.sin(9 * q + lane) - 130 * (1 - q) ** 3)
        for i in range(n):
            q = (i + 0.5) / n
            p, v = pt(q), pt(q + 0.004) - pt(q - 0.004)
            L = float(np.linalg.norm(pt(q + 0.5 / n) - pt(q - 0.5 / n)))
            v = W.unit(v)
            o = W.unit(p - UP * float(p @ UP))
            o = W.unit(o - v * (o @ v))
            w.part = "wind"
            w.plate(p, o, v, (42 * math.sin(math.pi * min(1, q * 1.25 + 0.05)) ** 0.5 if q < 0.76 else 42 - 100 * (q - 0.76), 11, L * 0.95), W.BLUE if (i + lane) % 7 == 0 else A)
    c = P(math.pi, 560, 210)                                      # this is the wind. It is not sorry
    g = W.unit(F * 0.95 + UP * 0.1)
    u = W.unit(UP - g * (UP @ g))
    x = np.cross(g, u)
    for i in range(9):
        la = math.pi * ((i + 0.5) / 9 - 0.5)
        rr = 122 * math.cos(la)
        k = max(4, round(math.tau * rr / 44))
        for j in range(k):
            a = math.tau * (j + 0.5 * (i % 2)) / k
            o = (g * math.cos(a) + x * math.sin(a)) * math.cos(la) + u * math.sin(la)
            w.part = "windface"
            w.plate(c + o * 122, o, W.unit(u - o * (u @ o)), (math.tau * rr / k * 0.95, 13, 41), A if (i * 3 + j) % 6 else W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        w.plate(c + g * 130 + x * 44 * e + u * 34, g, u, (34, 13, 40), W.BLUE)
        w.plate(c + g * 140 + x * 44 * e + u * 30, g, u, (14, 10, 17), C)
        w.plate(c + g * 137 + x * 46 * e + u * 66, g, W.unit(x * e + u * 0.5), (11, 14, 44), C)
    for m in range(3):
        w.part = "face"
        hoop(w, c + g * (134 + 17 * m) - u * 30, g, u, 30 - 5 * m, 8, 16, 11, (B, W.BLUE) if m % 2 else (B,), tilt=0.2)


def miller(w):
    p, q = P(0.62, 330, 4), P(0.60, rad(290) + 30, 285)
    v = W.unit(q - p)
    L = float(np.linalg.norm(q - p))
    x = W.unit(np.cross(v, UP))
    n = round(L / 42)
    for i in range(n):
        for e in (-1, 1):
            w.part = "ladder"
            w.plate(p + v * L * (i + 0.5) / n + x * 20 * e, W.unit(np.cross(x, v)), v, (9, 11, L / n * 0.96), W.BLUE)
        w.plate(p + v * L * (i + 0.5) / n, W.unit(np.cross(x, v)), x, (9, 9, 30), C)
    c = p + v * L * 0.66 + UP * 12
    w.part = "folk"
    person(w, c, UP, W.unit(-(F * math.cos(0.6) + S * math.sin(0.6))), W.BLUE, C, (2.0, 1.4), 1.25)
    w.part = "bun"
    hoop(w, c + UP * 132 - F * 30, UP, F, 12, 6, 15, 10, (C, W.BLUE), tilt=0.3)
    for k in range(9):                                            # there is no flour
        c, d, f, s = at_(0.62 + 0.10 * (k % 3), -70 - 62 * (k // 3), 0)
        c = d * rise(d)
        w.part = "folk"
        person(w, c, d, W.unit(turned(d, UP)), (A, W.BLUE, C)[k % 3], (C, C, B)[k % 3], (0.4, 0.4) if k % 2 else (1.3, 1.3), 1.15)
        w.part = "sack"
        hoop(w, c + np.cross(d, f) * 42 + d * 12, d, f, 15, 6, 22, 8, (W.BLUE, C), tilt=0.5)


def rest(w):
    wind(w)
    miller(w)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.80 or 0.45 < t < 1.0 and abs(d @ S) < 0.5

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 5 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (B, C, A)[k % 3], 1 + k % 2, 1.05, A)
        elif k % 5 == 1:
            for h, r in ((0, 32), (1, 25), (2, 15)):
                w.part = "tree"
                hoop(w, c + d * (38 + 30 * h) - F * 9 * h, W.unit(d + F * 0.35), f, r, 7 - h, 32, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
        else:                                                     # corn, waiting
            for i in range(-1, 2):
                for j in range(-1, 2):
                    q = c + f * 31 * i + s * 31 * j
                    w.part = "corn"
                    w.plate(q + d * 24, f, W.unit(d + F * 0.22), (11, 9, 46), C if (i + j) % 2 else W.BLUE)
                    w.plate(q + d * 54 + F * 7, f, W.unit(d + F * 0.5), (17, 13, 20), C)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        return ("land", (B if (d @ F) > 0.25 else C if (d @ F) < -0.35 else A) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, B)[int((q / math.tau * 8 + lat * 1.5) % 2)], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mill(w)
    rest(w)
    core(w)
    air.fill(w, "windmill", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "face", "bun", "ladder", "folk", "sack", "spar", "sail", "hat", "windface", "tower", "wind", "corn", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 880 + UP * 960 + S * 420, UP * 700, 106, UP),
    "sulk": look(P(-0.21, 358, 220), P(0, 0, 220), 108, UP),
    "miller": look(P(0.98, 330, 330), P(0.3, 90, 230), 106, UP),
    "wind": look(P(2.2, 250, 330), P(math.pi, 560, 210), 108, UP),
    "round": look(P(-1.4, 330, 250), P(-0.4, 150, 220), 108, UP),
    "below": look(at_(1.15, 60, 90)[0], UP * (Z0 + 240), 106, at_(0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisthatway", "cytoplasm": ("Swarm", "streams"), "sky": "Notrealatall"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Yi", "Space", 4), ("Sagittarius", "Mass", 4), ("Macroglossum", "Time", 4), ("Microraptor", "Charge", 4), ("Owlfly", "Space", 4))]
HIVES = []

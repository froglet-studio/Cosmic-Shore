"""a cloud caught on a church steeple, being unhooked
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cloudsteeple"
SEED = 4790
NAME = "Hold Still, It Is Only Your Vest"
DESCRIPTION = "A cloud has caught itself on the steeple. It was not looking. It is hanging there by its vest, going round, and it has begun to let go a little bit on the wedding. The fire brigade has come with the long ladder. Hold still, they say. The verger has got it by the ankles."
ORIGIN = {
    "maker": "a cloud, which was not looking",
    "today": "a steeple, and a long ladder",
    "needs": "its vest back",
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
    return R + 12 + 30 * smooth(0.52, 0.25, q)


def P(x, y, z):
    return UP * (R + 44 + z) + F * x + S * y


def church(w):
    for h in range(5):                                            # the tower
        for e in (-1, 1):
            for j in (-1, 0, 1):
                w.part = "church"
                w.plate(P(60 * e, 41 * j, 22 + 44 * h), F, UP, (40, 14, 43), C if (h + j) % 3 else W.BLUE)
                w.plate(P(41 * j, 60 * e, 22 + 44 * h), S, UP, (40, 14, 43), C if (h + j) % 3 else W.BLUE)
    for e in (-1, 1):
        for i in (-1, 1):
            for h in range(2):
                w.part = "church"
                w.plate(P(62 * e, 62 * i, 246 + 26 * h), F, UP, (17 - 7 * h, 17 - 7 * h, 25), W.BLUE)
        w.part = "pane"
        w.plate(P(70 * e, 0, 176), F, UP, (36, 9, 36), W.BLUE)
    for h in range(7):                                            # and the steeple
        r = 50 - 7.2 * h
        w.part = "spire"
        hoop(w, P(0, 0, 244 + 40 * h), UP, F, r, max(5, 8 - h // 2), 41, 13, (B, B, W.BLUE) if h % 2 else (B,), tilt=0.17)
    w.part = "spire"
    w.plate(P(0, 0, 548), F, UP, (9, 9, 52), C)
    for i in range(5):                                            # the church part of it
        for e in (-1, 1):
            for h in range(3):
                w.part = "church"
                w.plate(P(-92 - 45 * i, 78 * e, 22 + 44 * h), S, UP, (43, 14, 43), (C if (i + h) % 3 else W.BLUE) if h != 1 or i % 2 else A)
            for h in range(2):
                w.part = "lead"
                w.plate(P(-92 - 45 * i, (66 - 41 * h) * e, 148 + 31 * h), W.unit(UP + S * 0.75 * e), F, (50, 12, 43), B if (i + h) % 4 else W.BLUE)
    for j in (-1, 0, 1):
        for h in range(4 - abs(j)):
            w.part = "church"
            w.plate(P(-318, 44 * j, 22 + 44 * h), F, UP, (43, 14, 43), C if (j + h) % 3 else W.BLUE)


def cloud(w):
    """hanging there by its vest, going round"""
    c = P(36, 168, 440)
    BL = [(0, 0, 0, 96), (-50, 66, -26, 70), (58, 60, -22, 66), (0, 108, -36, 66), (-34, 18, 62, 58), (44, 34, 52, 54), (4, 62, -74, 62)]
    BL = [tuple(1.34 * v for v in b) for b in BL]
    for m, (x, y, z, r) in enumerate(BL):
        k = max(5, round(math.pi * r / 40))
        for i in range(k):
            la = math.pi * ((i + 0.5) / k - 0.5)
            rr = r * math.cos(la)
            n = max(4, round(math.tau * rr / 44))
            for j in range(n):
                a = math.tau * (j + 0.5 * (i % 2)) / n
                o = (F * math.cos(a) + S * math.sin(a)) * math.cos(la) + UP * math.sin(la)
                q = F * x + S * y + UP * z + o * r
                if any(np.linalg.norm(q - (F * X_ + S * Y_ + UP * Z_)) < R_ + 5 for v, (X_, Y_, Z_, R_) in enumerate(BL) if v != m):
                    continue
                if abs((c + q) @ F) < 34 and abs((c + q) @ S) < 34:
                    continue
                w.part = "cloud"
                w.plate(c + q, o, W.unit(np.cross(o, UP if abs(o @ UP) < 0.9 else S)), (math.pi * r / k * 0.95, 13, math.tau * rr / n * 0.94), A if (i + 2 * j) % 5 else W.BLUE)
    for e in (-1, 1):                                             # it does not like it
        w.part = "eye"
        w.plate(c + F * 138 + S * (22 + 38 * e) + UP * 14, F, UP, (42, 12, 50), W.BLUE)
        w.plate(c + F * 148 + S * (22 + 35 * e) + UP * 24, F, UP, (19, 9, 22), B)
        w.plate(c + F * 139 + S * (22 + 39 * e) + UP * 52, F, W.unit(S * e - UP * 0.45), (10, 12, 33), B)
    hoop(w, c + F * 152 + S * 22 - UP * 36, F, UP, 17, 7, 11, 11, (B,), tilt=0)
    for i in range(5):                                            # the vest
        q = c + S * (-104 - 13 * i) + UP * (24 + 15 * i) - F * 34
        w.part = "vest"
        w.plate(q, W.unit(F + S * 0.4), W.unit(-S + UP * 1.1), (58 - 9 * i, 8, 21), C if i % 2 else W.BLUE)
    for e in (-1, 1):                                             # ankles
        for k in range(4):
            w.part = "ankle"
            hoop(w, c + S * (62 + 24 * e) + F * 4 - UP * (196 + 36 * k), UP, F, 17, 6, 34, 11, (A, W.BLUE) if k < 3 else (B,), tilt=0)
    for k in range(70):                                           # a little bit, on the wedding
        a = 2.39996 * k
        r = 17 * math.sqrt(k + 2)
        x, y = 40 + r * math.cos(a) * 0.9, 190 + r * math.sin(a)
        z = 40 + (53 * k) % 210
        if x * x + y * y < 90 ** 2 or abs(x - 4) < 40 and abs(y - 190) < 60:
            continue
        w.part = "rain"
        w.plate(P(x, y, z - 0.5 * (x * x + y * y) / R * 0.4), F, UP, (7, 7, 30), W.BLUE if k % 3 else A)


def rescue(w):
    c, d, f, s = at_(0.62, 40, 0)                                 # the engine
    g = W.unit(-f)
    x = np.cross(d, g)
    for i in range(5):
        for e in (-1, 1):
            for h in range(2):
                w.part = "engine"
                w.plate(c + g * 44 * (i - 2) + x * 38 * e + d * (34 + 40 * h), x, d, (43, 12, 39), C if h == 0 or i < 3 else W.BLUE)
            if i % 2 == 0:
                w.part = "wheel"
                hoop(w, c + g * 44 * (i - 2) + x * 47 * e + d * 19, x, d, 18, 7, 12, 11, (B, W.BLUE), tilt=0)
        w.part = "engine"
        w.plate(c + g * 44 * (i - 2) + d * 100, d, g, (74, 12, 43), C if i % 3 else W.BLUE)
    for e in (-1, 1):
        w.part = "engine"
        w.plate(c + g * 111 * e + d * 54, g, d, (72, 12, 78), C)
    p = c + d * 112                                               # the long ladder
    q = P(70, 96, 300)
    v = W.unit(q - p)
    L = float(np.linalg.norm(q - p))
    n = round(L / 40)
    x = W.unit(np.cross(v, UP))
    for i in range(n):
        for e in (-1, 1):
            w.part = "ladder"
            w.plate(p + v * L * (i + 0.5) / n + x * 22 * e, W.unit(np.cross(x, v)), v, (9, 11, L / n * 0.96), W.BLUE)
        w.plate(p + v * L * (i + 0.5) / n, W.unit(np.cross(x, v)), x, (9, 9, 34), C)
    for i, k in enumerate((0.34, 0.62, 0.9)):
        w.part = "folk"
        person(w, p + v * L * k + UP * 9, UP, W.unit(v - UP * (v @ UP)), (C, B, C)[i], W.BLUE, (2.2, 1.5), 1.1)
    w.part = "folk"
    person(w, P(40, 230, 62), UP, W.unit(-S - F * 0.3), B, W.BLUE, (2.7, 2.7), 1.5)   # the verger, off the ground
    for k in range(17):                                           # the wedding
        a = 2.39996 * k
        r = 30 * math.sqrt(k + 1)
        c, d, f, s = at_(0.12 + r * math.cos(a) / R, 262 + r * math.sin(a) * 0.8, 0)
        c = d * rise(d)
        w.part = "folk"
        person(w, c, d, W.unit(turned(d, UP)), (W.BLUE, C, B, A)[0 if k == 0 else k % 4], B if k % 4 != 2 else C, (0.6, 2.6) if k % 3 else (0.5, 0.5), 1.1)
        if k % 3:
            w.part = "brolly"
            hoop(w, c + d * 122, d, f, 25, 7, 28, 7, ((C, W.BLUE), (B, W.BLUE), (A, C))[k % 3], tilt=0.6)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -0.78 < t < 0.92 and -170 < y < 420

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if d @ UP > 0.35 and k % 2:                               # the churchyard
            w.part = "stone"
            for i in range(3):
                q = c + np.cross(d, f) * 48 * (i - 1)
                w.plate(q + d * 25, f, d, (30, 10, 46), W.BLUE if i % 2 else C)
        elif k % 3 == 0:
            for h, r in ((0, 30), (1, 23), (2, 14)):
                w.part = "tree"
                hoop(w, c + d * (36 + 28 * h), d, f, r, 7 - h, 30, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (B, C, C)[k % 3], 1 + k % 3, 0.95, A)
    spread(w, 176, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(y - 30) < 46 and t > 0.2 or abs(math.sin(3 * t)) < 0.08 and d @ UP < 0.5:
            return ("path", W.BLUE, False, 0)
        return ("green", (B if d @ UP > 0.1 else C if d @ UP > -0.4 else A) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(4 * q)) < 0.3 else ((A if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    church(w)
    cloud(w)
    rescue(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bell")
    land.first(w, "eye", "vest", "pane", "folk", "ladder", "ankle", "brolly", "rain", "wheel", "spire", "engine", "lead", "church", "cloud", "stone", "window", "door", "house", "roof", "tree", "path", "green", "land", "core", "core")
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
    "whole": look(F * 620 + UP * 760 + S * 330, UP * 760, 106, UP),
    "cloud": look(P(430, 170, 400), P(20, 110, 410), 104, UP),
    "ladder": look(P(330, -60, 90), P(30, 80, 340), 108, UP),
    "below": look(P(150, 330, 60), P(10, 110, 380), 110, UP),
    "wedding": look(at_(0.62, 420, 200)[0], at_(0.10, 240, 100)[0], 106, at_(0.3)[1]),
    "back": look(at_(-1.28, -90, 250)[0], P(-60, 30, 330), 106, at_(-0.9)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Drizzle", "cytoplasm": ("Puddle", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Birch", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macroglossum", "Space", 4), ("Yi", "Mass", 4), ("Snakefly", "Time", 4), ("Colugo", "Charge", 4), ("Archaeopteryx", "Space", 4))]
HIVES = []

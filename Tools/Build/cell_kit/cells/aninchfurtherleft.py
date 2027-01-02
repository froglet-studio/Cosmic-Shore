"""A picture as big as a village that has been planted in a field with rice, and a tower to look at it from.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "aninchfurtherleft"
SEED = 4415
NAME = "From Down Here It Is Only Wet"
DESCRIPTION = "Every spring the whole village stands in the water and plants a picture. There is green rice, and there is dark rice, and rice that comes up yellow, and everybody has been given a string and a number. This year it is a fish. Nobody in the field can see it. There is a tower with a man on it who shouts, and he has just told them that it has two tails."
ORIGIN = {
    "maker": "a village where nobody came any more",
    "today": "four kinds of rice and nine miles of string",
    "needs": "one man on a tower with a big voice",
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
    return R + 12 + (22 * math.sin(4 * (d @ F) + 2) * math.sin(5 * (d @ S)) if d @ UP < 0.1 else 0)


def at_(d):
    """where that is in the picture"""
    th = math.acos(max(-1.0, min(1.0, d @ UP)))
    v = d - UP * (d @ UP)
    n = max(1e-6, np.linalg.norm(v))
    return th * (v @ F) / n, th * (v @ S) / n


def picture(a, b):
    """a fish. it was only meant to have one tail"""
    c = b - 0.11 * math.sin(2.6 * a + 0.4)                        # it is swimming
    s = (a + 0.52) / 1.30                                         # 0 where the tails begin, 1 at the nose
    if 0 <= s <= 1:
        wide = 0.355 * math.sin(math.pi * (0.09 + 0.91 * s) ** 0.72) ** 0.70 + 0.012
        e = c / wide
        if abs(e) < 1:
            if abs(e) > 0.86:
                return B
            x, y = (s - 0.86) * 1.30, c - 0.10
            if math.hypot(x, y) < 0.030:
                return B
            if math.hypot(x, y) < 0.066:
                return W.BLUE
            if abs(s - 0.735 + 0.05 * e * e) < 0.018:             # where the face stops
                return B
            if s > 0.735 - 0.05 * e * e:
                return C
            if abs(s * 9 - math.floor(s * 9) - 0.15 - 0.5 * e * e) < 0.13 and s > 0.1:
                return B
            return C
    for m in (-1, 1):                                             # and these are the tails
        x = -(a + 0.50)
        y = c - m * (0.03 + 0.62 * x)
        if -0.02 < x < 0.42 and abs(y) < 0.035 + 0.34 * x:
            return B if abs(y) > 0.010 + 0.27 * x or int(x * 22) % 4 == 3 else C
    for a0, side, big in ((0.26, 1, 0.26), (0.20, -1, 0.30), (-0.20, 1, 0.17), (-0.24, -1, 0.17)):   # fins
        y = side * c - 0.25
        x = a0 - a
        if 0.4 * y < x < 0.17 + 0.6 * y and 0 < y < big * (1 - 0.7 * abs(x - 0.2)):
            return B if int((x + y) * 30) % 4 == 0 or y > big * 0.82 else C
    return None


def field(w):
    def paint(d, i, h):
        if d @ UP < 0.27:
            return None
        a, b = at_(d)
        hue = picture(a, b)
        if hue is None:
            k = math.hypot(a, b)
            if abs(k - 1.18) < 0.024:
                return ("rim", C, False, 0)
            return ("rice", A if math.sin(17 * a + 3 * math.sin(6 * b)) > -0.93 else W.BLUE, False, 0)
        return ("fish", hue, False, -7 if hue != W.BLUE else 0)
    ground(w, rise, 104, paint, UP)


def low(w):
    def clear(d, x, z):
        return d @ UP > 0.12

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 3 == 0:                                            # straw roofs, nearly down to the ground
            w.part = "wall"
            for g in (-1, 1):
                w.plate(c + d * 20 + s * 32 * g, s * g, f, (36, 7, 82), W.BLUE)
                w.plate(c + d * 20 + f * 40 * g, f * g, s, (36, 7, 56), W.BLUE)
            w.plate(c + d * 18 + f * 45, f, d, (20, 5, 32), B)
            w.part = "straw"
            for g in (-1, 1):
                for h in range(3):
                    t = (h + 0.5) / 3
                    for m in range(2):
                        w.plate(c + d * (36 + 68 * t) + s * 54 * g * (1 - t) + f * 53 * (m - 0.5), W.unit(s * g * 1.25 + d), f, (30, 12, 50), C if d @ F > 0 else B)
            return
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (54 + 25 * h), d, f, (25, 33, 20)[h], 8, 26, 7, (B,) if d @ F > 0 else (A,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
        stick(w, c, c + d * 45, 10, 10, C)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP >= 0.27:
            return None
        return ("land", C if d @ S > 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def stand(w, d, f, k, bent=True, K=0.8):
    """somebody in a big hat, with wet feet"""
    c = d * (rise(d) + 5)
    s = np.cross(d, f)
    hue = (B, A, W.BLUE)[k % 3]
    w.part = "hat_"
    top = c + d * (62 if bent else 96) * K + f * (30 if bent else 0) * K
    n = W.unit(d + f * (0.9 if bent else 0))
    hoop(w, top, n, s, 17 * K, 8, 20 * K, 4, (C,), tilt=1.0)
    w.plate(top + n * 9 * K, n, s, (9, 6, 9), C)
    if not bent:
        person(w, c, d, f, hue, C, (2.6, 0.5), K)
        return
    w.part = "man"
    for g in (-1, 1):
        stick(w, c + s * 7 * g * K, c + s * 7 * g * K + d * 38 * K, 9 * K, 9 * K, W.BLUE if hue != W.BLUE else B)
        stick(w, c + d * 50 * K + f * 20 * K + s * 11 * g * K, c + d * 9 * K + f * (34 + 6 * g) * K + s * 6 * g * K, 6 * K, 6 * K, hue)
    w.plate(c + d * 49 * K + f * 11 * K, W.unit(d - f * 0.4), W.unit(f + d * 0.4), (21 * K, 14 * K, 36 * K), hue)
    w.part = "seedling"
    for m in range(3):
        stick(w, c + f * 38 * K + s * 5 * (m - 1), c + f * 38 * K + s * 9 * (m - 1) + d * 22 * K, 4, 3, A)


def planters(w):
    n = 0
    for m, (q0, th0) in enumerate(((0.95, 0.12), (1.35, 0.30), (3.4, 1.02), (5.35, 1.02), (0.6, 1.02), (2.0, 1.02))):
        for k in range(7):
            q = q0 + (0.085 / max(0.35, math.sin(th0 + 0.2))) * k
            th = th0 + (0.02 * k if th0 < 0.5 else 0)
            v = F * math.cos(q) + S * math.sin(q)
            d = UP * math.cos(th) + v * math.sin(th)
            if m < 2:
                d = W.unit(UP + F * (0.08 + 0.11 * m) + S * 0.062 * (k - 3))
                f = turned(d, F)
            else:
                f = turned(d, -v)
            n += 1
            stand(w, d, f, n, k != 3 or m % 2 == 0, 0.72)
        w.part = "string"                                         # everybody stands along this
        if m < 2:
            continue
        for k in range(6):
            q, q1 = q0 + 0.10 * k, q0 + 0.10 * (k + 0.94)
            p = [W.unit(UP * math.cos(th0 - 0.11) + (F * math.cos(x) + S * math.sin(x)) * math.sin(th0 - 0.11)) for x in (q, q1)]
            stick(w, p[0] * (R + 24), p[1] * (R + 24), 4, 4, C)


def tower(w):
    d = W.unit(UP * 0.40 - F * 0.92 + S * 0.05)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (rise(d) - 4)
    tall = 330.0
    w.part = "leg"
    for g in (-1, 1):
        for e in (-1, 1):
            p, q = c + (s * g + f * e) * 56, c + (s * g + f * e) * 26 + d * tall
            for h in range(5):
                stick(w, p + (q - p) * h / 5, p + (q - p) * (h + 0.95) / 5, 12, 12, C)
    w.part = "brace"
    for h in range(4):
        t = (h + 0.5) / 5
        b = 56 - 30 * t
        for v, x in ((s, f), (-s, f), (f, s), (-f, s)):
            stick(w, c + v * b - x * (b - 9) + d * tall * (h + 0.16) / 5, c + v * (b - 6) + x * (b - 15) + d * tall * (h + 0.90) / 5, 6, 6, W.BLUE)
    w.part = "deck"
    for i in range(3):
        w.plate(c + d * (tall + 8) + f * 33 * (i - 1), d, s, (31, 8, 100), B)
    for v, x in ((s, f), (-s, f), (f, s), (-f, s)):
        w.plate(c + d * (tall + 40) + v * 49, v, x, (6, 6, 96), C)
        for g in (-1, 1):
            stick(w, c + d * (tall + 12) + v * 47 + x * 44 * g, c + d * (tall + 104) + v * 47 + x * 44 * g, 6, 6, C)
    w.part = "straw"
    for h in range(3):
        hoop(w, c + d * (tall + 118 + 20 * h), d, f, 60 - 20 * h, 10, 30, 8, (C,), tilt=0.9, off=0.5 * (h % 2))
    o = c + d * (tall + 13)
    person(w, o + f * 18, d, f, A, B, (1.4, 2.6), 0.92)
    w.part = "horn"
    for h in range(3):
        hoop(w, o + f * (36 + 13 * h) + d * 82, f, d, 6 + 5 * h, 7, 13, 4, (C,), tilt=-0.35)
    person(w, o - f * 14 - s * 22, d, W.unit(f + s * 0.4), B, W.BLUE, (0.4, 2.9), 0.8)
    w.part = "stair"
    for k in range(20):
        q = 0.9 * k
        w.plate(c + d * (14 + 15.4 * k) + (f * math.cos(q) + s * math.sin(q)) * 17, d, f * math.cos(q) + s * math.sin(q), (15, 4, 26), A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    planters(w)
    tower(w)
    field(w)
    low(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    planters(w)
    tower(w)
    field(w)
    low(w)
    core(w)
    air.fill(w, "duck", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "hat_", "hat", "arm", "man", "seedling", "string", "horn", "deck", "stair", "brace", "leg", "straw", "wall", "tree", "fish", "rim", "rice", "land", "core", "core")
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
    "whole": look(UP * 1130 - F * 230 + S * 40, UP * 440, 104, F),
    "tower": look(W.unit(UP * 0.40 - F * 0.92) * (R + 440) + UP * 120, UP * 440, 104, UP),
    "low": look(W.unit(UP - F * 0.30 + S * 0.30) * (R + 110), W.unit(UP + F * 0.25) * (R + 30), 104, UP),
    "side": look(F * 760 + S * 460 + UP * 760, UP * 360, 104, UP),
    "feet": look(W.unit(UP + F * 0.36 + S * 0.10) * (R + 74), W.unit(UP + F * 0.04 - S * 0.05) * (R + 40), 104, UP),
    "far": look(-F * 900 - S * 700 + UP * 460, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tussock", "cytoplasm": ("Leaf", "even"), "sky": "Holdstill"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Alucita", "Time", 4), ("Mantid", "Mass", 4), ("SwordBill", "Charge", 4), ("Wasp", "Space", 4), ("Equus", "Mass", 2))]
HIVES = []

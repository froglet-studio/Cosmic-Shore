"""A shadow that has been kept in after school
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shadowkeptin"
SEED = 4899
NAME = "It Can Go When It Has Said Sorry"
DESCRIPTION = "One of the shadows would not lie down when it was told. It has been kept in. It is sitting at a desk made for a much smaller shadow, and the sun is outside waiting to walk it home."
ORIGIN = {
    "maker": "a shadow, that would not lie down",
    "today": "a desk, for a smaller one",
    "needs": "four o'clock",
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


def desk(w, c, u, f, k, hue):
    s = np.cross(u, f)
    for i in (-1, 1):
        w.part = "desk"
        w.plate(c + u * 62 * k + s * 24 * k * i, W.unit(u - f * 0.16), f, (47 * k, 9, 58 * k), hue)
        w.plate(c + u * 28 * k + s * 41 * k * i, s, u, (44 * k, 8, 52 * k), W.BLUE)
        w.plate(c + u * 34 * k - f * 58 * k + s * 24 * k * i, u, f, (46 * k, 9, 38 * k), hue)
        w.plate(c + u * 15 * k - f * 58 * k + s * 38 * k * i, s, u, (24 * k, 7, 30 * k), W.BLUE)


def rest(w):
    for i in range(15):                                           # a schoolroom, and the board is at the F end
        for j in range(11):
            w.part = "boards"
            w.plate(P(50 * (i - 7), 50 * (j - 5), 32), UP, F, (49, 13, 48), C if (i + j) % 2 else (W.BLUE if (i * j) % 3 == 0 else C))
    for j in range(11):                                           # back wall and front wall
        for h in range(8):
            y = 50 * (j - 5)
            w.part = "wall"
            if not (2 <= h <= 5 and 1 <= j <= 9):
                w.plate(P(366, y, 62 + 48 * h), F, UP, (49, 12, 47), A if h > 2 else B)
            else:
                w.part = "black"
                w.plate(P(362, y, 62 + 48 * h), F, UP, (49, 10, 47), B)
    for i in range(15):                                           # and the windows are down this side
        for h in range(8):
            x = 50 * (i - 7)
            if 2 <= h <= 6 and i % 4 != 0:
                if i % 4 == 2:
                    w.part = "bar"
                    w.plate(P(x, 270, 62 + 48 * h), S, UP, (8, 10, 47), W.BLUE)
                continue
            w.part = "wall"
            w.plate(P(x, 270, 62 + 48 * h), S, UP, (49, 12, 47), A if h > 2 else B)
    for ln in range(9):                                           # I must lie down when I am told
        for m in range(17):
            if m in (1, 6, 10, 14) or (ln == 8 and m > 5):
                continue
            y = 200 - 24.5 * m
            z = 346 - 23 * ln
            w.part = "chalk"
            w.plate(P(352, y, z), F, W.unit(UP * (1 if (3 * m) % 4 else 0.3) + S * 0.7 * math.sin(2.7 * m)), (5, 5, 14 + 3 * ((5 * m) % 2)), W.BLUE)
    c = P(0, -40, 40)                                             # it is a big one, and it is all knees
    f, u, s = F, UP, np.cross(UP, F)
    desk(w, c + F * 60, UP, F, 1.0, W.BLUE)
    for e in (-1, 1):
        for q, (x0, y0, z0, x1, y1, z1) in enumerate(((-40, 36, 44, 70, 104, 150), (70, 104, 150, 92, 118, 8))):
            a0, a1 = c + F * x0 + S * y0 * e + UP * z0, c + F * x1 + S * y1 * e + UP * z1
            v = W.unit(a1 - a0)
            L = float(np.linalg.norm(a1 - a0))
            n = max(2, round(L / 38))
            for i in range(n):
                w.part = "shadow"
                for g in (-1, 1):
                    w.plate(a0 + v * L * (i + 0.5) / n + np.cross(v, W.unit(np.cross(v, UP + F * 0.2))) * 15 * g, W.unit(np.cross(v, W.unit(np.cross(v, UP + F * 0.2)))), v, (42, 14, L / n * 0.95), B)
        w.part = "shadow"
        w.plate(c + F * 128 + S * 122 * e + UP * 6, UP, F, (44, 15, 92), B)
    for h in range(6):
        r = (62, 68, 74, 80, 82, 66)[h]
        w.part = "shadow"
        hoop(w, c - F * (44 - 6 * h) + UP * (54 + 40 * h), W.unit(UP + F * 0.18), F, r, round(math.tau * r / 38), 40, 15, (B,), tilt=(0, 0, 0, 0.1, 0.35, 0.8)[h], off=h % 2)
    m0 = c + F * 26 + UP * 330                                    # with its chin in its hand
    orb(w, m0, UP, W.unit(F + S * 0.8 - UP * 0.1), 62, ((B,), (B, B)), "shadow", 6, 30)
    g = W.unit(F + S * 0.8 - UP * 0.1)
    q = W.unit(np.cross(UP, g))
    for e in (-1, 1):
        w.part = "face"
        w.plate(m0 + W.unit(g + q * 0.36 * e + UP * 0.12) * 71, g, q, (9, 10, 25), W.BLUE)
        w.plate(m0 + W.unit(g + q * 0.38 * e + UP * 0.42) * 71, g, W.unit(q * e - UP * 0.45), (8, 11, 29), W.BLUE)
    w.part = "face"
    w.plate(m0 + W.unit(g - UP * 0.42 + q * 0.1) * 71, g, W.unit(q + UP * 0.25), (8, 11, 27), W.BLUE)
    tube(w, [c - F * 6 + UP * 268 - S * 74, c + F * 74 + UP * 112 - S * 64, m0 + g * 20 - UP * 74], 19, (B,), "shadow", 24)
    tube(w, [c - F * 6 + UP * 268 + S * 74, c + F * 34 + UP * 170 + S * 116, c + F * 92 + UP * 92 + S * 14], 19, (B,), "shadow", 24)
    for i in range(9):                                            # and the rest of it goes out of the door
        for j in range(3):
            w.part = "tail"
            x = -96 - 34 * i
            yy = -40 + 26 * math.sin(0.6 * i) + 37 * (j - 1)
            if x > -372:
                w.plate(P(x, yy, 46), UP, F, (36, 8, 33), B)
    for i in range(62):
        t = i / 62
        c0, d, f1, s1 = at_(-0.80 - 2.0 * t, -40 + 90 * math.sin(5 * t), 0)
        for m in range(4 if t < 0.7 else 3):
            w.part = "tail"
            w.plate(d * (R + 26) + s1 * 37 * (m - 1.5), d, f1, (36, 8, 15 + 13 * (m % 2)) if t > 0.94 else (36, 8, 28), B)
    for i in range(3):                                            # everybody else has gone home
        for j in range(4):
            x, y = -250 + 130 * i, 160 - 104 * j
            if abs(x - 40) < 150 and abs(y + 40) < 130:
                continue
            desk(w, P(x, y, 40), UP, F, 0.86, (A, C)[(i + j) % 2])
    for m in range(12):                                           # it is only ten to
        a = math.tau * m / 12
        w.part = "clock"
        w.plate(P(350, 0, 428) + (UP * math.cos(a) + S * math.sin(a)) * 32, F, np.cross(F, UP * math.cos(a) + S * math.sin(a)), (12, 10, 17), C)
    for v, l in ((W.unit(UP * math.cos(1.05) + S * math.sin(1.05)), 24), (W.unit(UP * 0.36 - S * 0.87), 17)):
        w.part = "clock"
        w.plate(P(344, 0, 428) + v * l * 0.5, F, v, (5, 5, l), W.BLUE)
    k0 = P(110, 470, 250)                                         # the sun is outside, waiting to walk it home
    v = W.unit(-S + UP * 0.12 - F * 0.2)
    orb(w, k0, UP, v, 92, ((C, C, W.BLUE), (C,)), "sun", 8, 36)
    for i in range(14):
        a = math.tau * i / 14
        o = UP * math.cos(a) + np.cross(UP, v) * math.sin(a)
        for m in range(2):
            w.part = "sun"
            w.plate(k0 + o * (122 + 36 * m), v, o, (24 - 8 * m, 12, 33), C if m == 0 else B)
    for e in (-1, 1):
        w.part = "face"
        qq = np.cross(UP, v)
        w.plate(k0 + W.unit(v + qq * 0.34 * e + UP * 0.1) * 103, v, UP, (13, 10, 21), W.BLUE)
        w.plate(k0 + W.unit(v + qq * 0.14 * e - UP * 0.36) * 103, v, W.unit(qq * e + UP * 0.4), (9, 10, 25), B)
        for m in range(3):
            w.part = "leg"
            w.plate(k0 - UP * (116 + 38 * m) + qq * 30 * e, v, UP, (17, 17, 36), B if m % 2 else W.BLUE)
        tube(w, [k0 - UP * 20 + qq * 100 * e, k0 - UP * 62 + qq * 128 * e + v * 20], 10, (C,), "leg", 16)
    for h in range(3):                                            # it has brought a coat
        w.part = "coat"
        hoop(w, k0 - UP * (90 + 34 * h) + np.cross(UP, v) * 134 + v * 20, UP, v, 21 + 5 * h, 7, 33, 8, (A, W.BLUE), tilt=-0.2, off=h % 2)

    def clear(d1, x, z):
        return d1 @ UP > 0.52 or abs(d1 @ S) < 0.24 and d1 @ F < 0.2

    def put(k, d1, x, z):                                         # all of the others are at home, lying down
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 2:
            hs(w, c1 + d1 * 2, d1, f1, (A, W.BLUE)[k // 2 % 2], C, 1 + k % 3 // 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
        l = turned(d1, -S * 0.8 - UP * 0.4)
        for m in range(4):
            w.part = "tail"
            w.plate(d1 * (R + 24) + l * (72 + 33 * m), d1, l, (40 - 8 * m, 7, 31), B)
    spread(w, 142, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if (h // 3) % 2 else C) if (i + 2 * h) % 6 else B, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if math.cos(q) > 0 else A) if (int(q * 5) + int(lat * 5)) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "chair", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "face", "chalk", "clock", "desk", "shadow", "tail", "coat", "leg", "sun", "bar", "black", "wall", "boards", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(-560, 640, 460), P(60, 40, 150), 108, UP),
    "it": look(P(260, 150, 240), P(0, -40, 230), 108, UP),
    "class": look(P(-320, 60, 330), P(200, -20, 210), 112, UP),
    "board": look(P(90, 150, 330), P(362, -20, 260), 108, UP),
    "sun": look(P(-60, 150, 260), P(130, 480, 240), 106, UP),
    "tail": look(at_(-1.15, 90, 190)[0], at_(-2.0, 0, 50)[0], 110, at_(-1.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Script", "cytoplasm": ("Swarm", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Charge", 4), ("Lemur", "Mass", 3), ("Porcupine", "Space", 3), ("Tomopteris", "Time", 4), ("Hylobates", "Time", 4))]
HIVES = []

"""a lighthouse that has been sent to bed, reading under the blankets by its own light
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lighthousebed"
SEED = 4797
NAME = "Lights Out, We Said Half an Hour Ago"
DESCRIPTION = "The lighthouse has been sent to bed. You can see the light going round under the blankets. It says it is asleep. It is on chapter nine and somebody is in a cave. The ships have all come in close to hear what happens. Lights out, we said, half an hour ago. Just to the end of the page, it says."
ORIGIN = {
    "maker": "a lighthouse, which was told",
    "today": "one bed, and its own light",
    "needs": "to get to the end of the page",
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


ZB = R + 118


def P(a, r, z):
    return UP * (ZB + z) + (F * math.cos(a) + S * math.sin(a)) * r


def tent(a, q):
    """blankets, with somebody in them"""
    KEYS = ((26, 416), (92, 396), (146, 330), (176, 236), (204, 140), (250, 54), (330, 16))
    g = q * (len(KEYS) - 1)
    i = min(int(g), len(KEYS) - 2)
    g -= i
    k = [KEYS[max(0, min(len(KEYS) - 1, i + m))] for m in (-1, 0, 1, 2)]
    r, z = (0.5 * (2 * k[1][x] + (k[2][x] - k[0][x]) * g + (2 * k[0][x] - 5 * k[1][x] + 4 * k[2][x] - k[3][x]) * g * g + (3 * k[1][x] - k[0][x] - 3 * k[2][x] + k[3][x]) * g ** 3) for x in (0, 1))
    r *= 1 + 0.055 * q * math.cos(9 * a) + 0.10 * q * abs(math.cos(a))
    return P(a, r, z)


def blankets(w):
    m = 13
    for i in range(m):
        q = (i + 0.5) / m
        r = float(np.linalg.norm(tent(1.57, q) - UP * float(tent(1.57, q) @ UP)))
        n = max(6, round(math.tau * r / 46))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            b = (a + math.pi) % math.tau - math.pi
            if abs(b) < 0.60 * smooth(0.10, 0.34, q) + 0.02 and q > 0.12:
                continue
            p = tent(a, q)
            v = tent(a, min(1, q + 0.5 / m)) - tent(a, max(0, q - 0.5 / m))
            x = tent(a + math.pi / n, q) - tent(a - math.pi / n, q)
            k = W.unit(np.cross(x, v))
            lit = abs(abs(((a - 0.9 + math.pi) % math.tau) - math.pi) - 0.0) < 0.42 and 0.22 < q < 0.5    # you can see the light going round
            w.part = "blanket"
            w.plate(p, k, W.unit(v), (float(np.linalg.norm(x)) * 0.95, 12, float(np.linalg.norm(v)) * 0.95), C if lit else W.BLUE if (i // 2 + j) % 6 == 0 else A)


def reader(w):
    for h in range(7):
        r = 72 - 3.6 * h
        w.part = "tower"
        hoop(w, P(0, 0, 21 + 37 * h), UP, F, r, 10, 36, 13, (C,) if h % 2 else (W.BLUE, W.BLUE, W.BLUE, C), tilt=0.09, off=h % 2)
    w.part = "gallery"
    hoop(w, P(0, 0, 264), UP, F, 62, 10, 13, 26, (C,), tilt=0)
    for k in range(6):
        a = math.tau * k / 6
        w.part = "lamp"
        w.plate(P(a, 38, 298), W.unit(P(a, 1, 0) - P(a, 0, 0)), UP, (11, 11, 50), W.BLUE)
    hoop(w, P(0, 0, 298), UP, F, 16, 6, 40, 12, (C,), tilt=0)
    w.part = "gallery"
    hoop(w, P(0, 0, 336), UP, F, 34, 7, 30, 12, (B, W.BLUE), tilt=0.7)
    for e in (0, 1):                                              # going round
        a = 0.9 + math.pi * e
        o = F * math.cos(a) + S * math.sin(a)
        for m in range(3):
            w.part = "beam"
            w.plate(P(a, 66 + 30 * m, 298 - 4 * m), UP, o, (13 + 9 * m, 9 + 4 * m, 28), C if m % 2 == 0 else W.BLUE)
    for e in (-1, 1):                                             # it says it is asleep
        a = 0.36 * e
        n = F * math.cos(a) + S * math.sin(a)
        w.part = "face"
        w.plate(P(a, 71, 214), n, UP, (30, 11, 34), W.BLUE)
        w.plate(P(a, 80, 206), n, UP, (12, 10, 14), B)
        w.plate(P(a, 76, 238), n, W.unit(np.cross(UP, n) + UP * 0.35 * e), (9, 12, 34), B)
    for k in (-1, 0, 1):
        n = F * math.cos(0.12 * k) + S * math.sin(0.12 * k)
        w.plate(P(0.17 * k, 78, 176 + 4 * abs(k)), n, W.unit(np.cross(UP, n) + UP * 0.4 * k), (9, 11, 14), B)
    c = P(0, 158, 128)                                            # chapter nine
    n = W.unit(-F + UP * 0.75)
    u = W.unit(UP + F * 0.75)
    for e in (-1, 1):
        x = S * e
        for m in range(3):
            w.part = "book"
            w.plate(c + W.unit(x - n * 0.0) * (23 + 0 * m) + n * (3 + 7 * m) + u * 26 * (0), W.unit(n - x * (0.28 - 0.06 * m)), u, (42 - 3 * m, 5, 92 - 6 * m), B if m == 0 else W.BLUE)
        for i in range(4):
            w.part = "print"
            w.plate(c + x * 23 + n * 24 + u * (28 - 18 * i), W.unit(n - x * 0.16), x, (6, 4, 26 - 8 * (i == 3)), B)
        p, q = P(0.95 * e, 68, 150), c + x * 52 - u * 10          # holding it
        v = W.unit(q - p)
        L = float(np.linalg.norm(q - p))
        for i in range(3):
            w.part = "arm"
            hoop(w, p + v * L * (i + 0.5) / 3, v, UP, 11, 5, L / 3 * 0.95, 9, (C, W.BLUE), tilt=0)


def bed(w):
    for i in range(-8, 9):
        for j in range(-5, 6):
            w.part = "sheet"
            w.plate(P(0, 0, -8) + F * 44 * i + S * 44 * j, UP, F, (42, 15, 42), W.BLUE if (i + j) % 2 else C)
    for i in range(-8, 9):
        for e in (-1, 1):
            w.part = "bed"
            w.plate(P(0, 0, -36) + F * 44 * i + S * 247 * e, S, F, (56, 13, 43), B)
    for i in range(-5, 6):
        for h in range(5):
            w.part = "bed"
            w.plate(P(0, 0, -34 + 44 * h - 0.9 * (i * i) * (h == 4)) - F * 384 + S * 44 * i, F, UP, (42, 15, 43), B if (i + h) % 4 else W.BLUE)
        w.plate(P(0, 0, -34) + F * 384 + S * 44 * i, F, UP, (42, 15, 43), B)
        if i % 2 == 0:
            w.plate(P(0, 0, 8) + F * 384 + S * 44 * i, F, UP, (15, 13, 40), B)
        w.plate(P(0, 0, 38) + F * 384 + S * 44 * i, F, S, (18, 18, 42), W.BLUE)
    for e in (-1, 1):
        for x, top in ((384, 72), (-384, 210)):
            for h in range(6):
                z = -70 - 40 * h
                q = P(0, 0, z) + F * x + S * 236 * e
                if float(np.linalg.norm(q)) > R + 30:
                    w.part = "bed"
                    w.plate(q, F, UP, (24, 24, 39), B)
            w.part = "knob"
            hoop(w, P(0, 0, top) + F * x + S * 236 * e, UP, F, 20, 7, 30, 12, (C, W.BLUE), tilt=0)
    for i in range(-3, 4):                                        # the pillow, for show
        for h, z in ((0, 30), (1, 62)):
            w.part = "pillow"
            w.plate(P(0, 0, z) - F * (338 - 6 * abs(i) * h) + S * 46 * i, W.unit(F + UP * 0.6 * h), UP, (44, 22, 34), W.BLUE if i % 2 else A)
    for e in (-1, 1):                                             # slippers
        c, d, f, s = at_(1.08, 46 * e, 0)
        w.part = "slipper"
        for i in range(4):
            w.plate(c + d * 7 - f * 26 * (i - 1.5), d, f, (38, 10, 25), C)
        hoop(w, c + d * 22 + f * 24, f, d, 19, 7, 42, 9, (B, C), tilt=0.1)


def ship(w, c, d, f, k):
    s = np.cross(d, f)
    hue = (B, C, W.BLUE)[k % 3]
    for i in range(5):
        q = (i - 2) / 2
        wide = 27 * (1 - 0.62 * max(0, q) ** 2)
        for e in (-1, 1):
            w.part = "hull"
            w.plate(c + f * 34 * (i - 2) + s * wide * e + d * (19 + 5 * q * q), W.unit(s * e - d * 0.25 + f * 0.6 * max(0, q)), f, (36, 10, 33), hue)
        w.part = "deck"
        w.plate(c + f * 34 * (i - 2) + d * 34, d, f, (wide * 1.5, 7, 33), W.BLUE if hue != W.BLUE else C)
    if k % 2:
        for m in range(2):
            w.part = "cabin"
            w.plate(c - f * 26 + d * (54 + 28 * m), f, s, (27, 40 - 12 * m, 38 - 12 * m), C if hue != C else W.BLUE)
        w.part = "funnel"
        hoop(w, c - f * 26 + d * 118, d, f, 11, 6, 40, 8, (B if hue != B else C, W.BLUE), tilt=0)
    else:
        for h in range(4):
            w.part = "mainsail"
            w.plate(c - f * 8 + d * (60 + 33 * h) , W.unit(f + s * 0.3), d, (74 - 16 * h, 8, 31), W.BLUE if hue != W.BLUE else C)
    w.part = "folk"                                               # come in close to hear
    person(w, c + f * 44 + d * 38, d, f, C if hue != C else W.BLUE, B, (0.4, 2.3), 0.62)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S)))
        return d @ UP > 0.62 or abs(y) < 0.24 and 0.8 < t < 1.3

    def put(k, d, x, z):
        ship(w, d * (rise(d) + 2), d, W.unit(turned(d, UP)), k)
    spread(w, 158, clear, put)

    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, float(d @ UP))))
        if q < 1.24:
            return ("mat", C if int(q * 9) % 2 else B, False, 0)
        return ("sea", (B if (h // 3) % 2 else A) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(2 * q) > 0.55 else ((B if lat > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    reader(w)
    blankets(w)
    bed(w)
    rest(w)
    core(w)
    air.fill(w, "book", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="gulls")
    land.first(w, "face", "print", "book", "beam", "arm", "lamp", "gallery", "folk", "knob", "slipper", "funnel", "cabin", "mainsail", "deck", "hull", "tower", "pillow", "blanket", "sheet", "bed", "mat", "sea", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 880 + S * 440, UP * 720, 106, UP),
    "in": look(P(0.06, 420, 150), P(0, 0, 190), 104, UP),
    "page": look(P(0.50, 128, 290), P(0, 130, 120), 108, UP),
    "lamp": look(P(2.6, 118, 130), P(0.6, 60, 290), 112, UP),
    "bed": look(P(2.75, 640, 330), P(0, 0, 150), 104, UP),
    "ships": look(at_(1.62, 130, 210)[0], P(0, 100, 150), 106, at_(1.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Heneedstogo", "cytoplasm": ("Midnight", "even"), "sky": "Undertheotherarm"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BlanketOctopus", "Time", 4), ("Euprymna", "Space", 4), ("Cotylorhiza", "Charge", 4), ("Puffer", "Mass", 4), ("HorseshoeCrab", "Time", 4))]
HIVES = []

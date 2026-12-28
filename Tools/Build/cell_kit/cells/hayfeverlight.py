"""A lighthouse with hay fever, and all of the ships leaning over
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hayfeverlight"
SEED = 4896
NAME = "Everybody Duck"
DESCRIPTION = "The lighthouse has got hay fever. It has a hanky as big as a mainsail. When it goes, all of the ships lean over together, and the light goes on for a fortnight in the wrong place."
ORIGIN = {
    "maker": "a lighthouse, in June",
    "today": "a hanky as big as a mainsail",
    "needs": "all of the grass there is",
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


def rest(w):
    q0 = P(-30, 0, 10)                                            # it has got its head back
    for h in range(11):
        a = -0.05 - 0.026 * h
        v = W.unit(UP * math.cos(a) + F * math.sin(a))
        r = 108 - 4.2 * h
        w.part = "tower"
        hoop(w, q0 + v * 20, v, F, r, round(math.tau * r / 42), 39, 15, ((B,), (B,), (W.BLUE,))[h % 3], tilt=0.06, off=h % 2)
        q0 = q0 + v * 40
    for i in range(16):
        a = math.tau * i / 16
        g = W.unit(np.cross(S, v))
        o = g * math.cos(a) + S * math.sin(a)
        w.part = "rail"
        w.plate(q0 + v * 8 + o * 84, v, np.cross(v, o), (34, 11, 34), C)
        w.plate(q0 + v * 32 + o * 98, o, v, (7, 7, 38), C)
    g = W.unit(np.cross(S, v))
    g = g if g @ F > 0 else -g
    c = q0 + v * 74                                               # the lamp room
    for h in range(3):
        w.part = "lamp"
        hoop(w, c + v * (34 * (h - 1)), v, g, 58, 9, 32, 9, (C, W.BLUE), tilt=0, off=0)
    for h, r in enumerate((68, 46, 20)):
        w.part = "cap"
        hoop(w, c + v * (62 + 22 * h), v, g, r, 11 - 3 * h, 34, 13, (B, B, W.BLUE), tilt=(0.6, 0.9, 1.0)[h], off=h % 2)
    m0 = q0 - v * 74                                              # this is its face, and it is going to go
    for e in (-1, 1):
        w.part = "face"
        o = W.unit(g + S * 0.52 * e)
        w.plate(m0 + v * 14 + o * 75, o, W.unit(S * e + v * 0.5), (9, 11, 40), C)
        w.plate(m0 + v * 2 + o * 75, o, W.unit(S * e - v * 0.3), (9, 11, 36), C)
        w.plate(m0 + v * 38 + o * 73, o, W.unit(S * e - v * 0.5), (11, 12, 40), W.BLUE if e > 0 else C)
    orb(w, m0 - v * 18 + g * 88, v, g, 29, ((C,), (C, B)), "face", 4, 20)
    w.part = "face"
    hoop(w, m0 - v * 62 + g * 86, g, v, 20, 8, 14, 13, (C,), tilt=0)
    for i in range(9):                                            # a hanky as big as a mainsail
        for j in range(8):
            x, y = 36 * (i - 4), 36 * (j - 3.5)
            z = 24 * math.sin(0.021 * x + 1) * math.cos(0.027 * y) + 13 * math.sin(0.05 * (x + y))
            q = m0 + g * (232 + z) + v * (x - 60) + S * y
            nn = W.unit(g - v * 24 * 0.021 * math.cos(0.021 * x + 1) * math.cos(0.027 * y) + S * 24 * 0.027 * math.sin(0.021 * x + 1) * math.sin(0.027 * y))
            edge = i in (0, 8) or j in (0, 7)
            w.part = "hanky"
            w.plate(q, nn, v, (35, 7, 35), A if edge or (i + j) % 6 == 0 else W.BLUE)
    for e in (-1, 1):                                             # held at both corners
        tube(w, [q0 - v * 190 + S * 78 * e, q0 - v * 170 + S * 170 * e + g * 90, m0 + g * 226 + v * 70 + S * 134 * e], 17, (B, W.BLUE), "arm", 24)
    for i in range(3):                                            # and a box of the other sort
        d = W.unit(P(-120, 230, low(-120, 230)))
        f1 = turned(d, F)
        s1 = np.cross(d, f1)
        for e in (-1, 1):
            w.part = "box"
            w.plate(d * (R + 48) + f1 * 40 * e + s1 * 50 * (i - 1), f1, d, (49, 9, 70), A)
        w.plate(d * (R + 86) + s1 * 50 * (i - 1), d, f1, (49, 8, 78), A if i != 1 else W.BLUE)
        w.part = "hanky"
        w.plate(d * (R + 108 + 26 * i) + s1 * 9 * math.sin(2 * i), W.unit(f1 + d * 0.3 * i), d, (52 - 9 * i, 6, 32), W.BLUE)
        for m in range(4):                                        # the used ones
            d3 = W.unit(P(-230 + 60 * i + 9 * m, 130 + 40 * m + 20 * i, low(-200, 200)))
            orb(w, d3 * (R + 33), d3, turned(d3, F + S * m), 19, ((W.BLUE,), (W.BLUE, A)), "wad", 3, 20)
    for i in range(12):                                           # all of the ships lean over together
        t = 0.98 + 0.34 * (i // 2)
        c0, d, f1, s1 = at_(t, 128 * (1 if i % 2 else -1), 0)
        l = 0.75 * math.exp(-0.25 * (i // 2)) + 0.1
        u1 = W.unit(d + f1 * l)
        sx = s1
        for m in range(6):
            x = (m - 2.5) / 2.5
            for e in (-1, 1):
                w.part = "ship"
                w.plate(d * (R + 40 + 11 * x * x) + sx * 66 * x + np.cross(u1, sx) * (25 - 14 * x * x) * e, W.unit(np.cross(u1, sx) * e + sx * 0.4 * x), sx, (34, 10, 27), (B, C)[i // 2 % 2])
            w.plate(d * (R + 48 + 11 * x * x) + sx * 66 * x, u1, sx, (40 - 22 * x * x, 8, 26), W.BLUE)
        for k in (-1, 1):
            for h in range(4):
                w.part = "sail"
                w.plate(d * (R + 48) + u1 * (34 + 33 * h) + sx * 36 * k, W.unit(np.cross(u1, sx)), u1, (62 - 11 * h, 7, 32), (C, B)[i // 2 % 2] if h % 2 else W.BLUE)
        w.part = "folk"
        w.plate(d * (R + 48) + u1 * 184, W.unit(np.cross(u1, sx)), u1, (7, 7, 34), W.BLUE)
    for i in range(70):                                           # everybody duck
        t = i / 70
        a = 2.4 * i
        q = m0 + g * (300 + 300 * t) - v * (60 + 200 * t * t) + (S * math.cos(a) + v * math.sin(a)) * (40 + 210 * t) * math.sqrt((i % 7 + 1) / 7)
        if np.linalg.norm(q) < R + 40:
            continue
        w.part = "spray"
        w.plate(q, W.unit(S * math.cos(a) + v * math.sin(a)), W.unit(g + (S * math.cos(a) + v * math.sin(a)) * 0.5), (11, 9, 34), A if i % 3 else W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.66 or abs(d @ S) < 0.42 and d @ F > 0

    def put(k, d, x, z):                                          # and this is what is doing it
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 5 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k // 5 % 2], C, 1, 1.0, A)
            return
        for m in range(3):
            a = 2.1 * m + k
            o = f * math.cos(a) + s * math.sin(a)
            for h in range(3):
                w.part = "stalk"
                w.plate(c + o * (11 + 5 * h * h) + d * (21 + 40 * h), W.unit(o - d * 0.2 * h), W.unit(d + o * 0.22 * h), (9, 8, 40), A if k % 2 else B)
            for h in range(4):
                for e in (-1, 1):
                    w.part = "seed"
                    v1 = W.unit(d + o * 0.6)
                    q1 = np.cross(v1, o)
                    w.plate(c + o * 36 + d * 134 + v1 * 18 * h + q1 * 8 * e, o, W.unit(v1 + q1 * 0.6 * e), (11, 9, 23), C if (h + m) % 3 else W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (A if abs(d @ S) < 0.42 and d @ F > 0 and d @ UP < 0.7 else (B if (h // 3) % 2 else C)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else W.BLUE) if int(q * 5) % 5 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "flower", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "face", "rail", "lamp", "cap", "arm", "hanky", "box", "wad", "folk", "ship", "sail", "spray", "tower", "seed", "stalk", "window", "door", "house", "roof", "land", "core", "core")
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
    "whole": look(P(760, -460, 380), P(80, 0, 230), 110, UP),
    "sneeze": look(P(330, 230, 560), P(20, 0, 430), 106, UP),
    "up": look(P(200, 60, 60), P(0, 0, 450), 112, UP),
    "ships": look(at_(0.75, 0, 250)[0], at_(1.5, 0, 90)[0], 112, at_(1.0)[1]),
    "grass": look(W.unit(-F + UP * 0.2 + S * 0.3) * (R + 270), W.unit(-F - UP * 0.5 + S * 0.1) * (R + 90), 108, -F),
    "back": look(P(-420, 190, 470), P(0, 0, 400), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tussock", "cytoplasm": ("Meadow", "streams"), "sky": "Pencil"}
FLORA = [
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tridacna", "Mass", 4), ("Harlequin", "Charge", 4), ("Chelmon", "Space", 4), ("Amblyrhynchus", "Time", 4), ("CoconutCrab", "Time", 4))]
HIVES = []

"""An inflatable city being blown up with a foot pump
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cityinflates"
SEED = 4894
NAME = "It Is Only the Post Office to Go"
DESCRIPTION = "The city came in a bag. It is nearly all up. Six people are on the foot pump, and the cathedral has got a slow leak. It is only the post office to go."
ORIGIN = {
    "maker": "one city, in a bag",
    "today": "six people and a foot pump",
    "needs": "a patch, for the cathedral",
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


def blown(w, c, u, f, a, b, h, hue, trim, full=1.0, lean=0.0, wins=1, part="balloon"):
    """a block of flats that is mostly air: it bulges in the middle, and it has fat corners"""
    s = np.cross(u, f)
    v = W.unit(u + s * lean + f * lean * 0.4)
    n = max(2, round(h / 42))
    for j in range(n):
        z = h * (j + 0.5) / n
        t = 2 * (j + 0.5) / n - 1
        bulge = 1 + 0.17 * full * (1 - t * t) - (1 - full) * 0.35 * (j / n)
        sag = v * z * (0.55 + 0.45 * full)
        for (o, q, l, off) in ((f, s, a, b), (-f, s, a, b), (s, f, b, a), (-s, f, b, a)):
            m = max(1, round(l * bulge / 46))
            for i in range(m):
                x = ((i + 0.5) / m - 0.5) * l * bulge
                w.part = part
                w.plate(c + sag + o * (off / 2 * bulge + 9 * (1 - (2 * x / l / bulge) ** 2)) + q * x, W.unit(o - u * t * 0.36 + q * x / l * 0.4), v, (l * bulge / m * 0.95, 13, h / n * 0.95), hue if (i + j) % 5 or part != "balloon" else W.BLUE)
            if wins and l == a and full > 0.6:
                for i in (-1, 1):
                    w.part = "win"
                    w.plate(c + sag + o * (off / 2 * bulge + 18) + q * l * 0.22 * i, W.unit(o - u * t * 0.36), v, (15, 7, 21), trim)
        if j in (0, n - 1):
            for ef in (-1, 1):
                w.part = "seam"
                w.plate(c + sag + (f * ef * b / 2 + s * a / 2) * bulge * 1.02, W.unit(f * ef + s), v, (17, 17, h / n * 0.9), trim)
                w.plate(c + sag + (f * ef * b / 2 - s * a / 2) * bulge * 1.02, W.unit(f * ef - s), v, (17, 17, h / n * 0.9), trim)
    m, k = max(1, round(a / 46)), max(1, round(b / 46))
    for i in range(m):
        for j in range(k):
            w.part = "seam"
            w.plate(c + v * h * (0.55 + 0.45 * full) + s * ((i + 0.5) / m - 0.5) * a + f * ((j + 0.5) / k - 0.5) * b + u * 6 * full, u, f, (a / m * 0.95, 15, b / k * 0.95), trim)
    return c + v * h * (0.55 + 0.45 * full)


def rest(w):
    c = P(-60, 40, 12)                                            # the cathedral has got a slow leak
    blown(w, c, UP, F, 150, 250, 190, A, C, 1.0)
    for i in range(6):                                            # a big fat roof
        for e in (-1, 1):
            for j in range(3):
                w.part = "seam"
                q = c + UP * (206 + 27 * j) + S * e * (70 - 28 * j) + F * (44 * (i - 2.5))
                w.plate(q, W.unit(UP + S * e * 0.95), F, (39, 17, 43), C if (i + j) % 4 else W.BLUE)
    for e in (-1, 1):
        t = blown(w, c + F * 152 + S * 62 * e, UP, F, 84, 84, 330 if e > 0 else 300, A, C, 1.0 if e > 0 else 0.45, 0.0 if e > 0 else 0.34)
        v = UP if e > 0 else W.unit(UP * 0.35 + S * -0.9 + F * 0.5)
        for h, r in enumerate((50, 37, 22, 9)):
            w.part = "spire"
            hoop(w, t + v * (22 + 32 * h), v, F, r, 8 - h, 32, 13, (C, W.BLUE) if h % 2 else (C,), tilt=0.36, off=h % 2)
    for m in range(12):                                           # a rose window, with a valve
        a = math.tau * m / 12
        w.part = "win"
        w.plate(c + F * 158 + UP * 128 + (UP * math.cos(a) + S * math.sin(a)) * 27, F, UP * math.cos(a) + S * math.sin(a), (11, 11, 21), B if m % 2 else W.BLUE)
    lk = c + F * 152 - S * 62 + UP * 176 - S * 60                 # psss
    for m in range(10):
        w.part = "hiss"
        w.plate(lk - S * (24 + 24 * m) + UP * (9 * math.sin(2.2 * m) + 6 * m), F, W.unit(-S + UP * 0.6 * math.cos(2.2 * m)), (8 + m, 7, 21), W.BLUE)
    city = ((190, 210, 96, 80, 210, B), (60, 250, 82, 82, 150, C), (330, 90, 84, 90, 260, C), (-250, 160, 90, 84, 230, B), (-280, -70, 84, 100, 300, C), (-90, -210, 110, 80, 170, B), (-230, -230, 80, 80, 210, A), (330, 250, 80, 80, 170, A), (-120, 290, 84, 80, 190, A))
    for i, (x, y, a, b, h, hue) in enumerate(city):
        d = W.unit(P(x, y, low(x, y)))
        blown(w, d * (R + 12), d, turned(d, F if i % 2 else S), a, b, h, hue, (C, A, B)[i % 3] if hue != (C, A, B)[i % 3] else W.BLUE, 1.0, 0.0)
    p = W.unit(P(190, -190, low(190, -190)))                      # it is only the post office to go
    g = turned(p, F)
    s = np.cross(p, g)
    for i in range(5):
        for j in range(5):
            w.part = "flop"
            x, y = 44 * (i - 2), 44 * (j - 2)
            z = 30 + 21 * math.sin(1.9 * i + 0.8 * j) + (52 if (i, j) in ((1, 2), (2, 2), (2, 1)) else 0) + (25 if (i, j) == (1, 1) else 0)
            w.plate(p * (R + 12 + z) + g * x + s * y, W.unit(p + g * 0.5 * math.cos(1.9 * i) + s * 0.4 * math.sin(2.1 * j)), W.unit(g - p * 0.4 * math.cos(1.9 * i)), (46, 12, 46), B if (i + j) % 3 else W.BLUE)
    for e in (-1, 1):
        w.part = "win"
        w.plate(p * (R + 96) + g * 10 + s * 26 * e, p, g, (22, 8, 34), C)
    q = W.unit(P(330, -330, low(330, -330)))                      # six people are on the foot pump
    g = turned(q, S + F * 0.2)
    s = np.cross(q, g)
    for i in range(4):
        for j in range(6):
            for lay in range(2):
                w.part = "pump"
                v = W.unit(g + q * 0.42 * lay)
                w.plate(q * (R + 24 + 14 * lay) - g * 90 + v * (24 + 46 * i) + s * 46 * (j - 2.5), W.unit(q - g * 0.42 * lay), v, (45, 13, 45), (A if j % 2 else W.BLUE) if lay else B)
    for j in range(6):                                            # pleats
        for m in range(3):
            w.part = "pump"
            w.plate(q * (R + 42 + 17 * m) + g * 78 + s * 46 * (j - 2.5), W.unit(g + q * 0.6 * (-1) ** m), s, (19, 7, 45), C)
    for i in range(6):
        w.part = "folk"
        a = q * (R + 88 + (6 if i % 2 else 34)) - g * (20 - 36 * (i % 2)) + s * 46 * (i - 2.5)
        person(w, a, q, -g if i % 2 else g, (B, C, A)[i % 3], (C, A, B)[i % 3], (2.6, 2.6) if i % 2 else (0.8, 0.8), 1.25)
    tube(w, [q * (R + 30) - g * 100, P(300, -230, 26), P(262, -214, 24), P(222, -150, 30)], 14, (W.BLUE, C), "pump", 20)
    k0, d, f1, s1 = at_(-1.15, 0, 0)                              # and that is the bag that it came in
    for h in range(6):
        for i in range(14):
            a = math.tau * (i + 0.5 * (h % 2)) / 14
            o = f1 * math.cos(a) + s1 * math.sin(a)
            r = 118 - 6 * h + 11 * math.sin(3 * a + h)
            slump = s1 * 2.75 * h * h
            w.part = "bag"
            w.plate(d * (R + 32 + 41 * h) + slump + o * r, W.unit(o + d * 0.15 * math.sin(a * 2)), d, (math.tau * r / 14 * 0.96, 11, 40), B if i % 7 else W.BLUE)
    for i in range(9):
        for e in (-1, 1):
            w.part = "bag"
            a = math.pi * i / 8
            w.plate(d * (R + 262 + 74 * math.sin(a)) + s1 * 68 + f1 * 62 * math.cos(a) + s1 * 74 * e, s1, W.unit(-f1 * math.sin(a) + d * math.cos(a) * 1.2), (17, 8, 30), C)

    def clear(d1, x, z):
        return d1 @ UP > 0.5 or d1 @ d > 0.93

    def put(k, d1, x, z):                                         # these ones have been up since Thursday
        f = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * (rise(d1) + 4)
        if k % 5 == 2:                                            # trees come with it
            for h, r in enumerate((30, 44, 40, 20)):
                w.part = "bush"
                hoop(w, c1 + d1 * (62 + 27 * h), d1, f, r, 9, 27, 14, (A, A, W.BLUE), tilt=(-0.6, -0.1, 0.4, 0.9)[h], off=h % 2)
            for h in range(2):
                w.plate(c1 + d1 * (12 + 24 * h), f, d1, (22, 22, 23), B)
            return
        hue = (B, C, A)[k % 3]
        blown(w, c1, d1, f, 74, 70, 84 + 42 * (k * 7 % 3), hue, (C, A, B)[k % 3], 1.0, 0.05 * math.sin(2 * k))
    spread(w, 150, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (B if d1 @ UP > 0.55 else (A if (h // 3) % 2 else B)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int(q * 5 / math.pi * 1.6) % 2 else B) if abs(lat) < 1.2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "toy", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, 26, 6, second="house")
    land.first(w, "win", "hiss", "folk", "pump", "flop", "spire", "seam", "balloon", "bag", "bush", "land", "core", "core")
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
    "whole": look(P(760, -430, 470), P(0, 0, 130), 108, UP),
    "street": look(P(120, -131, 241), P(0, 60, 120), 112, UP),
    "leak": look(P(330, -90, 330), P(60, -10, 260), 106, UP),
    "pump": look(P(470, -170, 230), P(300, -330, 70), 108, UP),
    "post": look(P(80, -330, 210), P(200, -170, 50), 106, UP),
    "bag": look(at_(-0.72, -60, 330)[0], at_(-1.15, 20, 160)[0], 106, at_(-0.9)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Foam", "cytoplasm": ("Swarm", "layers"), "sky": "Vigil"}
FLORA = [
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silverfish", "Mass", 4), ("Earwig", "Time", 4), ("Poodle", "Charge", 4), ("Corgi", "Space", 4), ("Tapirus", "Mass", 2))]
HIVES = []

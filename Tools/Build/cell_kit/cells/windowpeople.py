"""A department store where the lights have gone out and the window people get down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "windowpeople"
SEED = 4660
NAME = "Hold That Till They Come Back"
DESCRIPTION = "They stand all day with one hand out. At nine they rub their necks. They try on the hats from the other window. The family on the plastic beach have never been wet and go down to the basement to look at the taps. One of them has lost an arm and is asking everybody. There is a dance on the third floor, on the escalators, and it is slow because of the knees. The cleaner has never said anything. Fly in through the glass, up the middle between the escalators, and out over the hats."
ORIGIN = {
    "maker": "somebody who dresses windows",
    "today": "one department store, with the lights out",
    "needs": "an arm, a left one",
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


WX, WZ, FL = 330.0, 300.0, 148.0                                  # so big, and so high to the next floor


def rise(d):
    return table(d, 470, 0.42)


def dummy(w, c, u, f, hue, hat, k=1.0, arms=(1.4, 0.3), gone=0):
    """one hand out, and the neck is stiff"""
    s = np.cross(u, f)
    w.part = "dummy"
    for e in (-1, 1):
        w.plate(c + (s * 10 * e + u * 24) * k, s, u, (13 * k, 15 * k, 48 * k), W.BLUE)
    w.plate(c + u * 53 * k, u, f, (42 * k, 14 * k, 30 * k), hue)
    w.plate(c + u * 77 * k, f, u, (32 * k, 21 * k, 36 * k), hue)
    w.plate(c + u * 101 * k, f, u, (9 * k, 9 * k, 12 * k), W.BLUE)
    w.plate(c + u * 118 * k, f, u, (20 * k, 21 * k, 24 * k), W.BLUE)
    w.plate(c + u * 133 * k, u, f, (36 * k, 6 * k, 38 * k), hat)
    for h, e in enumerate((-1, 1)):
        if gone and e < 0:
            continue
        v = W.unit(-u * math.cos(arms[h]) + f * math.sin(arms[h]) + s * 0.22 * e)
        w.plate(c + (s * 22 * e + u * 90) * k + v * 21 * k, s, v, (9 * k, 10 * k, 42 * k), W.BLUE)


def shop(w):
    for h in range(4):                                            # the floors, with a hole up the middle
        y = FL * h
        for i in range(10):
            for j in range(9):
                x, z = -WX + 66 * (i + 0.5), -WZ + 66.6 * (j + 0.5)
                if h and abs(x) < 190 and abs(z) < 105:
                    continue
                if h == 3 and (abs(x) < 200 and abs(z) < 170):
                    continue
                w.part = "floor"
                w.plate(G(x, y, z), UP, F, (64, 9, 63), (C if (i + j) % 2 else W.BLUE) if h == 0 else (A if (i + j) % 3 else W.BLUE))
        if 0 < h < 3:
            w.part = "rail"
            for e in (-1, 1):
                for i in range(7):
                    w.plate(G(-171 + 57 * i, y + 34, 108 * e), S, F, (8, 8, 53), C)
                    w.plate(G(-171 + 57 * i, y + 18, 108 * e), S, UP, (7, 7, 24), W.BLUE)
                for j in range(4):
                    w.plate(G(200 * e, y + 34, -78 + 52 * j), F, S, (8, 8, 48), C)
        if h < 3:
            w.part = "wall"                                       # the back, and the sides
            for i in range(9):
                for g in range(2):
                    w.plate(G(WX + 8, y + 38 + 72 * g, -266 + 66.6 * i), F, UP, (64, 10, 69), B if (i + g) % 4 else W.BLUE)
            for e in (-1, 1):
                for i in range(10):
                    for g in range(2):
                        w.plate(G(-297 + 66 * i, y + 38 + 72 * g, (WZ + 8) * e), S, UP, (64, 10, 69), B if (i + g + h) % 4 else W.BLUE)
            w.part = "post"
            for i in (-215, 215):
                for z in (-128, 128):
                    w.plate(G(i, y + 72, z), F, UP, (20, 20, 132), W.BLUE)
                    w.plate(G(i, y + 126, z), UP, F, (38, 9, 38), C)


def stairs_(w):
    """there is a dance on these"""
    n = 0
    for h in range(3):
        for e in (-1, 1):
            z = 52 * e
            a, b = G(-165 * e * (-1) ** h, FL * h + 8, z), G(165 * e * (-1) ** h, FL * (h + 1) + 4, z)
            v = W.unit(b - a)
            for i in range(13):
                p = a + (b - a) * (i + 0.5) / 13
                w.part = "step"
                w.plate(p, UP, S, (25, 9, 44), W.BLUE if i % 2 else A)
                if i % 3 == 1:
                    w.part = "belt"
                    for g in (-1, 1):
                        w.plate(p + S * 28 * g + UP * 30, S, v, (17, 8, 78), B)
                if i % 3 == 0:
                    n += 1
                    dummy(w, p + UP * 6, UP, F * (-1) ** n, (B, C, A)[n % 3], (C, A, B)[n % 3], 0.72, (1.4, 1.4) if n % 2 else (0.3, 2.6))


def front(w):
    """and this is where they stand all day"""
    for h in range(3):
        y = FL * h
        for i in range(5):
            z = 120 * (i - 2)
            x = -WX - 8
            w.part = "frame"
            for e in (-1, 1):
                w.plate(G(x, y + 72, z + 56 * e), F, UP, (13, 16, 128), W.BLUE if h else C)
            for g in (6, 138):
                w.plate(G(x, y + g, z), F, S, (15, 18, 100), W.BLUE if h else C)
            if h == 0 and i == 2:                                 # the way in
                w.part = "awning"
                for g in range(5):
                    w.plate(G(x - 42, 146, z - 48 + 24 * g), W.unit(UP - F * 0.5), F, (22, 7, 86), A if g % 2 else W.BLUE)
                continue
            if h == 0:
                w.part = "awning"
                for g in range(5):
                    w.plate(G(x - 36, 150, z - 48 + 24 * g), W.unit(UP - F * 0.5), F, (22, 7, 74), B if g % 2 else W.BLUE)
            if i in (0, 4) or h:
                if (h + i) % 2 == 0:
                    dummy(w, G(x + 40, y + 6, z), UP, -F, (C, A, B)[(h + i) % 3], (B, C, A)[(h + i) % 3], 0.85)
                else:                                             # one has got the glass out
                    w.part = "glass_"
                    for g in range(3):
                        w.plate(G(x, y + 34 + 38 * g, z), F, S, (6, 6, 94), A)
    w.part = "sign"
    for i in range(13):
        w.plate(G(-WX - 14, 3 * FL + 40, 46 * (i - 6)), F, UP, (30 if i % 2 else 42, 12, 58 if i % 2 else 72), C if i % 2 else B)
    for i in range(7):
        a = math.pi * (i + 0.5) / 7
        w.plate(G(-WX - 14, 3 * FL + 78 + 74 * math.sin(a), 74 * math.cos(a)), F, UP * math.cos(a) - S * math.sin(a), (22, 12, 32), W.BLUE if i % 2 else C)


def goods(w):
    n = 0
    for h in range(3):
        for e in (-1, 1):
            for i in range(5):
                x, z = -250 + 118 * i, 208 * e
                n += 1
                if (h, e) == (0, 1):                              # the hats out of the other window
                    w.part = "hat"
                    w.plate(G(x, 28, z), UP, F, (70, 40, 92), C)
                    for g in range(3):
                        q = G(x - 30 + 30 * g, 60, z)
                        w.plate(q, UP, F, (30, 5, 28), (A, B, W.BLUE)[g])
                        w.plate(q + UP * 11, UP, F, (16, 16, 16), (A, B, W.BLUE)[g])
                elif (h, e) == (1, 1):                            # beds
                    w.part = "bed"
                    w.plate(G(x, FL + 24, z), UP, S, (68, 18, 104), W.BLUE)
                    w.plate(G(x, FL + 37, z - 14), UP, S, (70, 8, 74), (B, C)[i % 2])
                    w.plate(G(x, FL + 46, z + 56), S, UP, (70, 8, 66), C)
                elif (h, e) == (2, 1):                            # lamps
                    w.part = "lamp"
                    w.plate(G(x, 2 * FL + 38, z), F, UP, (7, 7, 62), W.BLUE)
                    hoop(w, G(x, 2 * FL + 82, z), UP, F, 21, 7, 31, 6, (C,), tilt=-0.4)
                else:                                             # something on rails
                    w.part = "coat"
                    for g in range(5):
                        w.plate(G(x - 36 + 18 * g, FL * h + 58, z), F, UP, (48, 11, 74), (A, C, B, W.BLUE)[(g + n) % 4])
                    w.plate(G(x, FL * h + 100, z), UP, F, (6, 6, 96), C)
                if n % 2:
                    dummy(w, G(x + 56, FL * h + 6, z - 62 * e), UP, W.unit(-S * e + F * 0.4 * (-1) ** n), (A, C, B)[n % 3], (C, B, W.BLUE)[n % 3], 0.8, gone=n == 9)
    w.part = "cleaner"                                            # has never said anything
    person(w, G(-250, 6, -60), UP, F, W.BLUE, B, (1.0, 1.0), 0.95)
    w.plate(G(-214, 40, -60), S, W.unit(UP - F * 0.5), (7, 7, 92), C)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:                                            # some of them have gone out
            dummy(w, c + d * 3, d, f, (A, C, B)[k // 3 % 3], (B, A, C)[k // 3 % 3], 1.0, (1.4, 0.3), gone=k % 2)
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 3 % 3], (C, B, C)[k // 3 % 3], 2, 1.0)
        else:
            w.part = "lamp"
            for h in range(3):
                w.plate(c + d * (22 + 42 * h), f, d, (9, 9, 40), W.BLUE)
            w.plate(c + d * 146, f, d, (25, 25, 28), C)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.6 and abs(d @ F) * BASE < (WX + 30) * (d @ UP) and abs(d @ S) * BASE < (WZ + 30) * (d @ UP):
            return None
        if d @ UP > 0.7:
            return ("pave", (A, W.BLUE)[(i + h) % 2], (i + h) % 3 == 0, 0)
        return ("street", (B, W.BLUE, A, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if int(q * 12 / math.tau) % 4 == 0 and int((lat + 2) * 6) % 2 else ((B if int((lat + 2) * 5) % 3 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    goods(w)
    front(w)
    stairs_(w)
    shop(w)
    rest(w)
    core(w)
    air.fill(w, "parcel", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "dummy", "cleaner", "person", "hat", "lamp", "bed", "coat", "step", "belt", "sign", "awning", "glass_", "rail", "frame", "post", "floor", "wall", "window", "door", "house", "roof", "pave", "street", "core", "core")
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
    "whole": look(-F * 700 + UP * 1000 + S * 420, UP * 640, 100, UP),
    "windows": look(G(-560, 90, 170), G(-330, 210, 20), 104, UP),
    "up": look(G(-60, 34, 0), G(90, 330, 0), 108, F),
    "floor": look(G(-215, 108, 160), G(260, 60, 100), 106, UP),
    "beds": look(G(300, FL + 112, 136), G(-200, FL + 40, 190), 106, UP),
    "top": look(G(-60, 600, -240), G(20, 200, 20), 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Parade", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owlfly", "Space", 4), ("Microraptor", "Mass", 4), ("Yi", "Time", 4), ("Spoonwing", "Charge", 4), ("Colugo", "Space", 4))]
HIVES = []

"""A cliff that has come out in ledges because it has eaten something
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cliffledges"
SEED = 4953
NAME = "Has It Got Nuts in It"
DESCRIPTION = "The cliff was all right until the pudding. Now it is ledges from top to bottom. Has it got nuts in it, says the cliff."
ORIGIN = {
    "maker": "a cliff, and it had seconds",
    "today": "a bowl, that is empty",
    "needs": "somebody with some cream",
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
    def front(y, z):
        """how far out it comes, there"""
        x = 40 - 0.00085 * y * y - 0.10 * (z - 240)
        x += 34 * math.exp(-((y / 150) ** 2 + ((z - 150) / 90) ** 2))        # that was the pudding
        for q in (-1, 1):
            x += 40 * math.exp(-(((y - 150 * q) / 78) ** 2 + ((z - 235) / 62) ** 2))     # and cheeks
        return x
    spots = []
    for i in range(34):                                           # it has come out in these
        y, z = 336 * (((i * 0.618) % 1) * 2 - 1), 60 + 400 * ((i * 0.381 + 0.13) % 1)
        if abs(y) < 118 and 262 < z < 372 or abs(y) < 74 and 120 < z < 215 or abs(y) < 40 and z < 262:
            continue
        if any((y - a1) ** 2 + (z - b1) ** 2 < 74 ** 2 for a1, b1, _ in spots):
            continue
        spots.append((y, z, 27 + 9 * (i % 3)))
    for i in range(-10, 11):
        for h in range(14):
            y, z = 38 * i, 22 + 36 * h
            x = front(y, z)
            if z < low(min(300, abs(x)), min(300, abs(y))) - (0 if abs(y) < 300 else 90) + 6:
                continue
            if h == 13 and (i % 3 == 0):
                continue
            gy = (front(y + 6, z) - front(y - 6, z)) / 12
            gz = (front(y, z + 6) - front(y, z - 6)) / 12
            n = W.unit(F - S * gy - UP * gz)
            w.part = "cliff"
            w.plate(P(x, y, z), n, UP, (36, 17, 34), B if (i + 2 * h) % 6 else W.BLUE)
            if (i + h) % 2 == 0:
                w.plate(P(x - 130, y, z), -F, UP, (74, 15, 70), B if (i + h) % 4 else W.BLUE)
    for i in range(-10, 11):
        for j in range(4):
            w.part = "grass"
            w.plate(P(front(38 * i, 480) - 14 - 34 * j, 38 * i, 512 + 5 * (i % 2)), UP, F, (36, 14, 32), A if (i + j) % 4 else W.BLUE)
    for y, z, k in spots:
        x = front(y, z)
        w.part = "ledge"
        for m in range(3):                                        # with a bird on
            w.plate(P(x + 23, y + k * 0.78 * (m - 1), z - 3 * abs(m - 1)), W.unit(UP + F * 0.2), F, (k * 0.74, 15, 44 - 8 * abs(m - 1)), C)
            w.plate(P(x + 14, y + k * 0.6 * (m - 1), z - 19), W.unit(F - UP * 0.8), S, (17, 14, k * 0.56), C)
        w.part = "bird"
        if int(y) % 3:
            p = P(x + 30, y, z + 10)
            w.plate(p + UP * 9, F, UP, (17, 17, 19), W.BLUE)
            w.plate(p + UP * 26 + F * 4, F, UP, (12, 12, 12), W.BLUE)
            w.plate(p + UP * 26 + F * 15, F, F, (5, 5, 11), C)
            for q in (-1, 1):
                w.plate(p + UP * 11 + S * 11 * q, W.unit(S * q + UP * 0.3), UP, (12, 5, 19), A)
    for q in (-1, 1):                                             # it feels very sorry for itself
        e = P(front(70 * q, 322) + 8, 70 * q, 322)
        w.part = "face"
        orb(w, e, UP, F, 42, ((W.BLUE,), (W.BLUE, W.BLUE, A)), "face", 5, 26)
        w.part = "face"
        w.plate(e + W.unit(F - UP * 0.45) * 44, W.unit(F - UP * 0.45), UP, (26, 12, 29), C)
        w.plate(e + UP * 34 + F * 30, W.unit(F + UP * 0.8), S, (14, 14, 66), B)
        w.plate(e + UP * 66 + F * 14, F, W.unit(S * q - UP * 0.6), (17, 18, 72), A)
    for m in range(4):
        w.part = "face"
        w.plate(P(front(0, 290 - 27 * m) + 14 + 7 * m, 0, 290 - 27 * m), W.unit(F + UP * 0.25), UP, (28 + 9 * m, 28, 29), B if m < 3 else C)
    for m in range(7):                                            # and that has swollen up
        a = math.pi * (m / 6 - 0.5)
        w.part = "lips"
        w.plate(P(front(0, 160) + 20, 54 * math.sin(a), 176 - 9 * math.cos(a)), F, W.unit(S * math.cos(a) + UP * 0.3 * math.sin(a)), (24, 28, 30), C)
        w.plate(P(front(0, 140) + 20, 46 * math.sin(a), 140 - 16 * math.cos(a)), F, W.unit(S * math.cos(a) + UP * 0.5 * math.sin(a)), (24, 28, 27), C)
    bc = P(292, 60, low(292, 60) + 6)                             # that is what did it
    bu = W.unit(UP + F * 0.55)
    for h in range(4):
        r = (44, 78, 101, 116)[h]
        w.part = "bowl"
        hoop(w, bc + bu * (14 + 27 * h), bu, S, r, max(8, round(math.tau * r / 38)), 34, 12, (A, A, W.BLUE) if h % 2 else (A, W.BLUE, A), tilt=-0.62, off=h % 2)
    for m in range(7):
        w.part = "spoon"
        w.plate(bc + bu * (52 + 27 * m) + S * (28 + 17 * m), F, W.unit(bu + S * 0.62), (17, 12, 31), W.BLUE)
    orb(w, bc + bu * 28 + S * 12, bu, S, 30, ((W.BLUE,), (W.BLUE,)), "spoon", 3, 23)
    for m in range(9):                                            # yes, it had
        a = 2.399 * m
        w.part = "nut"
        q = bc + bu * 34 + (S * math.cos(a) + np.cross(bu, S) * math.sin(a)) * (30 + 5 * m)
        w.plate(q, bu, W.unit(S + bu * 0.3 * m), (17, 15, 23), C)
    ld = [(-262, 252, 44), (232, 330, 30), (-150, 420, 36)]       # it is only cream
    for n, (y, z, _) in enumerate(ld):
        x = front(y, z) + 62
        for h in range(40):
            z1 = z - 27 * h
            if z1 < low(min(440, x + 0.32 * (z - z1)), min(300, abs(y))) + 10:
                break
            w.part = "ladder"
            for q in (-1, 1):
                w.plate(P(x + 0.32 * (z - z1), y + 19 * q, z1), S, W.unit(UP - F * 0.32), (8, 8, 28), A)
            w.plate(P(x + 0.32 * (z - z1), y, z1), F, S, (7, 7, 34), W.BLUE)
        w.part = "folk"
        person(w, P(x + 14, y, z + 4), UP, -F, (A, C, A)[n], W.BLUE, (2.0, 1.4), 0.98)
        for m in range(4):
            w.part = "cream"
            w.plate(P(front(y, z + 60) + 12, y + 30 * (m - 1.5), z + 72 + 13 * (-1) ** m), F, W.unit(S + UP * 0.4 * (-1) ** m), (23, 9, 36), W.BLUE)
    tb = P(262, -210, low(262, 210) + 8)                          # a tub of it
    tu = W.unit(tb)
    for h in range(3):
        w.part = "tub"
        hoop(w, tb + tu * (18 + 33 * h), tu, F, 62, 12, 33, 12, (A, W.BLUE) if h == 1 else (A,), tilt=0, off=h % 2)
    hoop(w, tb + tu * 104, tu, F, 31, 6, 12, 56, (W.BLUE,), tilt=0)

    def clear(d1, x, z):
        return d1 @ UP > 0.42

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if d1 @ F > 0:                                            # the sea has come in to have a look
            for m in range(5):
                w.part = "wave"
                w.plate(c1 + d1 * (14 + 15 * math.sin(math.pi * m / 4)) + s1 * 31 * (m - 2), W.unit(d1 + f1 * 0.9), s1, (31, 13, 29), W.BLUE if m % 2 else A)
                if 0 < m < 4:
                    w.plate(c1 + d1 * 46 + f1 * 14 + s1 * 29 * (m - 2), W.unit(d1 - f1 * 0.6), s1, (16, 10, 25), W.BLUE)
        else:
            d, f, c = d1, f1, c1
            if k % 5 == 0:
                hs(w, c1 + d1 * 2, d1, f1, (C, W.BLUE)[k // 5 % 2], A, 1, 1.0, B)
            else:
                for h, r in ((0, 38), (1, 31), (2, 19)):
                    w.part = "tree"
                    hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
                w.part = "tree"
                w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if d1 @ F > 0.25 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "gulls", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "face", "nut", "spoon", "lips", "bird", "cream", "folk", "ladder", "ledge", "bowl", "tub", "cliff", "grass", "wave", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(860, -260, 430), P(40, 0, 210), 104, UP),
    "face": look(P(430, 40, 330), P(40, 0, 270), 106, UP),
    "up": look(P(190, -60, 110), P(70, 30, 330), 110, UP),
    "bowl": look(P(330, 330, 260), P(270, 50, 60), 104, UP),
    "along": look(P(170, -420, 330), P(50, 0, 260), 106, UP),
    "behind": look(P(-560, 200, 330), P(-80, 0, 230), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Whatkeptyou", "cytoplasm": ("Seafront", "streams"), "sky": "Moonrise"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Murex", "Charge", 4), ("Chimaera", "Time", 4), ("Amblyrhynchus", "Mass", 4), ("Scallop", "Space", 4), ("Zanclus", "Charge", 4))]
HIVES = []

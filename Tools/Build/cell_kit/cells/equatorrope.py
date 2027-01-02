"""The equator being used as a skipping rope by the two poles
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "equatorrope"
SEED = 4886
NAME = "You Have to Jump In on the Ice"
DESCRIPTION = "The north pole has one end and the south pole has the other. They are turning the equator. A line of countries is waiting to run in, and one of them has left its islands behind."
ORIGIN = {
    "maker": "the two poles, with an afternoon off",
    "today": "one equator",
    "needs": "a run up",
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


def pole(w, side, hue, scarf):
    """a very big round person with an icicle for a nose"""
    c = UP * (R + 10) + S * 470 * side
    d = W.unit(c)
    c = d * (R + 8)
    f = turned(d, -S * side + F * 0.5)
    s = np.cross(d, f)
    for h in range(7):
        r = (112, 122, 118, 104, 84, 62, 50)[h]
        w.part = "coat"
        hoop(w, c + d * (24 + 45 * h), d, f, r, round(math.tau * r / 46), 44, 14, (hue, hue, W.BLUE) if h % 3 else (W.BLUE,), tilt=(-0.1, 0, 0.1, 0.3, 0.45, 0.3, 0)[h], off=h % 2)
    m0 = c + d * 392
    orb(w, m0, d, f, 74, ((W.BLUE, W.BLUE, C), (W.BLUE,)), "head", 7, 32)
    for e in (-1, 1):
        w.part = "face"
        w.plate(m0 + W.unit(f + s * 0.36 * e + d * 0.15) * 84, f, d, (13, 11, 24), B)
        w.plate(m0 + W.unit(f + s * 0.16 * e - d * 0.42) * 84, f, W.unit(s * e + d * 0.55), (10, 11, 25), B)
        w.part = "leg"
        w.plate(c + s * 46 * e + f * 40 + d * 10, d, f, (50, 26, 118), B if hue != B else C)
    for m in range(3):
        w.part = "face"
        w.plate(m0 + f * (92 + 24 * m), s, f, (15 - 4 * m, 15 - 4 * m, 23), A)
    for h in range(4):                                            # a bobble hat
        w.part = "hat"
        hoop(w, m0 + d * (44 + 25 * h), d, f, (78, 66, 48, 24)[h], (12, 10, 8, 5)[h], 25, 12, (scarf, W.BLUE) if h % 2 else (scarf,), tilt=(0, 0.5, 0.8, 1.0)[h], off=h % 2)
    orb(w, m0 + d * 146, d, f, 24, ((W.BLUE,),), "hat", 3, 22)
    hand = c + d * 262 + f * 176
    for e in (-1, 1):
        tube(w, [c + d * 272 + s * 84 * e, c + d * 226 + s * 104 * e + f * 82, hand + s * 14 * e - f * 20], 23, (hue, W.BLUE), "arm", 26)
    orb(w, hand, d, f, 30, ((scarf,),), "arm", 4, 28)
    return hand


def rest(w):
    a = pole(w, 1, A, C)
    b = pole(w, -1, B, A)
    ax = W.unit(b - a)
    n = 78
    turn = 0.62                                                   # they are turning the equator
    out = W.unit(UP * math.cos(turn) + F * math.sin(turn))
    pts = []
    for i in range(n + 1):
        t = i / n
        q = a + (b - a) * t + out * 372 * math.sin(math.pi * t) ** 0.8
        pts.append(q)
    for i in range(n):
        q, v = (pts[i] + pts[i + 1]) / 2, pts[i + 1] - pts[i]
        g = W.unit(v)
        s = W.unit(np.cross(g, W.unit(q)))
        l = float(np.linalg.norm(v))
        w.part = "rope"
        for m in range(3):                                        # three strands of it, laid up
            p = math.tau * m / 3 + 0.5 * i
            o = s * math.cos(p) + np.cross(g, s) * math.sin(p)
            w.plate(q + o * 13, o, W.unit(g + np.cross(g, o) * 0.4), (23, 12, l), C if m else (W.BLUE if i % 3 else B))
        if i % 6 == 3:                                            # and it still has the degrees on
            w.part = "tick"
            w.plate(q + np.cross(g, s) * 40, s, np.cross(g, s), (8, 8, 32), W.BLUE)
    for k in range(5):                                            # where it was a moment ago
        o2 = W.unit(UP * math.cos(turn - 0.33 * (k + 1)) + F * math.sin(turn - 0.33 * (k + 1)))
        for i in range(12 - k):
            t = 0.5 + (i - (11 - k) / 2) * 0.05
            q = a + (b - a) * t + o2 * 372 * math.sin(math.pi * t) ** 0.8
            w.part = "swish"
            w.plate(q, W.unit(np.cross(ax, o2)), ax, (13 - 2 * k, 6, 38 - 4 * k), W.BLUE)
    shapes = ((3, 2, 4, 3, 2), (2, 4, 4, 2, 1), (4, 4, 3, 3, 3), (1, 3, 5, 4, 2), (3, 3, 2, 4, 4), (2, 5, 3, 1, 1), (4, 2, 3, 5, 3))

    def country(d, f, k, hue, up, arms):
        """cut out round its own coast, with its rivers still in"""
        s = np.cross(d, f)
        for h, m in enumerate(shapes[k % 7]):
            for i in range(m):
                w.part = "country"
                w.plate(d * (R + 76 + up + 37 * h) + s * 37 * (i - (m - 1) / 2 + 0.3 * math.sin(k + 2 * h)), f, d, (36, 21, 36), hue if (i * 2 + h) % 4 else W.BLUE)
        for e in (-1, 1):
            w.part = "face"
            w.plate(d * (R + 194 + up) + f * 15 + s * 15 * e, f, d, (9, 9, 17), W.BLUE if hue != A else B)
            w.part = "leg"
            g = f * (0.55 * e if up else 0)
            for m in range(2):
                w.plate(d * (R + 46 + up - 28 * m) + s * 17 * e + g * (11 + 22 * m) * (1 if up else 0), f, W.unit(d - g), (12, 12, 27), hue)
            w.plate(d * (R + 14 + up * 0.94) + s * 17 * e + f * 9 + g * 34, d, f, (15, 10, 31), B if hue != B else C)
            v = W.unit(s * e + d * arms)
            for m in range(2):
                w.part = "limb"
                w.plate(d * (R + 150 + up) + s * 62 * e + v * (17 + 27 * m), f, v, (11, 11, 26), hue)

    for i in range(3):                                            # three of them are in already
        d = W.unit(P(14 * i - 50, 130 * (i - 1), low(0, 130 * (i - 1))))
        country(d, turned(d, F), i, (B, A, C)[i], 58 + 24 * (i % 2), 0.9)
    for i in range(11):                                           # and there is a line of them, waiting to run in
        t = 0.80 + 0.36 * i
        c, d, f1, s1 = at_(t, 46 * math.sin(1.3 * i), 0)
        country(d, turned(d, -f1 + s1 * 0.25 * math.sin(2 * i)), i + 3, (A, B, C)[i % 3], 0, (-0.7, 0.2, 1.2, -0.7)[i % 4])
    for i in range(6):                                            # one of them has left its islands behind
        c, d, f1, s1 = at_(0.80 + 0.36 * 4.4 + 0.02 * i, 140 + 38 * (i % 3), 0)
        w.part = "isle"
        w.plate(d * (R + 24 + 9 * i), d, W.unit(f1 + s1 * math.sin(i)), (31, 15, 27), (B, C)[i % 2])

    def clear(d, x, z):
        return d @ UP > 0.62 or abs(d @ S) < 0.34 or abs(d @ S) > 0.55 and d @ UP > 0.35

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 4 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k // 4 % 2], C, 1 + k % 3 // 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 118, clear, put)

    def paint(d, i, h):                                           # the sea, with the holes where they were
        m = math.sin(5 * float(d @ F) + 2) + math.sin(6 * float(d @ S)) + math.sin(5 * float(d @ UP) + 1)
        if d @ UP > 0.6 or abs(d @ S) < 0.3:
            return ("land", (C if (i + h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
        return ("land", (B if m > 0.7 else (C if m > -0.1 else A)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if (int((lat + 1.6) * 5) + int(q * 5)) % 2 else W.BLUE) if int(q * 5) % 5 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "flake", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="balloon")
    land.first(w, "face", "hat", "tick", "head", "arm", "limb", "leg", "coat", "rope", "swish", "country", "isle", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(900, 40, 330), P(40, 0, 190), 108, UP),
    "rope": look(P(330, 260, 330), P(120, -120, 300), 112, UP),
    "pole": look(P(260, 170, 330), P(-10, 470, 170), 106, UP),
    "under": look(P(-190, 0, 160), P(170, 0, 270), 112, UP),
    "line": look(at_(0.95, 170, 190)[0], at_(1.7, 0, 90)[0], 108, at_(1.3)[1]),
    "last": look(at_(3.9, -150, 170)[0], at_(3.2, 0, 90)[0], 108, at_(3.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Mindthecarpet", "cytoplasm": ("Parade", "layers"), "sky": "Trench"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uroplatus", "Space", 4), ("SpiderCrab", "Charge", 4), ("Physalia", "Mass", 4), ("MuskOx", "Time", 2), ("Megaloceros", "Mass", 2))]
HIVES = []
